# SaigonBite — Online Food Delivery Hub (OFDH)

Final project of **Requirements Analysis and Design (RAD)**, Sem01_2627, **Team 09**.
Võ Minh Luân — 523V0010 (UC3, UC7) · Nguyễn Khánh Duy — 523K0036 (UC14, UC16).

Release **v0.2-part3** (Sprint 2 / Part 3): UC3 *Place an order* and UC7 *Confirm or
reject an incoming order* run end to end in one web app on one SQLite database.
UC14 and UC16 (owner: Duy) are modelled in Part 2 (their model files are
committed by Duy to `UC14_ManageMenu/` and `UC16_Reports/`) and are not
implemented in this release.

## Run it locally (report section 5.2)

Needs **Python 3.11+** (Django 5.2 does not run on 3.9) and Git.

```sh
git clone https://github.com/minhluan3105/saigonbite.git && cd saigonbite
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python manage.py migrate          # creates db.sqlite3 and the 13 ordering tables
.venv/bin/python manage.py seed_demo        # demo hubs, menu, accounts, orders
.venv/bin/python manage.py test ordering    # 15 tests, all must pass
.venv/bin/python manage.py runserver        # http://127.0.0.1:8000
```

Windows: use `py -3.11 -m venv .venv` and `.venv\Scripts\python` instead of `.venv/bin/python`.
Health check: http://127.0.0.1:8000/health/ returns `{"status": "ok", ...}`.
Fresh demo database: delete `db.sqlite3` and run `migrate` + `seed_demo` again,
or set `SAIGONBITE_DB=/path/new.sqlite3` before the commands.

### Demo accounts (local test data only)

| Role | Username | Password | Use |
|---|---|---|---|
| Customer (local) | `an` | `demo1234` | UC3: addresses Home 1.4 km, Office 5 km, Grandma > 10 km |
| Customer (tourist) | `emma` | `demo1234` | UC3 with international card |
| Kitchen staff, Hub Quận 7 | `bep.q7` | `demo1234` | UC7 queue of Hub Quận 7 |
| Kitchen staff, Hub Quận 1 | `bep.q1` | `demo1234` | UC7 queue of Hub Quận 1 |
| Django admin | `admin` | `admin1234` | /admin/ — data inspection only |

Demo data: Hub Quận 7 is *quiet* (10,000 VND incentive), Hub Quận 1 is normal,
Hub Bình Thạnh is *busy* (refuses orders). Vouchers: `SAIGON10` (10 %, cap 20,000,
min 100,000), `WELCOME20`, `OLD5` (expired). Online payments above 1,000,000 VND
are declined by the payment simulator, to demonstrate UC3 exception 6.3.

### Demo script: one order through UC3 → UC7 (section 4.3.6 / 5.3)

1. Log in as `an` → Hub Quận 7 → Phở Sài Gòn → 2 × Phở bò tái + 1 × Gỏi cuốn → *Review price*.
2. Voucher `SAIGON10` → *Update price*: 140,000 + 15,000 − 10,000 − 14,000 = **131,000 VND** → *Confirm order*.
3. The order page shows `SB-0000NN` **PLACED**. Log out.
4. Log in as `bep.q7` → the order is in the queue (an older seeded order is *Overdue*) → prep 20 → *Confirm*.
5. Log in as `an` → *My orders* → the order is **CONFIRMED**, "ready in about 20 minutes".

## Three layers — where each design class lives

The sequence diagrams and design class diagrams of Part 2 (UC3: Figures 3.1.4–3.1.5,
UC7: Figures 3.2.4–3.2.5) use these names; the full trace is in
[`docs/design-to-code.md`](docs/design-to-code.md).

| Layer | Design classes | Code |
|---|---|---|
| View | PlaceOrderView, KitchenQueueView | `ordering/templates/ordering/*.html` |
| Controller | OrderController, KitchenController | `ordering/views.py`, `ordering/urls.py` |
| Domain | PlaceOrderService, PricingPolicy, OrderIntakeService, OrderStateMachine, Order (entity) | `ordering/domain/` (no Django import) |
| Data access | HubRepository, MenuItemRepository, VoucherRepository, OrderRepository, HubMenuItemRepository; PaymentGateway, Notifier (interfaces) | `ordering/data/repositories.py`, `ordering/data/gateways.py`, `ordering/models.py` |

Rule: controllers never touch the ORM; domain code never imports Django;
repositories are the only classes that run queries.

## Database (section 4.3.1, 4.3.4)

* Tables: `ordering/models.py` → migration `ordering/migrations/0001_initial.py`.
* SQL: `docs/sql/schema.sql` (CREATE TABLE), `docs/sql/migration_0001.sql`
  (raw migration SQL), `docs/sql/sample_data.sql` (INSERT of the demo data).
  Rebuild them with `sh scripts/export_sql.sh`.

## Tests (section 5.1)

`ordering/tests/`: UC3-TC01…08, UC7-TC01…06, INT-TC01 — each derived from a
post-condition or exception condition. `.venv/bin/python scripts/test_report.py`
runs them and writes `docs/testing/test-cases.md` (table with actual results) and
`docs/testing/test-run.txt` (raw output).

## Structure

```
config/                settings (SAIGONBITE_DB), root URLs, login/logout
ordering/
  models.py            persistent classes -> tables
  domain/              place_order.py, pricing.py, order_intake.py, order_states.py, payment_rules.py
  data/                repositories.py (ORM), gateways.py (payment + notifier simulators)
  views.py, urls.py    controllers
  templates/           views
  tests/               UC3, UC7, integration
  management/commands/seed_demo.py
docs/                  design-to-code trace, SQL, test results, decisions, AI usage log
scripts/               export_sql.sh, test_report.py
UC3_PlaceOrder/ UC7_ConfirmRejectOrder/   Part 2 models of Luân's use cases (UC14/UC16 folders: Duy)
```

## Use cases and owners

| # | Use case | Owner | Status in v0.2-part3 |
|---|---|---|---|
| 3 | Place an order | Võ Minh Luân — 523V0010 | Implemented, tested |
| 7 | Confirm or reject an incoming order | Võ Minh Luân — 523V0010 | Implemented, tested |
| 14 | Manage brands and menu items | Nguyễn Khánh Duy — 523K0036 | Modelled (Part 2) |
| 16 | Produce management reports | Nguyễn Khánh Duy — 523K0036 | Modelled (Part 2) |

## AI use

Code in this release is AI-assisted (Claude); every use is logged in
[`docs/ai-usage-log.md`](docs/ai-usage-log.md). The use case owner reviewed it,
ran the tests and the demo, and must be able to explain each class.
