# UC16 Produce management reports

Author: 523K0036 (drafted by 523V0010) · AI-assisted draft (see report Appendix 5)

## Fully developed use case description

| Item | Content |
|---|---|
| Use case name | UC16 Produce management reports (sales, hub workload) |
| Scenario / trigger | Manager reviews performance, e.g. every Monday. Trigger: manager requests a report. |
| Brief description | The system computes a sales report or a hub workload report for a date range and selected hubs, shows it, and can export it to CSV. |
| Actors | Manager (primary) |
| Related use cases | Reads data created by UC3, UC7 (orders, status changes) and UC14 (brands, items). |
| Stakeholders | Manager, owner (decisions on new hubs), administrators (menu decisions) |
| Preconditions | Manager is logged in. Order and status-change data exist for the period (empty periods give an empty report). |
| Post-conditions | A report is displayed whose totals equal the sum of its rows; sales figures include only DELIVERED orders; workload minutes come from the Hub load status (2.2.4-iv); no persistent data is changed. If exported, a CSV file with the same rows is produced. |
| Flow of activities | Actor: 1. chooses report type, date range, hubs. 2. reads the report. 3. asks for CSV (optional).<br>System: 1.1 validates range (from ≤ to, ≤ 92 days). 1.2 computes rows (sales: orders, revenue, average order value by hub/brand/item; workload: orders per hour, peak load %, busy minutes, rejections by hub). 1.3 shows table, totals and chart. 3.1 generates CSV. |
| Exception conditions | 1.1 invalid range → error, back to 1. No data → empty report with zero totals. Hub filter empty → all hubs. |

Consistency: the workload report reads the Hub load status state machine (time in Busy/Quiet/Paused) and the Order status history; it changes no state, so its post-condition is only about what is displayed.

## Design classes

| Layer | Class | Attributes | Methods |
|---|---|---|---|
| View | ReportView | - params: ReportParams | + showForm()<br>+ showReport(report)<br>+ download(file) |
| Controller | ReportController | - service: ReportService | + getReport(type, from, to, hubIds)<br>+ getExport(reportId, format) |
| Domain | ReportService | - maxRangeDays: Integer = 92 | + build(params): Report<br>+ export(report, format): File |
| Domain | Report {abstract}, SalesReport, HubWorkloadReport | - fromDate, toDate: Date<br>- hubIds: Integer[*]<br>- rows: ReportRow[*] | + totals(): ReportRow |
| Data access | ReportQueryRepository | — | + deliveredOrders(from, to, hubIds)<br>+ statusChanges(from, to, hubIds)<br>+ hubs(hubIds) |
| Data access (interface) | CsvExporter | — | + write(rows): File |

## CRC cards

**ReportService** — responsibilities: Validate the date range; Choose the report type; Build the report from query results; Export to CSV. Collaborators: ReportQueryRepository, SalesReport, HubWorkloadReport, CsvExporter.

**HubWorkloadReport** — responsibilities: Compute orders per hour and peak load % per hub; Sum minutes in Busy, Quiet, Paused; Count rejections. Collaborators: OrderStatusChange data (via repository).

## Sequence diagram notes

The workload branch is shown in detail; the sales branch is a single aggregate query over DELIVERED orders (A-11). Export reuses the report already built, so the file always equals the screen.

## Part 3 (Sprint 2) status — 29/11/2026

UC16 is **modelled, not implemented** in release v0.2-part3 (the release implements UC3 and UC7).
The data the two reports read is already produced by UC3 and UC7 in the shared database:

| Report figure | Table / column (report 4.3.1) |
|---|---|
| Orders and revenue by hub / brand / item (A-11: revenue only for DELIVERED) | `ordering_order` (`hub_id`, `status`, `total`, `placed_at`), `ordering_orderline` (`menu_item_id`, `quantity`, `line_total`) |
| Rejections by hub and reason | `ordering_order` (`status` = REJECTED, `reject_reason`, `decided_by_id`) |
| Orders per hour, time to confirm | `ordering_orderstatuschange` (`from_status`, `to_status`, `changed_at`) |
| Hub capacity and busy threshold | `ordering_hub` (`capacity_units`, `busy_threshold`) |

Note: in v0.2-part3 no order reaches DELIVERED yet (UC8 onwards are out of scope), so a
sales report built on A-11 would show zero revenue on demo data; a workload report
(orders, confirmations, rejections per hub) has data today.

## Consistency review (523K0036)

Author: 523K0036 · AI-assisted (Claude), reviewed by 523K0036. Checked against the use case description, design classes, sequence diagram (Figure 3.4.4), final DCD (Figure 3.4.5), Hub load state machine (Figure 2.2.4-iv) and the tables of the shared database.

1. **`getExport(reportId, format)` has no report to point to.** The final DCD says reports are not persistent (computed on request), so no `reportId` exists. Fix: `getExport(type, from, to, hubIds, format)`, which builds the report again from the same parameters and passes it to `export(report, format)`.
2. **Busy / Quiet / Paused minutes have no data source.** The workload report sums the minutes each hub spends in Busy, Quiet and Paused (Figure 2.2.4-iv), but no table stores the history of the hub load status: `ordering_hub` keeps only the current status and `ordering_orderstatuschange` records orders, not hubs. Fix: add a `HubStatusChange` class and table (hub, from, to, changed_at), or drop the minutes from the report and keep orders per hour, peak load % and rejections.
3. **The sequence diagram never reads the hubs.** Peak load % needs each hub's `capacityUnits`, and an empty hub filter means all hubs, but Figure 3.4.4 calls only `statusChanges` and `deliveredOrders`. Fix: add `hubs(hubIds)` on `ReportQueryRepository` before `create(changes, hubs)`.
