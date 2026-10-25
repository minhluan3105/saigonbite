"""Repository cho các persistent class của Iteration 1."""

from ordering.models import Hub, MenuItem, Order, OrderLine, Voucher


class MenuItemRepository:
    def available_at_hub(self, hub_id: int):
        """Món còn bán tại một hub. Món đã archive không hiện ra (AS-07)."""
        return (
            MenuItem.objects.filter(
                hub_id=hub_id, is_available=True, is_archived=False, brand__is_archived=False
            )
            .select_related("brand")
            .order_by("brand__name", "name")
        )

    def get(self, menu_item_id: int) -> MenuItem:
        return MenuItem.objects.select_related("brand", "hub").get(pk=menu_item_id)


class HubRepository:
    def active(self):
        return Hub.objects.filter(is_archived=False).order_by("name")

    def get(self, hub_id: int) -> Hub:
        return Hub.objects.get(pk=hub_id)

    def active_order_count(self, hub_id: int) -> int:
        """Số đơn đang chiếm công suất bếp. AS-02: chốt lại mốc giải phóng
        công suất sau khi khách hàng xác nhận."""
        return Order.objects.filter(
            hub_id=hub_id, status__in=[Order.PLACED, Order.CONFIRMED, Order.PREPARING]
        ).count()


class VoucherRepository:
    def get_active(self, code: str):
        return Voucher.objects.filter(code=code, is_active=True).first()


class OrderRepository:
    def create_with_lines(self, *, customer, hub, voucher, delivery_address,
                          distance_km, breakdown, line_specs) -> Order:
        """Tạo đơn và các dòng của nó. Gọi trong transaction ở tầng service."""
        order = Order.objects.create(
            customer=customer, hub=hub, voucher=voucher,
            delivery_address=delivery_address, distance_km=distance_km,
            status=Order.PLACED,
            subtotal=breakdown.subtotal, delivery_fee=breakdown.delivery_fee,
            discount=breakdown.discount, total=breakdown.total,
        )
        OrderLine.objects.bulk_create([
            OrderLine(
                order=order, menu_item=spec["menu_item"], quantity=spec["quantity"],
                unit_price=spec["unit_price"],
                line_total=spec["unit_price"] * spec["quantity"],
            )
            for spec in line_specs
        ])
        return order

    def get(self, order_id: int) -> Order:
        return Order.objects.select_related("hub", "customer").prefetch_related(
            "lines__menu_item"
        ).get(pk=order_id)

    def recent(self, limit: int = 20):
        return Order.objects.select_related("hub", "customer").order_by("-placed_at")[:limit]
