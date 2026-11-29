"""PricingPolicy: price an order (UC3 'Price order', included use case).

FR-03: total = subtotal + delivery fee + surcharge - quiet-hub discount
                - voucher discount, shown before the customer confirms.

Team assumptions (Assumption Log, Part 2, still to confirm with the client):
  A-01 delivery fee by distance: <= 3 km 15,000; <= 6 km 25,000;
       <= 10 km 35,000; no delivery beyond 10 km.
  A-03 at most one voucher per order.
  A-06 quiet-hub incentive: 10,000 VND off while hub load < 30 %.
  A-10 small-order surcharge: 10,000 VND when subtotal < 50,000 VND.
Pure Python: no Django import.
"""

import math
from dataclasses import dataclass


class DeliveryTooFar(Exception):
    """Exception 3.1 of UC3: the address is outside the delivery area."""


@dataclass(frozen=True)
class LineInput:
    """One cart line, detached from the ORM so it can be priced without a DB."""

    unit_price: int
    quantity: int

    @property
    def line_total(self) -> int:
        return self.unit_price * self.quantity


@dataclass(frozen=True)
class PriceBreakdown:
    subtotal: int
    delivery_fee: int
    surcharge: int
    quiet_hub_discount: int
    voucher_discount: int
    total: int
    distance_km: float


class PricingPolicy:
    fee_bands = [(3.0, 15_000), (6.0, 25_000), (10.0, 35_000)]   # A-01
    max_distance_km = 10.0                                       # A-01
    quiet_load_below = 0.30                                      # A-06
    quiet_hub_discount_vnd = 10_000                              # A-06
    small_order_below = 50_000                                   # A-10
    small_order_surcharge_vnd = 10_000                           # A-10

    @staticmethod
    def distance_km(lat1, lon1, lat2, lon2) -> float:
        """Straight-line (haversine) distance, rounded to 0.1 km."""
        r = 6371.0
        p1, p2 = math.radians(float(lat1)), math.radians(float(lat2))
        dp = p2 - p1
        dl = math.radians(float(lon2) - float(lon1))
        a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
        return round(2 * r * math.asin(math.sqrt(a)), 1)

    def delivery_fee(self, distance_km: float) -> int:
        if distance_km > self.max_distance_km:
            raise DeliveryTooFar(
                f"The address is {distance_km} km from the hub, outside the "
                f"{self.max_distance_km:g} km delivery area.")
        for upper_km, fee in self.fee_bands:
            if distance_km <= upper_km:
                return fee
        raise DeliveryTooFar(f"{distance_km} km is not in the fee table.")

    def discount(self, subtotal: int, voucher) -> int:
        """Percentage discount capped by the voucher's max_discount."""
        if voucher is None:
            return 0
        return min(subtotal * voucher.percent_off // 100, voucher.max_discount)

    def voucher_problem(self, subtotal: int, voucher, code: str):
        """Return why a voucher cannot be used, or None if it can (UC3 step 4.1)."""
        if not code:
            return None
        if voucher is None:
            return f"Voucher {code} is unknown, inactive or expired."
        if subtotal < voucher.min_order_value:
            return (f"Voucher {code} needs an order of at least "
                    f"{voucher.min_order_value:,} VND.")
        return None

    def price_order(self, lines, km: float, voucher=None, load: float = 1.0) -> PriceBreakdown:
        """Full breakdown. ``load`` = hub active orders / capacity (0..1+)."""
        subtotal = sum(line.line_total for line in lines)
        fee = self.delivery_fee(km)
        surcharge = self.small_order_surcharge_vnd if subtotal < self.small_order_below else 0
        quiet = min(self.quiet_hub_discount_vnd, subtotal) if load < self.quiet_load_below else 0
        voucher_discount = min(self.discount(subtotal, voucher), subtotal - quiet)
        return PriceBreakdown(
            subtotal=subtotal, delivery_fee=fee, surcharge=surcharge,
            quiet_hub_discount=quiet, voucher_discount=voucher_discount,
            total=subtotal + fee + surcharge - quiet - voucher_discount,
            distance_km=km,
        )
