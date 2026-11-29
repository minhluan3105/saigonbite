"""Repositories: the only classes that use the Django ORM (data access layer).

Method names follow the design class diagrams of UC3 (Figure 3.1.5) and UC7
(Figure 3.2.5), written in Python style: availableAtHub -> available_at_hub,
activeOrderCount -> active_order_count, createWithLines -> create_with_lines,
incomingAtHub -> incoming_at_hub, addStatusChange -> add_status_change,
setAvailable -> set_available.
"""

import uuid

from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from ordering.domain.order_states import OrderStatus
from ordering.domain.payment_rules import PaymentMethod, PaymentStatus, PaymentType
from ordering.models import (
    Brand, Customer, Hub, HubMenuItem, MenuItem, Order, OrderStatusChange, Payment, Staff, Voucher,
)


class HubRepository:
    def get(self, hub_id: int) -> Hub:
        return Hub.objects.get(pk=hub_id)

    def open_hubs(self, brand_id=None):
        """Open hubs; only those offering ``brand_id`` when it is given."""
        qs = Hub.objects.filter(status=Hub.OPEN)
        if brand_id is not None:
            qs = qs.filter(brands__pk=brand_id, brands__status=Brand.ACTIVE)
        return list(qs.distinct().order_by("name"))

    def active_order_count(self, hub_id: int) -> int:
        """A-02: orders that occupy kitchen capacity (PLACED, CONFIRMED, PREPARING)."""
        return Order.objects.filter(hub_id=hub_id, status__in=OrderStatus.ACTIVE).count()


class MenuItemRepository:
    def available_at_hub(self, hub_id: int, brand_id=None):
        """HubMenuItem rows a customer may order at this hub (UC3 step 1.1)."""
        qs = (HubMenuItem.objects
              .filter(hub_id=hub_id, is_available=True,
                      menu_item__status=MenuItem.ACTIVE, menu_item__brand__status=Brand.ACTIVE,
                      menu_item__brand__hubs__pk=hub_id)
              .select_related("menu_item", "menu_item__brand")
              .order_by("menu_item__brand__name", "menu_item__name"))
        if brand_id is not None:
            qs = qs.filter(menu_item__brand_id=brand_id)
        return list(qs.distinct())

    def brands_at_hub(self, hub_id: int):
        return list(Brand.objects.filter(hubs__pk=hub_id, status=Brand.ACTIVE).order_by("name"))

    def get(self, menu_item_id: int) -> MenuItem:
        return MenuItem.objects.select_related("brand").get(pk=menu_item_id)


class HubMenuItemRepository:
    def set_available(self, hub_id: int, item_code: str, flag: bool) -> int:
        """UC7 exception 3b: change availability of one item at one hub only."""
        return HubMenuItem.objects.filter(hub_id=hub_id, menu_item__item_code=item_code).update(
            is_available=flag, updated_at=timezone.now())


class VoucherRepository:
    def get_active(self, code: str):
        """Active voucher whose validity period contains today, or None."""
        today = timezone.localdate()
        return Voucher.objects.filter(
            code__iexact=code, status=Voucher.ACTIVE, valid_from__lte=today, valid_to__gte=today,
        ).first()


class CustomerRepository:
    def for_user(self, user):
        return Customer.objects.filter(user=user).first() if user.is_authenticated else None

    def addresses(self, customer):
        return list(customer.addresses.order_by("id"))

    def address(self, customer, address_id):
        return customer.addresses.filter(pk=address_id).first()


class StaffRepository:
    def for_user(self, user):
        if not user.is_authenticated:
            return None
        return Staff.objects.select_related("hub", "user").filter(user=user).first()


class OrderRepository:
    def atomic(self):
        """Unit of work: the domain groups several saves into one DB transaction."""
        return transaction.atomic()

    def create_with_lines(self, draft, lines) -> Order:
        """Save Order (PLACED) + OrderLines + first OrderStatusChange + Payment
        in ONE transaction (UC3 step 6.2)."""
        b = draft.breakdown
        online = PaymentMethod.is_online(draft.payment_method)
        with transaction.atomic():
            order = Order.objects.create(
                order_no=f"TMP-{uuid.uuid4().hex[:8]}", customer=draft.customer, hub=draft.hub,
                voucher=draft.voucher, placed_at=timezone.now(), status=OrderStatus.PLACED,
                delivery_address_text=draft.delivery_address_text, distance_km=b.distance_km,
                subtotal=b.subtotal, delivery_fee=b.delivery_fee, surcharge=b.surcharge,
                quiet_hub_discount=b.quiet_hub_discount, voucher_discount=b.voucher_discount,
                total=b.total, payment_method=draft.payment_method,
            )
            order.order_no = f"SB-{order.pk:06d}"
            order.save(update_fields=["order_no"])
            for hub_item, quantity in lines:
                order.add_line(hub_item, quantity).save()
            OrderStatusChange.objects.create(order=order, from_status="",
                                             to_status=OrderStatus.PLACED,
                                             changed_by=draft.customer.user.username,
                                             reason="Order placed")
            Payment.objects.create(
                payment_no=f"PAY-{order.pk:06d}", order=order, amount=order.total,
                payment_type=PaymentType.ONLINE if online else PaymentType.CASH,
                status=PaymentStatus.PENDING,
                provider="Simulated gateway" if online else "",
                method=draft.payment_method,
            )
        return order

    def get(self, order_no: str) -> Order:
        return (Order.objects.select_related("hub", "customer", "customer__user", "voucher")
                .get(order_no=order_no))

    def save(self, order: Order) -> None:
        order.save()

    def add_status_change(self, change: OrderStatusChange) -> None:
        change.save()

    def incoming_at_hub(self, hub_id: int):
        """PLACED orders of a hub, oldest first (UC7 step 1.1)."""
        return (Order.objects.filter(hub_id=hub_id, status=OrderStatus.PLACED)
                .select_related("customer", "payment")
                .prefetch_related("lines__menu_item")
                .order_by("placed_at", "id"))

    def decided_at_hub(self, hub_id: int, limit: int = 8):
        return (Order.objects.filter(hub_id=hub_id)
                .filter(Q(status=OrderStatus.CONFIRMED) | Q(status=OrderStatus.REJECTED))
                .select_related("decided_by").order_by("-placed_at")[:limit])

    def for_customer(self, customer, limit: int = 10):
        return Order.objects.filter(customer=customer).select_related("hub")[:limit]

    def lines_of(self, order: Order):
        return list(order.lines.select_related("menu_item").order_by("id"))

    def history_of(self, order: Order):
        return list(order.history.all())

    def item_codes(self, order: Order):
        return set(order.lines.values_list("menu_item__item_code", flat=True))

    def payment_of(self, order: Order):
        return Payment.objects.filter(order=order).first()

    def record_payment(self, order: Order, status: str, transaction_ref: str = "") -> None:
        fields = {"status": status}
        if transaction_ref:
            fields["transaction_ref"] = transaction_ref
        if status == PaymentStatus.AUTHORIZED:
            fields["paid_at"] = timezone.now()
        Payment.objects.filter(order=order).update(**fields)
