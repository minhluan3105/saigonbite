"""PlaceOrderService: domain service of UC3 Place an order (owner 523V0010).

Follows the UC3 sequence diagram (Part 2, Figure 3.1.4):
  place() -> HubRepository.get / activeOrderCount -> [busy? HubTooBusy]
          -> quote() -> MenuItemRepository.availableAtHub, VoucherRepository.getActive,
                        PricingPolicy.priceOrder
          -> OrderRepository.createWithLines (one transaction)
          -> [online] PaymentGateway.authorize -> [declined] Order PLACED -> CANCELLED

Repositories and gateways are passed in, so the service has no Django import
and can be tested with fakes.
"""

from dataclasses import dataclass, field

from ordering.domain.order_states import OrderStatus
from ordering.domain.payment_rules import PaymentMethod, PaymentStatus
from ordering.domain.pricing import DeliveryTooFar, LineInput, PriceBreakdown, PricingPolicy

MAX_QUANTITY = 20


class OrderError(Exception):
    """Base class: a UC3 exception condition; the message is shown to the customer."""


class EmptyOrder(OrderError):
    pass


class InvalidQuantity(OrderError):
    pass


class MixedBrands(OrderError):
    """UC3 scenario: one brand at one hub per order."""


class HubClosed(OrderError):
    """Precondition: the hub is open (not Closed or Paused)."""


class HubTooBusy(OrderError):
    """Exception 6.1: hub load >= busy threshold; quieter hubs suggested (FR-06)."""

    def __init__(self, message, quieter_hubs=()):
        super().__init__(message)
        self.quieter_hubs = list(quieter_hubs)


class ItemUnavailable(OrderError):
    """Exception 6.2: an item became unavailable; it is removed from the cart."""

    def __init__(self, message, menu_item_ids=()):
        super().__init__(message)
        self.menu_item_ids = list(menu_item_ids)


class PaymentMethodNotAllowed(OrderError):
    """A-05: payment options depend on the customer type."""


class PriceChanged(OrderError):
    """Post-condition guard: the saved price must equal the breakdown the customer saw."""

    def __init__(self, message, breakdown=None):
        super().__init__(message)
        self.breakdown = breakdown


class PaymentDeclined(OrderError):
    """Exception 6.3: order CANCELLED, the customer may choose another method."""

    def __init__(self, message, order=None):
        super().__init__(message)
        self.order = order


__all__ = [
    "PlaceOrderService", "OrderDraft", "OrderError", "EmptyOrder", "InvalidQuantity",
    "MixedBrands", "HubClosed", "HubTooBusy", "ItemUnavailable", "PaymentMethodNotAllowed",
    "PaymentDeclined", "PriceChanged", "DeliveryTooFar", "PriceBreakdown",
]


@dataclass
class OrderDraft:
    """Everything OrderRepository.create_with_lines needs to save one order."""

    customer: object
    hub: object
    voucher: object
    delivery_address_text: str
    payment_method: str
    breakdown: PriceBreakdown
    lines: list = field(default_factory=list)   # [(hub_menu_item, quantity)]


