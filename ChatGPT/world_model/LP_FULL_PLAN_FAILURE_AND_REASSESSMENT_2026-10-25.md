# Full LP review plan: pre-growth guard stop and tool reassessment, 25 October 2026 MDT

**Status: full-sheet terrain launch stopped before tile planning or erosion.** The author approved a review-only full-LP candidate and confirmed points exhausted for the conditional [preflight](LP_FULL_CONTINENT_REVIEW_CANDIDATE_PREFLIGHT_2026-10-25.md). The same-line v30 review runner, owner v3 and input contract v3 were generated, but no full-duration LP or five-step whole-sheet terrain has run. The accepted Carry, C34 source, prior bounded terrain and historical LP outputs are unchanged.

## Code and bounded checks before the plan

**REUSE CHECK:** the v29 runner, v56 terrain producer, existing Windows owner, C34 source receipt, tile checkpoints and tracker remain the one line. New same-line versions are `c1_s12_medium_chain_v30.py` (SHA-256 `966cf60172f562f33a86bd23660cca15c4762f88b34368e39671c50e99757cf4`), `world_model/owned_process_v3.py` (SHA-256 `2ed833eb2bcbe3d9fb2cfd783015024018502bbb576d2e3812e3c688bcdc71b8`) and `s13_stage_d_input_contract_v3.json` (SHA-256 `ac50ac224402f3cc964cefe5c09b34a89e2f73519451d415aef18a2ea6166b90`). The global runner hold remains; only verified-source `--stop-after D` is eligible for the review branch. Ordinary and source-only v29/v30 dry plans match exactly. The v30 Stage D signature accepted 11 bound inputs/24 code files and rejected omission of `--lone-cone-local-ceiling`. A real retained v56 five-step checkpoint replay through owner v3 produced four arrays byte-identical to the original; it remains incomplete diagnostic terrain.

Under §2.5 the author approved two prelaunch corrections: **“Correct now and continue”** for the v30 generator's ambiguous Stage D anchor (two failed generator invocations wrote no runner), and **“Correct contract now”** for the inherited geometry-v1 SHA typo in the new review contract. Their price was generator/contract text and seconds of rechecking, with no source or terrain invalidation. The corrected exact Stage D signature passed.

## Two plan-only attempts

Both attempts used the complete 62,029,824-cell C34 field, v56 with the local-ceiling option, the recorded LP physical arguments and four configured workers. They performed **no erosion**. The owner returned stopped trees with zero active processes; no plan file or terrain output exists from either attempt.

| Attempt | Owner wall | Peak job memory | Limit | Outcome |
|---|---:|---:|---:|---|
| `lp_full_plan_v56_owner` | 137.251 s | 17,190,785,024 B | 16 GiB | Worker exit 1 just above cap; no driver log on this direct diagnostic. |
| `lp_full_plan_v56_r2_owner` | 179.800 s | 17,470,525,440 B | 24 GiB | Worker exit 1 under cap; tracked log identifies the actual pre-growth refusal. |

The author chose verbatim **“Retry plan at 24 GiB”** after the first stopped attempt. The second tracked [driver log](../../v3_new_world/modeling/registry/run_logs/20261025T214446_l3_mountain_lem_v56_105bf3_attempt1.log) reports 22 pass complexes, 13 shaped; eight rough regions; 162,248 type-clock lone cells; and family-roughness application to **6,524 family-5** cells. It then stops at **`REFUSED v55: 934 lone prepared-start cells exceed local ceiling`**. The 24 GiB cap was not hit. The independent full-source scan found 862,505 class-5 source cells with finite ceilings and zero source `z_start` excess over 0.001 m. The 934 excesses therefore arise during Stage D preparation, before growth or fit.

## Current explanation and boundary

**Verified:** v55 caps the plateau-lone cone at each cell's ceiling minus 1 m; the later family-roughness path adds seeded relief on eligible family-5 cells after that cap and before the guard. The complete LP log confirms family-5 roughness is active and the guard refuses 934 cells. The precise intersection of those 934 cells with family-5 roughness, summit positions and authored limits has **not** yet been measured. Family roughness is a plausible cause, not yet a proven per-cell attribution. The author's local-summit ruling does not automatically say that every flank cell must be clamped, and a blind clamp could flatten natural texture.

The smallest useful next step is a **report-only, same-line v57 guard diagnostic**: on the same full-sheet plan path, report excess count, maximum and a bounded coordinate/component sample before the existing refusal; classify overlap with family-5 roughness, plateau-lone cone cells and each affected component's summit. It changes no terrain equation, source value, guard outcome or acceptance. The prior plan path reached the guard in 179.8 s at 17.47 GB; one diagnostic repetition at the unchanged **24 GiB / 15-minute** plan limits should cost minutes. If the excess is only non-summit rough texture, reconsider whether the guard exceeded the author ruling; if summits or artificial forms are affected, price a localized math repair and bounded requalification. Do not choose either reading silently. No further full-sheet terrain production until this tool behavior is resolved; the user's project standard treats needed model/code changes during a run as evidence for reassessment.

**§7 wall-clock spent:** two owned plan attempts 317.051 s, plus minutes of read-only source/code review and bounded code qualification; exact session start not captured.
**§7 compute and disk consumed:** plan-only field preparation, peak 17.47 GB, no plan or terrain output; two small owner records and one tracked log retained.
**§7 files added:** same-line v30 runner and patcher, owner v3 and patcher, v3 input contract, plan preflight, owner records/log and this failure record; no source/terrain arrays.
**§7 product value:** the full-LP attempt stopped before hours of erosion and exposed a specific pre-growth code/model inconsistency to resolve at minute-scale diagnostic cost.

**Later result:** the author directed **“Trace now, then reassess.”** The [report-only v57 trace](LP_FULL_PLAN_V57_TRACE_RESULT_2026-10-25.md) confirms 934 offending cells across four lone components and three affected prepared crests. Only 139 overlap the eligible family-5 roughness mask, so the hypothesis above is insufficient; the exact stage term awaits targeted attribution. The launch hold remains.
