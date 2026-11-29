# Design to code trace — UC3 and UC7 (release v0.2-part3)

Author: 523V0010 · AI-assisted (see `ai-usage-log.md`).
Purpose: every class and message of the Part 2 design (final design class
diagrams Figures 3.1.5 / 3.2.5, sequence diagrams Figures 3.1.4 / 3.2.4, Order
state machine Figure 2.2.1-iv) can be found in the code under the same name.
Python style turns `availableAtHub` into `available_at_hub`.

## 1. Design classes → code

| Layer | Design class | Code (file → class) | Design methods → Python methods |
|---|---|---|---|
| View | PlaceOrderView | `templates/ordering/menu.html`, `checkout.html`, `hub_busy.html`, `order.html` | showMenu → menu.html · showBreakdown → checkout.html · showHubBusy → hub_busy.html · showConfirmation → order.html |
| View | KitchenQueueView | `templates/ordering/kitchen_queue.html` | showQueue / showOrder → one card per order · showResult → success/error message after redirect |
| Controller | OrderController | `ordering/views.py` → `OrderController` | getMenu → `get_menu` · postQuote → `post_quote` · postPlaceOrder → `post_place_order` |
| Controller | KitchenController | `ordering/views.py` → `KitchenController` | getQueue → `get_queue` · postConfirm → `post_confirm` · postReject → `post_reject` |
| Domain | PlaceOrderService | `ordering/domain/place_order.py` → `PlaceOrderService` | quote → `quote(hub_id, items, distance_km, code)` · place → `place(customer, hub_id, items, address, distance_km, code, method)` · busyThreshold → `busy_threshold` / `Hub.busy_threshold` |
| Domain | PricingPolicy | `ordering/domain/pricing.py` → `PricingPolicy` | deliveryFee → `delivery_fee` · discount → `discount` · priceOrder → `price_order(lines, km, voucher, load)` · feeBands → `fee_bands` · maxDistanceKm → `max_distance_km` |
| Domain | OrderIntakeService | `ordering/domain/order_intake.py` → `OrderIntakeService` | incoming → `incoming` · confirm → `confirm(order_no, staff, est_prep)` · reject → `reject(order_no, staff, reason)` · markUnavailable → `mark_unavailable` · confirmLimitMin → `confirm_limit_min` |
| Domain | OrderStateMachine | `ordering/domain/order_states.py` → `OrderStateMachine` | allowed → `allowed` · canTransition → `can_transition` · checkTransition → `check_transition` |
| Domain (entity) | Order | `ordering/models.py` → `Order` | addLine → `add_line` · changeStatus → `change_status(to, by, reason)` |
| Data access | HubRepository | `ordering/data/repositories.py` | get → `get` · activeOrderCount → `active_order_count` |
| Data access | MenuItemRepository | same file | availableAtHub → `available_at_hub` |
| Data access | VoucherRepository | same file | getActive → `get_active` |
| Data access | OrderRepository | same file | createWithLines → `create_with_lines` · incomingAtHub → `incoming_at_hub` · get → `get` · save → `save` · addStatusChange → `add_status_change` |
| Data access | HubMenuItemRepository | same file | setAvailable → `set_available` |
| Data access «interface» | PaymentGateway | `ordering/data/gateways.py` → `PaymentGateway`, `SimulatedPaymentGateway` | authorize → `authorize` · refund → `refund` |
| Data access «interface» | Notifier | `ordering/data/gateways.py` → `Notifier`, `LogNotifier` | notify → `notify` |

## 2. Sequence diagram messages → code

### UC3 Place an order (Figure 3.1.4)

| # | Message in the diagram | Code |
|---|---|---|
| 1 | Customer → PlaceOrderView: confirm order | button *Confirm order* in `checkout.html` |
| 2 | PlaceOrderView → OrderController: POST /orders(request) | `POST /order/place/` → `OrderController.post_place_order` |
| 3 | OrderController → PlaceOrderService: place(customer, hubId, items, …) | `self.service.place(...)` in `post_place_order` |
| 4 | PlaceOrderService → HubRepository: get(hubId) | `self.hubs.get(hub_id)` in `place` |
| 5 | PlaceOrderService → HubRepository: activeOrderCount(hubId) | `self.is_busy(hub)` → `self.hubs.active_order_count` |
| 6 | alt n ≥ capacity × threshold: HubTooBusy → showHubBusy(quieterHubs) | `raise HubTooBusy(..., self.quieter_hubs(...))` → `hub_busy.html` |
| 7 | PlaceOrderService → MenuItemRepository: availableAtHub(hubId) | `quote` → `_check_lines` → `self.menu_items.available_at_hub` |
| 8 | self: check every line is available | `_check_lines` raises `ItemUnavailable` |
| 9 | (note) VoucherRepository.getActive inside quote() | `self.vouchers.get_active(code)` in `quote` |
| 10 | PlaceOrderService → PricingPolicy: priceOrder(lines, km, voucher, load) | `self.pricing.price_order(lines, distance_km, voucher, load=...)` |
| 11 | PlaceOrderService → OrderRepository: createWithLines(order PLACED, lines) | `self.orders.create_with_lines(draft, draft.lines)` (one transaction, uses `Order.add_line`) |
| 12 | opt online: PaymentGateway: authorize(total, method) → authRef | `self.payments.authorize(order.total, method)` → `record_payment(AUTHORIZED, ref)`; declined → `order.change_status(CANCELLED)` + `PaymentDeclined` |
| 13 | OrderController → PlaceOrderView: showConfirmation(order) | redirect to `/orders/<order_no>/` → `order.html` |

