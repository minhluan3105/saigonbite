"""OrderIntakeService: domain service of UC7 Confirm or reject an incoming
order (owner 523V0010).

Follows the UC7 sequence diagram (Part 2, Figure 3.2.4):
  incoming(hubId) -> OrderRepository.incomingAtHub
  confirm(orderNo, staff, estPrep) -> OrderRepository.get
      -> OrderStateMachine.checkTransition(PLACED, CONFIRMED)
      -> OrderRepository.save + addStatusChange -> Notifier.notify
  reject(orderNo, staff, reason) -> OrderStateMachine.checkTransition(PLACED, REJECTED)
      -> [sold out] HubMenuItemRepository.setAvailable(hubId, itemCode, false)
      -> OrderRepository.save + addStatusChange
      -> [paid online] PaymentGateway.refund -> Notifier.notify
No Django import: repositories, gateway and notifier are passed in.
"""

from datetime import datetime, timezone

from ordering.domain.order_states import OrderStateMachine, OrderStatus
from ordering.domain.payment_rules import PaymentStatus, PaymentType

MIN_PREP, MAX_PREP = 1, 120


class IntakeError(Exception):
    """A UC7 exception condition; the message is shown to kitchen staff."""


class InvalidInput(IntakeError):
    pass


class NotYourHub(IntakeError):
    """Precondition: the staff member works at the order's hub."""


class OrderIntakeService:
    confirm_limit_min = 5   # A-09: after 5 minutes an order is Overdue

    def __init__(self, *, orders, hub_menu_items, notifier, payments, state_machine=None,
                 now=None):
        self.orders = orders
        self.hub_menu_items = hub_menu_items
        self.notifier = notifier
        self.payments = payments
        self.state_machine = state_machine or OrderStateMachine
        self.now = now or (lambda: datetime.now(timezone.utc))

    def incoming(self, hub_id):
        """PLACED orders of one hub, oldest first, with age and Overdue flag (step 1.1)."""
        now = self.now()
        orders = list(self.orders.incoming_at_hub(hub_id))
        for order in orders:
            order.age_minutes = int((now - order.placed_at).total_seconds() // 60)
            order.is_overdue = order.age_minutes >= self.confirm_limit_min
        return orders

    def confirm(self, order_no, staff, est_prep):
        """Post-condition: CONFIRMED with est_prep_minutes, change recorded, customer notified."""
        est = self._prep_minutes(est_prep)
        order = self.orders.get(order_no)
        self._check_staff(order, staff)
        self.state_machine.check_transition(order.status, OrderStatus.CONFIRMED)

        with self.orders.atomic():
            change = order.change_status(OrderStatus.CONFIRMED, by=staff.user.username,
                                         reason=f"Estimated prep {est} min")
            order.est_prep_minutes = est
            order.decided_by = staff
            self.orders.save(order)
            self.orders.add_status_change(change)
        self.notifier.notify(order.customer,
                             f"Order {order.order_no} was confirmed. Ready in about {est} minutes.")
        return order

    def reject(self, order_no, staff, reason, sold_out_item_code=""):
        """Post-condition: REJECTED with reason, change recorded, refund if paid
        online, sold-out item hidden at this hub, customer notified."""
        reason = (reason or "").strip()
        if not reason:
            raise InvalidInput("Choose or type a reason before rejecting the order.")
        if len(reason) > 255:
            raise InvalidInput("The reason must be at most 255 characters.")
        order = self.orders.get(order_no)
        self._check_staff(order, staff)
        self.state_machine.check_transition(order.status, OrderStatus.REJECTED)

        with self.orders.atomic():
            if sold_out_item_code:
                if sold_out_item_code not in self.orders.item_codes(order):
                    raise InvalidInput("The sold-out item must be one of the items in this order.")
                self.mark_unavailable(order.hub_id, sold_out_item_code)
            change = order.change_status(OrderStatus.REJECTED, by=staff.user.username,
                                         reason=reason)
            order.reject_reason = reason
            order.decided_by = staff
            self.orders.save(order)
            self.orders.add_status_change(change)

            payment = self.orders.payment_of(order)
            if payment is not None:
                if payment.payment_type == PaymentType.ONLINE and payment.status == PaymentStatus.AUTHORIZED:
                    self.payments.refund(payment.payment_no, payment.amount)
                    self.orders.record_payment(order, PaymentStatus.REFUNDED)
                elif payment.payment_type == PaymentType.CASH:
                    self.orders.record_payment(order, PaymentStatus.VOIDED)
        self.notifier.notify(order.customer, f"Order {order.order_no} was rejected: {reason}")
        return order

    def mark_unavailable(self, hub_id, item_code):
        """Exception 3b: hide a sold-out item at this hub only (HubMenuItem.is_available)."""
        self.hub_menu_items.set_available(hub_id, item_code, False)

    # -- internal ----------------------------------------------------------
    @staticmethod
    def _prep_minutes(value):
        try:
            est = int(value)
        except (TypeError, ValueError):
            raise InvalidInput("Estimated prep time must be a whole number of minutes.")
        if not MIN_PREP <= est <= MAX_PREP:
            raise InvalidInput(f"Estimated prep time must be {MIN_PREP}-{MAX_PREP} minutes.")
        return est

    @staticmethod
    def _check_staff(order, staff):
        if staff is None or staff.role != "KITCHEN" or staff.hub_id != order.hub_id:
            raise NotYourHub("You can only answer orders of the hub you work at.")
