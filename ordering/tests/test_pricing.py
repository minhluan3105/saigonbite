"""Kiểm luật tính giá. Không chạm database — đó là lợi ích của việc tách lớp domain."""

from django.test import SimpleTestCase

from ordering.domain import pricing


class FakeVoucher:
    def __init__(self, percent_off, max_discount):
        self.percent_off = percent_off
        self.max_discount = max_discount


class DeliveryFeeTests(SimpleTestCase):
    def test_bac_phi_theo_khoang_cach(self):
        self.assertEqual(pricing.delivery_fee_for(2.0), 15_000)
        self.assertEqual(pricing.delivery_fee_for(3.0), 15_000)   # đúng biên
        self.assertEqual(pricing.delivery_fee_for(3.1), 25_000)
        self.assertEqual(pricing.delivery_fee_for(10.0), 35_000)  # đúng biên

    def test_qua_ban_kinh_thi_tu_choi(self):
        with self.assertRaises(pricing.DeliveryTooFar):
            pricing.delivery_fee_for(10.1)


class PriceOrderTests(SimpleTestCase):
    def setUp(self):
        self.lines = [
            pricing.LineInput(unit_price=55_000, quantity=2),
            pricing.LineInput(unit_price=30_000, quantity=1),
        ]  # tạm tính 140.000

    def test_khong_voucher(self):
        b = pricing.price_order(self.lines, distance_km=2.0)
        self.assertEqual(b.subtotal, 140_000)
        self.assertEqual(b.delivery_fee, 15_000)
        self.assertEqual(b.discount, 0)
        self.assertEqual(b.total, 155_000)

    def test_voucher_bi_chan_boi_tran_giam_gia(self):
        b = pricing.price_order(self.lines, 2.0, FakeVoucher(percent_off=50, max_discount=20_000))
        self.assertEqual(b.discount, 20_000)   # 50% của 140.000 là 70.000, bị chặn còn 20.000
        self.assertEqual(b.total, 135_000)
