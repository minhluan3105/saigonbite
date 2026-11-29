# Generative AI Usage Log

Requirements, section 9: every use of AI is logged here with the date and tool, the
purpose, a summary of the prompt, what was kept or changed, and how it was checked.
Full prompts and outputs are kept so they can be handed in within 48 hours if asked.
AI-generated figures and text are labelled. The use case owner must be able to
explain every model and every line of code submitted under their name.

| Date | Tool | Purpose | Prompt summary | Kept / changed | How it was checked | Who |
|---|---|---|---|---|---|---|
| 25/10 | Claude (Opus) | Build the Django skeleton for Iteration 1: three-layer structure, draft v1 models, pricing rule, state machine, seed data, 10 tests | "Set up the repository and a Django skeleton for Iteration 1", with the assignment and the proposal as context | Kept the whole structure; models and state machine marked **draft v1**, to be fixed after the team's own domain model (D2–D3) | `manage.py check` (0 issues), `manage.py test` (10/10 pass), opened 3 pages in a browser with real data | Luân |
| 18/11 (commit dates) | Claude | Part 2 (Sprint 1) models and report text: UC3/UC7 descriptions, activity diagrams, SSDs, state machines, design class diagrams, CRC cards, sequence diagrams; diagram renderer (`docs/models/`) | Draft the Part 2 models from the case study and the team's requirements | Every figure carries the label "AI-assisted draft, reviewed by author"; details in the Part 2 report, Appendix 5 | Owner reviewed each figure against the use case description; consistency notes under each UC | Luân |
| 29/11 | Claude (Opus 5.5, Claude Code) | Sprint 2 / Part 3: refactor code to the final DCDs and sequence diagrams of UC3 and UC7; persistent classes from the final domain model; controllers, views, seed data, 15 test cases from post-conditions; SQL export and test-report scripts; repository text translated to English | "Implement UC3 and UC7 to match the Part 2 design (class/method names traceable from the sequence diagrams), three layers kept apart, tests from post-conditions, export SQL and evidence", with the Part 2 models and the lecturer's Chapter 12/13 as context | Kept the three-layer structure of 25/10; rewrote models (12 classes), domain services, repositories, controllers and templates; differences from the design listed in `docs/design-to-code.md` §4 | `manage.py test ordering` 15/15 pass on a fresh database; walked UC3 → UC7 in Chrome with screenshots; read the diff | Luân (owner reviews and must be able to explain) |

> Add the next row at the time AI is used; do not rebuild this history at the end of the term.
