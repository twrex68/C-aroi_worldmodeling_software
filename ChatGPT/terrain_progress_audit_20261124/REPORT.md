# Guardrail integration audit, 24 November 2026

Instrument: `consulting - claude/proposed_prompts/CEAROI_GUARDRAIL_INTEGRATION_AUDIT_PROMPT_2026-11-24.md`, run by the advisory session at the author's request ("run full prescribed audit here first, document findings and updates to build plan and architecture, updates to guardrails and agents file, and updated prompt series").

**Who audited what.** The prompt was written for a session that had not done the work. This session wrote the registry, the gate, the short `AGENTS.md` and the 23 November audit. To keep the tests of that work honest, four checks were given to fresh sessions on a different model with no knowledge of this conversation: the row sample, the search for missing rows, the comparison of old and new `AGENTS.md`, and the rounds against the registry. Their result files are in `checks/`. Section 5, the reassessment of the 23 November audit, is self-review and is marked as such. An audit by a session that did none of this work is still owed.

Evidence grades: **[fresh]** a check run in this audit; **[independent]** a fresh check by a separate session; **[inspected]** an existing result opened and read; **[inferred]**; **[unavailable]**.

Cutoff: 2026-11-25 06:31 UTC (24 November 23:31 America/Denver). Main checkout: branch `claude/network-first-constructor-20261115`, HEAD `08576777469243e0e4e563038ca2fe545c1363ca`, unchanged since the 23 November audit, so no terrain work entered the window. Audited branch: `claude/obligations-registry-20261124`, HEAD `5e6af48dc` before this audit's changes; pull request 104 open, not merged. README hash prefix `726c2c89650d06b9` at the start.

## 1. Verdict, and the one thing to know

**Verdict: MEASURABLE ENGINEERING PROGRESS, TERRAIN UNPROVEN. RESULTS CONTRADICT RULINGS** for the mountain side of attempts 24 to 26 and for every unit built on the old lake levels.

**The one thing to know.** The guardrails work as built and they were not yet safe to rely on. The gate could be passed with an empty box, a box off the sheet, or the sheet's name in capitals; and about one geography ruling in five in the files checked had no row, including the three sheet-wide rules that matter most for mountains (closed basins get outlets, floors inside mountains sit high, and the island contract). Both are repaired as far as this audit could reach: the gate is rewritten and tested, and fourteen rows are added. About 140 ruling files have not had the missing-row check. Until they have, an empty lookup does not mean the author was silent.

## 2. Scorecard

Planning judgments, not success percentages. Self-review of the 23 November figures in the light of the author's answers.

| Estimate | 23 Nov | Now | Range | Why it moved |
|---|---:|---:|---:|---|
| Terrain production code goals | 27% | 25% | 18 to 33% | The front operator was applied to the wrong role and has no valid real run; no hinterland, lake-country or skeleton code exists. Against that, the registry, gate and lookup are real capability |
| Integrated LP terrain | 9% | 8% | 5 to 12% | 81 LP rulings need carrying, work the earlier estimate did not count. The base is geography only, so no saved height counts toward the plate |
| World terrain | 5% | 4% | 3 to 7% | 142 rows on other sheets unverified; on LP only 13 of the rows expected in the base were there |

**Rulings carried and tested** (the figure audit prompt v6 adds):

| Sheet | Current rows | Verified in the base | Standing rules | Carried by no input | Tested on generated terrain |
|---|---:|---:|---:|---:|---:|
| Lishan and Palantine | 106 | 13 (6 whole, 7 in part) | 12 | 81 | 0 |
| All other sheets | 174 | 0 | 1 | 29 known; 142 expected in the base and unverified | 0 |

Generated real 50 m area is unchanged at about 0.04% of LP land. Author-accepted area: 0.

## 3. Guardrail test