class PlaceOrderService:
    busy_threshold = 0.8   # default; each Hub row may set its own (A-02)

    def __init__(self, *, hubs, menu_items, vouchers, orders, payments, pricing=None):
        self.hubs = hubs
        self.menu_items = menu_items
        self.vouchers = vouchers
        self.orders = orders
        self.payments = payments
        self.pricing = pricing or PricingPolicy()

    # -- helpers used by the controller before quote() -------------------
    def distance_km(self, hub, address) -> float:
        """UC3 step 3.1: distance from the hub to the chosen delivery address."""
        return self.pricing.distance_km(hub.latitude, hub.longitude,
                                        address.latitude, address.longitude)

    def hub_load(self, hub) -> float:
        return self.hubs.active_order_count(hub.pk) / max(hub.capacity_units, 1)

    def is_busy(self, hub) -> bool:
        threshold = float(hub.busy_threshold or self.busy_threshold)
        return self.hubs.active_order_count(hub.pk) >= hub.capacity_units * threshold

    # -- design methods ----------------------------------------------------
    def quote(self, hub_id, items, distance_km, code="") -> PriceBreakdown:
        """Price a cart without saving anything (UC3 steps 2.1-5.1).

        items: [{"menu_item_id": int, "quantity": int}, ...]
        Returns a BreakdownView: the PriceBreakdown plus the priced lines
        (``hub_items``, ``quantities``), the voucher used and ``voucher_note``. Raises EmptyOrder, InvalidQuantity, MixedBrands,
        ItemUnavailable, DeliveryTooFar.
        """
        hub = self.hubs.get(hub_id)
        hub_items, quantities = self._check_lines(hub_id, items)
        lines = [LineInput(unit_price=hi.price, quantity=q) for hi, q in zip(hub_items, quantities)]
        subtotal = sum(line.line_total for line in lines)

        code = (code or "").strip().upper()
        voucher = self.vouchers.get_active(code) if code else None
        problem = self.pricing.voucher_problem(subtotal, voucher, code)
        if problem:
            voucher = None   # exception 4.1: continue without discount, show reason

        breakdown = self.pricing.price_order(lines, distance_km, voucher, load=self.hub_load(hub))
        return BreakdownView.of(breakdown, hub_items, quantities, voucher, problem)

    def place(self, customer, hub_id, items, address, distance_km, code, method,
              expected_total=None):
        """Create the order (UC3 steps 6.1-6.4).

        Post-condition: Order in PLACED with >= 1 OrderLine, price fields equal
        to the breakdown shown (checked with ``expected_total``), an
        OrderStatusChange (- -> PLACED), a Payment (online AUTHORIZED, cash
        PENDING), and the hub load count + 1.
        """
        if method not in PaymentMethod.allowed_for(customer.customer_type):
            raise PaymentMethodNotAllowed(
                f"{PaymentMethod.LABELS.get(method, method)} is not available for your account.")

        hub = self.hubs.get(hub_id)
        if hub.status != "OPEN":
            raise HubClosed(f"{hub.name} is not taking orders right now.")
        if self.is_busy(hub):   # busy check before pricing: no DB writes for a busy hub
            raise HubTooBusy(f"{hub.name} is busy and cannot take new orders right now.",
                             self.quieter_hubs(hub, items))

        breakdown = self.quote(hub_id, items, distance_km, code)
        if expected_total is not None and int(expected_total) != breakdown.total:
            raise PriceChanged(
                f"The price changed from {int(expected_total):,} to {breakdown.total:,} VND "
                "(hub load or menu changed). Please review it and confirm again.", breakdown)
        voucher = breakdown.voucher
        draft = OrderDraft(
            customer=customer, hub=hub, voucher=voucher,
            delivery_address_text=str(address), payment_method=method,
            breakdown=breakdown, lines=list(zip(breakdown.hub_items, breakdown.quantities)),
        )
        order = self.orders.create_with_lines(draft, draft.lines)

        if PaymentMethod.is_online(method):
            result = self.payments.authorize(order.total, method)
            if result.approved:
                self.orders.record_payment(order, PaymentStatus.AUTHORIZED, transaction_ref=result.ref)
            else:
                with self.orders.atomic():
                    change = order.change_status(OrderStatus.CANCELLED, by="payment-gateway",
                                                 reason=result.message)
                    self.orders.save(order)
                    self.orders.add_status_change(change)
                    self.orders.record_payment(order, PaymentStatus.DECLINED)
                raise PaymentDeclined(
                    f"Payment was declined ({result.message}). Order {order.order_no} was "
                    f"cancelled; please choose another payment method.", order)
        return order

    def quieter_hubs(self, busy_hub, items, limit=3):
        """FR-06: up to three open, non-busy hubs that sell the same brand."""
        brand_id = None
        if items:
            brand_id = self.menu_items.get(int(items[0]["menu_item_id"])).brand_id
        candidates = [h for h in self.hubs.open_hubs(brand_id) if h.pk != busy_hub.pk]
        quiet = [h for h in candidates if not self.is_busy(h)]
        return sorted(quiet, key=self.hub_load)[:limit]

    # -- internal ----------------------------------------------------------
    def _check_lines(self, hub_id, items):
        if not items:
            raise EmptyOrder("Your cart is empty. Add at least one item.")
        available = {hi.menu_item_id: hi for hi in self.menu_items.available_at_hub(hub_id)}
        hub_items, quantities, missing = [], [], []
        for item in items:
            try:
                quantity = int(item["quantity"])
            except (TypeError, ValueError):
                raise InvalidQuantity("Quantity must be a whole number.")
            if not 1 <= quantity <= MAX_QUANTITY:
                raise InvalidQuantity(f"Quantity must be between 1 and {MAX_QUANTITY}.")
            hub_item = available.get(int(item["menu_item_id"]))
            if hub_item is None:
                missing.append(int(item["menu_item_id"]))
                continue
            hub_items.append(hub_item)
            quantities.append(quantity)
        if missing:
            raise ItemUnavailable(
                "Some items are no longer available at this hub and were removed from "
                "your cart. Please check the new price.", missing)
        if len({hi.menu_item.brand_id for hi in hub_items}) > 1:
            raise MixedBrands("An order can contain items from one brand only.")
        return hub_items, quantities


@dataclass(frozen=True)
class BreakdownView(PriceBreakdown):
    """PriceBreakdown plus what the view needs to show it (lines, voucher note)."""

    hub_items: tuple = ()
    quantities: tuple = ()
    voucher: object = None
    voucher_note: str = ""

    @classmethod
    def of(cls, b, hub_items, quantities, voucher, note):
        return cls(**b.__dict__, hub_items=tuple(hub_items), quantities=tuple(quantities),
                   voucher=voucher, voucher_note=note or "")

    @property
    def rows(self):
        return [(hi, q, hi.price * q) for hi, q in zip(self.hub_items, self.quantities)]
