# LP raised-bed full-duration review candidate — 29 October 2026

**APPROVED: the author answered “Approved” on 29 October (R151).** Execute this one Stage D review candidate on the verified C35 source, followed by independent readback and at most four comparison plates. No renewed approval is required inside the stated scope and gates. It is not final terrain, downstream/glacial/plains work, another sheet or GIS acceptance. The earlier 60-minute/500-path qualification remains a separately charged, preserved cycle. The decision request below is retained as history; live execution is recorded in `LP_BED_FULL_REVIEW_RESULT_2026-10-29.md`.

## Findings that support proceeding

The physical repair is independently verified: same missing local bed rise applied to starts, ceilings and targets on 564,112 lone cells; unrelated fields and source geography remain unchanged. All 153 five-step checkpoints validate. All 30 remaining local-height discrepancies satisfy R151's accepted sub-100 m error on mountains over 2,000 m. Higher shoulders are review concerns only if artificial or conflicting with prescribed geography/hydrology; no final-ranking repair is proposed.

Saved morphology review `bed_morphology_contacts_20261029_q2.json` uses the existing fill helper on complete lones 18/34/70/153/234, with physical 12 and 24 km collars. Reported footprint/ring maxima are identical across those collars. New fitted internal depths are respectively 0, 0, 37.3, 142.1 and 82.8 m, on 0/0/1/2/1 cells deeper than 5 m. Old equal-duration internal depths were 54.3/479.9/219.3/133.2/345.5 m. The ring lows persist locally but mostly shrink; they are not a natural/artificial classification. They do not intersect prescribed water or valley masks in these samples. Five-step texture and edges cannot establish the final carved form. Existing R148 review-candidate treatment of H7/ring-low findings remains applicable; preserve and label these findings rather than alter terrain to force a screen pass.

Across the sheet, the corrected and old five-step outputs are identical on 35,480,085 water-mask cells, 12,773 fixed-bank cells, 1,062 authored-valley cells and 35,482,810 source-outlet cells. Two differences of 0.000122 m occur under the original source-protection mask; both are class-9 cells explicitly released by the saved pass frame, not held crests or water/bank/valley controls. Their sources and prepared values are unchanged. This is not a violation of effective protection. All 13 shaped routes pass at five steps. Neither mask equality nor the five-step result certifies full catchment drainage or full-duration pass 16; those remain output checks.

## Concrete implementation and qualification

REUSE CHECK: inspected installed medium runner v34, its v33/v34 patchers, v6 input contract, source-derivative readback, exact prefix command and existing owner/recovery/checkpoint/readback/rendering assets. **Runner v35** adds only `--bed-completion-review` to the same line. It selects v62/C35 and the already tested `--pass-counter-ramp`; the rejected `--lone-core-target` is forbidden. Contract v7 pins the derivative receipt, field, table, provenance, source profile, producers, checker and source owner result. Existing/default source/review paths remain unchanged. No terrain equation changes; no second launcher or renderer.

- Runner SHA-256: `2ce37333fb6387a6677e6ea06be628204af79370d2f7b6cc2f648562edcbd322`.
- Contract SHA-256: `c81a3838a0e29586505be8b6c44ca078b7b4507a830244068c35fc1394da3960`.
- Driver v62 SHA-256: `05aee67b69f48b16c8669918b7bf3d24c2ca6c87be1b549aa8d40f1fe6b485a2`.
- Source NPZ SHA-256: `0de6ac955544b6fc5702b98d54f0a47f23febbca79b91fac584a1a21c863016f`.
- Complete-context plan SHA-256: `484c600acdd405b29f4b1ec998276bb99109c2a24863abefe3a6998afc6cf651`.

Receipt `evidence/LP_R04_20261025/bed_runner_v35_qualification_20261029.json` records three default dry-plan equality checks, regenerated runner identity, exact scientific-argument equality with the successful prefix (excluding output/work/tag and the removed five-step limit), all derivative source bindings, 11 signature inputs, 24 code entries and four negative checks. The first comparison failed because the test read a UTF-8 owner record with Windows default decoding; explicit UTF-8 fixed the test. No path or source bytes were changed to satisfy it.

The receipt contains the complete dry argv and emitted driver command. To launch, use the installed Python and runner v35, take `runner_dry_argv`, remove only `--dry`, and append:

```text
--native-review-workers 4
--native-job-memory-bytes 34359738368
--native-job-output-bytes 25769803776
--native-job-min-free-bytes 68719476736
--native-job-wall-seconds 63000
--native-job-cpu-count 4
--native-job-report <PROJECT>/ChatGPT/world_model/evidence/LP_R04_20261025/lp_bed_review_v62_owner
```