| Check | Result | Grade |
|---|---|---|
| Obligations test modules | 38 tests pass after this audit's changes (33 before) | fresh |
| Full suite | 537 tests pass, zero skips, 156 s, on the tree before the registry patch (`checks/suite_r2.json`). The final run on the changed tree also passes with 537 tests in 190 s (`checks/suite_r3.json`). Run directly, not under the owned supervisor; not an attestation | fresh |
| Suite, first run | Reported 421 tests with 17 load errors and 1 failure. Cause: the audit's own invocation left `v3_new_world/modeling/scripts` off the path. Not a result. The runner does not set its own path, so a wrong call looks like a broken suite | fresh |
| Real-raster checks | 13 pass, 118 s, on the gate as it was. After the gate rewrite four of them failed because they used the old declaration form; they were updated and those four plus one neighbour pass. The full 13 were not rerun after that edit | fresh |
| Row sample, 40 rows, seed 20261124, 26 on LP | 31 faithful, 9 with small faults, 0 wrong. Every cited file and line exists and holds the decision. Five of the nine are quotations that are not character exact; one row holds a quotation that supports a different clause; one row's wording is overtaken by a later addendum in the same file | independent |
| Missing rows, six ruling files and the decision log from D-35 | 84 geography decisions: 60 covered, 7 in part, 16 missing, 1 borderline. Miss rate 19%, or 27% counting partial rows | independent |
| Supersessions | All 16 are a specific ruling replaced by a later specific ruling on the same feature. One (`OBL-R77-1`) is marked as the extractor's reading | fresh |
| Locators, all 96 located LP rows | Geometry computed for each (`checks/LOCATORS_LP.json`). No locator falls outside its named place. Two weaknesses: basin-routing rows cover basin floors (7,805 and 35,070 cells), not the routes; six rows about one fjord sub-district use the whole district mask (8.36 million cells) and over-refuse | fresh |
| Carriers | The 13 verified rows re-verify on the rasters. Three rows name a file by a short path that does not resolve as written (`rf1/range_types_ruled_20260925_v4/...`). Whether any current producer loads a staged file was not re-searched in this audit | fresh, partly unavailable |
| Gate attacks, 16 cases | Before: 12 got through or crashed. After the rewrite: 15 refused; 1 remains (a one-cell declared region for a large job) | fresh |
| Launcher scan | The suite test looked only for `run_job.ps1`. Six launchers under other names start the supervisor and were invisible to it. The closed list is now 99 and the test scans every shell launcher | fresh |
| `AGENTS_LOG.md` equals the old `AGENTS.md` | Yes, byte for byte, 288,675 bytes (checked at the commit) | inspected |
| Standing instructions, old file against new | 24 found: 12 carried, 5 pointed to, 4 superseded inside the old file, 3 dropped (no installs without asking; provenance on every export; drawn channels give direction only). Restored in this audit | independent |

**What still gets past the gate**, in order of weight:

1. **A job started without the launcher.** Anything that calls the supervisor or Python directly is not gated. Smallest fix: the supervisor refuses when its report lies in a new evidence round and no allowed gate record exists (stage S0, item 3). Not done here because it changes a pinned supervisor.
2. **A false "no world region".** Now needs a kind and a real reason, and the gate records a warning when the worker script names world data. It is still a statement, not a proof.
3. **A declared region smaller than the work.** `declared.require_inside` lets a worker prove its window, and stops it when outside. Nothing yet forces a worker to call it (stage S0, item 4).
4. **Rows without a locator** (ten on LP) are never tested. The gate record now names them as a warning.

## 4. The work against the registry

Regions were derived by a separate session from each round's own configuration files, scripts and saved-array origins, not from its report, and each was run through `check_region.py` (`checks/ROUNDS_VS_REGISTRY.json`, one `region_<round>.txt` per round). All 39 rounds resolved. **[independent]**, with one correction by this audit, noted below.

