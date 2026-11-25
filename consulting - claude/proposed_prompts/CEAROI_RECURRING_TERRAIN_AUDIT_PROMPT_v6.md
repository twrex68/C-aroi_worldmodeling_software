# Cëaroi recurring terrain progress audit, version 6

Written 24 November 2026 after the guardrail integration audit. Use on request; this creates no schedule. It supersedes the operational direction of [v5](CEAROI_RECURRING_TERRAIN_AUDIT_PROMPT_v5.md), which stays unchanged as history. Sections of v5 not named here are carried over word for word: "Audit the execution path and root cause", the requirements table, and the annexes inherited from v3. Changed: purpose, reading list, the window rule, the treatment of inherited findings, two new required parts (the registry test and the guardrail test), the rabbit-hole list and the report sections. Live author instructions and `AGENTS.md` override this prompt. Proposed by the advisory session; not authority until the author adopts it.

## Purpose

Determine whether the work advances the full detailed terrain build the author asked for, and whether it does so **inside what the author has ruled**. A result can pass every software test and every morphology range and still contradict the author. Earlier audit prompts tested the work against the README. They did not test the README, the handoffs or the work against the rulings, and for seven weeks the author's lake levels, falls, fjord districts and range fronts were absent from the plan without any audit noticing.

Distinguish six things: implemented, tested, scientifically validated, author-accepted, published with an attestation, and **ruled and carried**.

## Who audits

A session that did not do the work. If part of the work under audit is the auditor's own, the report says which part, and every check on that part is one a stranger can repeat from the files.

## Read

`AGENTS.md`; the current handoff named in `README.md`; the [coding master prompt of 24 November](CEAROI_CODING_MASTER_PROMPT_2026-11-24.md); `ChatGPT/world_model/obligations/README.md` and `records/WHY_RULINGS_ARE_NOT_FOLLOWED.md`; the [terrain build series](terrain_build_series_20261124/00_README.md) for the stage under audit; the last completed audit and its errata; the decision log; exact manifests, approvals and receipts. Treat every dated status paragraph and every summary written by an assistant, including registry readings, as a claim to test. The author's quoted words are authority.

## Window

The window for **work** opens at the last completed audit cutoff, capped at seven days, as in v5. The window for **rulings** has no cap: every current registry row is in scope at every audit. Record the cutoff in UTC and America/Denver, branch, full HEAD, published against local state, README hash, working-tree changes and concurrent work.

## Inherited findings

Keep stable TA identifiers. A finding carried as closed, superseded or out of scope is rechecked against the registry once. **A disposition that rests on "outside the active frame" or "does not gate this unit" is reopened**: that is a statement about one region and closes nothing. Never close a finding by scope.

## Part A. The registry test (required)

1. **Work against rulings.** For every round in the window and every real attempt, derive the region actually worked from its inputs and outputs, not from its report or its declaration. Run `check_region.py` on it. Table: round, region, rulings that applied, carried, accepted, contradicted, and whether the round's record named them.
2. **Outputs against rulings.** Run the ruling-test runner on every saved real unit in the window. Report every fail and every row with a measurable statement and no test.
3. **Documents against rulings.** README, the current handoff, the architecture and build plan, the coding prompt, the manifest and the binding table: every current row they do not carry, and every statement in them that a row or an author answer contradicts.
4. **Declarations.** For every `OBLIGATIONS.json` in the window: was the declared region the region worked; was each "no world region" true (read the worker; check the gate record's warnings); does each worker on real cells call `require_inside`. List every acceptance with its reason and authority and say whether it was specific, needed and authorised.
5. **Registry movement.** Rows added, carriers changed, rows superseded or closed. Each carrier change needs an input that carries the ruling and a passing ruling test. Each author statement in the window needs its row, with the words exact. A specific ruling marked superseded by a general one is a finding.
6. **The moments rulings are lost.** Was a carry-over list produced at each change of method, operator, control surface or assistant. Was any question put to the author that the registry or the decision queue already answered.

## Part B. The guardrail test (required at S0, then when the guardrails change)

- Sample at least 40 current rows at random with a recorded seed against their source files: decision, values, quote character for character, standing. Report the error rate with its denominator.
- Read at least six source files not sampled before and list geography decisions with no row. Report the miss rate.
- Try to get past the gate: a declared region smaller than the work, a false "no world region", a vague acceptance, a launcher under another name or outside the evidence folder, a job started without the launcher. Report what gets through and the smallest fix.
- Confirm `AGENTS.md` still carries or points to every standing instruction of the author's.

## Part C. Progress (as v5, with these changes)

Apply v5's execution-path, root-cause, scaling and convergence sections. Add to the list of things to flag:

- an operator applied to a face without its ruled role;
- a shape fitted and scored on the same station, window or survey, or fitted once and called a form with no held-out check;
- reconstruction of one surveyed cell with no transferable parameter;
- heights of the old surface held as exact controls without a row that gives them;
- drainage scored against the old surface's low points or terminals;
- any depth of the old sea floor entering a fresh-bed consumer;
- a round with no production consumer, or a result that exists only in an evidence script;
- a real attempt spent on a defect a fixture or plane could show;
- the two-failed-fixes rule kept inside each round and lost across rounds;
- an "independent" readback by the same writer on shared inputs;
- a suite count taken from a wrong invocation.

**Scorecard.** Three rows as in the 23 November brief (terrain production code goals; integrated LP terrain; world terrain), each with a weighted breakdown, a range and a confidence, and a fourth figure beside them: **current rulings carried and tested, as a count and a share, per sheet**. Report generated, independently verified and author-accepted area separately. These are planning judgments, never success percentages.

## Report

`REPORT.md` in a fresh dated folder under `ChatGPT/`, never overwriting a completed report:

1. **Verdict and the one thing the author should know.** One of v5's verdicts, and, where it applies, the added line: RESULTS CONTRADICT RULINGS.
2. **Scorecard and rulings carried.**
3. **Registry test** (Part A tables).
4. **Guardrail test** (Part B), when run.
5. **Window ledger** and requirements matrix, as v5.
6. **Ranked findings and causal analysis**, stable TA identifiers.
7. **Source, consumer and reference delta**, as v5.
8. **Resource reconciliation**, as v5.
9. **Bounded correction plan**: one immediate action, the next two, what to stop, and decisions only the author can make. Each question for the author has been looked up first.
10. **Carry-forward, direction and the limits of this audit.**

Mark every statement fresh, inspected, inferred or unavailable. Give exact paths, revisions, fields, counts and denominators.

## Limits

Read-only unless the author scopes otherwise. No terrain attempt, layout, acquisition, gate weakening, carrier change, source admission, registered-number change, merge or push. Numerical checks are bounded, run under the existing owner and are accounted. If a decisive check needs a release, give its exact scope and the conclusion that depends on it. No em dashes.
