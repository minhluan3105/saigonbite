# UC14 MenuItem state machine: as built

Author: 523K0036 · AI-assisted (Claude), reviewed by 523K0036
Drawn from the code of commit `2b1c735` (implemented by 523V0010): `ordering/models.py` (`MenuItem.status`), `ordering/domain/catalogue.py` (`CatalogueService`). Design: Figure 2.2.3-iv (`uc14_state`).

```mermaid
stateDiagram-v2
    [*] --> ACTIVE : add_item() [name unique in brand, base price > 0, ≥ 1 hub]
    ACTIVE --> ACTIVE : update_item() / old order lines keep unit_price
    ACTIVE --> ARCHIVED : archive_item() [no open orders]
    ARCHIVED --> ACTIVE : restore_item()

    state ACTIVE {
        [*] --> Available
        Available --> SoldOut : set_available(hub, item, false)
        SoldOut --> Available : set_available(hub, item, true)
    }
    note right of ACTIVE : Availability is per hub (HubMenuItem.is_available)
    note left of ACTIVE : archive_item() with open orders is refused; the order numbers are listed
    note right of ARCHIVED : Hidden from all menus; kept for old orders and reports
```

Differences from the design: the code has **no DRAFT state**. An item is saved only when it is assigned to at least one hub, so `add_item()` goes straight to ACTIVE, and `delete()` [never ordered] does not exist (the database refuses to delete an ordered item). `restore_item()` checks nothing; the design gives restore no guard either.