| Region worked | Rounds | Native box (y0, x0, y1, x1) | Rulings that applied | Not carried | Named in the rounds' reports |
|---|---|---|---:|---|---|
| LP-E008 and LP-E024 pilot window | fq21, rc21, jp21, ja21, jn21 (attempts 24 to 26); fc21 on its western half | 4048, 3734, 4113, 3764 | 11 | `OBL-R89-1` (fronts of LP-R04 and LP-R05 face west), `OBL-R43-1` (the boundary is a closing ocean with a suture) | None |
| D02 stations on that contact | sq21 | 4053, 3734, 4107, 3744 | 11 | The same two | None |
| Station 5064 | tv21, cv21, cw21, sb21, br21, rd21 | 4102, 3741, 4106, 3744 | 10 | `OBL-R43-1` | None |
| Plain sliver east of the contact | pr21 | 4080, 3753, 4096, 3764 | 7 | None | None |
| Manufactured join seeded from two real reservoirs | mj21 | 4056, 3743, 4109, 3759 | 10 | `OBL-R43-1` | None |
| Corprey shore crossing | sh21, nj21, ks21, se21, ac21, sc21, sl22, cj22, ff22, si22, sw22, we22, bs22, ax22 | from 6420, 5742, 6785, 6085 down to a 7 by 7 cell tile at 6611, 5908 | 7 | None | One cites R117 in general |
| D01 and D15 coastal contact | mp22, cb23 | 670, 2688, 684, 2781 | 17 | 8: the fjord district and its upland (`OBL-R94-1`, `R103-1`, `R121-6`, `R122-1`, `R125-1`, `R135-2`, `R137-2`, `R142-1-2`) | None of the eight. cb23 cites R13 and R117-3; mp22 cites R42 |
| The two R13 fjord mouths | mb22, fm22 | 331, 6356, 1010, 6679 | 21 | 12: the eight above plus `OBL-R13-1`, `R116-4`, `R117-6`, `R135-3` | Each cites four of the twelve |
| Shelf beyond the mouths | rs22 | 278, 6349, 766, 7234 | 21 | The same 12 | One of the twelve |
| Island outlets toward Minith | mp22 | 5721, 2292, 7258, 5909 (an enclosing box, medium confidence) | 14 | 4: `OBL-R100-2-LP-4`, `R101-1-LP-4`, `R101-3a`, `R127-1-Palantine` | None |
| Inland frame, attempts 22 and 23 | ri16, rl17 | 3379, 5378, 3473, 5460 (recomputed, approximate) | 7 sheet-wide rules | None | None |
| No world region | ds21 (analytical planes), bh21 and hs22 (Earth survey data only) | | | | |

**Correction.** The independent session placed the inland frame at 1841, 4255 to 6021, 7095 by subtracting 50 m cell offsets from native pixel coordinates, which made the box about forty times too large and reported 23 uncarried rulings. This audit had also told it that a native pixel is about 1.36 km; it is about 2.24 km north to south. Recomputed from the same anchor (native 3414.5, 5411.5; frame position 1573, 1156; frame 4,179 by 2,839 cells), the frame is about 94 by 82 native pixels and overlaps no located ruling beyond the sheet-wide rules. The pilot window, which the same session derived, agrees with its cell count at 2.24 km per pixel and with the box this session used on 23 November. The Minith throat itself inverts to a row just beyond the bottom of the LP sheet: it lies on the Arisca-Ulthwain sheet, which has no locators.

**What this shows.**

1. **No round in the window named a ruling it broke.** 19 of the 36 rounds on real ground worked where at least one ruling was not carried. Their reports cite rulings at all in six cases, and never the ones that applied to the land.
2. **Attempts 24 to 26 and the six station rounds stand on `OBL-R89-1`.** The front form was built on the east face of LP-E008. Confirmed by the author as hinterland on 23 November. The drainage mechanics, pit repair, dispatch and restart results do not depend on the role and stand. The front morphology and the station 5064 fit do not.
3. **`OBL-R43-1` was on file and unused**: the Lishan and Palantine boundary as a closing ocean with a suture and underthrusting. It governs how the collision range is structured at exactly this contact.
4. **The coastal and marine rounds worked inside the author's fjord district without it.** The D01 and D15 contact and both R13 mouths lie in the outlined district whose land is the R94 upland. Those rounds graded a coast and measured shelves on the old surface there. The two mouths were treated with their sill and stage (R13, R116-4, R117-6 were cited in part), which is why some of that work is reusable as a check of function.
5. **The Corprey rounds and attempts 22 and 23 contradict no located ruling.** Their problems are the ones the 23 November audit found: no transferable result at Corprey, and a level plain built to rolling-plain targets inland.
6. **Sheet-wide rules now appear in every lookup**, including the island contract on an inland plain. That is noise and should be narrowed by class in stage S1.

**Governing documents against the registry.** Fresh search of the README, the 20 November architecture, the 16 November coding prompt, the 20 November handoff and `district_carver.py` for the identifiers of the 81 uncarried LP rows' source rulings: the architecture cites R13 and R117 (for the two fjord mouths and the sea floor) and nothing else from that list; the others cite none. The architecture's "west-dipping LP-E008 front" and "43 sanctioned sinks" are now annotated at its head and amended in the plan update. Manifest v6 names one physical control. **[fresh for the architecture and plan; inspected for the rest, from the 23 November erratum 2]**

