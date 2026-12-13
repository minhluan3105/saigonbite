# UC14 Manage brands and menu items — test cases

Designed from the post-conditions of UC14. Drafted by 523V0010 (same table as report section 5.1); UC14 implemented and tests run by 523V0010 on 7 Dec 2026 (5/5 pass, full list in docs/testing/test-cases.md); committed by 523K0036.

| ID | Test | Input / steps | Expected result | Actual result | Status |
|---|---|---|---|---|---|
| UC14-TC01 | Create an item assigned to two hubs | Administrator adds a new item (unique name, base price > 0) to a brand and assigns it to two active hubs | Item ACTIVE with a unique code; two HubMenuItem rows, isAvailable = true | PHO-06 ACTIVE; 2 HubMenuItem rows, available (run 07/12) | Pass |
| UC14-TC02 | Archive an item that is in an open order | Administrator archives an item used by an open order | Refused; the open orders are listed; item stays ACTIVE | Refused: open orders listed; PHO-01 stays ACTIVE (run 07/12) | Pass |
| UC14-TC03 | Update the price; old orders keep their price | An order with BMI-01 is placed; administrator raises the base price of BMI-01 by 5,000 | New base price saved; the old order line keeps its unit price | Base price 40000; old order line keeps 35000 (run 13/12) | Pass |
| UC14-TC04 | Invalid data refused | New item with the name of an existing item of the brand, base price 0, no hub chosen | Refused with three errors; nothing saved | Refused with 3 errors; nothing saved (run 13/12) | Pass |
| UC14-TC05 | Archive an item that no open order uses | Administrator archives an item of Hub Quận 7 that no order uses | Item ARCHIVED; no longer on the hub menu (UC3) | BMI-02 ARCHIVED; not on the HQ7 menu (run 13/12) | Pass |

Post-condition → test: TC01 covers "Create"; TC02 covers the archive guard [no open orders] of the MenuItem state machine.

TC03–TC05 added by 523K0036 · AI-assisted (Claude), reviewed by 523K0036. TC03 covers "Update" (old OrderLines keep their unitPrice); TC04 covers exception 3.1 (invalid data, duplicate name); TC05 covers "Archive" (hidden from all menus).
Test run of TC01–TC05: run on 523K0036's machine, 13 Dec 2026, command run by Claude, on the UC14 code of commit `2b1c735` (implemented by 523V0010): `python manage.py test ordering.tests.test_uc14_catalogue -v 2` → `Ran 5 tests`, `OK`. The full suite `python manage.py test ordering` gave `Ran 20 tests`, `OK`.