### UC7 Confirm or reject an incoming order (Figure 3.2.4)

| # | Message in the diagram | Code |
|---|---|---|
| 1 | View → KitchenController: GET /kitchen/{hubId} | `GET /kitchen/<hub_id>/` → `KitchenController.get_queue` |
| 2 | KitchenController → OrderIntakeService: incoming(hubId) | `self.service.incoming(hub_id)` |
| 3 | OrderIntakeService → OrderRepository: incomingAtHub(hubId) | `self.orders.incoming_at_hub(hub_id)` (PLACED, oldest first) |
| 4 | showQueue(orders) | `kitchen_queue.html` |
| 5 | alt confirm: POST confirm(orderNo, estPrep) → confirm(orderNo, staff, estPrep) | `POST /kitchen/orders/<order_no>/confirm/` → `post_confirm` → `service.confirm` |
| 6 | OrderRepository: get(orderNo) | `self.orders.get(order_no)` |
| 7 | OrderStateMachine: checkTransition(PLACED, CONFIRMED) | `self.state_machine.check_transition(order.status, CONFIRMED)` |
| 8 | OrderRepository: save(order); addStatusChange() | `order.change_status(...)`, `self.orders.save(order)`, `self.orders.add_status_change(change)` in one transaction |
| 9 | Notifier: notify(customer, 'confirmed, ETA') | `self.notifier.notify(order.customer, ...)` |
| 10 | else reject: POST reject(orderNo, reason) → reject(orderNo, staff, reason) | `post_reject` → `service.reject` |
| 11 | OrderStateMachine: checkTransition(PLACED, REJECTED) | `self.state_machine.check_transition(order.status, REJECTED)` |
| 12 | opt reason = item sold out: HubMenuItemRepository: setAvailable(hubId, itemCode, false) | `self.mark_unavailable(order.hub_id, code)` → `hub_menu_items.set_available(..., False)` |
| 13 | OrderRepository: save(order); addStatusChange() | same as row 8 |
| 14 | opt paid online: PaymentGateway: refund(paymentNo, total) | `self.payments.refund(payment.payment_no, payment.amount)` → `record_payment(REFUNDED)` |
| 15 | Notifier: notify(customer, 'rejected: reason') → showResult(order.status) | `self.notifier.notify(...)`; redirect to queue with message |

## 3. Order state machine → code

`OrderStateMachine.allowed` in `ordering/domain/order_states.py` is the table of
Figure 2.2.1-iv: PLACED → {CONFIRMED, REJECTED, CANCELLED}; CONFIRMED →
{PREPARING, CANCELLED}; PREPARING → READY; READY → DELIVERING; DELIVERING →
{DELIVERED, FAILED}; REJECTED, CANCELLED, DELIVERED, FAILED are final. Every
status change goes through `Order.change_status`, which calls
`check_transition` and returns the `OrderStatusChange` row (from, to, by, reason).

## 4. Differences from the Part 2 design (changed during Sprint 2)

| # | Change | Why |
|---|---|---|
| D1 | `PlaceOrderService.distance_km(hub, address)` helper added | UC3 step 3.1 'compute distance'; the design passed `distanceKm` in without saying who computes it. |
| D2 | `place(..., expected_total)` optional argument; `PriceChanged` exception | Guarantees the post-condition "price fields equal the breakdown shown": if hub load or a price changed between quote and confirm, the customer sees the new total first. |
| D3 | `quote()` returns `BreakdownView`, a subclass of `PriceBreakdown` with the lines and the voucher note | The view needs the lines and the reason a voucher was refused (exception 4.1). |
| D4 | `Hub.latitude`, `Hub.longitude` added | Needed to compute the distance to a `DeliveryAddress` (which already had coordinates). |
| D5 | `reject(..., sold_out_item_code="")` optional argument | Carries the item code of the opt fragment 'reason = item sold out' into `setAvailable`. |
| D6 | `Order.decided_by` (FK to Staff) and `Order.est_prep_minutes` | Domain association KitchenStaff 'confirms / rejects' Order, and the UC7 DCD attribute estPrepMinutes. |
| D7 | Generalizations (Customer, Staff, Payment) stored as one table per hierarchy with a type column | Simplest mapping for a small system; subclass columns are nullable/blank. |
| D8 | Customer and Staff link one-to-one to Django's `auth_user` | Login is the precondition of both use cases. |
| D9 | Extra navigation methods: `OrderController.home / get_order / my_orders`, `KitchenController.my_queue` | Pages to start the use case and to see the result; no business rule. |
| D10 | Not implemented in this release: customer cancel button, alert to hub manager for Overdue orders, real notification channel | Outside UC3/UC7 main flows; Overdue is shown in the queue, notifications go to the server log (A-04). |
