"""Integration of UC3 and UC7 through the web pages (report section 4.3.6)."""

import re

from django.urls import reverse

from ordering.models import MenuItem, Order
from ordering.tests.base import SeededTestCase


class OneOrderThroughUC3AndUC7(SeededTestCase):

    def test_INT_TC01_one_order_from_customer_to_kitchen_and_back(self):
        """INT-TC01 | One order goes UC3 -> UC7 through the web pages with the same price everywhere
        Input: an logs in, opens Hub Quận 7 / Phở Sài Gòn, orders 2 x Phở bò tái (Home, cash); bep.q7 confirms it with 15 minutes; an reopens the order.
        Expected: checkout shows total 115,000; order page shows PLACED; the order appears in the Hub Quận 7 kitchen queue with 115,000; after confirm the customer page shows CONFIRMED and 'about 15 minutes'.
        """
        c = self.client
        pho = MenuItem.objects.get(item_code="PHO-01")
        self.assertTrue(c.login(username="an", password="demo1234"))
        menu = c.get(reverse("ordering:hub-menu", args=[self.hq7.pk]), {"brand": pho.brand_id})
        self.assertContains(menu, "Phở bò tái")

        checkout = c.post(reverse("ordering:order-quote"), {
            "from_menu": "1", "hub_id": self.hq7.pk, "brand_id": pho.brand_id, f"qty_{pho.pk}": "2"})
        self.assertContains(checkout, "115,000 ₫")
        placed = c.post(reverse("ordering:order-place"), {
            "address_id": self.an_home.pk, "voucher_code": "", "payment_method": "CASH",
            "expected_total": "115000"})
        self.assertEqual(placed.status_code, 302)
        order_no = re.search(r"SB-\d{6}", placed["Location"]).group()
        self.assertContains(c.get(placed["Location"]), "PLACED")

        c.logout()
        self.assertTrue(c.login(username="bep.q7", password="demo1234"))
        queue = c.get(reverse("ordering:kitchen-queue", args=[self.hq7.pk]))
        self.assertContains(queue, order_no)
        self.assertContains(queue, "115,000 ₫")
        c.post(reverse("ordering:kitchen-confirm", args=[order_no]), {"est_prep": "15"})

        c.logout()
        c.login(username="an", password="demo1234")
        page = c.get(reverse("ordering:order-detail", args=[order_no]))
        self.assertContains(page, "CONFIRMED")
        self.assertContains(page, "about 15 minutes")
        order = Order.objects.get(order_no=order_no)
        self.assertEqual((order.status, order.total), ("CONFIRMED", 115_000))
        self.record("INT-TC01", f"checkout 115,000 -> {order_no} PLACED -> in Hub Quận 7 queue at 115,000 -> "
                                f"confirmed by bep.q7 -> customer page shows CONFIRMED, about 15 minutes.")
