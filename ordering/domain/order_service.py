"""Điều phối UC #3 Place an order (chủ sở hữu: Võ Minh Luân — 523V0010).

Service nhận repository từ ngoài vào, nên kiểm được bằng repository giả.
Luật nghiệp vụ nằm ở pricing.py và order_states.py, service chỉ ghép lại.

NHÁP v1 (25/10/2026) — luồng thành công. Luồng lỗi, voucher và luật hub bận
hoàn thiện ở Iteration 2 theo roadmap.
"""

from django.db import transaction

from ordering.domain import pricing

#: AS-02 (chờ xác nhận): hub ngừng nhận đơn khi vượt tỉ lệ này của công suất.
BUSY_THRESHOLD = 0.8


class HubTooBusy(Exception):
    """Hub đã quá tải, không nhận đơn mới."""


class ItemUnavailable(Exception):
    """Món không còn bán tại hub này."""


class EmptyOrder(Exception):
    """Đơn không có dòng nào."""


class PlaceOrderService:
    def __init__(self, *, orders, menu_items, hubs, vouchers):
        self.orders = orders
        self.menu_items = menu_items
        self.hubs = hubs
        self.vouchers = vouchers

    def quote(self, *, hub_id, items, distance_km, voucher_code=""):
        """Tính giá trước khi khách xác nhận.

        items: [{"menu_item_id": int, "quantity": int}, ...]
        Trả về (breakdown, line_specs, voucher).
        """
        if not items:
            raise EmptyOrder("Đơn chưa có món nào")

        available = {m.pk: m for m in self.menu_items.available_at_hub(hub_id)}
        line_specs, lines = [], []
        for item in items:
            menu_item = available.get(item["menu_item_id"])
            if menu_item is None:
                raise ItemUnavailable(f"Món {item['menu_item_id']} không còn bán tại hub này")
            quantity = int(item["quantity"])
            line_specs.append(
                {"menu_item": menu_item, "quantity": quantity, "unit_price": menu_item.price}
            )
            lines.append(pricing.LineInput(unit_price=menu_item.price, quantity=quantity))

        voucher = self.vouchers.get_active(voucher_code) if voucher_code else None
        breakdown = pricing.price_order(lines, distance_km, voucher)
        return breakdown, line_specs, voucher

    def place(self, *, customer, hub_id, items, delivery_address, distance_km, voucher_code=""):
        """Hậu điều kiện: đơn tồn tại trong DB ở trạng thái PLACED, tổng tiền
        bằng đúng bảng giá đã hiện cho khách trước khi xác nhận."""
        hub = self.hubs.get(hub_id)
        if self.hubs.active_order_count(hub_id) >= hub.capacity_units * BUSY_THRESHOLD:
            raise HubTooBusy(f"{hub.name} đang quá tải, mời chọn hub khác")

        breakdown, line_specs, voucher = self.quote(
            hub_id=hub_id, items=items, distance_km=distance_km, voucher_code=voucher_code
        )
        with transaction.atomic():
            return self.orders.create_with_lines(
                customer=customer, hub=hub, voucher=voucher,
                delivery_address=delivery_address, distance_km=distance_km,
                breakdown=breakdown, line_specs=line_specs,
            )
