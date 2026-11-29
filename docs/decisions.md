# Technical decisions

| Date | Decision | Reason | Who |
|---|---|---|---|
| 25/10 | Python + **Django 5.2 LTS** (supported until 04/2028), SQLite, Django templates | AI use is allowed, so the stack need not be one we already know; Django ships an ORM, migrations, admin and a test runner — enough for every graded item | Luân |
| 25/10 | **One monolithic app, one database** | The brief grades "use cases integrate in one working system"; splitting services only adds work | Luân |
| 25/10 | Fixed mapping of the three layers (table in README) | The rubric grades the three-layer design; without a convention before drawing sequence diagrams, figures and code drift apart (risk R5) | Luân |
| 25/10 | **Repositories** in `ordering/data/`; views never call `Model.objects` | So the "sequence diagram with data access" can be drawn exactly as the code runs | Luân |
| 25/10 | Pure domain code, no ORM import | Pricing and lifecycle rules are tested without a database: fast tests, easy to explain when asked | Luân |
| 25/10 | **Risk-first** iteration order: UC3 first, UC14 later | UP addresses architectural risk early | Luân |
| 25/10 | Django admin is for operations only, never a substitute for UC14 | The brief requires team-built CRUD screens | Luân |
| 25/10 | Money stored as **integer VND** | No floating-point rounding when adding amounts | Luân |
| 25/10 | `unit_price` copied into OrderLine at order time | Menu prices change; past orders keep the price they were placed at | Luân |
| 29/11 | Persistent classes follow the final Part 2 domain model (MenuItem + HubMenuItem association class; Customer/Staff/Payment one table per hierarchy) | Code must follow the design (Part 3 rubric "Code follows the design"); see `docs/design-to-code.md` | Luân |
| 29/11 | Status changes only through `Order.change_status` → `OrderStateMachine.check_transition` | One place enforces the Order state machine; illegal moves (e.g. confirming a cancelled order) are refused | Luân |
| 29/11 | `place()` re-prices and compares with the total the customer saw (`expected_total`) | Guarantees the UC3 post-condition "price fields equal the breakdown shown" | Luân |
