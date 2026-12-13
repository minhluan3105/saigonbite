# UC16 Produce management reports: test cases

Author: 523K0036 · AI-assisted (Claude), reviewed by 523K0036
Designed from the post-conditions and exception conditions of UC16 (README of this folder). UC16 is modelled, not implemented, so no test has been run.

| ID | Test | Input / steps | Expected result | Actual result | Status |
|---|---|---|---|---|---|
| UC16-TC01 | Sales report counts only DELIVERED orders | Manager asks for a sales report over a range that has DELIVERED, REJECTED and CANCELLED orders | Orders and revenue include only the DELIVERED orders (A-11) | Not run: UC16 is not implemented | Not run |
| UC16-TC02 | Totals equal the sum of the rows | Sales report by hub for two hubs that both have DELIVERED orders | The totals row equals the sum of the hub rows for orders and revenue; average order value = revenue / orders | Not run: UC16 is not implemented | Not run |
| UC16-TC03 | Invalid date range refused | (a) from date after to date; (b) a range of 93 days | Error shown, back to step 1; no report built | Not run: UC16 is not implemented | Not run |
| UC16-TC04 | Empty period gives an empty report | Range with no orders at the chosen hubs | Report shown with no rows and zero totals; no error | Not run: UC16 is not implemented | Not run |
| UC16-TC05 | Empty hub filter means all hubs | Workload report with no hub chosen | One row for every hub; rejections per hub match REJECTED orders in the range | Not run: UC16 is not implemented | Not run |
| UC16-TC06 | CSV equals the screen and nothing is changed | Build a workload report, then export CSV | CSV has the same rows and totals as the screen; Order, OrderStatusChange and Hub data unchanged before and after | Not run: UC16 is not implemented | Not run |

Post-condition → test: "only DELIVERED" → TC01; "totals equal the sum of its rows" → TC02; "no persistent data is changed" and "CSV with the same rows" → TC06. Exception conditions → TC03 (invalid range), TC04 (no data), TC05 (hub filter empty).
