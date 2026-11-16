# Cëaroi recurring terrain progress audit, window 14 November 22:22 UTC to 15 November 06:45 UTC

Auditor: Claude, on the author's instruction "audit then diagnosis and continuation". Instrument: audit prompt v4. Read-only for the project except this folder and the advisory evidence folder `ChatGPT/world_model/evidence/bs14/` (the diagnosis that followed, reported in [the diagnosis record](../../consulting%20-%20claude/2026-11-15_er14_bound_source_diagnosis.md)). No production edit, terrain attempt, layout, acquisition, install, commit, push or ledger write was made.

## 1. Verdict and next decision

**Verdict: MEASURABLE ENGINEERING PROGRESS, TERRAIN UNPROVEN, with a convergence warning.** The window isolated the real-frame failure onto a frozen 177,317-cell fixture, added a morphology hold to the producer route, and proved several specific defects. No generated field in the window passes the unchanged morphology ranges together with the original error gates. The last four rounds (hg14, sf14, jt14, er14) ended in refusals or rejected pairs.

**Did the top blocker move?** It was located, not removed. The 14 November audit's TA-031 (the generator follows the baseline) is now explained on the fixture: the request asks for valleys below the level that can drain over the fixed collar, and the fit raises them onto a near-flat minimum-grade ramp. The work record of sl14 said this at 18:17 MST ("A better route alone cannot preserve heights below every admissible drainage path"). The four rounds after it still searched for a better route under error gates that measure distance to that undrainable request.

**New top finding (TA-038):** the original final-error gate and the morphology ranges conflict on this fixture, for every shared fixed-incision tree. Measured after this audit by the bs14 diagnosis: 99.4 percent of the selected tree's final lower bound is forced by one fixed collar cell; the error-ideal field fails three of four ranges; the final reference itself is outside the Hurst range. Routing changes cannot resolve that. It needs a decision on the reference, then a request-side repair.

**Smallest next action:** an author decision on whether the fit-to-original-request error gates stay as acceptance gates or become reported comparators, followed by one request-datum test on the same fixture (section 7).

## 2. Window ledger