The installed Python is `C:/Users/Zakalwe/AppData/Local/Programs/Python/Python313/python.exe`; execute from `v3_new_world/modeling/scripts`, with `-B` and explicit UTF-8 text handling. Launch hidden/detached using the established Windows process path. Fresh output is `rf1/mountain_lem_20261029_bed_review_v62_lp`; actual driver work is its `_work_mountain_lem_20261029_bed_review_v62_lp` sibling. Do not copy the five-step or old full checkpoints: their signatures differ. The old C34/v61/F80 and all earlier checkpoints/failures remain intact. No code is changed while the run is active.

## Price and limits for the requested new cycle

Measured fixed planning cost is about 192 s. New five-step run took 1,140 s and peaked at 27.62 GB; the dominant north tile took 669.2 s for five steps. The earlier full v61 run cost 13 h 21 m across two attempts. Expect **11–13 hours** for fresh full growth, plus roughly 10–30 minutes for readback and four plates. This is a forecast, not a guaranteed completion time. Source-bed changes can affect erosion cost; the diagnostic does not establish final-duration speed or morphology.

**Requested total compute cap: 18 hours (64,800 s), including all attempts and checks in this new cycle.** The existing runner receives a 63,000 s aggregate owner ceiling across its permitted attempts, reserving 1,800 s for verification/plates. Charge checks against the actual total; stop at 64,800 s. The earlier bounded cycle's consumed compute remains recorded separately and is not erased. Four workers, 32 GiB owned memory, 24 GiB new active run work/output, 64 GiB free floor, **1,000 new path events**, at most four authored review plates, no agent fan-out or installs. Around 40.4 GB RAM and 674.9 GB disk were available at preparation; recheck immediately before launch, including competing processes.

File basis: 153 final checkpoints require 306 temporary/final publication events. The prefix geometry identifies six large tiles likely to use 50-step partials: tiles 1/4 plan 300 steps and 19/21/23/24 plan 600. Conservative repeated-publication count is 108 partial events, giving about 414 checkpoint events before arrays/provenance, owner/tracker records, checks, plates and a possible interruption. The 1,000-path ceiling includes those, unique temporaries, failures and recovery metadata; stop/reprice if actual use approaches it. The source staging slab from the completed prior cycle remains preserved and is not falsely counted as a newly created full-run output.

Existing 50-step durable partials retain the established crash policy; a north-tile interruption can lose about 1.7 hours. The runner permits one retained-work host retry only after stopped-owner, frozen command/input/code/limit and checkpoint proof. Existing v34 recovery rules are retained: a failed or ambiguous owner record without admissible evidence stops; do not relabel it or reset the aggregate clock. Any host event requires environment/G5 checks. A resource-limit exit, nonresumable crash or further code change is a stop.

## Checks and review covered by the single go

1. Recheck frozen hashes, interpreter, memory/disk and fresh paths; launch the exact qualified full command through runner v35. No repeated prefix is needed because the scientific command is already matched to its verified five-step output.
2. Independently reopen all checkpoints and final arrays; check provenance, 153-tile coverage, source/effective protection and held cells, finite values, local ceilings and the planetary cap. Verify all 13 shaped pass routes, explicitly pass 16 and unchanged prescribed banks/water/outlets. Keep structural completion distinct from acceptance.
3. Apply R151's height tolerance as a separate author disposition over the unchanged raw gate. Larger residual errors or other new refusal families stop for disposition. Higher shoulders alone do not stop the run. Known H7/R04/basin screens travel visibly; a demonstrated artificial structure or prescribed geography/hydrology conflict blocks final acceptance.
4. Produce up to four physical-geometry review plates with existing renderers: whole LP versus F80; complete representative lones including 18/34/70; pass 16 and prescribed receiving-water context; general-terrain/fjord context with matched F80 and Earth references. Verify feature coverage, locator/scale/legend and one question per plate. Explicitly label Stage D versus complete-chain F80; do not claim later general-terrain detail is already restored.

**Decision requested:** I believe the points are exhausted for this concrete next cycle. Authorize one full-duration LP Stage D review candidate plus the checks and four plates under the limits above? This is required by Operating Law §2.3 and §3-G4 before a new committed run and §8 before changing the previous 60-minute/500-path resource scope. It is not a renewed request to decide the height or shoulder rule.

Wall-clock spent: continuation review and runner preparation on 29 October through approximately 13:10 MDT; final record/commit work follows.
Compute and disk: two saved-data owner runs 4.533 s and 5.545 s; reserve a conservative 30 s for runner generation, failed/successful qualification and short resource/contact reads. No growth executed; under 1 MB additional code and evidence.
Files added: 14 continuation files including this preflight (scratch reader, two readbacks, six owner records, runner/patcher/contract, qualification receipt); no new terrain arrays or plates.
Product value: confirmed the source correction improves the sampled defects without altering prescribed water controls; prepared and tested one concrete full-duration review path without imposing an unnecessary shoulder repair.
