"""UC3 Place an order -- test cases from the post-condition and exception conditions.

Post-condition (Part 2, UC3): an Order exists in state PLACED, linked to
customer, hub and (0..1) voucher, with >= 1 OrderLine; its price fields equal
the breakdown shown; an OrderStatusChange (- -> PLACED) is recorded; for
online payment an OnlinePayment is AUTHORIZED, for cash a CashPayment is
PENDING; the hub load count increases by one.
"""

from django.test import SimpleTestCase

from ordering.domain.pricing import DeliveryTooFar, LineInput, PricingPolicy
from ordering.domain.place_order import (
    HubTooBusy, ItemUnavailable, PaymentDeclined, PaymentMethodNotAllowed,
)
from ordering.models import HubMenuItem, Order, Voucher
from ordering.tests.base import SeededTestCase, record_result


class PlaceOrderTests(SeededTestCase):

    def test_UC3_TC01_cash_order_meets_post_condition(self):
        """UC3-TC01 | Cash order creates a PLACED order that matches the breakdown shown
        Input: customer an, Hub Quận 7, 2 x Phở bò tái (55,000), Home address (1.4 km), no voucher, cash.
        Expected: Order PLACED with 1 line; subtotal 110,000 + fee 15,000 - quiet-hub 10,000 = total 115,000 (same as quote); history '- -> PLACED'; CashPayment PENDING 115,000; hub load 2 -> 3.
        """
        load_before = self.hub_repo.active_order_count(self.hq7.pk)
        quote, order = self.quote_and_place(self.an, self.hq7, self.an_home, [("PHO-01", 2)])

        order = Order.objects.get(pk=order.pk)
        self.assertEqual(order.status, "PLACED")
        self.assertEqual((order.customer, order.hub, order.voucher), (self.an, self.hq7, None))
        self.assertEqual(order.lines.count(), 1)
        line = order.lines.get()
        self.assertEqual((line.quantity, line.unit_price, line.line_total), (2, 55_000, 110_000))
        self.assertEqual(
            (order.subtotal, order.delivery_fee, order.surcharge, order.quiet_hub_discount,
             order.voucher_discount, order.total),
            (quote.subtotal, quote.delivery_fee, quote.surcharge, quote.quiet_hub_discount,
             quote.voucher_discount, quote.total))
        self.assertEqual(order.total, 115_000)
        self.assertEqual(list(order.history.values_list("from_status", "to_status")), [("", "PLACED")])
        self.assertEqual((order.payment.payment_type, order.payment.status, order.payment.amount),
                         ("CASH", "PENDING", 115_000))
        self.assertEqual(self.hub_repo.active_order_count(self.hq7.pk), load_before + 1)
        self.record("UC3-TC01", f"{order.order_no} PLACED, 1 line; quote total {quote.total:,} = saved "
                                f"total {order.total:,}; history '- -> PLACED'; payment CASH PENDING; "
                                f"hub load {load_before} -> {load_before + 1}.")

    def test_UC3_TC02_online_payment_and_voucher(self):
        """UC3-TC02 | Online payment is AUTHORIZED and one valid voucher is applied
        Input: tourist emma, Hub Quận 1, 2 x Phở bò tái (hub price 60,000), voucher SAIGON10, international card.
        Expected: subtotal 120,000, voucher -12,000 (10 %, cap 20,000), fee 15,000, total 123,000; order linked to SAIGON10; OnlinePayment AUTHORIZED with a transaction ref. A tourist cannot pick VN e-wallet (A-05).
        """
        quote, order = self.quote_and_place(self.emma, self.hq1, self.emma_hotel, [("PHO-01", 2)],
                                            code="saigon10", method="INTL_CARD")
        order.refresh_from_db()
        self.assertEqual(order.voucher, Voucher.objects.get(code="SAIGON10"))
        self.assertEqual((order.subtotal, order.voucher_discount, order.delivery_fee, order.total),
                         (120_000, 12_000, 15_000, 123_000))
        self.assertEqual(order.lines.get().unit_price, 60_000)
        self.assertEqual((order.payment.payment_type, order.payment.status), ("ONLINE", "AUTHORIZED"))
        self.assertTrue(order.payment.transaction_ref.startswith("SIM-"))
        with self.assertRaises(PaymentMethodNotAllowed):
            self.quote_and_place(self.emma, self.hq1, self.emma_hotel, [("PHO-01", 1)], method="VN_WALLET")
        self.record("UC3-TC02", f"{order.order_no}: subtotal {order.subtotal:,}, voucher -{order.voucher_discount:,}, "
                                f"fee {order.delivery_fee:,}, total {order.total:,}; payment ONLINE AUTHORIZED "
                                f"({order.payment.transaction_ref}); VN e-wallet refused for tourist.")

    def test_UC3_TC04_invalid_voucher_continues_without_discount(self):
        """UC3-TC04 | Invalid voucher: the order continues without discount and the reason is shown
        Input: an, Hub Quận 7, 2 x Phở bò tái with expired voucher OLD5; then 1 x Phở bò tái with SAIGON10 (min order 100,000).
        Expected: both quotes have voucher discount 0 and a reason (expired / minimum order); the first order is saved with no voucher.
        """
        quote, order = self.quote_and_place(self.an, self.hq7, self.an_home, [("PHO-01", 2)], code="OLD5")
        self.assertIn("OLD5", quote.voucher_note)
        self.assertEqual((order.voucher, order.voucher_discount), (None, 0))
        km = self.place_service.distance_km(self.hq7, self.an_home)
        small = self.place_service.quote(self.hq7.pk, self.items(("PHO-01", 1)), km, "SAIGON10")
        self.assertEqual(small.voucher_discount, 0)
        self.assertIn("at least 100,000", small.voucher_note)
        self.record("UC3-TC04", f"OLD5 -> '{quote.voucher_note}' (order {order.order_no} saved, discount 0); "
                                f"SAIGON10 on 55,000 -> '{small.voucher_note}'.")

    def test_UC3_TC05_address_outside_delivery_area(self):
        """UC3-TC05 | Address farther than 10 km is refused (exception 3.1)
        Input: an, Hub Quận 7, 1 x Phở gà, address 'Grandma' in Củ Chi.
        Expected: DeliveryTooFar 'outside the 10 km delivery area'; no order is created.
        """
        before = Order.objects.count()
        km = self.place_service.distance_km(self.hq7, self.an_far)
        with self.assertRaises(DeliveryTooFar) as ctx:
            self.place_service.place(self.an, self.hq7.pk, self.items(("PHO-02", 1)), self.an_far,
                                     km, "", "CASH")
        self.assertIn("outside the 10 km delivery area", str(ctx.exception))
        self.assertEqual(Order.objects.count(), before)
        self.record("UC3-TC05", f"{km} km -> '{ctx.exception}'; orders before {before}, after {Order.objects.count()}.")

    def test_UC3_TC06_busy_hub_refuses_and_suggests_quieter_hubs(self):
        """UC3-TC06 | Busy hub: no order, quieter hubs suggested (exception 6.1, FR-06)
        Input: an orders 1 x Phở bò tái at Hub Bình Thạnh (4 active orders, capacity 5, threshold 80 %).
        Expected: HubTooBusy; suggested hubs sell Phở Sài Gòn and are not busy (Hub Quận 7, Hub Quận 1); order count unchanged.
        """
        before = Order.objects.count()
        km = self.place_service.distance_km(self.hbt, self.an_home)
        with self.assertRaises(HubTooBusy) as ctx:
            self.place_service.place(self.an, self.hbt.pk, self.items(("PHO-01", 1)), self.an_home,
                                     km, "", "CASH")
        names = [h.name for h in ctx.exception.quieter_hubs]
        self.assertEqual(set(names), {"Hub Quận 7", "Hub Quận 1"})
        self.assertEqual(Order.objects.count(), before)
        self.record("UC3-TC06", f"HubTooBusy; suggested {', '.join(names)}; orders unchanged ({before}).")

    def test_UC3_TC07_item_became_unavailable(self):
        """UC3-TC07 | Item became unavailable before confirmation (exception 6.2)
        Input: an builds a cart 1 x Phở bò tái + 1 x Phở gà at Hub Quận 7; Phở gà is then marked unavailable at that hub.
        Expected: ItemUnavailable naming Phở gà so the controller removes it; no order is created; the remaining cart can be re-quoted.
        """
        cart = self.items(("PHO-01", 1), ("PHO-02", 1))
        HubMenuItem.objects.filter(hub=self.hq7, menu_item__item_code="PHO-02").update(is_available=False)
        km = self.place_service.distance_km(self.hq7, self.an_home)
        before = Order.objects.count()
        with self.assertRaises(ItemUnavailable) as ctx:
            self.place_service.place(self.an, self.hq7.pk, cart, self.an_home, km, "", "CASH")
        self.assertEqual(ctx.exception.menu_item_ids, [cart[1]["menu_item_id"]])
        self.assertEqual(Order.objects.count(), before)
        requote = self.place_service.quote(self.hq7.pk, cart[:1], km)
        self.assertEqual(requote.subtotal, 55_000)
        self.record("UC3-TC07", f"ItemUnavailable for Phở gà; no order; new quote subtotal {requote.subtotal:,} "
                                f"(surcharge {requote.surcharge:,}), total {requote.total:,}.")

    def test_UC3_TC08_declined_payment_cancels_order(self):
        """UC3-TC08 | Declined online payment cancels the order (exception 6.3)
        Input: an orders 9 x Bowl cá hồi (1,071,000 VND) at Hub Quận 7 by VN e-wallet; the simulated gateway declines above 1,000,000.
        Expected: PaymentDeclined; the order ends CANCELLED with history PLACED -> CANCELLED; payment DECLINED; hub load unchanged.
        """
        load_before = self.hub_repo.active_order_count(self.hq7.pk)
        with self.assertRaises(PaymentDeclined) as ctx:
            self.quote_and_place(self.an, self.hq7, self.an_home, [("SLD-02", 9)], method="VN_WALLET")
        order = Order.objects.get(pk=ctx.exception.order.pk)
        self.assertEqual(order.status, "CANCELLED")
        self.assertEqual(list(order.history.values_list("from_status", "to_status")),
                         [("", "PLACED"), ("PLACED", "CANCELLED")])
        self.assertEqual(order.payment.status, "DECLINED")
        self.assertEqual(self.hub_repo.active_order_count(self.hq7.pk), load_before)
        self.record("UC3-TC08", f"{order.order_no} total {order.total:,}: payment DECLINED, order CANCELLED "
                                f"(history - -> PLACED -> CANCELLED); hub load stays {load_before}.")


