# Cëaroi terrain production handoff, 16 November 2026

**17 November restart update:** use [the Codex-to-Claude handoff](CEAROI_CODEX_TO_CLAUDE_HANDOFF_2026-11-17.md) first. The author released attempt 23, one layout and 0.7 GB under D-38; all are now used/charged as applicable. The unchanged level-channel form ran once on the real frame, saved all fields, passed independent controls/drainage checks and all four registered ranges. Status COMPUTED_UNREVIEWED, no terrain accepted. The single comparison is in `ChatGPT/world_model/evidence/rl17/render_r1/out/REVIEW.png`; attempts 23/23 and layouts 199/159. D-39 requests the Claude handoff. Older pending-release and never-run statements below are historical.

Written by Claude under author decision D-5. D-34 handed primary writing back to Codex on 17 November. The [17 November shape-measurement repair](ChatGPT/world_model/SHAPE_MEASUREMENT_REPAIR_2026-11-17.md) records the current scoped correction and supersedes the affected comparison claims below. This handoff replaces the [14 November handoff](CEAROI_TERRAIN_PRODUCTION_HANDOFF_2026-11-14.md) as the restart point. That file, every dated work record, prompt, approval and failure stay unchanged as history. Live author instructions and the top of [AGENTS.md](AGENTS.md) take precedence over this text. This document grants no terrain attempt, layout, acquisition, installation or resource increase.

**17 November continuation:** [Local hypsometry](ChatGPT/world_model/HYPSOMETRIC_COMPARATOR_2026-11-17.md) now supplies observable height-distribution comparisons on complete 1 km windows in all five retained references. Analytical shape checks, excluded-value checks and independent retained-data verification pass. Attempt 22's raw median HI is 0.44591, versus 0.42665 to 0.59175 across the five examples; plane removal changes the comparison. This is a descriptive comparator, not a universal acceptance range, valley-spacing measure or validation of the old ratios. The form and registered ranges remain unchanged. See evidence/hy17 for the complete-suite and resource closure.

**17 November next-run preparation:** [Report integration and concrete request](ChatGPT/world_model/LEVEL_CHANNEL_RUN_PREPARATION_2026-11-17.md) extend the existing adapter. Named forms now retain local hypsometry; refreshed reference summaries/ranges exactly equal the historical values. The unchanged level-channel form passes all four frozen seeds and all fields are retained. The new adapter hash requires fresh profiles. The prepared attempt-23 request is explicitly unreleased and the adapter refuses its draft authority. Specific release of one attempt, one review layout and 0.7 GB remains the next author decision; no real terrain was generated in this preparation.

## Goal, scope and direction after this session

**Goal (unchanged).** Reusable software that generates new, physically coherent terrain from authored maps and agreed district modules. First application: the Lishan/Palantine (LP) plate at 50 m land, with the Libera and Kunis seas and the shelves off the remaining LP coast (250 m shelf, 1 km deep basins). The inland outlet is the Palan Sea. Authored features, prescribed hydrology, accepted outlets and carving are fixed. The first build feeds hydrology and climate, whose results feed later refinement.

**Scope of the current stage.** One district class on one real unit: rolling dendritic plains (LP-E024) on the 209 by 141 km inland frame (4,179 by 2,839 cells, 11,864,181 cells). It is README step 3, "one authorized real inland comparison". The full LP plate stays held for the nine classes without banks.

**Direction (changed in this session).**

