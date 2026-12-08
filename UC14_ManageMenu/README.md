# UC14 Manage brands and menu items

Author: 523K0036 (drafted by 523V0010) · AI-assisted draft (see report Appendix 5)

## Fully developed use case description

| Item | Content |
|---|---|
| Use case name | UC14 Manage brands and menu items |
| Scenario / trigger | SaigonBite launches a brand, adds or changes a dish, or withdraws one. Trigger: administrator opens the catalogue. |
| Brief description | The administrator creates, reads, updates and archives brands and menu items and assigns items to hubs with an optional hub price. |
| Actors | Administrator (primary) |
| Related use cases | Supplies the catalogue read by UC3; UC9 changes per-hub availability; UC13 maintains the hubs. |
| Stakeholders | Administrator, customers (accurate menu), kitchens (only dishes they can cook), managers (report by brand/item) |
| Preconditions | Administrator is logged in. At least one active hub exists. |
| Post-conditions | Create: Brand and/or MenuItem exist with unique codes; an item assigned to ≥ 1 hub is ACTIVE with HubMenuItem rows (isAvailable = true). Update: changed fields saved; existing OrderLines keep their unitPrice. Archive: item status ARCHIVED, hidden from all menus, still readable by old orders and reports. |
| Flow of activities | Actor: 1. opens catalogue. 2. chooses create, update or archive. 3. enters data (name, English name, cuisine, base price, hubs, hub price). 4. saves.<br>System: 1.1 lists brands, items, hubs and status. 3.1 validates (name unique within brand, price > 0, ≥ 1 hub). 4.1 saves; creates HubMenuItem rows; sets ACTIVE. 4.2 shows the updated catalogue. |
| Exception conditions | 3.1 invalid data → errors shown, back to 3. Archive with open orders → refused, orders listed. Brand archive → all its items archived only if none is in an open order. Duplicate name → refused. |

Consistency: create → DRAFT → ACTIVE, update (self-transition) and archive are the transitions of the MenuItem state machine; the archive guard [no open orders] equals the exception in the description.

## Design classes

| Layer | Class | Attributes | Methods |
|---|---|---|---|
| View | CatalogueView | - filter: CatalogueFilter | + showCatalogue(rows)<br>+ showForm(item)<br>+ showErrors(errors) |
| Controller | CatalogueController | - service: CatalogueService | + getCatalogue(filter)<br>+ postBrand(form)<br>+ postItem(form)<br>+ putItem(itemCode, form)<br>+ postArchive(itemCode) |
| Domain | CatalogueService | — | + createBrand(name, cuisine, hubIds): Brand<br>+ addItem(brandCode, data): MenuItem<br>+ assignToHubs(itemCode, hubIds, price)<br>+ updateItem(itemCode, changes): MenuItem<br>+ archiveItem(itemCode) |
| Domain (entity) | Brand | - brandCode, name, cuisine: String<br>- status: Status | + archive() |
| Domain (entity) | MenuItem | - itemCode, name, nameEn: String<br>- basePrice: Integer<br>- status: ItemStatus | + publish()<br>+ archive()<br>+ restore() |
| Data access | BrandRepository, MenuItemRepository, HubMenuItemRepository, OrderRepository | — | + list(filter), save(brand), existsName(name)<br>+ get(itemCode), save(item)<br>+ assign(itemCode, hubIds, price)<br>+ countOpenWithItem(itemCode) |

## CRC cards

**CatalogueService** — responsibilities: Create brands and items with unique codes; Validate price and hub assignment; Update items without changing old orders; Archive only when no open order uses the item. Collaborators: BrandRepository, MenuItemRepository, HubMenuItemRepository, OrderRepository, MenuItem, Brand.

**MenuItem** — responsibilities: Know name (vi/en), base price, status; Move DRAFT → ACTIVE → ARCHIVED and back (restore). Collaborators: Brand, HubMenuItem.

## Sequence diagram notes

Create and archive are shown; update follows the create path (validate → save). The archive guard is checked in the domain before the item changes state, matching the state machine guard [no open orders].

## Part 3 (Sprint 2) status — 29/11/2026

UC14 is **modelled, not implemented** in release v0.2-part3 (the release implements UC3 and UC7).
The persistent classes UC14 works on already exist as tables, created by the shared
migration, so the implementation can start from them:

| UC14 design class | Table (report 4.3.1) | Key columns |
|---|---|---|
| Brand | `ordering_brand` | PK id; `brand_code`, `name` unique; `status` ACTIVE/ARCHIVED |
| Brand offered at Hub | `ordering_brand_hubs` | PK id; FK brand_id, hub_id; unique pair |
| MenuItem | `ordering_menuitem` | PK id; FK brand_id; `item_code` unique; `base_price`; `status` |
| HubMenuItem | `ordering_hubmenuitem` | PK id; FK hub_id, menu_item_id; unique pair; `is_available`, `price_override` |

Archive instead of delete (A-07) is already enforced by the database: `ordering_orderline.menu_item_id`
uses ON DELETE PROTECT, so a menu item used by an order cannot be deleted. Demo catalogue data:
`python manage.py seed_demo` (3 brands, 11 items). Until UC14 screens exist, catalogue data comes from
seed data only, which does not count as CRUD.

## Sprint 3 status — 7 Dec 2026

UC14 is implemented by 523V0010 from this design: `ordering/domain/catalogue.py` (CatalogueService), CatalogueController in `ordering/views.py`, pages `catalogue.html` and `item_form.html`, tests `ordering/tests/test_uc14_catalogue.py` (5/5 pass). Deviation: the DRAFT state is not stored.

## Review notes (523K0036)

- The MenuItem state machine is easy to follow: DRAFT → ACTIVE → ARCHIVED, and the archive guard [no open orders] matches the exception in the use case description.
- The design has a DRAFT state, but the code does not store it. The state machine diagram should note this difference.
- test-cases.md lists only TC01–TC02, while this README and the video script mention five tests (TC01–TC05). The table should list all five.
