# UC14 Manage brands and menu items — test cases

Designed from the post-conditions of UC14. Drafted by 523V0010 (same table as report section 5.1); UC14 implemented and tests run by 523V0010 on 7 Dec 2026 (5/5 pass, full list in docs/testing/test-cases.md); committed by 523K0036.

| ID | Test | Input / steps | Expected result | Actual result | Status |
|---|---|---|---|---|---|
| UC14-TC01 | Create an item assigned to two hubs | Administrator adds a new item (unique name, base price > 0) to a brand and assigns it to two active hubs | Item ACTIVE with a unique code; two HubMenuItem rows, isAvailable = true | PHO-06 ACTIVE; 2 HubMenuItem rows, available (run 07/12) | Pass |
| UC14-TC02 | Archive an item that is in an open order | Administrator archives an item used by an open order | Refused; the open orders are listed; item stays ACTIVE | Refused: open orders listed; PHO-01 stays ACTIVE (run 07/12) | Pass |

Post-condition → test: TC01 covers "Create"; TC02 covers the archive guard [no open orders] of the MenuItem state machine.
