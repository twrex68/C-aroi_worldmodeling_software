# Cëaroi recurring terrain progress, integrity and direction audit, 14 November 2026

Auditor: Claude (advisory role; read-only except this report folder). No terrain run, acquisition, install, commit, push or merge was made by this audit. One read-only code review was delegated to a single Opus-level agent; its findings are marked "code review" and were spot-checked against the saved arrays where possible.

## A. Executive progress verdict

**Verdict: MEASURABLE ENGINEERING PROGRESS, TERRAIN UNPROVEN.** For the first time since these audits began, the window produced real generated 50 m terrain on the actual LP-E024 inland frame, and the result is honest: it drains and preserves every control, and its morphology fails. That is a large step up from the prior audit's "no carver exists", but the saved surface is not yet believable terrain, so the verdict cannot be "terrain progress".

**What was accomplished (window: 49 h 48 min, 41 merged PRs, #46 to #86):**

- **The district carver now exists** (closing the prior top finding, TA-025, as a build): `district_carver.py`, `district_descriptors.py`, `reference_use.py`, `drainage_contracts.py`, plains v130 to v145, chain v64, drainage integrity v15 to v17, and nine new test modules. The suite grew from 321 to 421 tests, zero skips.
- **Thirteen terrain attempts** (7 to 20 of 20), ending in a retained full-frame candidate: 11,864,181 cells, 22 fields, all 292,993 fixed cells exact, zero sinks, zero unconnected cells, all 5,318 incoming and 4,436 outgoing boundary crossings exact, maximum cut 16.57 m, no final raises.
- **A sequence of honest negative results, each converted into a guard:** the first full-size run left 121,671 sinks; the cause (finite cut bounds making 95,576 sinks undrainable) was proven and a refusal contract added; a feasible interval construction was proven and integrated.
- **Manifest v6** with source-use qualification for eight A1 landscapes (12,322 km2, four continents, "relative landform comparison" only).
- **Eleven roster pages approved** for the nine no-bank classes (165 candidates), then per-source qualification of Canterbury, Guadix and Death Valley.
- **Hosted CI replaced by local attestations** (author policy, 13 November) after GitHub Actions minutes ran out.
- **The 50 GB retention audit was completed** (14 November 05:07 UTC), closing TA-028.

**What did not improve:** the saved terrain's organization. Median slope (1.02 degrees against 1.09 to 3.51) and Hurst exponent (0.371 against 0.421 to 0.730) are outside the reference ranges, and Hurst moved further out on the last attempt. The review plate shows a near-featureless ramp with long parallel diagonal drainage.

**Is the LP first proof closer?** Yes on plumbing, no on morphology. The route from qualified descriptors to a saved, drained, control-preserving 50 m array on the real frame now runs end to end. What comes out is the coarse control baseline with a thin texture on it.

**Single most consequential blocker (new TA-031):** on the real frame the generator reproduces the smooth coarse baseline instead of the terrain it requests. This audit measured it directly on the saved arrays (section D1): the initial drainage forest agrees cell for cell with the baseline's steepest descent on 62.4 percent of cells and with the requested surface on 12.2 percent. The code review identifies the mechanism candidate: the edge-drop rule `min(0.005 * length, 0.5 * baseline fall)` makes baseline-downhill edges nearly free, so the baseline chooses the paths.

**Second blocker (new TA-032):** Earth data reaches the generator as four scalars only, one of which is never used; slope is never targeted; drainage density, which the contract calls the one robust carver input, is not consumed; channel depth saturates to one constant. Low slope, low Hurst and missing hierarchy follow from the code, not from tuning.

**Recommended direction:** stop spending real terrain attempts. Run the prepared 60-second analytical path diagnosis, extended by the two measurements in section G, then repair the drop rule and the consumer gaps on fixtures before any further full-frame attempt. Pause nine-class source qualification until one consumer contract exists for a non-A1 class.

**Audit prompt version.** The user again pasted **v2**. The live instrument is **v3** (`consulting - claude/proposed_prompts/CEAROI_RECURRING_TERRAIN_AUDIT_PROMPT_v3.md`), and the 12 November district-carver correction supersedes v2's arrangement-plate milestone. This audit is judged against the live rulings: the immediate milestone is generated 50 m LP terrain from an example-informed carver (TA-029 remains open).

### Window and predecessor

- **Predecessor:** `ChatGPT/terrain_progress_audit_20261112/REPORT.md`, cutoff **2026-11-12 20:33:56 UTC (13:33:56 MST)**.
- **This cutoff:** **2026-11-14 22:22:11 UTC (15:22:11 MST)**. No daylight-saving transition inside the window.
- **Git at cutoff:** HEAD = `origin/main` = `00c31001a` (PR #86 merge). Branch `codex/inland-orphan-audit-20261114`. All PRs #46 to #86 are MERGED on GitHub (checked with `gh`).
- **README:** last changed in `f5b1fae1b`; sha256 prefix `166e19bd1b2b9d99`.
- **Hosted CI:** removed by author policy on 13 November. "Green CI" no longer exists as a signal; the local 421-test attestation is the hygiene gate.

## B. Window change ledger

Times are MST. Scope classes use the live (v3) reading.

### 12 November (after 13:34)

| Time | Scope | Activity | Evidence | Result |
|---|---|---|---|---|
| 14:04-15:44 | ON-PATH (A1 bank) | A1 context qualification; Uruguay recovered and confirmed as eighth landscape; manifest v5; source-use qualification, manifest v6 | PRs #46-#48 | 12,322.33 km2, four continents, USGS 54.95 percent. Use limited to relative comparison. **Verified evidence** |
| 16:06 | ON-PATH / GENERAL | Descriptor integration (Claude study repaired to v6 source-use rules) | PR #49 | Seven A1 cores with slope, 1 km relief, roughness. **Verified engineering** |
| 16:52-18:58 | ON-PATH / GENERAL | Opt-in carver component (plains v130, chain v64); manufactured 65,536-cell candidates; comb drainage held; cut-only connectivity repair (v134, v136, integrity v16/v17) | PRs #50-#52 | Attempts 8 to 14. Component drains; straight reaches remain. **Verified engineering on a manufactured component** |
| 19:16-22:13 | ON-PATH | Real-unit control registration; metric repair (v137-v140); receiving stencils; full-run plan | PRs #53-#57 | Controls separated from proxies; 1.08 to 4.42 GB measured working sets. **Verified engineering** |
| 22:42 | ON-PATH | **First full-size inland 50 m attempt** (attempt 15) | PR #58; `INLAND_50M_TEST_2026-11-12.md` | Saved; **121,671 sinks, 11.2 M cells unconnected**. Failure retained. **Terrain attempt, failed drainage** |
| 23:08 | OFF-PATH for the A1 test, ON-PATH for the full plate (author D3) | Nine-class runbooks; D1-D5 author decisions | PR #59 | Decisions recorded; 53 renders saved, 40 over the layout allowance |

### 13 November

| Time | Scope | Activity | Evidence | Result |
|---|---|---|---|---|
| 11:30 | OFF-PATH (authorized) | Eleven rosters approved (165 candidates); supervisor launch repair | PR #60 | No bank qualified |
| 11:57-22:33 | OFF-PATH (authorized) | Source qualification: Western Cascades, Flat Tops, Canterbury (five passes), Guadix (three), Death Valley (four) | PRs #61-#72 | **Zero newly qualified examples.** Canterbury fans: zero complete 1 km windows; Guadix deferred as primary; Death Valley: five context windows, 5.84 km2 |
| 15:07-15:28 | Process | GitHub Actions refused (billing); author replaces hosted CI with local attestations | PR #66 | Policy change |
| 22:59-23:52 | ON-PATH | Drainage failure diagnosed (finite-cut infeasibility, union-find agreement on all sinks); refusal contracts; feasible interval family proven on all 11.86 M control cells; v142 integration | PRs #73-#76 | **Verified engineering; root cause of the sink failure proven** |

### 14 November

| Time | Scope | Activity | Evidence | Result |
|---|---|---|---|---|
| 08:51-10:16 | ON-PATH | Bounded component (attempt 16): horizontal terraces, all witness edges on the manufactured baseline; v143 requested paths (attempt 17); author accepts the **component improvement** | PRs #77-#80 | East-west channel share 66 to 32 percent on the component. **Component only** |
| 10:37-12:08 | ON-PATH | Scoped integration v144; two test timeouts retained; 413 then 415 tests; attempt 18 refused at an unpropagated inner cap | PRs #81, #82 | One attempt lost to a missed guard |
| 12:35 | ON-PATH | **Attempt 19: full frame drains**, morphology held (median slope 0.65, three of four measures fail; initialization already flat) | PR #83 | **First drained real-frame terrain** |
| 13:08-14:42 | ON-PATH | v145 bounded L2 selector (421 tests); **attempt 20** stopped at publication by a logical-byte cap (planning error), payload intact; independent array audit | PRs #84-#86 | Median slope 1.02, relief inside range, Hurst worse; bands and diagonals remain |

### Window totals (derived from [window_receipts.json](window_receipts.json))

- **Owner receipts:** 365; **owned seconds:** 9,269.2.
- **Outcomes:** 311 exited normally; 48 worker failures, 4 time limits, 2 disk limits, all retained.
- **Spend by stream (folder-code grouping, heuristic):** carver, drainage and real-unit work about 4,850 s (52 percent); nine-class and retained-source qualification about 3,209 s (35 percent); Uruguay recovery and reference-use about 1,211 s (13 percent).
- **Repository:** 99 commits; 2,650 files changed; 16 full copies of the 6,000 to 6,650 line plains script (v130 to v145) account for about 102,000 of the code lines added.

## C. Requirements and implementation matrix

| Requirement (source) | Evidence | Changed in window | Status | Remaining acceptance condition |
|---|---|---|---|---|
| 50 m global land (README; 11 Nov) | Real 50 m candidate saved and read back on the inland frame | Yes | PARTIAL | Manifest v6 still declares `land_spacing_m: 25` and pins v62/v127 (TA-030) |
| 7-15 examples per district category | Enforced on the carver route by counting core-role sources (`district_carver.py:112`, code review) | Yes | PASS (count law) | Count is 7 only if the two Spanish examples with a shared parent count separately (TA-011) |
| Actual carver consumption of the bank (12 Nov) | Four scalars drawn from per-example ranges; `source_geometry_consumed=False` (code review, `district_carver.py:119-129`) | Yes | **PARTIAL, weak** | TA-032: slope not targeted, `slope_p90` unused, drainage density unused |
| Earth data influences shaping (levels 1-5) | Level 3 reached for relief amplitude and noise persistence only. Level 4 absent. Level 5 **fails**: saved output outside two of four ranges | Yes | FAIL at level 5 | TA-031, TA-032 |
| Saved terrain drains and preserves controls | Independent readback of all 11.86 M cells (`ia14/audit_r1/out/VERIFY.json`) | Yes | **PASS** (local halo; not Palan Sea connection) | Complete receiving banks |
| Morphology within reference ranges | Median slope and Hurst outside; plate shows bands and parallel diagonals | Yes | **FAIL**, honestly held | TA-031 |
| Novelty / no-copy | Not implemented; `novelty_qualified` always false | No | UNTESTED | Low risk now (no Earth geometry enters), needed before acceptance |
| Design contract agrees with code | Four disagreements (section D3) | Yes | FAIL (documentation) | TA-033 |
| Tests can detect wrong morphology | No test asserts direction diversity, slope or Hurst of generated output (code review) | Yes | **FAIL** | TA-034 |
| Authored features and 2 Nov joining rule | Fixed cells and anchor exact at every saved stage; proxies kept distinct from authored rivers | Yes | PASS | Incidental forest correctly labelled "not authored geography" |
| Natural adjacency and deviation fraction | Metadata only | No | PARTIAL | Consumption by a generator |
| Initial build, then hydrology/climate, then refinement | No change (v63 step dormant) | No | PARTIAL | Needs an accepted generated unit first |
| Dual-purpose (general world) | LP inland cell counts hard-coded in general code; `sheet_geom('lp', ...)` used for every frame; the ±84.375 degree export bound inside the metric path (code review) | Yes | PARTIAL | TA-035 |
| Production publication | Attempt 20 has no producer REPORT or journal commit; payload is an orphan with unverifiable producer metadata | Yes | FAIL (for that run) | Not worth repairing: the morphology is held anyway |
| Required environment, Clarabel, zero skips | 421 tests, zero skips, local attestation; last two commits evidence-only | Yes | PASS (hygiene) | Not scientific acceptance |
| Nine no-bank classes qualified before the full LP plate (author D3) | 165 candidates rostered; zero qualified | Yes | FAIL (in progress) | TA-036 |
| GIS/globe/seasonal deliverables; marine scope | No change | No | UNTESTED | Deferred, correctly |

## D. Root-cause and technical analysis

### D1. The real-frame generator follows the baseline, not the request (TA-031, top finding)

**Observed symptom.** The review plate (`evidence/ia14/render_r2/out/REVIEW.png`, inspected) shows a smooth ramp with faint texture, stepped bands, and raw drainage as long parallel diagonal lines. Median slope 1.02 degrees and Hurst 0.371 are below range.

**Demonstrated behavior (independent measurements by this audit, read-only on the retained payload):**

| Surface | Steepest-descent direction exactly southeast | Source |
|---|---:|---|
| Control baseline | 76.0 percent (plus 21.1 percent south) | [independent_direction_check.json](independent_direction_check.json) |
| Initial lower bound | 75.6 percent | same |
| Requested initial perturbation | 10.8 percent (isotropic: 10.7 to 13.4 percent in all eight directions) | same |
| Requested carved surface | 12.5 percent | same |
| Realized initial surface | 36.7 percent | same |
| Final surface | 28.0 percent | same |

| Witness forest | Share pointing southeast | Agrees with D8 of baseline | Agrees with D8 of requested surface |
|---|---:|---:|---:|
| Initial | 72.78 percent | **62.4 percent** | **12.2 percent** |
| Final | 44.5 percent | 38.4 percent | 35.8 percent (requested carved) |

Source: [independent_forest_agreement.json](independent_forest_agreement.json). The 72.78 percent figure reproduces the project's own count exactly, from different code.

Two further measured facts: the baseline's median gradient is 0.0035 m per cell (about 0.07 m per km), and the median width of the initial height band is 34 m. The baseline is a nearly flat, smooth interpolation of about 2 km native control support. It carries almost no information except a regional tilt, and on a D8 grid a smooth tilt resolves to one dominant direction.

**So "requested path" construction is misnamed on the real frame.** It works on the manufactured component (east-west share fell from 66 to 32 percent) because that fixture's request was feasible. On the real frame 4.0 M of 11.3 M requested initial heights fall below their lower bound, the request error bracket is 73 m against a 30 m budget, and the solver falls back on what is cheap, which is the baseline.

**Root-cause hypotheses (from the code review; ranked):**

1. **The edge-drop rule lets the baseline choose paths.** The interval flood uses `min(grade * length, 0.5 * fall_of_origin)` (`drainage_contracts.py:364-367`), and for the initial projection the origin is the coarse baseline (`l3_plains_stage_v145.py:6245-6247`). Edges that already descend on the baseline cost almost nothing; every other edge costs real height from a 34 m band. The L2 selector then pools blocks in which every edge binds, reproducing the baseline's facets as bands. This fits the 78 percent near-binding share, the 62 percent baseline agreement and the visible bands.
2. **Tie-breaking.** Where a lower bound sets the level, the first settled neighbour wins; the heap has no index tie-break and neighbours scan in a fixed order (`cearoi_erosion_v4.py:56-57, 120-150`).
3. **D8 on planar ramps plus constant channel depth** gives straight parallel paths regardless of the above.

**Smallest discriminating tests** (all read-only or fixture-only):

- On the retained arrays: among near-binding initial edges, the share whose drop equals exactly half the baseline fall. A high share confirms hypothesis 1 directly.
- Fixture: identical noise and controls over a flat baseline versus a tilted plane. If direction bias appears only with the tilt, hypothesis 1 holds; if it appears on the flat case, hypothesis 2.
- Fixture: flip and transpose equivariance with ports on all sides (isolates hypothesis 2). The project's prepared `ia14/NEXT_STEP.json` already plans this one.

**A deeper design question the fixture work should not hide.** A 34 m band around a flat ramp, with every cell required to descend strictly along one forest, leaves little room for valleys whose 1 km relief should be 19 to 54 m. Real rolling plains get their organization from a drainage network that is designed first and a surface that is built around it. The prior audit and the contract both said "channel network to drainage-density targets" first. The implemented order is the reverse: noise first, then route on the noise, then project into the band. Even a perfect projection of isotropic fractal noise will not produce dendritic hierarchy. If the fixture confirms hypothesis 1, the repair should consider building the network first (from authored ports, to the measured drainage density) and deriving bounds from it, not another selector on the same construction.

### D2. Earth influence is four scalars, one unused (TA-032)

From the code review (`district_carver.py:26, 113-131`; `l3_plains_stage_v145.py:6195-6263`):

- `relief_1km_mw_m` sets noise amplitude and incision depth.
- `structure_hurst` sets noise persistence only.
- `slope_p50_deg` sets channel width only. No slope target is applied to the surface.
- `slope_p90_deg` is validated and never used.
- Drainage density, 4 km relief and hypsometry are measured, listed as conditioning keys or core inputs, and never consumed.
- The noise has six octaves from a 4 km lattice, shortest wavelength about 125 m, as cubic-zoomed value noise. Nothing in it carries valley spacing or hierarchy.

So the two failing measures are the two the generator never controls directly: slope is an outcome of amplitude and projection, and the Hurst of the result is degraded by projection. This is audit level 3 for two scalars and level 2 for the rest.

### D3. Contract and code disagree (TA-033)

| `DISTRICT_CARVER_INPUT_CONTRACT_2026-11-12.md` says | Code does |
|---|---|
| Drainage density is the one robust carver input | Never consumed |
| Envelope widened by the median split-half difference | Raw union of example ranges |
| Interfluves filled to the slope distribution | Not implemented |
| Novelty check | Not implemented |

Also: `minimum_grade` 0.005 reads as a floor but the half-fall rule overrides it on most edges (11.4 M adaptive edges in the ft14 run), and a docstring still states the 262,144-cell limit that the scoped route lifts.

### D4. Tests cannot see the failure (TA-034)

All 421 tests would pass on the current banded output. They check bounds, custody, drainage, determinism and null-path equality (the null path is properly proven by byte comparison, which is good). None asserts direction diversity, anisotropy, slope or Hurst on generated output. Every morphology failure in the window was found only by spending a real attempt and a layout. A fixture-level morphology regression would have caught the terrace, comb and diagonal artifacts at no attempt cost.

### D5. Attempts were spent on plumbing defects (TA-037)

Of the six full-frame or scale-related attempts, two produced no usable science because of avoidable guards: attempt 18 died on an unpropagated inner cell cap after 147 s, and attempt 20 stopped at publication on a logical-byte cap that double-counted one hard-linked payload. Two test-suite timeouts also consumed approvals. A dry run of the full publication path on a small frame with the real caps would have exposed both.

### D6. Source qualification rate (TA-036)

About 3,200 owned seconds, five author approvals (+600, +600, +400, +200, +400 s) and two layouts went into qualifying leads for the nine no-bank classes. Outcome: zero qualified primary examples. Canterbury fans have no complete 1 km window on the registered grid; Guadix lost both fan windows to observed works; Death Valley yields 5.84 km2 of context. The author's D3 decision makes these banks a real gate for the full LP plate, so the work is authorized. But it repeats the pattern the last audit named: screening against generic window sizes before any consumer says what a fan module (D11) or a structural-front module (D02) needs from an example. Fans are small landforms; a 1 km complete-window rule may simply be the wrong support. The record itself notes that "missing broad windows do not impose a new core-area minimum", which is the right instinct but leaves no measurable target.

### Standing concerns (section 7)

| Concern | Status |
|---|---|
| Channel-depth saturation in `dissect` | **Still present and now on the active route.** `dissect_metric` uses `chan = rel >= 1` with `clip(rel ** 0.35, 0, 1)` (`l3_plains_stage_v145.py:6420-6426`, code review): every channel cell gets one depth. TA-010 moves from "off-route" to on-path |
| Pixel dependence | Improved: distances, edge lengths, accumulated area, taper and relief windows are metric. Remaining: fill epsilon 1e-4 per pixel step; channel kept 0.1 m below its receiver regardless of edge length; dimensionless width scaling |
| Historical 6-15 km band relief | Not re-measured. Superseded in practice by the new route's own measures |
| Rejected depth-share pilot | Unchanged, off-route |
| District identity | No new confusion found |
| Hydrological preservation | Fixed cells exact at every saved stage; Palan Sea identity kept separate from Libera/Kunis; local halo continuity is not sea connection, and the records say so |
| COMPLETE semantics | No change to `s13_complete_v10.py` in the window (TA-007) |

## E. Source and reference integrity delta

- **Living register** ("Cearoi references"): metadata read through the Drive connector this run. Modified time **2026-11-09 03:24 UTC**, unchanged for a second audit. It still states 25 m land and 6-12 references (TA-024). Content was not re-read; the inherited reading from 12 November stands.
- **Sources used in the window and absent from the register:** USDA NAIP 2022 via the CDFW mirror; USGS SIM 3013 (Death Valley geology); LINZ Canterbury 2024 imagery and survey index; GNS QMAP geology; Spain PNOA orthoimagery and the Guadix LiDAR model; the strict isotonic regression reference (Stout) used for the L2 selector. Carried from before: GEDI, WorldCover, DEMNAS, CNIG MDT, GUGiK, EarthDEM, IGN, Clarabel.
- **Register entries still not consulted:** the generator literature (Génevaux, Cordonnier, Guérin, the LIRIS review). Section D1's design question (network first) is exactly what those papers address.
- **Provider concentration (A1, manifest v6):** USGS 54.95 percent, improved from 83.25 percent of admitted area. Eight landscapes, four continents. The Spanish pair shares a parent; collapsing it leaves seven landscapes by the v6 list, or six core-role sources as the carver counts them (code review). The count law is therefore fragile.
- **Earth-data rabbithole check:** no Earth-gap reconstruction or course perfection seen. No Earth height patch enters generation. GEDI work stayed paused.
- **Data quality:** Death Valley 10 m metadata dates conflict with newer lineage, kept explicit; a WCS radiance-unit field on Guadix kept explicit. Correct handling.

## F. Development effectiveness assessment

**Most valuable activities**

1. **Building the carver route end to end and running it on the real frame** (PRs #50 to #86). It converted an abstract blocker into a specific, measurable one.
2. **The sink-failure diagnosis** (PRs #73 to #75): union-find agreement on all 121,671 sinks, proof that the retained repair could not drain 95,576 of them, and a refusal contract so the failed recipe cannot run again. A model root-cause cycle.
3. **Honest holds.** Every morphology failure was held instead of relabelled, scalar range passes were explicitly not treated as acceptance, and the orphan payload was audited without reconstructing producer state.

**Most consequential inefficiencies**

1. **Selector iterations on real attempts before the path-choice question was isolated.** Attempts 16 to 20 changed height selection (fixed witness, requested paths, reversed traversal, bounded L2) while the baseline kept choosing the forest. The measurement in section D1 takes ten seconds on saved arrays and could have been run after attempt 19.
2. **Nine-class qualification with no consumer contract** (section D6): 35 percent of window spend, zero qualified examples.
3. **Version-copy growth.** Sixteen full copies of a 6,000-line producer in two days. It preserves custody, but each 10 to 50 line patch costs a 6,600-line file, and the review surface is the patcher chain, not the product. Micro-approval pacing (TA-027) continued: at least eleven allowance approvals in two days.

**Workstream dispositions**

| Workstream | Decision | Reason |
|---|---|---|
| Carver path-choice diagnosis on fixtures and saved arrays | **CONTINUE** (next action) | Cheapest decisive step |
| Real full-frame attempts | **PAUSE** | No attempts remain, and none should be requested until a fixture shows direction diversity and in-range slope/Hurst |
| L2 or other height-selector refinement | **STOP** | The forest, not the selector, carries the defect |
| Carver consumer gaps (slope, drainage density, depth hierarchy) | **CORRECT** | TA-032; do on fixtures |
| Morphology regression tests | **START** | TA-034 |
| Nine-class source qualification | **PAUSE**, pending one consumer contract | TA-036 |
| Publication repair of attempt 20 | **STOP** | Morphology held; promoting it fixes nothing (the record agrees) |
| Refinement feedback step; marine; GIS/globe | PAUSE (dormant) | Need an accepted unit first |

## G. Ranked correction plan (until the next audit)

### 1. Immediate: discriminate path choice (extends the prepared `ia14/NEXT_STEP.json`)

- **Problem:** TA-031.
- **Action:** (a) on the retained arrays, measure the share of near-binding initial edges whose drop equals half the baseline fall, and the angle between witness edges and the baseline gradient; (b) fixture with identical noise over flat versus tilted baseline; (c) the planned flip/transpose equivariance fixture.
- **Files:** `drainage_contracts.py` (`_interval_flood`, `project_requested`), existing tests `test_requested_construction.py`, `test_bounded_l2_selection.py`; the two audit scripts in this folder can be reused.
- **Output:** one JSON with the three results.
- **Pass:** one hypothesis is confirmed or rejected with a number, on a case where the null (feasible request) is preserved.
- **Stop:** if results do not discriminate, report that and do not tune amplitude or retry terrain.
- **Cost:** within the 80.63 s and 623 MB remaining; no attempt, layout or approval needed (the 60 s plan is already prepared). Lands as evidence plus, if a fixture is kept, a test in the repository.

### 2. Next: fixture-level morphology gate, then a repair that the gate can fail

- **Problem:** TA-034, TA-032, TA-010.
- **Action:** add a small-frame regression that measures direction entropy, slope p50 and Hurst of generated output against the bank ranges on a tilted-baseline fixture. Then repair on that fixture only: the drop rule (or a network-first construction, see D1), a real slope target, drainage-density consumption, and a channel-depth term with hierarchy.
- **Pass:** the fixture is inside all four ranges with no direction above a stated share, null path still bit-exact, full suite green.
- **Approval needed:** processing seconds for implementation and the 300 s suite. This is a new allowance request the working session should make with a measured basis. No terrain attempt.
- **General-world check:** move the LP cell counts and `sheet_geom('lp', ...)` out of the general code into the profile while touching it (TA-035).

### 3. Next, in parallel and cheap: one consumer contract for a non-A1 class

- **Problem:** TA-036.
- **Action:** a one-page contract for D11 (fans): which descriptors a fan module consumes and the minimum support that estimates them. No acquisition. Then re-read the retained Death Valley, Guadix and Canterbury evidence against it.
- **Pass:** a stated support size and descriptor list that the retained windows either meet or do not.
- **Stop:** if the retained windows cannot meet it, bring the specific gap to the author instead of screening more leads.

### Deferred

Further full-frame attempts until task 2 passes; publication of attempt 20; the other eight class banks; GEDI weights; reconciling manifest `land_spacing_m` (do it when the carver route is bound); the register refresh (author's document: proposed text is in section E); COMPLETE semantics; marine; GIS/globe.

## H. Resource and approval report

| Item | Value | Source |
|---|---|---|
| Owned seconds remaining | **80.63 s** | `RETAINED_INLAND_ARRAY_AUDIT_2026-11-14.md`; `ia14/CONTROL.json` |
| Output bytes remaining | 622,863,118 | same |
| Window owned spend (derived) | 9,269.2 s, 365 receipts | [window_receipts.json](window_receipts.json) |
| Allowance credited in window (from AGENTS.md entries) | +1,600, +600, +600, +400, +200, +400, +400, +200, +200, +1,500 = 6,700 s | AGENTS.md |
| Terrain attempts | **20/20, zero remain** (7 at prior cutoff) | ledger |
| Review layouts | 197 used against an allowance of 157; **40 historical overrun** (53 D3 renders saved where 13 pages were scoped); zero available | AGENTS.md, 12 November entry |
| Retention since last consolidation audit | 2,624,469,139 bytes (audit completed 14 Nov 05:07 UTC) | `RESOURCE_RETENTION_STATE.json` |
| Free disk | about 405 GiB measured now (floor 64 GiB) | `df` this audit |
| Limits in force | 32 GiB memory, 4 CPUs, 64 GiB free floor, no file-count cap, 300 s test cap | retention state; AGENTS.md |

**Reconciliation note.** Starting 3,286.49 s plus 6,700 s credited minus 9,269.2 s of receipts gives about 717 s, against 80.63 s reported. The difference of about 637 s was not re-derived by this audit; the project records describe non-owner charges (advisory seconds, pre-owner refusals at one second each, runner preparation, and the D3 preparation session). Treat it as unreconciled by the auditor, not as an error. Unknown historical usage is not assumed to be zero. The audit's own two read-only array checks took 23.7 s and 10.4 s of wall time outside the owned-process ledger; the integrator may charge them as advisory seconds.

**Approvals.**

- **Already granted and sufficient for task 1:** the prepared 60 s / 10 MB analytical diagnosis.
- **Missing for task 2:** processing seconds for a fixture repair and one full local suite.
- **Not recommended to request now:** a terrain attempt or a layout.
- **Unchanged:** all A1 source masks; the manufactured component improvement (accepted 14 November, component only). No mask needs reconfirmation.

## I. Carry-forward ledger

| ID | Finding | Status | Note |
|---|---|---|---|
| TA-003 | 105 unverified subclass bindings | OPEN, unchanged | Fifth audit without movement |
| TA-004 | Runner integration gap | PROGRESSED | Chain v64 opt-in route runs on the real frame; manifest still binds v62/v127 |
| TA-005 | Version reconciliation | OPEN, worse | Sixteen new plains versions in two days |
| TA-006 | Organization and originality | OPEN, **now measurable** | Blocked on TA-031 and TA-032, no longer on a missing carver |
| TA-007 | COMPLETE semantics | OPEN, unchanged | Fifth audit without movement |
| TA-008 | Receiving system | PROGRESSED | Witnessed ports and halo continuity verified; sea connection open |
| TA-009 | Production recovery | PROGRESSED | Refusal contracts; orphan payload audited without falsifying state |
| TA-010 | Saturation / pixel dependence | **REOPENED on-path** | `dissect_metric` saturates channel depth on the active route |
| TA-011 | Diversity, repetition, no-copy | PROGRESSED | Four continents; USGS share 55 percent; count law depends on the Spanish pair |
| TA-013 | Earth/meta-work drift | PROGRESSED | Source share fell from 94 to about 35 to 48 percent of spend; still no consumer for the nine classes (TA-036) |
| TA-016 | Scratch assembly not reusable | PROGRESSED | New reusable modules under `world_model/`; 69 new scratch scripts |
| TA-017 | Marine execution absent | OPEN | D1/D2 spacing decisions recorded; no execution |
| TA-023 | Preparation stages LP-bound scratch | OPEN, de-prioritized | Fitting-test only |
| TA-024 | Register missing window sources and stating superseded limits | OPEN, widened | Unchanged since 9 November |
| TA-025 | No district-carver consumer | **RESOLVED as a build** | Carver, contract, tests and real-frame run exist. Quality carried in TA-031, TA-032 |
| TA-026 | Gross area before usable capacity | RESOLVED (lesson) | No acquisition to close a gross deficit in the window |
| TA-027 | Allowance exhaustion and micro-approvals | OPEN | At least eleven approvals in two days; 80.63 s remain |
| TA-028 | Retention near 50 GB | **RESOLVED** | Audit completed 14 November; 2.62 GB since |
| TA-029 | Audit run on superseded prompt v2 | OPEN (minor) | v2 pasted again; v2 file has no superseded banner |
| TA-030 | Manifest `land_spacing_m: 25` | OPEN (minor) | Still true in v6 |
| TA-031 | **New:** real-frame drainage forest follows the coarse baseline (62 percent) not the request (12 percent) | OPEN, **top finding** | Task 1 |
| TA-032 | **New:** Earth influence limited to four scalars; slope untargeted, `slope_p90` unused, drainage density unused | OPEN | Task 2 |
| TA-033 | **New:** carver contract and code disagree in four places | OPEN | Fix the document or the code, state which |
| TA-034 | **New:** no test asserts generated morphology | OPEN | Task 2 |
| TA-035 | **New:** LP-specific constants in general carver code | OPEN | Move to profile |
| TA-036 | **New:** nine-class qualification has no consumer contract; zero qualified from about 3,200 s | OPEN | Task 3 |
| TA-037 | **New:** two real attempts lost to unrehearsed guards (inner cap, publication byte cap) | OPEN (lesson) | Rehearse the full path on a small frame with real caps |

Resolved earlier and unchanged: TA-001, TA-002, TA-012, TA-014, TA-015, TA-018, TA-020, TA-021. Superseded and unchanged: TA-019, TA-022.

**Persistence flag.** TA-003 and TA-007 have been open across five consecutive audits with no activity. Neither blocks the current path; the author may wish to close them as deferred by decision so they stop being carried.

## J. Final direction decision

1. **Did the window materially advance terrain generation toward the LP first proof?** Yes in capability, not yet in result. The project went from no generator to a generator that produces a drained, control-exact 50 m surface for the real inland frame, with independent readback. The surface itself is not acceptable terrain.
2. **What evidence proves that?** Attempts 7 to 20; the retained 1.19 GB payload with 22 verified fields; zero sinks across 11.86 M cells; median slope 1.02 degrees and Hurst 0.371 outside range; this audit's measurement that the initial forest matches the baseline's steepest descent on 62.4 percent of cells and the requested surface on 12.2 percent; the code review showing four scalar inputs and no morphology tests.
3. **What should stop or change?** Stop refining the height selector and stop spending real attempts to observe artifacts a fixture can show. Stop screening nine-class leads without a consumer contract. Add a morphology gate to the fixtures. No Earth-data rabbithole was found this window.
4. **Do the recommended fixes serve both Cëaroi and the general case?** Yes. The drop rule, slope and drainage-density consumption, depth hierarchy and morphology gate are world-independent. Task 2 also removes LP constants from the general code.
5. **What is the next action?** See below.

**NEXT ACTION:** run the prepared analytical path diagnosis, extended with the half-baseline-fall binding share on the retained arrays and a flat-versus-tilted baseline fixture.

- **Expected evidence:** the share of binding edges whose drop equals half the baseline fall; direction histograms for the flat and tilted fixtures; the equivariance result.
- **Pass:** direction bias appears with the tilted baseline and not the flat one, and the binding share is high. Then repair the forest construction on fixtures (task 2) before asking for any terrain attempt.
- **Fail:** bias appears on the flat fixture too. Then tie-breaking is the first repair, which is smaller.
- **Stop rule:** if neither fixture discriminates within the 60 s plan, report the non-result and bring the network-first design question (section D1) to the author instead of another selector change.