class PricingPolicyTests(SimpleTestCase):
    """Pure domain test: no database."""

    def test_UC3_TC03_price_breakdown_rules(self):
        """UC3-TC03 | PricingPolicy computes fee, surcharge, quiet-hub and voucher discounts (FR-03)
        Input: fee at 3.0 / 3.1 / 10.0 km; subtotal 30,000 at load 0.29; subtotal 300,000 with a 10 % voucher capped at 20,000 at load 0.30.
        Expected: fees 15,000 / 25,000 / 35,000; small order: surcharge 10,000 and quiet discount 10,000; big order: voucher 20,000 (cap), no quiet discount; total = subtotal + fee + surcharge - discounts.
        """
        p = PricingPolicy()
        self.assertEqual([p.delivery_fee(3.0), p.delivery_fee(3.1), p.delivery_fee(10.0)],
                         [15_000, 25_000, 35_000])

        class V:
            percent_off, max_discount = 10, 20_000

        small = p.price_order([LineInput(30_000, 1)], 2.0, None, load=0.29)
        self.assertEqual((small.surcharge, small.quiet_hub_discount, small.total), (10_000, 10_000, 45_000))
        big = p.price_order([LineInput(100_000, 3)], 5.0, V(), load=0.30)
        self.assertEqual((big.voucher_discount, big.quiet_hub_discount, big.total), (20_000, 0, 305_000))
        record_result("UC3-TC03",
                      f"fees 15,000/25,000/35,000; small order total {small.total:,} "
                      f"(+10,000 surcharge, -10,000 quiet); big order total {big.total:,} "
                      f"(voucher capped at {big.voucher_discount:,}).")
