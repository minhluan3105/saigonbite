"""Tính giá một đơn: tạm tính, phí giao, giảm giá, tổng.

Giả định đang chờ khách hàng xác nhận (Assumption Log trong proposal):
  AS-01  phí giao theo bậc khoảng cách; quá MAX_DISTANCE_KM thì từ chối giao.
         Các con số dưới đây là nhóm tự đề xuất, CHƯA được xác nhận.
  AS-03  mỗi đơn nhiều nhất một voucher — case study đã xác nhận.
"""

from dataclasses import dataclass

MAX_DISTANCE_KM = 10.0

# (tới bao nhiêu km, phí VND) — AS-01, chờ xác nhận
DELIVERY_FEE_BANDS = [(3.0, 15_000), (6.0, 25_000), (10.0, 35_000)]


class DeliveryTooFar(Exception):
    """Vượt quá bán kính giao hàng tối đa."""


@dataclass(frozen=True)
class LineInput:
    """Một dòng đơn, đã tách khỏi ORM để tính được mà không cần database."""

    unit_price: int
    quantity: int

    @property
    def line_total(self) -> int:
        return self.unit_price * self.quantity


@dataclass(frozen=True)
class PriceBreakdown:
    subtotal: int
    delivery_fee: int
    discount: int
    total: int


def delivery_fee_for(distance_km: float) -> int:
    """Phí giao theo bậc khoảng cách. Quá bán kính thì không nhận đơn."""
    if distance_km > MAX_DISTANCE_KM:
        raise DeliveryTooFar(f"{distance_km} km vượt bán kính {MAX_DISTANCE_KM} km")
    for upper_km, fee in DELIVERY_FEE_BANDS:
        if distance_km <= upper_km:
            return fee
    raise DeliveryTooFar(f"{distance_km} km không nằm trong bảng phí")


def discount_for(subtotal: int, percent_off: int, max_discount: int) -> int:
    """Giảm giá theo phần trăm, chặn trên bởi trần của voucher."""
    return min(subtotal * percent_off // 100, max_discount)


def price_order(lines, distance_km: float, voucher=None) -> PriceBreakdown:
    """Tính toàn bộ giá một đơn.

    voucher: None hoặc object có percent_off và max_discount. AS-03 cho phép
    nhiều nhất một voucher, nên tham số này là một chứ không phải danh sách.
    """
    subtotal = sum(line.line_total for line in lines)
    fee = delivery_fee_for(distance_km)
    discount = (
        discount_for(subtotal, voucher.percent_off, voucher.max_discount) if voucher else 0
    )
    return PriceBreakdown(
        subtotal=subtotal,
        delivery_fee=fee,
        discount=discount,
        total=subtotal + fee - discount,
    )
