"""Shared test fixture: a fresh database loaded with `seed_demo`.

Every test case has an ID (UC3-TC01 ...) in the first line of its docstring,
and its Input / Expected lines come from the post-conditions and exception
conditions of the use case descriptions (Part 2, section 2.2).
``record()`` stores the observed result so scripts/test_report.py can build
the 'Actual result' column of the test case table (report section 5.1).
"""

import json
import logging
import os
from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from ordering.data.gateways import LogNotifier, SimulatedPaymentGateway
from ordering.data.repositories import (
    HubMenuItemRepository, HubRepository, MenuItemRepository, OrderRepository, VoucherRepository,
)
from ordering.domain.order_intake import OrderIntakeService
from ordering.domain.place_order import PlaceOrderService
from ordering.models import Customer, Hub, MenuItem, Staff

logging.getLogger("saigonbite").setLevel(logging.WARNING)


class SeededTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", stdout=StringIO())
        cls.hq7 = Hub.objects.get(hub_code="HQ7")
        cls.hq1 = Hub.objects.get(hub_code="HQ1")
        cls.hbt = Hub.objects.get(hub_code="HBT")
        cls.an = Customer.objects.get(user__username="an")
        cls.emma = Customer.objects.get(user__username="emma")
        cls.an_home = cls.an.addresses.get(label="Home")
        cls.an_far = cls.an.addresses.get(label="Grandma")
        cls.emma_hotel = cls.emma.addresses.get(label="Hotel")
        cls.bep_q7 = Staff.objects.get(user__username="bep.q7")
        cls.bep_q1 = Staff.objects.get(user__username="bep.q1")

    def setUp(self):
        self.hub_repo = HubRepository()
        self.order_repo = OrderRepository()
        self.gateway = SimulatedPaymentGateway()
        self.notifier = LogNotifier()
        self.place_service = PlaceOrderService(
            hubs=self.hub_repo, menu_items=MenuItemRepository(), vouchers=VoucherRepository(),
            orders=self.order_repo, payments=self.gateway)
        self.intake = OrderIntakeService(
            orders=self.order_repo, hub_menu_items=HubMenuItemRepository(),
            notifier=self.notifier, payments=self.gateway)

    @staticmethod
    def items(*lines):
        """items(('PHO-01', 2), ...) -> [{'menu_item_id': id, 'quantity': 2}, ...]"""
        return [{"menu_item_id": MenuItem.objects.get(item_code=c).pk, "quantity": q}
                for c, q in lines]

    def quote_and_place(self, customer, hub, address, lines, code="", method="CASH"):
        """What the controller does: quote (shown to the customer), then place."""
        km = self.place_service.distance_km(hub, address)
        quote = self.place_service.quote(hub.pk, self.items(*lines), km, code)
        order = self.place_service.place(customer, hub.pk, self.items(*lines), address, km,
                                         code, method, expected_total=quote.total)
        return quote, order

    def record(self, test_id, actual):
        record_result(test_id, actual)


def record_result(test_id, actual):
    """Append the observed result when SAIGONBITE_RECORD names a file."""
    path = os.environ.get("SAIGONBITE_RECORD")
    if path:
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps({"id": test_id, "actual": actual}, ensure_ascii=False) + "\n")