1. **The method is network-first construction.** Build the drainage network first, then heights from it. The older order (noise heights, channel stamp, projection onto drainable heights) is closed for new work. Its error gates measured closeness to a noise field, which is not a terrain goal. The line of work sf14 to rd15 (shared trees, error budgets, bound-source diagnosis) is closed; do not reopen it.
2. **Authored water levels hold (D-8).** The coarse height is a placeholder. Relief is built upward from authored and fixed levels, and the district mean may sit above the coarse height. In this route a plains component may rise to twice its 1 km relief target (D-9).
3. **The four referee numbers are necessary, not sufficient.** Slope p50, slope p90, 1 km relief and Hurst do not see shape. Three like-for-like shape measures (share of ground at valley-floor level, median height above valley floors, distance to a valley floor) and a plate beside real examples are required at every step. They are comparators, not registered gates.

   **17 November support correction:** the historical shape routine filled excluded source cells and extended cropped boundaries. The repaired shared measurement finds zero complete footprints for its roughly 15 km-wide composite floor filter across all five retained source frames. Their historical shape ranges and the support for ratios 0.65/1.5 are unvalidated, not replacement acceptance gates. See the [repair record](ChatGPT/world_model/SHAPE_MEASUREMENT_REPAIR_2026-11-17.md). Preserve the named form and the four registered ranges while choosing a scientifically justified, observable shape definition; no further terrain attempt is released by this correction.
4. **A form must be run at two or more sizes before a real run.** The first real-scale result showed a defect the 25 km fixture could not show.
5. **A target must belong to the ground it is applied to.** The plains relief target comes from tilted plains (0.9 to 4.6 m per km). The Cëaroi inland plain falls 0.06 m per km. Whether a plain this level is a different, lower-relief district class is an open author decision.
6. **Earth forms may seed up to 20 percent of ground, conditionally (D-16).** Warped and combined only, never raw mosaics. Not implemented; `reference_use.py` and manifest v6 still forbid it.
7. **One landform per module.** A setting cannot turn one landform into another. Cordoba-type rolling hills and the high block in the north-west of the frame each need their own district module.

## Read first

1. [AGENTS.md](AGENTS.md) (dated entries, newest first), the [Operating Law](consulting%20-%20claude/proposed_prompts/CEAROI_OPERATING_LAW.md), [README](README.md), this handoff, then the [16 November coding prompt](consulting%20-%20claude/proposed_prompts/CEAROI_CODING_MASTER_PROMPT_2026-11-16.md).
2. The [author decision log](ChatGPT/world_model/AUTHOR_DECISION_LOG_2026-11-15.md): every decision D-1 to D-32 with the author's words, the scope as read, and the list of open decisions.
3. The [session record](ChatGPT/world_model/NETWORK_FIRST_CONSTRUCTOR_2026-11-15.md): method, every result, every mistake, limits of each claim.
4. The [lessons file](ChatGPT/world_model/PLAINS_CARVER_LESSONS_2026-11-15.md) and the [path assessment](ChatGPT/world_model/PATH_ASSESSMENT_2026-11-15.md).
5. [TESTING](ChatGPT/world_model/TESTING.md), [RUN_CONTROL](ChatGPT/world_model/RUN_CONTROL.md), the [600-second short-test policy](ChatGPT/world_model/SHORT_TEST_EXECUTION_POLICY_2026-11-14.md), the [local attestation policy](ChatGPT/world_model/LOCAL_TEST_ATTESTATION_POLICY_2026-11-13.md) and the [attestation index](ChatGPT/world_model/attestations/README.md).
6. Live numbers from the [execution ledger](ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json) and the [retention registry](v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json), never from this page.

## What exists now

| Piece | Where | State |
|---|---|---|
| Constructor | `ChatGPT/world_model/network_first.py`, function `construct` | Trunks from authored points, a least-cost drainage forest, area-scaled channels, slope-weighted hillsides. Drains by construction; no projector. Opt-in arguments, defaults bit-exact with the first verified form. |
| Producer | `v3_new_world/modeling/scripts/l3_plains_stage_v151.py` (patchers `_s12_patchers/make_plains_stage_v148.py` to `_v151.py`) | Each version is the one before it byte for byte plus one addition. Four named forms in `NETWORK_FIRST_PLAINS_FORMS`; no free settings. |
| Adapter | `ChatGPT/world_model/district_carver.py` | Method `network_first` (v148) and `network_first_form` (named forms, binds v151). Schema `district-carver-real-unit-v3` runs only the two floors-follow forms, under explicit one-attempt authority, with 18 retained fields. Real-unit v1 and v2 and every earlier route are unchanged. |
| Real round | `ChatGPT/world_model/evidence/ri16/` | Own launcher with attempt and layout counters, whole-suite pass with input hash, preflight, candidate, independent verifier, review layout. |
| Fixture round | `ChatGPT/world_model/evidence/nf15/` | Frozen 177,317-cell fixture work, plates, size and scale probes. |

