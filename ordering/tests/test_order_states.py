"""Kiểm vòng đời đơn hàng — bản code của state machine diagram."""

from django.test import SimpleTestCase

from ordering.domain import order_states as st


class TransitionTests(SimpleTestCase):
    def test_duong_di_binh_thuong(self):
        path = [st.PLACED, st.CONFIRMED, st.PREPARING, st.READY, st.DELIVERING, st.DELIVERED]
        for current, target in zip(path, path[1:]):
            self.assertTrue(st.can_transition(current, target), f"{current} → {target}")

    def test_bep_tu_choi_don_moi_dat(self):
        self.assertTrue(st.can_transition(st.PLACED, st.REJECTED))

    def test_khong_nhay_coc_tu_placed_sang_ready(self):
        self.assertFalse(st.can_transition(st.PLACED, st.READY))
        with self.assertRaises(st.IllegalTransition):
            st.check_transition(st.PLACED, st.READY)

    def test_trang_thai_ket_thuc_khong_di_tiep(self):
        for status in (st.DELIVERED, st.REJECTED, st.CANCELLED, st.FAILED):
            self.assertTrue(st.is_final(status))
