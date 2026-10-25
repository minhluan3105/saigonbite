"""UC #3 Place an order — luồng thành công, kiểm xuyên ba lớp tới database.

Test này sẽ được viết lại ở D5 theo đúng hậu điều kiện của use case
description. Bản này chỉ chứng minh bộ khung chạy thông.
"""

from django.test import TestCase

from ordering.data.repositories import (
    HubRepository, MenuItemRepository, OrderRepository, VoucherRepository,
)
from ordering.domain.order_service import PlaceOrderService
from ordering.models import Brand, Customer, Hub, MenuItem, Order


class PlaceOrderTests(TestCase):
    def setUp(self):
        self.hub = Hub.objects.create(name="Hub Quận 7", district="Quận 7", capacity_units=20)
        brand = Brand.objects.create(name="Phở Sài Gòn")
        brand.hubs.add(self.hub)
        self.item = MenuItem.objects.create(
            brand=brand, hub=self.hub, name="Phở bò tái", price=55_000
        )
        self.customer = Customer.objects.create(full_name="Nguyễn Văn A", phone="0900000001")
        self.service = PlaceOrderService(
            orders=OrderRepository(), menu_items=MenuItemRepository(),
            hubs=HubRepository(), vouchers=VoucherRepository(),
        )

    def test_dat_don_thanh_cong_thi_luu_duoc_va_doc_lai_dung_tong(self):
        order = self.service.place(
            customer=self.customer, hub_id=self.hub.pk,
            items=[{"menu_item_id": self.item.pk, "quantity": 2}],
            delivery_address="123 Nguyễn Thị Thập, Quận 7", distance_km=2.0,
        )
        saved = Order.objects.get(pk=order.pk)
        self.assertEqual(saved.status, Order.PLACED)
        self.assertEqual(saved.subtotal, 110_000)
        self.assertEqual(saved.delivery_fee, 15_000)
        self.assertEqual(saved.total, 125_000)
        self.assertEqual(saved.lines.count(), 1)

    def test_mon_khong_con_ban_thi_tu_choi(self):
        self.item.is_available = False
        self.item.save()
        with self.assertRaises(Exception):
            self.service.place(
                customer=self.customer, hub_id=self.hub.pk,
                items=[{"menu_item_id": self.item.pk, "quantity": 1}],
                delivery_address="123 Nguyễn Thị Thập", distance_km=2.0,
            )