## 5. The 23 November audit, reassessed (self-review)

| Finding | Standing now |
|---|---|
| Verdict | Stands, with "results contradict rulings" added |
| TA-042 attempts used as fixtures | Stands. Now a stop rule in the coding prompt |
| TA-043 one-section D02 fit | Stands and is stronger: wrong role (erratum 3). The held-out test it recommended is withdrawn |
| TA-044 Corprey residual chase | Stands. Stopped |
| TA-045 old sea floor measured as controls | Stands |
| TA-046, TA-048 coarse terminals and sinks | Closed by the author: pilot only |
| TA-047 attestation gap | Open. 43 commits are now published, none attested |
| TA-049 authored controls with no carrier | Addressed in mechanism by the registry and gate; open in substance until the 81 LP rows are carried |
| TA-050 LP-E008 direction | Confirmed by the author. Records still to be annotated |
| Immediate action (instance ledger) | Done on 23 November; still outside the repository |
| Its recommendation to move the join into the production route by a bit-exact replay of attempt 26 | Amended: prove the route on the two crops; do not make the wrong-role unit a production case |

**What that audit missed, found here:** it listed ADQ-137 and ADQ-138 as open since 29 September and put them to the author. Both were answered on 2 October in R121. The author gave different answers on 23 November. That is the failure this whole exercise is about, committed by the auditing session while describing it (TA-053).

## 6. Findings

| ID | Finding | Evidence | State |
|---|---|---|---|
| TA-051, NEW | The registry is incomplete, mostly for sheet-wide rules and individual basin routes. 16 of 84 decisions checked had no row. Missing until now: R117-9 (outlets for closed basins), R121-2 (floors inside mountains, 1,000 to 1,500 m and 2,500 to 3,500 m), R100-3 (island contract), R100-4 (passes), R121-1 (which sheets have fjord districts), R139-1 item 1 (schematic accepted), R25-4 (channels) | `checks/MISSING_ROWS_RESULT.json` | 14 rows added. About 140 files unchecked. Stage S1 |
| TA-052, NEW | The gate accepted malformed and evasive declarations | `checks/GATE_ATTACKS_BEFORE.json`, `_AFTER.json` | Rewritten as version 2 with tests. Two structural holes remain (section 3) |
| TA-053, NEW | Two questions were put to the author as open that had been answered seven weeks earlier, and the answers differ: range fronts (2 October: foothill apron; 23 November: by mountain type) and small plateaus (2 October: core guard at 40% of width; 23 November: let them dissect) | R121-2, R121-3; `records/AUTHOR_ANSWERS_2026-11-23.md` | Both pairs are rows marked unclear. For the author. Rule 5 added to `AGENTS.md` |
| TA-054, NEW | The short `AGENTS.md` dropped three standing instructions | `checks/AGENTS_COMPARISON_RESULT.json` | Restored |
| TA-055, NEW | Quotations in rows were not all character exact (5 of 40), against the registry's own claim | `checks/SAMPLE_40_RESULT.json` | Four corrected by copying from source by script. Whole-registry quote check is stage S1, item 8 |
| TA-056, NEW | Locators for routing rulings cover basins, not routes; some fjord rows are located too broadly | `checks/LOCATORS_LP.json` | Stage S1, items 4 and 5 |
| TA-057, NEW | The launcher test saw only one file name | 6 launchers under other names | Fixed |
| TA-058, NEW | A wrong suite invocation reports a plausible count (421) with errors | `checks/suite_r1.json` | Noted in `AGENTS.md` and the coding prompt. A runner that sets its own path is the real fix |
| TA-059, NEW | The seven R127 continent rows name examples and drop individual routes. On Palantine seven routes were absent from the row's text | Independent check | Palantine's row now lists all nine routes with the exact quotation. Other continents: stage S1, item 3 |
| TA-060, NEW | The core-dominance rule of 28 October was stated during the rejected rebuild and was not among the four rules shown to the author as kept | R151 | Row marked unclear. For the author |
| TA-049 | See section 5 | | Open in substance |
| TA-047 | See section 5 | | Open |
| TA-036, TA-003 | Banks and bindings | Zero of eleven banks; one of 105 instances | Open, top blocker for terrain. Unchanged in the window |

