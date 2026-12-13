# UC14 Manage brands and menu items: design-to-code trace

Author: 523K0036 · AI-assisted (Claude), reviewed by 523K0036
Design: UC14 design classes (README of this folder), final DCD `uc14_dcd_final`, sequence diagram `uc14_sequence`, MenuItem state machine `uc14_state` (Figure 2.2.3-iv).
Code: implemented by 523V0010, commit `2b1c735` (Sprint 3, 7 Dec 2026). Traced from the copy of that commit handed over by 523V0010, since it is not yet on `main` at the time of writing. Python style turns `addItem` into `add_item`.

## 1. Design classes and methods → code

| Layer | Design (class.method) | Code (file → name) | Difference and why |
|---|---|---|---|
| View | CatalogueView.showCatalogue(rows) | `templates/ordering/catalogue.html` | Same; a template instead of a class |
| View | CatalogueView.showForm(item) / showErrors(errors) | `templates/ordering/item_form.html` | One template shows the form and its errors |
| Controller | CatalogueController.getCatalogue(filter) | `ordering/views.py` → `CatalogueController.get_catalogue` | Filter is only the brand code (`?brand=`) |
| Controller | CatalogueController.postBrand(form) | — | **Not in the code.** No screen creates a brand; brands come from seed data |
| Controller | CatalogueController.postItem(form), putItem(itemCode, form) | `CatalogueController.item_form` | One method handles create and update (GET shows the form, POST saves) |
| Controller | CatalogueController.postArchive(itemCode) | `CatalogueController.post_archive` | Same |
| Controller | — | `CatalogueController.post_restore` | **Added in code**: the design has `restore()` only on MenuItem, not on the controller |
| Domain | CatalogueService.createBrand(name, cuisine, hubIds) | — | **Not in the code** (see postBrand) |
| Domain | CatalogueService.addItem(brandCode, data) | `ordering/domain/catalogue.py` → `CatalogueService.add_item(brand_code, data, hub_ids, price_override)` | Takes the hubs and hub price as well, because an item is saved only with ≥ 1 hub |
| Domain | CatalogueService.assignToHubs(itemCode, hubIds, price) | `HubMenuItemRepository.assign(item, hub_ids, price_override)`, called inside `add_item` and `update_item` | **Not a separate service method**: assigning hubs is part of create and update |
| Domain | CatalogueService.updateItem(itemCode, changes) | `CatalogueService.update_item(item_code, data, hub_ids, price_override)` | Same, plus hubs; old OrderLines keep `unit_price` |
| Domain | CatalogueService.archiveItem(itemCode) | `CatalogueService.archive_item` | Same; raises `ArchiveRefused` with the open order numbers |
| Domain | — | `CatalogueService.restore_item` | **Added in code**: sets ACTIVE with **no check** (no guard on hubs or brand status) |
| Entity | Brand.archive() | — | **Not in the code.** `Brand` has a `status` field but no method; brand archive is not implemented |
| Entity | MenuItem.publish(), archive(), restore() | — | The entity has no methods; `CatalogueService` sets `item.status` directly |
| Data access | MenuItemRepository.get(itemCode), save(item) | `MenuItemRepository.by_code`, `save`, `create`, `exists_name`, `catalogue` | `create` gives the next free code of the brand (e.g. PHO-04) |
| Data access | BrandRepository.list(filter), save(brand), existsName(name) | `BrandRepository.get(brand_code)`, `all()` | Read only; no save, because brands are not created |
| Data access | HubMenuItemRepository.assign(itemCode, hubIds, price) | `HubMenuItemRepository.assign` | Same; rows of hubs no longer chosen become unavailable, not deleted |
| Data access | OrderRepository.countOpenWithItem(itemCode) | `OrderRepository.open_orders_with_item(item_code)` | **Returns the list of order numbers, not a count**, so the refusal can list the orders (exception in the use case description) |

## 2. State machine → code

| Design (Figure 2.2.3-iv) | Code | Difference and why |
|---|---|---|
| DRAFT (not visible to customers) | — | **Not stored.** `MenuItem.status` is only ACTIVE or ARCHIVED; an item is saved only when assigned to ≥ 1 hub, so it goes straight to ACTIVE |
| addMenuItem() → DRAFT, assignToHubs() [price > 0, ≥ 1 hub] → ACTIVE | `add_item` validates, saves ACTIVE, assigns hubs | One step instead of two |
| delete() [never ordered] from DRAFT | — | Not in the code (no DRAFT); the database refuses deleting an ordered item (`on_delete=PROTECT`) |
| updateMenuItem() (self-transition on ACTIVE) | `update_item` | Same |
| archive() [no open orders] → ARCHIVED | `archive_item` | Same guard |
| restore() → ACTIVE | `restore_item` | Same, no guard |
| Available / Sold out per hub | `HubMenuItem.is_available`, `HubMenuItemRepository.set_available` (UC7) | Same |

The as-built diagram is in `uc14_state_as_built.md`.