- **Predecessor:** [14 November audit](../terrain_progress_audit_20261114/REPORT.md), cutoff 2026-11-14 22:22:11 UTC (15:22:11 MST), HEAD `00c31001a` (PR #86).
- **This cutoff:** 2026-11-15 06:45:00 UTC (14 November 23:45:00 MST). HEAD `24fbb801d` (PR #99 merge), branch `codex/production-handoff-prompts-20261114`. Window length 8 h 23 min.
- **Commits:** 26 (13 PRs, #87 to #99). 570 files changed. Production-side code changes: `drainage_contracts.py` (+120), `district_carver.py` (+69), plains v146 and v147 (two more full 6,650-line copies), three new test modules and one extended.
- **Owner receipts in window** ([window_receipts.json](window_receipts.json), membership by result-file time, derived): 65 receipts, 938.3 owned seconds; 52 exited normally, 11 worker failures, 2 disk limits, all retained.
- **Tests:** two fresh full suites in the window (428 at mg14, 435 at pg14) and a third at cg14 (443, zero skips). Later rounds carry the 443 result under 10,956 source identities. I did not rerun the suite or recheck the identity set.

| PR | Round | Tag | Result as recorded | Class |
|---|---|---|---|---|
| #87 | drainage path diagnosis | ON-PATH | Selected forest excludes a feasible optimum on a 1,089-cell fixture | verified defect |
| #88 | af14 | ON-PATH | 96.7 percent of near-binding initial edges equal half the baseline fall; flat versus tilted control isolates the rule; not a repair | verified mechanism |
| #89 | mg14 | ON-PATH | Producer marks failed morphology as held; D11 consumer draft | gate added (TA-034) |
| #90 | pg14, v146 | ON-PATH | Request-guided paths; component improves; real banding not proved repaired | engineering |
| #91 | bf14 | ON-PATH | Real failure reproduced on the frozen fixture; v146 leaves it unchanged | fixture, negative |
| #92 | tc14 | ON-PATH | 127 conflicts traced to one error cap | diagnosis |
| #93 | cg14, v147 | ON-PATH | Initialization SSE down 22 percent; three final measures still fail | partial, negative on morphology |
| #94 | sl14 | ON-PATH | Stage losses traced to requested valleys below drainage floors | **key diagnosis** |
| #95 | hg14 | ON-PATH | Headroom guidance: three of four measures pass, relief just under; original errors violated; refused | closest result, rejected by error gates |
| #96 | sf14 | ON-PATH | Shared feasibility returns the old pair exactly | negative |
| #97 | jt14 | ON-PATH | Joint tree fails final SSE; bound above budget | negative |
| #98 | er14 | ON-PATH | Two proposals refused before fitting | negative |
| #99 | handoff and prompts | GENERAL | Documentation consolidation | no terrain change |

Everything in the window is on the path. Nothing was spent on sources, layouts or attempts. That is a real improvement over the prior window (35 percent of spend on source screening).

## 3. Requirements matrix (changed rows only; others stand as in the predecessor)

| Requirement | Previous | Now | Evidence | Status | Remaining condition |
|---|---|---|---|---|---|
| New terrain quality on the real frame | Fails slope, Hurst | Unchanged; no new real attempt | attempts 20/20 | FAIL, held | A fixture pass first |
| Failure reproduced on a fixed fixture | None | 177,317-cell fixture, exact replay of 22 fields | bf14, sl14 | PASS | none |
| Tests can detect wrong morphology | FAIL (TA-034) | Producer holds failed morphology; `test_generated_morphology.py` | mg14 | PARTIAL | Direction and straight-run measures are diagnostics, not gates |
| Root cause of flattening | Hypothesis (drop rule) | Drop rule verified as one cause (af14); request below drainage floor verified (sl14); sill source and gate conflict verified (bs14) | this audit's diagnosis | PASS as diagnosis | Repair |
| Earth influence consumed | PARTIAL (TA-032) | Not touched in window | no code change in consumers | PARTIAL | unchanged |
| Nine no-bank classes | FAIL | D11 consumer contract drafted, no bank qualified | mg14 | FAIL, in progress | unchanged |
| Production readiness | Not ready | Not ready; manifest v6 still 25 m | handoff | FAIL | unchanged |
| Allowance pacing | Micro-approvals (TA-027) | 600-second per-test policy; no small requests since | AGENTS 14 November | PASS | none |

## 4. Ranked findings and causal analysis

**TA-038 (new, top). Error gates and morphology ranges conflict on the frozen fixture.** Demonstrated, not hypothesized, for shared fixed-incision trees (numbers from `bs14`, independently read back):

- The final reference (`requested_carved_m`) is below the least level that any shared path can reach on 77,073 cells, 56.8 percent of the measured cells, by 5.25 m on average and up to 16.54 m.
- That floor comes from one place. Fixed collar cell row 490, column 326 (306.895 m, the lowest inner collar cell) sources 96 percent of the all-path final bound through chains of up to 714 edges.
- The all-path final bound is 3,571,137.97 m2 against a budget of 3,589,530.49 m2. The budget is 99.5 percent forced floor. Any field passing the final gate sits within 0.49 m RMS of the floor on those cells.
- The best field any shared tree could reach cell by cell, clip(reference, floor, upper), measures median slope 0.200 degrees, relief 14.71 m, Hurst 0.348: the same failure as every fitted result in the window.
- The final reference itself has Hurst 0.3601, outside 0.421 to 0.730. A perfect final fit would fail Hurst. The sl14 stage table already contains this value (0.360091); its consequence was not drawn. The final reference is the carve applied to the already flattened initialization, so it is not an independent "original request".
- Mechanism versus hypothesis: the floor, its source and the error-ideal metrics are measured. That no shared tree can pass both gates and morphology is a strong inference, not a proof (see the diagnosis record for the exact limit of the claim).

**TA-039 (new). The "all-path bound leaves headroom" statement is weaker than it reads.** The pointwise bound ignores order constraints inside a tree. On the exchanged jt14 tree the pointwise final bound is 3,581,959 (passes) while the exact single-stage minimum on the same tree is 3,812,113 (fails by 222,583). Passing the pointwise bound says little. er14's refusal logic is still sound (a failing pointwise bound does exclude a tree).

**TA-040 (new, process). Five consecutive rounds after the cause was written down.** sl14 named request compatibility; hg14 then tested the matching repair and got the only near-pass of the window (slope 1.45, p90 3.17, Hurst 0.46 inside; relief 18.52 against 18.78), and it was refused on the original errors. sf14, jt14 and er14 then searched tree space under those same gates. Under v4's convergence rule this is the point for a direction decision, which the handoff also says.

**TA-031. PROGRESSED.** Mechanism isolated on a fixture; half-baseline-fall rule verified as a contributor; path restriction proven avoidable. Real frame unchanged.

**TA-037. OPEN, one new instance of the same class in my own work:** the bs14 exchange job was estimated at 240 s and took 557.6 s, inside the 600 s ceiling by 42 s. Estimates for search loops should be measured on a slice first.

## 5. Source, consumer and reference delta

No source was acquired, qualified or newly consumed in the window. The D11 consumer contract is a draft. The living register was not read in this audit (no method or source change was proposed that needed it); the predecessor's note that it still states 25 m and 6 to 12 references (TA-024) stands uninspected. No-copy and variety status are unchanged.

## 6. Effectiveness and resource reconciliation

| Item | Value | Source |
|---|---|---|
| Window owned seconds | 938.3 s, 65 receipts (11 failures, 2 disk limits) | [window_receipts.json](window_receipts.json) |
| Largest groups | cg14 221.1 s, pg14 197.3 s, mg14 173.0 s (each includes a full suite) | same |
| Attempts, layouts | 20/20; 197 used against 157, historical 40 overrun; none used in window | ledger scalars, AGENTS |
| Ordinary non-test balance | 0.83 s (as recorded; not re-derived) | AGENTS, er14 record |
| This audit and diagnosis | 573.38 owned test seconds in four jobs under `owned_process_v3` (4.80, 557.57, 8.87, 2.14), 7,272,852 bytes in `evidence/bs14`, **not written to the shared ledger** | `bs14/*_owner.result.json` |

What the spend bought: about 290 s (bf14, sl14, af14, tc14) produced the fixture and the two diagnoses that matter. About 150 s (hg14, sf14, jt14, er14) produced one informative near-pass and three refusals. No global success percentage is claimed.

The integrator should charge the bs14 seconds and bytes once, under the standing short-test policy, when it next closes a round. I left the ledger alone because it has one writer.

## 7. Bounded correction plan

**One recommendation: decide the reference, then run one request-datum test on the frozen fixture.**

- **Decision needed from the author (not mine to take):** whether "error against the original request" stays an acceptance gate for this fixture, or becomes a reported comparator, with acceptance resting on exact controls, physical displacement and cut limits, complete drainage, and the unchanged morphology ranges. The handoff forbids relaxing original limits quietly, so this is put as an explicit choice.
- **Test if approved:** same fixture, seed, controls, limits and ranges. Build the request so that carved valley floors sit at or above the level that can drain to the witnessed sill (relief built upward from a drainable valley datum inside the existing 30.13 m and 60.26 m budgets), then run the existing v147 route once.
- **Pass:** all four final ranges inside, controls exact, complete drainage, physical limits kept, no final raises. **Fail on Hurst only:** the carve request is the next defect (TA-010, channel depth saturation), with the initial request at Hurst 0.611 and the carved request at 0.360 as the before and after.
- **Expected cost:** one fixture run and one readback, tens of seconds each under the 600 s policy; a full suite only if production code changes.
- **Stop condition:** if the conditioned request cannot stay inside the physical budgets while clearing the floor, report the amplitude conflict and stop; do not raise the budgets.

Deferred, unchanged: real attempts, layouts, class banks, marine, manifest binding, register refresh.

## 8. Carry-forward and final direction

| ID | Finding | Status |
|---|---|---|
| TA-005 | Version-copy growth | OPEN, two more full copies (v146, v147) |
| TA-010 | Channel-depth saturation | OPEN, now the leading candidate for the Hurst loss in the carve request; not re-inspected in code |
| TA-024 | Register stale | OPEN, not inspected |
| TA-027 | Micro-approvals | RESOLVED by the 600-second policy |
| TA-031 | Real frame follows baseline | PROGRESSED: mechanism isolated on the fixture |
| TA-032 | Earth influence limited to four scalars | OPEN, untouched |
| TA-033 | Contract and code disagree | OPEN, not inspected |
| TA-034 | No morphology test | PROGRESSED: producer hold and test module exist |
| TA-035 | LP constants in general code | OPEN, not inspected |
| TA-036 | Nine classes without consumer contract | PROGRESSED: D11 draft |
| TA-037 | Unrehearsed guards and estimates | OPEN |
| TA-038 | Error gates conflict with morphology on the fixture | **NEW, top** |
| TA-039 | Pointwise bound overstated as headroom | NEW |
| TA-040 | Variants continued after the cause was recorded | NEW |
| TA-003, TA-004, TA-006 to TA-009, TA-011, TA-013, TA-016, TA-017, TA-023, TA-029, TA-030 | as in the predecessor | unchanged, not inspected |

**Direction: PAUSE FOR SPECIFIC DECISION, then CHANGE APPROACH.** Stop tree and path search under the present error gates. The decision is the one in section 7.

**Limits of this audit.** I read the AGENTS entries, the er14, sl14 and jt14 records and code, the predecessor report, and the saved arrays of cg14, jt14 and er14. I did not read every work record in full, did not rerun the suite, did not verify the 10,956-identity carry, and did not inspect the real-frame arrays again. Receipt membership is by file time. Statements about rounds other than sl14, jt14 and er14 rest on the project's own records.