## 7. What this audit changed

All on branch `claude/obligations-registry-20261124`, uncommitted at the time of writing.

| Change | Files |
|---|---|
| Gate version 2: validated regions, normalised sheet names, real reasons and authorities, unknown and unneeded acceptances refused, kind required for "no world region", warnings, registry hash in the record, record path passed to the job | `obligations/obligations_gate.py`, `registry_lib.py` |
| Worker helper to prove the window worked | `obligations/declared.py` |
| Tests: 5 new, 38 in the two modules | `tests/test_obligations_gate.py` |
| Closed launcher list, 93 to 99 | `obligations/ROUNDS_BEFORE_GATE.json` |
| Registry: 14 rows added (11 current, 3 unclear and put to the author), 6 rows corrected; 328 rows, 280 current | `obligations/REGISTRY.json`, `REGISTRY.csv` |
| `AGENTS.md`: gate rules, the worker rule, "an empty lookup is not silence", search before asking, exact quotes, the three restored instructions, the suite invocation | `AGENTS.md` |
| Registry README: version 2 rules and the measured limits | `obligations/README.md` |
| Plan and architecture | `world_model/LP_BUILD_PLAN_UPDATE_2026-11-24.md`; a dated note at the top of the 20 November architecture |
| Carry-over list for LP, 81 rows by stage | `CARRY_OVER_LP.md`, `CARRY_OVER_LP.json` in this folder |
| Prompts | Coding master prompt of 24 November; audit prompt v6; ten stage prompts in `terrain_build_series_20261124/` |
| Pointers | `README.md` start paragraph; addendum at the top of the 24 November handoff |

Not changed: no carrier of any existing row, no registered range, no terrain, no production carver, no supervisor, no shared ledger, no decision log.

## 8. Plan

The route, the stage table with the rows each stage carries, what survives from November, the route to the world, and the signs that the route is not converging are in `ChatGPT/world_model/LP_BUILD_PLAN_UPDATE_2026-11-24.md`. The carry-over list is `CARRY_OVER_LP.md`. The prompts are the series named above.

**Immediate action.** Stage S0: a session other than this one reviews this audit's changes to the gate and the registry, runs the suite in an owned worker, and, on the author's word, writes the attestation and merges.

**Next two.** S1 on LP together with S2; then S3 and its one confirmation plate.

**Stop.** Station 5064 fitting; Corprey bin corrections; any tuning toward coarse terminals; any real attempt before S2 and S4 are in place.

## 9. For the author

Each was looked up before being listed.

1. **Range fronts.** On 2 October you answered "ADQ 137 a", a foothill apron where a range meets the plain. On 23 November, asked again as if open, you chose fronts by mountain type: collision, Andean and alpine sharp; eroded, upland and volcanic graded. Do sharp fronts still get a modest apron, or does the later answer replace it?
2. **Small plateaus.** On 2 October: "ADQ138 a", a guard so the seam ramp takes at most about 40% of a plateau's width. On 23 November: let them dissect. Which holds?
3. **The 28 October rule "Keep original cores dominant".** Does it stay, as the height tolerance does, or did it go with the rebuild?
4. Still open from before: LP-ISL-097's group; basins P1 and P4; the wording of LP-8; LP-E021 as enclosed mountain plain or open tableland; the extent of the lake country.
5. Your word on merging pull request 104, and on adopting the plan update, the coding prompt, audit prompt v6 and the stage prompts.

## 10. Limits of this audit

- Self-audit in part, as stated at the top.
- The missing-row check covered 7 sources of about 150. The 19% miss rate is a sample from files chosen by the auditor, not a random draw.
- The independent sessions were asked to report what they verified; their own work was not audited beyond spot checks of five missing-row claims against the registry, all of which held.
- Not done: the suite under the owned supervisor; an attestation; a search of current producers for loaders of staged files; a recount of the instance ledger; any provider, licence or imagery check; any terrain, layout or acquisition.
- Resource use: no owned-worker time, no attempt, no layout, no acquisition. Direct runs: three suite runs and two raster runs, a few minutes each; four independent sessions on the smaller model.
