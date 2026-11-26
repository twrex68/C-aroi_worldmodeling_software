# S0. Integrate and harden the guardrails

**Goal.** The registry, the gate and the short `AGENTS.md` are part of the main line, cannot be gone around by accident, and every live pointer agrees with the author's answers of 23 and 24 November.

**Read.** The 24 November handoff, `ChatGPT/terrain_progress_audit_20261124/REPORT.md`, `ChatGPT/world_model/obligations/README.md`.

## Work

1. **Check the audit's guardrail changes.** The audit rewrote `obligations_gate.py` (version 2), added `declared.py`, extended the closed launcher list to 99 and added 14 registry rows. Review the diff, run the two obligations test modules and the full suite in an owned worker, and run `check_on_lp_rasters.py`.
2. **Publish.** With the author's word: committed-revision attestation (the ri16 pattern), then merge pull request 104.
3. **Make the gate unskippable.** Today a job started without the launcher is not gated. Produce `owned_process_v4` from its maker: when `--report` lies under `ChatGPT/world_model/evidence/` and the round is not in the closed list, require `<report>.obligations.json` with `allowed: true` and refuse otherwise. Null path bit exact for every other caller. Move the template to v4. Add the test.
4. **Make false declarations visible.** Add a suite test that, for every round after the gate, reads each worker script named in `CONTROL.json` and fails when a script that names world data belongs to a round declaring no world region, or does not call `require_inside`.
5. **Record the decisions.** Enter the 23 and 24 November author answers in the decision log as the next D numbers, quoting the author. Add the status note at the top of `AGENTS_LOG.md`.
6. **Correct the live pointers.** README status and "shortest viable path"; the LP architecture gets the amendments in `ChatGPT/world_model/LP_BUILD_PLAN_UPDATE_2026-11-24.md`; annotate, without rewriting, each record that carries a superseded premise (LP-E008 "west-dipping", sanctioned sinks as controls, parent heights as fixed controls, v7 depths as shelf controls).
7. **Bring the instance ledger into the repository** as the planning denominator, with the author's corrections held as proposals.
8. **Charge the one review layout** after verifying the counter against the ledger.
9. **Gate or list every launcher created since `085767774`.**

## Pass

- Suite green in an owned worker at the merged revision, with an attestation file.
- A job launched directly with the supervisor into a new evidence round is refused.
- `git grep` finds no live document that tells a session to hold parent heights as exact controls or to treat LP-E008's east face as a front.

## Stop

- The supervisor change alters any existing caller's bytes: stop, keep v3, report.
- The author has not given the word on the merge: do items 1 and 3 to 9 on the branch and wait.

## Not in this stage

No terrain, no layout, no acquisition, no registry carrier change.
