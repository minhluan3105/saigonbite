# Open questions — kept in sync with the Assumption Log (Part 2 report)

An assumption stays **Pending** until the client/lecturer answers; never mark it confirmed without that answer.

| ID | Assumption used in the code | Where in the code | Status |
|---|---|---|---|
| A-01 | Delivery fee by distance: ≤ 3 km 15,000 · ≤ 6 km 25,000 · ≤ 10 km 35,000 VND; refused beyond 10 km | `ordering/domain/pricing.py` (`PricingPolicy`) | Pending — Client Q&A |
| A-02 | A hub is Busy at 80 % of capacity; load = PLACED + CONFIRMED + PREPARING orders | `ordering/domain/place_order.py`, `Hub.busy_threshold` | Pending — Client Q&A |
| A-03 | At most one voucher per order | `ordering/domain/pricing.py` | **Confirmed by the case study** |
| A-04 | Payment and notification services are simulated behind interfaces (online payments above 1,000,000 VND are declined, for the demo) | `ordering/data/gateways.py` | Pending — Client Q&A |
| A-05 | Local customers pay by VN e-wallet or ATM card, tourists by international card; both may pay cash | `ordering/domain/payment_rules.py` | Pending |
| A-06 | Quiet-hub incentive: 10,000 VND off while hub load < 30 % | `ordering/domain/pricing.py` | Pending |
| A-07 | Menu items referenced by orders are archived, never deleted | `ordering/models.py` (`status = ARCHIVED`, FK `PROTECT`) | Pending — Client Q&A |
| A-08 | The customer may cancel only while the order is PLACED or CONFIRMED | `ordering/domain/order_states.py` | Pending |
| A-09 | Kitchen should answer within 5 minutes; older orders are shown as Overdue | `ordering/domain/order_intake.py` | Pending |
| A-10 | Small-order surcharge: 10,000 VND when the subtotal is below 50,000 VND | `ordering/domain/pricing.py` | Pending |

Changing an assumption ⇒ change the code, the tests and the report figures, and record
the date and who confirmed it in the Assumption Log.