**Named forms.**

| Form | Use | Status |
|---|---|---|
| `plains_feathered_graded_v1` | The form the author chose on fixture plates (D-21 to D-23). Near-level base only. | Fixture evidence. |
| `plains_continuous_v1` | Kept variant (one continuous surface). | Fixture evidence. |
| `plains_feathered_graded_follow_v1` | The chosen form with valley floors following the coarse surface. Used for real attempts 21 and 22. | Drains the real frame; relief held; lifts the plain on a large frame. |
| `plains_feathered_graded_follow_level_v1` | As above, with channels above a solved drainage area running on the coarse surface (D-30, D-31). | Planes and fixture only. Not yet run on the real frame. |

## Results of this session, in order

1. **Diagnosis of the old carver (15 November).** It built in the wrong order. 26.4 percent of its noise request was closed basins, exits were pinned at a flat baseline, and the 0.5 percent minimum grade is unphysical for plains.
2. **Network-first constructor passes the frozen fixture** on the unchanged 177,317 cells, 34,273 controls, limits and ranges, with complete drainage and an independent readback.
3. **Transfer cases.** Mirror images match; three of four seeds pass under the registered 30 m raise limit; with raise room (D-8, D-9) all four pass.
4. **Producer v148, pull request 100 merged** (D-14) with a 454-test local attestation.
5. **Shape work on the fixture (D-17 to D-23).** A like-for-like plate showed the generated ground was mostly valley while real plains are mostly broad upland. Repaired with two ratios measured on five qualified examples (upland at 0.65 of the top; top at 1.5 times the 1 km relief), a saturating channel profile, routing contrast 2 and a graded hillside form. The author chose the feathered form. Producer v149.
6. **Floors-follow mode joined to the form (D-25).** Producer v150. Needed because 14 percent of the real frame's editable cells are refused when channel levels are inherited from fixed cells.
7. **Real attempt 21 refused before any terrain** (D-26, D-27). The trunk search kept one route per cell, and those routes arrived at the authored anchor carrying a floor level its raise limit could not accept. Repaired with a cost-only fallback that cuts through rises inside the lower limit.
8. **Real attempt 22 completed** (D-28): 11,864,181 cells in 115 s at 5.07 GiB. Independent readback passes: all 292,993 fixed cells and the anchor exact, every cell reaches a registered port by strict descent, limits obeyed. Slope p50 1.58, p90 3.31 and Hurst 0.50 are inside range. 1 km relief is 17.8 m against a minimum of 18.8 m, so morphology is held. The network is dendritic over the whole frame, with no bands or straight runs. This is the first real-frame result of the project without the diagonal banding of the old carver.
9. **Diagnosis of the lifted plain (D-29).** The form sums channel rise along each path and presses it under a 29.4 m ceiling. On the real plain the sums are a median 51 m, so two thirds of channel cells sit near the ceiling, the plain rises as a whole (mean 29.7 m above the coarse surface) and only the hillside share is left as local relief (valleys about 10 m deep). Reproduced by frame size alone on analytical planes.
10. **Option A tested and integrated (D-30, D-31).** Channels at or above a drainage area solved per frame run on the coarse surface. On planes of 25, 50 and 100 km the result no longer depends on size (1 km relief 25.1, 25.5, 25.8 m). On the frozen fixture, four seeds, every gate and all four registered ranges pass. Producer v151 and the real-unit route accept the new form. 472 local tests pass, zero skips.

**Not accepted terrain.** No generated field has author acceptance as terrain. The author accepted a form on fixture plates and released two real attempts for comparison.

## Known limits and unexplained items

