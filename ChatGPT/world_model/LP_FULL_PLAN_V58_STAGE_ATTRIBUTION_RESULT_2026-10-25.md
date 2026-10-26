# Full LP lone-height stage attribution, 25 October 2026 MDT

**Status: the exact preparation term is identified; the full LP review candidate remains held before tile planning and erosion.** The author answered **“Yes proceed”** to the bounded report-only attribution proposed in the [v57 reassessment](LP_FULL_PLAN_V57_TRACE_RESULT_2026-10-25.md). No approved Carry, verified C34 source, prior terrain or GIS artifact changed.

## Reuse, cost and evidence

**REUSE CHECK:** searched the installed v57 refusal trace and the same Stage D transient-upland, cone and family-roughness blocks; the verified C34 source; and the prior owned full-plan attempts. The parent-pinned `make_mountain_lem_v58.py` extends only that driver line with an opt-in `--lone-stage-trace`, sampling class-5 values at existing preparation boundaries. No equation, limit, seed, guard outcome or output terrain path changed. Generated v58 SHA-256 is `31fc2cc4abe1aee61c4681cb50fd17f4fb835390e0f26a159fcfd08d511546db`; syntax and a scoped v57→v58 diff passed. The flag-off path adds only inactive checks and an argument; no full null terrain run was needed for this report-only code.

The same exact C34 LP source, physical parameters, four configured workers, **24 GiB** owned-memory cap and **15-minute** stop were used for one tracked plan-only attribution. Owner wall was **179.330 s**, peak job memory **17,545,764,864 B**, output bytes **0**, and the expected existing `REFUSED v55: 934...` returned exit 1 with zero active processes. The [start](evidence/LP_R04_20261025/lp_full_plan_v58_attribution_owner.start.json), [owner result](evidence/LP_R04_20261025/lp_full_plan_v58_attribution_owner.result.json) and [retained log](evidence/LP_R04_20261025/lp_full_plan_v58_attribution.log) are the durable evidence. The original registry log SHA-256 is `e8859121c37236101dbe02fe428cf32ec73854a76955079366904367093674d6`; the retained copy differs only by CRLF-to-LF normalization and has SHA-256 `ac5f00fdc2cb1cc17a5040dca8ee9eb30e12e3a8f8b9556cdd6d764142ab7ca2`.

## Exact cause

At the **934 final offending cells**, every value is below the effective in-run local ceiling at the initial start and after the transient upland raise. The bounded cone then raises all 934, but leaves every one **exactly 1.0 m below** its local ceiling. No height changes between the cone and family roughness on those cells. Family roughness then raises all 934; **all 934 cross** the local ceiling at that step. Its largest increase on those cells is **74.3745 m**; the final largest excess is **73.3745 m** and median excess **13.3678 m**. This is a measured stage attribution, not a mask correlation. The same transition holds in each of the four affected components (13, 693, 89 and 139 offending cells). The prepared highest cell exceeds the ceiling in three of them, per v57.

The source class-field readback found all four complete lone footprints and confirms they are geographically separated:

| LP component ID | Source footprint cells | Native bounding box `(y, x, height, width)` | Final offending cells |
|---:|---:|---|---:|
| 141 | 239 | `(1940, 5202, 18, 18)` | 13 |
| 168 | 4,849 | `(2351, 6257, 72, 91)` | 693 |
| 172 | 2,374 | `(2526, 6213, 49, 63)` | 89 |
| 237 | 3,128 | `(4486, 2962, 64, 68)` | 139 |

The v57 139-cell family-5 mask overlap named only one *family code*. It did **not** measure all family-roughness codes; the twelve largest excess samples are code 3, and v58 proves the family-roughness stage causes every excess. This corrects the earlier provisional family-5-only hypothesis without changing the source geography.

## Reassessment and next repair boundary

The Stage D v55 local-cone correction and the older family-roughness term have incompatible order at cells near an authored local height limit: the cone uses the full headroom and family roughness adds positive relief afterward. A late guard correctly detects the conflict; increasing memory or weakening the guard would conceal it. Under the author's local-summit ruling and operating law §4, the repair belongs to **the roughness term's height budget**, with the local ceiling as the proven upper bound. A versioned opt-in repair should preserve negative relief, other terrain classes and the family lithology term, and should report how many lone cells become bound-limited. A bounded terrain and visual comparison must check whether the bound creates flat cap patches; if it does, reassess the roughness/cone allocation before whole-sheet use.

**Proposed next cycle, requiring §2.5 author choice:** make one same-line opt-in family-roughness height-budget repair; prove the flag-off v58 null path; run a small affected lone first, then the other three complete source footprints with adequate collars; compare saved starts/terrain and legible visual plates against v58/v56 and local-height controls; finally rerun the full-LP plan under the measured 24 GiB/15-minute limit. The four source bboxes above allow bounded windows without rebuilding Stage C. The initial one-window run and full plan are minutes-scale by prior measurements; the full plan cost was **179.330 s**. A wrong repair reopens only this code and bounded qualification plus that plan, **zero approved source, historical terrain or GIS**. The whole-sheet five-step prefix and 12-hour-capped review candidate remain conditional on those gates.

**§7 wall-clock spent:** 179.330 s owned plan, about one second for the source footprint scan, plus minutes of code inspection and record writing; exact session start not captured.

**§7 compute and disk consumed:** plan-only preparation at peak 17.55 GB; one 10,296-byte registry log (10,289-byte normalized evidence copy), two small owner records, zero terrain arrays.

**§7 files added:** same-line v58 patcher and generated driver, two owner records, retained log, this result note; no new geographic data.

**§7 product value:** a reproducible whole-sheet failure is isolated to one existing preparation term, enabling a narrow repair without changing the definitive Carry or embarking on hours of invalid erosion.
