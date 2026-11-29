# Checkpoint

**29–30/11/2026 — Sprint 2 (Part 3) code: release v0.2-part3.**

- Working on: Part 3 (due 30/11 12:30) — UC3 and UC7 code following the Part 2 design, tests, evidence.
- Done: 12 persistent classes from the final domain model; domain (PlaceOrderService, PricingPolicy,
  OrderIntakeService, OrderStateMachine); repositories and simulated gateways; two controllers;
  web pages that take one order through UC3 → UC7; seed data with 3 hubs (quiet / normal / busy)
  and demo accounts; 15 passing tests; SQL in `docs/sql/`, test table in `docs/testing/`;
  design-to-code trace in `docs/design-to-code.md` (section 4 lists 10 differences from the design).
- Not done: UC14 and UC16 code (Duy, modelled only); customer cancel button; Overdue alert to the
  hub manager.
- First step when resuming: run the demo script in README and re-check that each class in
  `docs/design-to-code.md` can be explained by its owner.