- The level-channel form has not run on the real frame. The planes did not reach the real magnitudes of the lift, so its real effect is expected, not measured.
- With that form, valleys stand closer together than on real plains: distance to a valley floor 1.3 to 1.5 km on the fixture and 2.2 to 2.4 km on planes, against a real 3.1 to 6.9 km. Valley-floor share is at the top edge of the real range. Main valleys are broad and level.
- The solved level area is about 2 km2 on the fixture and about 13 km2 on the planes. Not diagnosed.
- Channels start at about three times the drainage area on the real frame compared with planes (82,132 m2 against 26,000 to 31,000 m2). Not diagnosed.
- About 1 percent of neighbouring cell pairs exceed the nominal gradient bound of the graded form. Not diagnosed.
- The high block (about 15 percent of the frame, to 598 m, slopes to 3 percent) is the wrong ground for the plains module. **Correction, 17 November:** it was substantially raised. The saved independent verifier's 1,560,376 measured cells with coarse height at least 340 m have mean rise 18.221 m, median rise 15.597 m and only 4.406% less than 0.5 m above coarse height; none is below it. This is 13.816% of the measured area, a different denominator from the full frame. The earlier "mostly left on the coarse surface" description was wrong. Its own district module and dispatch remain unbuilt.
- The frame uses a fixed 1 km collar. Trunk-rooted, overlapping tiles and district dispatch are proposed (open decision 7) and not built.
- The plain's regional fall does not match the examples behind the relief target (see direction item 5).
- Plate layout faults on the one real review layout: the lower third of the page is empty and the frame marker on the locator is very small.
- Hurst, slope and relief are referee scalars. No calibrated erosion, no Earth patches, no novelty claim.

## Mistakes made by Claude in this session

Each is in the session record with its evidence. The pattern matters more than the list: most were gates or calibrations stated more strongly than the code supports, or a test set that could not show the failure.

| Kind | What happened | Rule taken from it |
|---|---|---|
| Over-stated verifier gates (15e, 15k and others) | Verifiers gated things the constructor does not claim (for example strict descent along the construction forest). Failed runs are retained. | Gate only what the method claims; prove drainage on the raw saved surface. |
| Test gap on exact planes (15j) | The trunk search was tested only on exact planes, where the failure of attempt 21 cannot occur. | Test with ground that bends, and with a ridge round the anchor. |
| Calibration at one size (15l) | The form was calibrated on a 25 km fixture; a timing job had already printed the size trend and I read it for time and memory only. | Run every form at two sizes; read every number a job prints. |
| Zero rise on level channels (15m) | A long reach at one height cannot be made to descend one float step at a time; the constructor refused it. The trunk code already had the answer. | Reuse the existing solution before writing a new one. |
| Patcher slip on v149 | The raise limit was written as twice the design relief in place of twice the relief target. The bit-exact unit test caught it on its first run. | Keep a bit-exact test between the producer route and a direct constructor call. |
| Two join forms failed (D-25) | A floor alone left a 3 m wall beside a cut trunk; ramping the bank cut broad ground to the lower limit. | Stop after two failed forms and state the bound that is kept. |
| Wrong ties between numbers (D-19) | Level-off height tied to valley density; total height set equal to the 1 km relief. | Take each ratio from a measurement and say which. |
| Tooling | A sed edit swallowed a statement; shell heredocs with apostrophes failed; the shell working directory drifted. | Write scripts with the file tool; set the directory before every launcher. |

## What worked, and why

- **Building the network first.** Drainage holds by construction, so no projector, no error budget and no conflict between stages. The real frame drained on its first completed run.
- **Independent readback of saved fields**, by code that shares nothing with the constructor. It found defects in my own verifiers and reports.
- **Opt-in arguments with bit-exact defaults**, and producers made by patchers that append to the previous version. Every earlier result stays reproducible.
- **Like-for-like plates beside real examples**, and measuring what differs before changing anything when the author says a plate is wrong.
- **Ratios measured on the qualified examples** in place of chosen constants.
- **A feasibility switch (`network_only`)** that checks the trunk and forest searches on the real controls without building heights or using an attempt.
- **Asking one question at a time with a recommendation**, and recording the author's words and the scope as read.

