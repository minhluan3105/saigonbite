"""UC7 Confirm or reject an incoming order -- tests from post-conditions and exceptions.

Post-condition (Part 2, UC7). Confirm: order CONFIRMED with estPrepMinutes;
OrderStatusChange (PLACED -> CONFIRMED, staff, time) recorded; customer
notified. Reject: order REJECTED with rejectReason; OrderStatusChange
recorded; refund if paid online; sold-out item hidden at this hub; customer
notified. In both cases the order leaves the hub's incoming queue.
"""

from django.urls import reverse

from ordering.domain.order_intake import InvalidInput
from ordering.domain.order_states import IllegalTransition
from ordering.models import HubMenuItem, Order
from ordering.tests.base import SeededTestCase


class ConfirmRejectTests(SeededTestCase):

    def placed_order_at(self, hub):
        return Order.objects.filter(hub=hub, status="PLACED").order_by("placed_at").first()

    def test_UC7_TC01_confirm_with_prep_time(self):
        """UC7-TC01 | Confirm: CONFIRMED with prep time, change recorded, customer notified, leaves queue
        Input: bep.q7 opens the Hub Quận 7 queue (oldest PLACED order, 8 minutes old) and confirms it with 20 minutes.
        Expected: queue shows it first and Overdue (> 5 min); then status CONFIRMED, est_prep_minutes 20, decided_by bep.q7, history PLACED -> CONFIRMED by bep.q7, one notification to the customer, no longer in the queue.
        """
        queue = self.intake.incoming(self.hq7.pk)
        first = queue[0]
        self.assertTrue(first.is_overdue)
        order = self.intake.confirm(first.order_no, self.bep_q7, "20")

        order.refresh_from_db()
        self.assertEqual((order.status, order.est_prep_minutes, order.decided_by),
                         ("CONFIRMED", 20, self.bep_q7))
        last = order.history.last()
        self.assertEqual((last.from_status, last.to_status, last.changed_by),
                         ("PLACED", "CONFIRMED", "bep.q7"))
        self.assertEqual(len(self.notifier.sent), 1)
        self.assertIn(order.order_no, self.notifier.sent[0][1])
        self.assertNotIn(order.order_no, [o.order_no for o in self.intake.incoming(self.hq7.pk)])
        self.record("UC7-TC01", f"{order.order_no} was first in queue (Overdue, {first.age_minutes} min); now "
                                f"CONFIRMED, prep {order.est_prep_minutes} min, history PLACED -> CONFIRMED by "
                                f"{last.changed_by}; notified: '{self.notifier.sent[0][1]}'; left queue.")

    def test_UC7_TC02_reject_refunds_online_payment(self):
        """UC7-TC02 | Reject a paid-online order: REJECTED with reason, refund requested, customer notified
        Input: bep.q1 rejects the oldest Hub Quận 1 order (VN e-wallet, AUTHORIZED) with reason 'Kitchen too busy'.
        Expected: status REJECTED, reject_reason saved, history PLACED -> REJECTED, payment REFUNDED, notification sent, order leaves queue.
        """
        target = self.placed_order_at(self.hq1)
        self.assertEqual(target.payment.status, "AUTHORIZED")
        order = self.intake.reject(target.order_no, self.bep_q1, "Kitchen too busy")
        order.refresh_from_db()
        self.assertEqual((order.status, order.reject_reason), ("REJECTED", "Kitchen too busy"))
        self.assertEqual(order.history.last().to_status, "REJECTED")
        self.assertEqual(order.payment.status, "REFUNDED")
        self.assertIn("rejected", self.notifier.sent[0][1])
        self.assertNotIn(order.order_no, [o.order_no for o in self.intake.incoming(self.hq1.pk)])
        self.record("UC7-TC02", f"{order.order_no} REJECTED ('{order.reject_reason}'); payment AUTHORIZED -> "
                                f"{order.payment.status}; notified; left queue.")

    def test_UC7_TC03_reject_sold_out_hides_item_at_this_hub(self):
        """UC7-TC03 | Reject because an item is sold out hides it at this hub only (exception 3b)
        Input: bep.q7 rejects the PLACED Hub Quận 7 order (2 x Phở bò tái, cash) with reason 'Item sold out', item PHO-01.
        Expected: REJECTED; HubMenuItem(Hub Quận 7, PHO-01).is_available = false; still available at Hub Quận 1; cash payment VOIDED.
        """
        target = self.placed_order_at(self.hq7)
        order = self.intake.reject(target.order_no, self.bep_q7, "Item sold out", sold_out_item_code="PHO-01")
        order.refresh_from_db()
        q7 = HubMenuItem.objects.get(hub=self.hq7, menu_item__item_code="PHO-01")
        q1 = HubMenuItem.objects.get(hub=self.hq1, menu_item__item_code="PHO-01")
        self.assertEqual(order.status, "REJECTED")
        self.assertFalse(q7.is_available)
        self.assertTrue(q1.is_available)
        self.assertEqual(order.payment.status, "VOIDED")
        self.record("UC7-TC03", f"{order.order_no} REJECTED; PHO-01 available at Hub Quận 7 = {q7.is_available}, "
                                f"at Hub Quận 1 = {q1.is_available}; cash payment {order.payment.status}.")

    def test_UC7_TC04_reject_without_reason_is_refused(self):
        """UC7-TC04 | Reject without a reason is refused and the order is unchanged
        Input: bep.q7 rejects the PLACED Hub Quận 7 order with a blank reason ('   ').
        Expected: InvalidInput 'Choose or type a reason'; order still PLACED; no new history row.
        """
        target = self.placed_order_at(self.hq7)
        rows = target.history.count()
        with self.assertRaises(InvalidInput) as ctx:
            self.intake.reject(target.order_no, self.bep_q7, "   ")
        target.refresh_from_db()
        self.assertEqual(target.status, "PLACED")
        self.assertEqual(target.history.count(), rows)
        self.record("UC7-TC04", f"'{ctx.exception}'; {target.order_no} still {target.status}; history rows {rows}.")

    def test_UC7_TC05_cancelled_meanwhile_cannot_be_confirmed(self):
        """UC7-TC05 | Order cancelled meanwhile: confirm is refused by the state machine (exception 3c)
        Input: the customer cancels the Hub Quận 7 order (PLACED -> CANCELLED) just before bep.q7 presses Confirm.
        Expected: IllegalTransition 'CANCELLED; it cannot become CONFIRMED'; order stays CANCELLED; not in the queue.
        """
        target = self.placed_order_at(self.hq7)
        change = target.change_status("CANCELLED", by="an", reason="customer cancelled")
        target.save()
        change.save()
        with self.assertRaises(IllegalTransition) as ctx:
            self.intake.confirm(target.order_no, self.bep_q7, 15)
        target.refresh_from_db()
        self.assertEqual(target.status, "CANCELLED")
        self.assertNotIn(target.order_no, [o.order_no for o in self.intake.incoming(self.hq7.pk)])
        self.record("UC7-TC05", f"'{ctx.exception}'; {target.order_no} stays {target.status}.")

    def test_UC7_TC06_staff_of_other_hub_is_refused(self):
        """UC7-TC06 | Staff can only answer orders of their own hub (precondition)
        Input: bep.q1 (Hub Quận 1) opens /kitchen/<Hub Quận 7>/ and posts Confirm for a Hub Quận 7 order.
        Expected: HTTP 403 for both; the order stays PLACED.
        """
        target = self.placed_order_at(self.hq7)
        self.client.login(username="bep.q1", password="demo1234")
        page = self.client.get(reverse("ordering:kitchen-queue", args=[self.hq7.pk]))
        post = self.client.post(reverse("ordering:kitchen-confirm", args=[target.order_no]),
                                {"est_prep": 10})
        target.refresh_from_db()
        self.assertEqual((page.status_code, post.status_code), (403, 403))
        self.assertEqual(target.status, "PLACED")
        self.record("UC7-TC06", f"GET queue -> {page.status_code}, POST confirm -> {post.status_code}; "
                                f"{target.order_no} still {target.status}.")
