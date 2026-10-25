"""Lớp CONTROLLER — nhận request, gọi service, chọn template.

View không chứa luật nghiệp vụ và không gọi ORM trực tiếp: luật ở
ordering/domain/, truy cập dữ liệu ở ordering/data/repositories.py.
Đây là bộ khung của Iteration 1; màn hình đặt hàng thật dựng ở D3–D4.
"""

from django.http import JsonResponse
from django.shortcuts import render

from ordering.data.repositories import (
    HubRepository, MenuItemRepository, OrderRepository,
)

hubs = HubRepository()
menu_items = MenuItemRepository()
orders = OrderRepository()


def home(request):
    """Danh sách hub và vài đơn gần nhất — màn hình kiểm hệ thống còn chạy."""
    return render(request, "ordering/home.html", {
        "hubs": hubs.active(),
        "recent_orders": orders.recent(5),
    })


def hub_menu(request, hub_id: int):
    """Thực đơn còn bán tại một hub (nền cho UC #3)."""
    hub = hubs.get(hub_id)
    return render(request, "ordering/hub_menu.html", {
        "hub": hub,
        "items": menu_items.available_at_hub(hub_id),
        "active_orders": hubs.active_order_count(hub_id),
    })


def health(request):
    """Kiểm nhanh ứng dụng và database còn sống — dùng khi chạy trên máy khác."""
    return JsonResponse({
        "status": "ok",
        "hubs": hubs.active().count(),
        "iteration": "I1 skeleton",
    })
