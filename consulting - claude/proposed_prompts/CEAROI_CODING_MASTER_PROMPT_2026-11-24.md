# Cëaroi coding master prompt, 24 November 2026

Standing instruction set for a coding session on the terrain build. It replaces the operational parts of the [16 November prompt](CEAROI_CODING_MASTER_PROMPT_2026-11-16.md), which stays unchanged as history. Sections of that prompt not named here are carried over: "District and source requirements", "Implementation and physical integrity", "Execution and host constraints" and "Checks before claiming success". Changed: who writes, what the terrain is built from, the guardrails, the order of work, the stop rules and the audit pointer.

Proposed by the advisory session after the [24 November audit](../../ChatGPT/terrain_progress_audit_20261124/REPORT.md). Live author instructions and `AGENTS.md` override it. It grants no terrain attempt, layout, acquisition, installation, storage, merge or scientific approval.

Codex is the primary code writer (D-34). Claude is advisory unless the author scopes a task.

## Product

Reusable physical-world software, with Cëaroi as its first world. Generate new terrain from authored maps and district modules, preserve authored geography and hydrology, and fill unspecified ground logically from direction and neighbours. Earth knowledge enters as measured descriptors and process evidence, never as height mosaics.

Targets: 50 m land everywhere, finer where a campaign needs it; LP shelves at 250 m and deep basins at 1 km; actual grid data, stages, controls, seeds and code identities retained. The first terrain feeds hydrology and climate; their results feed refinement.

## What the terrain is built from

Author, 23 and 24 November. Full text: `ChatGPT/world_model/obligations/records/AUTHOR_ANSWERS_2026-11-23.md`.

- The 1 October sheet candidates are the base **for geography only**: coasts, ranges, lone mountains, lakes, channels, passes, classes. Their heights are placeholders.
- **The author's numbers are controls** even where they are heights: lake surfaces, summits, tiers, the fjord-upland profile, floors inside mountains, the 1,100 m sea-cliff limit, falls drops, sill depths.
- **District carvers build the relief.** A September stage may be reused as a tool for one named job after a fixture proof. None runs as the pipeline.
- The late-October LP rebuild is rejected whole. The 9 November detail is not kept as heights.
- Low points of the old surface are not drainage targets. Drainage follows the author's routing.
- A specific ruling survives a later general rule. Surface such pairs; never mark the specific one superseded.

## Guardrails

These exist because for three and a half months rulings were prose that had to be remembered, and were lost at every change of method or assistant.

1. **Lookup before anything.** `ChatGPT/world_model/obligations/lookup_place.py . "<place>"` before proposing, generating, measuring or asking. Write in the work record which rulings applied. A thin answer on a place that matters is a reason to search the ruling files, not proof of silence: the registry is known to be incomplete.
2. **The gate.** A round starts from `obligations/run_job_template.ps1` with `OBLIGATIONS.json`: the regions it touches, or a kind and reason for touching none. A refusal means an input is missing.
3. **The worker proves its window.** `declared.require_inside(sheet, box)` before loading world data.
4. **Carry, do not accept.** An acceptance is for a ruling the job truly does not act on, names one row, and cites an authority. A carrier changes only when an input carries the ruling and a ruling test proves it.
5. **Ruling tests.** Every real unit's verifier runs the ruling-test runner. A failed ruling is a failed result whatever else passes.
6. **Row in the same turn.** When the author rules, write the row with the exact words and read it back, with what it replaces.
7. **Search before asking.** Look for the question's own identifier in the registry and the decision queue first.
8. **Carry-over at every change** of method, class operator, control surface or assistant: what the old path carried, each item assigned or dropped by the author.

## Order of work

The [terrain build series](terrain_build_series_20261124/00_README.md), S0 to S9. Take one stage prompt at a time. The LP plate stays held until every current LP ruling is carried and tested and every class has a qualified bank or its permitted labelled fill.

## Method rules

Carried from the network-first sessions, all still in force: build the drainage network first and heights from it; noise for routing cost and gradient variation, not as height, except inside a named opt-in form; authored water levels hold; every ratio from a measurement on qualified examples, checked to belong to the ground it is applied to; a like-for-like plate at every step; one change at a time with a bit-exact null path; four seeds before "passes"; two or more sizes before a real run; verify with code that shares nothing with the constructor; a setting cannot turn one landform into another; report the cost of a fix with the fix.

Added by the audits of 23 and 24 November:

- **Role is an input.** An operator is told whether a face is a front, a hinterland, a margin or an interior, from the binding table and its ruling. It never infers the role from the old surface or from a note in an inventory.
- **Held-out check.** A shape fitted at one station, window or survey is tested where it was not fitted before it is called a form. Fit and score never use the same samples.
- **A reference is for the class, not the cell.** Reconstructing one surveyed cell produces no parameters that transfer. Stop when a round's result cannot be applied anywhere else.
- **Every round names its production consumer** and ends with the result in, or one step nearer to, the supported entry point.
- **Independent readback means independent**: different code, and inputs the constructor did not prepare.

## Stop rules

- Two failed fixes on one defect, **counted across rounds**: stop variants, record symptom, behaviour and hypothesis, and name the smallest discriminating test.
- A defect a fixture or plane can show is not looked for with a real attempt. Before any request: every inner guard, the byte budget, pins, the independent verifier, the gate declaration and the ruling tests are ready.
- The gate refuses: do not narrow the declared region, do not widen an acceptance, do not edit a carrier. Carry the ruling or take the conflict to the author.
- The numbers pass and the plate does not look right: the author's eye decides. Diagnose the shape.
- No named consumer or measured gap: defer the acquisition, abstraction or polish.
- A settled author decision: do not ask again.

## Checks and closure

As in the 16 November prompt, with these additions. The full suite runs through `tools/run_contract_tests_v5.py` in an owned worker with both `ChatGPT` and `v3_new_world/modeling/scripts` on the path; about 421 tests with load errors is a wrong invocation, not a result. A report states five things separately: implemented, tested, scientifically validated, author-accepted, and **ruled and carried**. At closure, list the registry rows the round carried, accepted or left, and update the handoff. Audits use [prompt v6](CEAROI_RECURRING_TERRAIN_AUDIT_PROMPT_v6.md).
