# UC3 Place an order

Author: 523V0010 · AI-assisted draft (see report Appendix 5)

## Fully developed use case description

| Item | Content |
|---|---|
| Use case name | UC3 Place an order (price it, apply a voucher, choose payment) |
| Scenario / trigger | Customer orders food from one brand at one hub. Trigger: customer confirms the cart (event 'Customer wants to place an order'). |
| Brief description | The customer builds a cart from the hub's available items, gives an address, optionally one voucher and a payment method; the system prices it, checks hub load and creates the order. |
| Actors | Customer (primary; local or tourist); Payment service (secondary, external) |
| Related use cases | Includes: Price order. Extended by: Apply voucher. Followed by UC7. Precondition supplied by UC1 and UC14. |
| Stakeholders | Customer (correct price), hub (manageable load), SaigonBite (revenue), office staff (fewer complaints) |
| Preconditions | Customer is registered and logged in. The hub is open (not Closed or Paused). The hub has at least one active, available item. |
| Post-conditions | An Order exists in state PLACED, linked to customer, hub and (0..1) voucher, with ≥ 1 OrderLine; its price fields equal the breakdown shown; an OrderStatusChange (— → PLACED) is recorded; for online payment an OnlinePayment is AUTHORIZED, for cash a CashPayment is PENDING; the hub load count increases by one. |
| Flow of activities | Actor: 1. selects hub and brand. 2. adds items and quantities. 3. enters or picks a delivery address. 4. enters a voucher code (optional). 5. chooses payment method. 6. confirms.<br>System: 1.1 shows available items at the hub. 2.1 updates cart subtotal. 3.1 computes distance and fee. 4.1 validates voucher; applies quiet-hub discount or small-order surcharge. 5.1 shows full breakdown. 6.1 checks hub load. 6.2 creates order PLACED with lines and status record. 6.3 authorizes online payment. 6.4 notifies hub; shows order number and ETA. |
| Exception conditions | 3.1 distance > 10 km → 'outside delivery area', back to 3. 4.1 voucher invalid → continue without discount, reason shown. 6.1 hub Busy → no order; quieter hubs suggested. 6.2 an item became unavailable → item removed, new breakdown shown. 6.3 payment declined → order CANCELLED, customer may choose another method. |

Consistency: the post-condition (Order in PLACED) is the first state of the Order state machine; the SSD messages are the system steps of the flow; the activity diagram's decisions are the exception conditions.

## Design classes

| Layer | Class | Attributes | Methods |
|---|---|---|---|
| View | PlaceOrderView | - cart: CartLine[*]<br>- breakdown: PriceBreakdown | + showMenu(items)<br>+ showBreakdown(b)<br>+ showHubBusy(hubs)<br>+ showConfirmation(order) |
| Controller | OrderController | - service: PlaceOrderService | + getMenu(hubId): MenuItem[*]<br>+ postQuote(request): PriceBreakdown<br>+ postPlaceOrder(request): Order |
| Domain | PlaceOrderService | - busyThreshold: Decimal = 0.8 | + quote(hubId, items, distanceKm, code): PriceBreakdown<br>+ place(customer, hubId, items, address, distanceKm, code, method): Order |
| Domain | PricingPolicy | - feeBands: (Decimal, Integer)[*]<br>- maxDistanceKm: Decimal = 10 | + deliveryFee(distanceKm): Integer<br>+ discount(subtotal, voucher): Integer<br>+ priceOrder(lines, km, voucher, load): PriceBreakdown |
| Domain (entity) | Order | - orderNo: String<br>- status: OrderStatus<br>- subtotal, deliveryFee, surcharge, quietHubDiscount, voucherDiscount, total: Integer | + addLine(item, qty)<br>+ changeStatus(to, by, reason) |
| Data access | HubRepository, MenuItemRepository, VoucherRepository, OrderRepository | — | + get(hubId), activeOrderCount(hubId)<br>+ availableAtHub(hubId)<br>+ getActive(code)<br>+ createWithLines(order, lines) |
| Data access (interface) | PaymentGateway | — | + authorize(amount, method): AuthResult |

## CRC cards

**PlaceOrderService** — responsibilities: Run the Place-order use case end to end; Refuse orders at a Busy hub; Check every line is still available; Create the order in PLACED inside one transaction. Collaborators: HubRepository, MenuItemRepository, VoucherRepository, PricingPolicy, OrderRepository, PaymentGateway.

**PricingPolicy** — responsibilities: Know the fee bands and maximum distance; Compute discount with voucher cap; Apply quiet-hub discount and small-order surcharge; Produce the PriceBreakdown. Collaborators: Voucher (read).

**OrderRepository** — responsibilities: Persist Order with its OrderLines and first status record; Hide SQL/ORM from the domain. Collaborators: Order, OrderLine, OrderStatusChange.

## Sequence diagram notes

The busy check happens before pricing so a busy hub costs no database writes. The order and its lines are saved in one transaction; payment authorization comes after the order exists so a declined payment can cancel it (state PLACED → CANCELLED).
