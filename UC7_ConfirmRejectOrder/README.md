# UC7 Confirm or reject an incoming order

Author: 523V0010 · AI-assisted draft (see report Appendix 5)

## Fully developed use case description

| Item | Content |
|---|---|
| Use case name | UC7 Confirm or reject an incoming order |
| Scenario / trigger | A new order reaches the hub. Trigger: order created by UC3 (event 'Kitchen staff answer an incoming order'). |
| Brief description | Kitchen staff look at an incoming order and accept it with an estimated prep time, or reject it with a reason and mark missing items sold out. |
| Actors | Kitchen staff (primary); Customer (receives notification); Payment service (refund) |
| Related use cases | Follows UC3. Followed by UC8 (prepare). Uses UC9 behaviour (mark item unavailable). |
| Stakeholders | Kitchen staff (clear queue), customer (fast answer), hub manager (no forgotten orders) |
| Preconditions | Staff member is logged in and works at the hub. The order is in state PLACED at that hub. |
| Post-conditions | Confirm: order is CONFIRMED with estPrepMinutes; OrderStatusChange (PLACED → CONFIRMED, staff, time) recorded; customer notified. Reject: order is REJECTED with rejectReason; OrderStatusChange recorded; if paid online a refund is requested; if the reason is a sold-out item, its HubMenuItem.isAvailable = false; customer notified. In both cases the order leaves the hub's incoming queue. |
| Flow of activities | Actor: 1. opens the incoming queue. 2. opens the oldest order. 3. enters prep time and confirms.<br>System: 1.1 lists PLACED orders of the hub, oldest first, with age. 2.1 shows lines, notes and availability. 3.1 checks the transition PLACED → CONFIRMED is allowed. 3.2 saves, records the change. 3.3 notifies the customer with ETA. |
| Exception conditions | 3a cannot cook: staff choose a reject reason → system checks PLACED → REJECTED, saves, refunds if online, notifies. 3b reason is a sold-out item: staff mark it unavailable → system hides it at this hub. 3c order was cancelled meanwhile: transition refused, queue refreshed. 1.1 order older than 5 minutes: shown as Overdue and the hub manager is alerted. |

Consistency: confirm and reject are exactly the two transitions out of PLACED in Figure 2.2.1-iv; Waiting/Overdue refine PLACED. The SSD's two alternatives match the activity diagram's [yes]/[no] branch.

## Design classes

| Layer | Class | Attributes | Methods |
|---|---|---|---|
| View | KitchenQueueView | - hubId: Integer | + showQueue(orders)<br>+ showOrder(order)<br>+ showResult(status) |
| Controller | KitchenController | - service: OrderIntakeService | + getQueue(hubId): Order[*]<br>+ postConfirm(orderNo, estPrep)<br>+ postReject(orderNo, reason) |
| Domain | OrderIntakeService | - confirmLimitMin: Integer = 5 | + incoming(hubId): Order[*]<br>+ confirm(orderNo, staff, estPrep): Order<br>+ reject(orderNo, staff, reason): Order<br>+ markUnavailable(hubId, itemCode) |
| Domain | OrderStateMachine | - allowed: Map<Status, Status[*]> | + canTransition(from, to): Boolean<br>+ checkTransition(from, to) |
| Domain (entity) | Order | - status: OrderStatus<br>- rejectReason: String<br>- estPrepMinutes: Integer | + changeStatus(to, by, reason) |
| Data access | OrderRepository, HubMenuItemRepository | — | + incomingAtHub(hubId), get(orderNo), save(order), addStatusChange(change)<br>+ setAvailable(hubId, itemCode, flag) |
| Data access (interface) | Notifier, PaymentGateway | — | + notify(customer, message)<br>+ refund(paymentNo, amount) |

## CRC cards

**OrderIntakeService** — responsibilities: List a hub's PLACED orders, oldest first; Confirm with prep time; Reject with reason; mark sold-out item; Trigger refund and notification. Collaborators: OrderStateMachine, OrderRepository, HubMenuItemRepository, Notifier, PaymentGateway.

**OrderStateMachine** — responsibilities: Know the legal transitions of Order; Refuse illegal transitions (IllegalTransition). Collaborators: — (pure rule).

**Order** — responsibilities: Know its status, reason, prep time; Record a status change with who/when/why. Collaborators: OrderStatusChange.

## Sequence diagram notes

Both branches call checkTransition before saving, so a race with a customer cancellation is refused instead of corrupting the order. The refund and the sold-out update are optional fragments, as in the activity diagram.
