# Terrain build prompt series, 24 November 2026

Ten stage prompts that take the project from today to the full detailed terrain build the author has asked for: 50 m land on every sheet, 250 m shelves and 1 km basins, authored geography and water levels preserved, relief built by district carvers from qualified Earth examples, then the hydrology and climate feedback cycle.

Written by the advisory session after the 24 November audit (`ChatGPT/terrain_progress_audit_20261124/REPORT.md`). These are proposals until the author adopts them. No prompt releases a terrain attempt, a review layout, an acquisition, storage, an install or a merge.

## How to use

Give the working session the [coding master prompt of 24 November](../CEAROI_CODING_MASTER_PROMPT_2026-11-24.md) and exactly one stage prompt. A stage ends with its deliverables and its pass conditions checked, or with a stop. Run [audit prompt v6](../CEAROI_RECURRING_TERRAIN_AUDIT_PROMPT_v6.md) after stages S0, S2, S4 and S7, and whenever the author asks. The auditor is a session that did not do the stage.

| Stage | Prompt | Depends on | Needs from the author |
|---|---|---|---|
| S0 | [Integrate and harden the guardrails](S0_INTEGRATE_AND_HARDEN.md) | Nothing | Word on the merge of pull request 104 |
| S1 | [Complete the registry](S1_COMPLETE_THE_REGISTRY.md) | S0 | Answers where two rulings conflict |
| S2 | [Ruling tests](S2_RULING_TESTS.md) | S1 for LP | Nothing |
| S3 | [Bindings for Lishan and Palantine](S3_LP_BINDINGS.md) | S1 | Confirmation by instance ID on one plate (one layout) |
| S4 | [Production route: drainage controls, tiles, dispatch, joins](S4_PRODUCTION_ROUTE.md) | S2, S3 | Nothing until a real unit is proposed |
| S5 | [Class operators and their reference banks](S5_CLASS_OPERATORS_AND_BANKS.md) | S3, S4 | Acquisition releases per bank; one layout per class for shape |
| S6 | [Coast, fjord districts, islands and sea floor](S6_COAST_FJORDS_ISLANDS_MARINE.md) | S4, S5 for D15 | Province registry confirmation; sea polygon review |
| S7 | [LP manifest, plate run, verification and review](S7_LP_PLATE.md) | S2 to S6 | Plate release; acceptance |
| S8 | [The other sheets](S8_OTHER_SHEETS.md) | S1, S7 | Per-sheet confirmations |
| S9 | [World assembly and the feedback cycle](S9_WORLD_AND_FEEDBACK.md) | S7, S8 | Retention decision; world release |

S1, S2 and S3 can overlap. S5 runs class by class in parallel with S6 once S4 has the route. S8 can start on locators and base verification as soon as S1 has done LP.

## Rules that hold in every stage

1. **Look the place up first.** `lookup_place.py` before proposing, generating, measuring or asking. State in the work record which rulings applied.
2. **Every job passes the gate**, and every worker on real cells calls `declared.require_inside`.
3. **A stage carries rulings; it does not accept its way past them.** Each stage prompt lists the registry rows it must carry. A row's carrier changes only when an input now carries it and a ruling test proves it.
4. **Fixture, then two sizes, then a real unit.** No real attempt looks for a defect a fixture or an analytical plane can show.
5. **Held-out check before a fit is called general.** A shape fitted at one station, window or survey is tested at others it never saw before it enters an operator.
6. **Two failed fixes, then stop and diagnose.** The count runs across rounds on the same defect, not inside one round.
7. **Every round names its production consumer.** A result that lives only in an evidence script has not reached production.
8. **The author's eye decides shape** on a like-for-like plate beside real examples. Measures are comparisons.
9. **When the author rules, write the row in the same turn and read it back.**
10. **No em dashes.**

## What "done" means for the series

The author can open one build and see every sheet's land at 50 m with the seas around it, follow a prescribed river across district boundaries to its receiving water, find every authored lake at its level and every ruled front on its side, and reproduce an edited district with its dependent joins from retained inputs. Every current registry row is either carried, with a passing ruling test, or closed by the author. Hydrology and climate have run on that terrain once and fed one refinement pass.
