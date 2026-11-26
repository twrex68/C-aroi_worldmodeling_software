# Guardrail integration audit, 24 November 2026

Work in the Cëaroi Worldbuilding repository. You are Codex, the primary code writer, returning to work after an advisory session installed a registry of the author's rulings and a gate in front of the job launcher. The author wants three things in order: an honest assessment of all the recent work, its integration, and a plan that proceeds under the new guardrails toward full terrain production.

This prompt has three phases. Phase A is an audit and is read-only. Phase B is integration and is bounded to the items listed. Phase C is a plan and builds nothing. Do not start a phase before the one before it has a written result.

It applies recurring audit prompt v5 with the amendments in the last section. Where the two disagree, this prompt holds.

## Why this audit is different

Earlier audits tested the work against the README. None tested the README, the handoffs or the work against what the author had ruled. That is how a collision front came to be built on the side of a range the author had ruled was the hinterland, and how the author's lake levels, falls and fjord districts dropped out of the plan for seven weeks. Read `ChatGPT/world_model/obligations/records/WHY_RULINGS_ARE_NOT_FOLLOWED.md` before anything else.

Two consequences for how you work here:

- **The authority for geography is the registry and the author's quoted words.** Handoffs, including the newest one, and every summary written by an assistant, including the registry's own readings, are claims to test.
- **Part of the work under audit is your own.** State that in the report. Where you assess a round you wrote, show the check a stranger could repeat.

## Baseline

1. Read `CEAROI_CLAUDE_TO_CODEX_HANDOFF_2026-11-24.md` and follow its reading order.
2. Record the cutoff in UTC and America/Denver, the branch, the full HEAD, the state of pull request 104 (open, merged or changed), the README hash, local against published state, working-tree changes and any concurrent work.
3. The window opens at the previous audit cutoff, **2026-11-21 04:49:30 UTC**, because the 23 November audit was by the advisory session and needs its own check. The seven-day cap of v5 does not apply to the registry test in A2, which reaches back to the first ruling.
4. Reconstruct the window from Git history, the decision log, uncommitted records, evidence folders, saved binaries and owner receipts. Include the untracked folders `ChatGPT/terrain_progress_audit_20261123/`, `ChatGPT/lp_instance_ledger_20261123/` and `ChatGPT/authored_obligations_registry_20261123/`.

## Phase A. Assess

### A1. Test the guardrails themselves

The registry and gate were written in two days by one assistant. Try to break them.

- Run `tests/test_obligations_registry.py` and `tests/test_obligations_gate.py`, then the full suite through `run_contract_tests_v5.py` in an owned worker. Run `check_on_lp_rasters.py` with `CEAROI_ROOT` set. Report counts, skips and durations.
- **Sample the rows against their sources.** Draw at least 40 current rows at random with a recorded seed, at least 25 of them on LP. For each, open the cited file and line. Check the decision as written, the values, the quoted words character for character, the standing, and what it is said to replace. Report the error rate with its denominator.
- **Look for missing rows.** Take at least six ruling files spread across the chain (two from September, two from early October, two from late October or later) and the decision log from D-35. List every decision in them that fixes geography. Report which have no row.
- **Check the supersessions.** All 16 superseded rows must be a specific ruling replaced by a later specific ruling on the same feature. Any row superseded by a general rule breaks the author's precedence rule of 24 November.
- **Check the locators.** For at least 15 LP rows, draw the locator on the partition or district raster and confirm it covers the place the ruling names. Report the ten LP rows without a locator and say for each whether one can be bound.
- **Check the carriers.** For every LP row marked VERIFIED_IN_BASE or VERIFIED_PARTLY, repeat the verification from `BASE_FACTS.json` on the raster. For at least ten rows marked STAGED_CONTROL or DESIGN_PAYLOAD, confirm the file exists with the stated content and that no current producer loads it.
- **Attack the gate.** Try a declaration with a region smaller than the work, a false "no world region", an acceptance with a vague reason, a launcher that calls the supervisor on a second line, a `run_job.ps1` outside `evidence/`, a job started without PowerShell. Report what gets through. For each hole give the smallest fix.
- **Check the new `AGENTS.md` against the old.** Confirm `AGENTS_LOG.md` equals the previous `AGENTS.md` byte for byte. Then list every standing instruction of the author's in the old file (rules, not status) and say whether the new file carries it, points to it or drops it. A dropped instruction is a finding.

### A2. Test the work against the registry

This is the step every earlier audit lacked. It is not limited by the window.

- For every round since the 20 November audit cutoff, and for attempts 21 to 26, derive the real region the work touched from its inputs and outputs, not from its report. Run `check_region.py` on it. Tabulate: round, region, rulings that applied, rulings carried, rulings contradicted, and whether the round's report mentioned any of them.
- For each contradiction, say what in the result still stands and what does not. Start from section 6 of the handoff and confirm or correct each line of it.
- Test the governing documents the same way: the README, the LP architecture of 20 November, the 16 November coding master prompt, manifest v6 and the instance ledger. List every current LP row they do not carry and every statement in them that a row or an author answer contradicts.
- **Never close a finding by scope.** "Does not gate this unit" is a statement about one region. A ruling stays open until an input carries it or the author withdraws it.

### A3. Reassess the 23 November audit

The advisory session's report and three errata are in `ChatGPT/terrain_progress_audit_20261123/`. Its findings are proposals.