## Open decisions for the author

The full list is at the end of the [decision log](ChatGPT/world_model/AUTHOR_DECISION_LOG_2026-11-15.md). The ones that steer the next work:

- **21 (second half).** Release of a third real attempt, with one review layout and 0.7 GB, using the level-channel form.
- **20.** After option A: B (raise limit grows with distance from rivers), C (more authored through-rivers), D (a level plain as its own lower-relief district class).
- **19 (a).** Does the plain on details A and B of `evidence/ri16/render_r1/out/REVIEW.png` read as the plains intended?
- **7.** Trunk-rooted, overlapping tiles in place of the fixed collar, and district dispatch inside the frame.
- **Bank qualification grade** (raised in the path assessment, no recommendation given).

## Plan from here

Each step names the README step it serves. Nothing here is released by this document.

**Prerequisite added 17 November:** repair of the excluded-cell measurement bug is complete in code, but its existing floor definition cannot be measured on these retained source masks. Resolve that measurement-definition gap before treating the old shape ranges or ratios as verified calibration. A new real run cannot resolve a source-side support gap.

1. **Third real comparison (README step 3), when the author releases it.** New request and approval files in a fresh round, fresh full-suite pass with input hash, preflight on the registered controls, one candidate, independent readback, one review layout. Pass condition: complete drainage, exact controls, all four registered ranges on the plain, and the three shape measures reported against the real ranges. No automatic retry.
2. **If valley spacing fails at real scale:** diagnose on the saved fields first (one read-only job), then at most two forms. The likely lever is the quantile that selects the level area, or a fall along the level channels; neither is to be tuned before the real result is in.
3. **The author's class decision (20 D).** If the level plain is its own class, it needs its own examples and targets under the district reference law.
4. **Second district module and dispatch (README step 4).** The high block is the first case. Then trunk-rooted tiles and crossings between tiles (decision 7).
5. **Earth seeds (D-16),** one bounded fixture test after the plains result is settled. Needs the deliberate, tested change to `reference_use.py` and the manifest.
6. **Then the remaining README sequence:** class consumers and banks, plate mechanics, coast and marine, assembly, hydrology and climate feedback.

## Execution rules that changed or were confirmed

- Project numerical environment: `ChatGPT/world_model/.venv/Scripts/python.exe`. Run every numerical job through an owned launcher from the repository root: `evidence/nf15/run_job.ps1` (600 s, 4 GiB) or `evidence/ri16/run_job.ps1` (non-candidate jobs to 600 s and 8 GiB; candidate jobs to 900 s and 16 GiB under a released attempt). Fresh job name every time. Failed jobs are retained, never deleted or overwritten.
- A real attempt needs the author's explicit release each time, and a storage release for the retained fields (617 MB per attempt at 18 fields). No automatic retry.
- Diagnostic plates of fixtures are not review layouts. A review layout of real terrain is counted.
- Commit and push only when the author asks. Never merge without the author's word. No hosted tests; local attestations are the publication gate.
- AGENTS.md is pure LF and is patched by prepending bytes. The shared ledger and the retention registry are CRLF.
- No em dashes anywhere.
- Ask before any Opus work. Keep the author's personal details out of any request to an outside service.

## Resources at the close of this session

Read live values from the ledger. At the time of writing: terrain attempts 22 used of 22 released; review layouts 198 against an allowance of 158 (the historical overrun of 40 is preserved, not waived); round ri16 is charged to the shared ledger at this close, with the attestation named in the [attestation index](ChatGPT/world_model/attestations/README.md). The retained fields of attempt 22 (616,942,004 bytes) are on disk under `evidence/ri16/candidate_r2` and are not in the repository.

## Do not restart these

- The projector line: shared trees, error budgets against a noise request, weight tuning, bound-source tracing.
- Seed or amplitude searches in place of diagnosis.
- More forms after two have failed, before the cause is on record.
- A real attempt to rediscover something a fixture or a plane can show.
- Source collection without a named consumer and a measured gap.
- Tuning a setting to turn plains into hills.