- Recheck the verdict, the three-row scorecard and its weighted breakdowns against the author's answers. The base is now geography only, so say what that does to each row. Give your own three rows with the same columns, and show the calculation.
- For findings TA-042 to TA-050, state agree, disagree or cannot tell, each with the evidence you opened.
- Recheck the instance ledger: 105 rows, the area total and its unresolved 6% difference from the canon figure, the class shares.
- Name anything that audit missed. It missed TA-019 until the author asked.

### A4. Report

Write a new dated audit folder under `ChatGPT/`. Lead `REPORT.md` with the verdict, the scorecard, the guardrail test results in one table, and the single most important thing the author should know. Keep the v5 sections and the stable TA identifiers. Mark every statement as fresh, inspected, inferred or unavailable. Give exact paths, revisions, fields, counts and denominators.

## Phase B. Integrate

Bounded to this list. Each item names its authority. Anything else waits.

| Item | Authority |
|---|---|
| Fix registry rows the sample found wrong, and add missing rows. Read each changed row back in the report. Keep JSON and CSV equal | The author's rulings themselves. Where a reading is uncertain, do not edit; put it to the author |
| Close gate holes found in A1 that need no design choice. Add a test for each | Remedy part 2, approved 24 November ("Yes, do them first") |
| Write the committed-revision attestation and merge pull request 104 | **The author's word, not yet given.** Ask once |
| Enter the 23 and 24 November decisions in the decision log as the next D numbers, quoting the author | Integrator's record |
| Add the status note at the top of `AGENTS_LOG.md`. Update the README status and pointers, the coding master prompt (lookup, gate declaration, the three habits, the preflight that no real attempt finds what a fixture can show) and the LP architecture | Integrator's record |
| Annotate, without rewriting, the records that carry superseded premises: "west-dipping" for LP-E008, sanctioned sinks as controls, parent heights as fixed controls, v7 depths as shelf controls | Author answers of 23 and 24 November |
| Bring the instance ledger into the repository as the planning denominator, with the author's corrections held as proposals | The author's release of the ledger, 23 November |
| Charge the one review layout after verifying the counter | The author's release, "Yes, one layout" |
| Gate, or list as closed history with a reason, every launcher created since `085767774` | The suite |

Rules for this phase:

- One commit per item, each with its tests run.
- A carrier changes only when an input now carries the ruling and a test proves it. Changing a carrier to pass the gate is the failure this system exists to prevent.
- No mass acceptance. Each acceptance in an `OBLIGATIONS.json` names one row, a reason specific to that job and an authority.
- When the author rules during this work, write the row in the same turn and read it back.
- No terrain attempt, layout, acquisition, source admission or registered-number change.

## Phase C. Plan

Deliver these in the audit folder. Build nothing from them in the same round.

1. **The LP carry-over list.** One line for each uncarried current LP row (80 at the handoff): the ruling, the place, the production step that will carry it, the input it enters through, the fixture that proves it, and the ruling test that checks the output. Rows that cannot be placed go into one batched question for the author, each with context and, where it is about a place, a plate request.
2. **The ruling tests.** The list of measurable LP rulings, the test for each, and the order in which they are written. The handoff names seven to start with.
3. **The route to the LP plate.** Take the route table of the 23 November audit, section 7, with the handoff's amendments, and correct it from your own findings. For each dependency: usable now, still to build, still to prove, the smallest discriminating test, pass and stop conditions, the authority or resource it needs, and **the registry rows it must carry**. Order banks and operators by ledger area. Name one immediate action and the next two.
4. **The route from LP to world terrain.** Locators and base verification per sheet, the ledger per sheet, the remaining families, seams, the polar sheet, the world ocean, storage against headroom, the feedback cycle.
5. **Questions for the author**, batched once. Run the lookup on each first. Do not ask what has been ruled. Start from section 7 of the handoff.
6. **Stop conditions for the plan itself.** State what result would show the district-carver route is not converging, and what you would bring to the author then.

## Standing amendments to recurring audit prompt v5

These apply to every later audit until a version 6 is written.

1. **Add the registry test.** Every audit runs A2: real regions of the window's work against the registry, and the governing documents against the registry. The result is a required table in the report.
2. **Drop the cap for rulings.** The seven-day window limits the work reviewed. It never limits which rulings are tested.
3. **Reopen inherited dispositions.** Any finding carried as closed, superseded or out of scope is rechecked against the registry once. A disposition that rests on "outside the active frame" is reopened.
4. **Audit the declarations.** For every `OBLIGATIONS.json` in the window: was the declared region the region worked, was each "no world region" true, was each acceptance specific and authorised. List every acceptance.
5. **Audit the registry's movement.** Rows added, carriers changed, rows superseded. Each carrier change needs its evidence and its test. Each new author statement in the window needs its row.
6. **Check the two habits at their moments.** Was a carry-over list produced at any change of method or assistant in the window. Was any question put to the author that the registry already answered.
7. **The auditor did not do the work**, or says plainly which parts it did.
8. **The report separates four things as before** (implemented, tested, scientifically validated, author-accepted) **and adds a fifth: ruled and carried.** A result can pass every test and contradict the author. Say so in the verdict when it does.

## Limits

Read-only in Phase A. No terrain attempt, layout, acquisition, gate weakening, source admission, registered-number change, merge or push without the author's word. Standing short-test authority covers the suite and the checks. If a decisive check needs a release, give its exact scope and say which conclusion depends on it. No em dashes.
