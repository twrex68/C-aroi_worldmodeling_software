# LP-R04 southwest Stage D plan-only diagnostic — result, 25 October 2026 MDT

**Boundary and author answer.** The [written plan-only preflight](LP_R04_SOUTHWEST_STAGE_D_PLAN_PREFLIGHT_2026-10-25.md) stated “I believe we are at that point” for the existing Stage D v54 `--plan-only` branch. The author replied verbatim **“Proceed”**. This released one plan-only run, not erosion, a model change, a larger field cap, or the LP sheet. The definitive Carry, independently checked [southwest source field](LP_R04_SOUTHWEST_COMPONENT_FIELD_RESULT_2026-10-25.md), P5 terrain and west-front terrain remain unchanged.

## Execution and saved plan

Prelaunch SHA-256s matched the pinned 260,378,762-byte source field (`12d84685…ba6`), readback report (`1bd6c1f0…e0a1d`), Stage D v54 (`37a2f715…05ef2`) and regional bindings (`2d668ff5…90b25`). Python 3.13 with NumPy 2.5.3, SciPy 1.18.1 and Numba 0.67.0 loaded directly. C: had 717,865,807,872 bytes free and physical memory 33,724,956 KiB available; output, work, plan and log paths were fresh.

The unchanged P5/west-front physical parameters ran on exact crop **y3224 x3828 h611 w707** with `--tile-plan ... --plan-only`. Exit 0 took **51.424 s wall**, below the ten-minute stop. The [saved plan](evidence/LP_R04_20261025/swcomp_stage_d_tileplan_v54.json), **3,156 bytes after line-ending normalization**, SHA-256 `51003940346416da5edae5d2367e015f5047af84dcb335d6e7fdadbc4436162a`, records **297,927 planned post-pass growth cells in 17 groups and four tiles**, with **716,097 aggregate tile-bounding-box cells** (overlaps count more than once). The original 3,232-byte CRLF producer plan, SHA-256 `cb0dede1114613012d834439bf6e62106850830a0a1af9c466b091a3a7c385b6`, remains recoverable from local Git commit `2a19b330b`; JSON parsing and every tile row are unchanged. The [log](../../v3_new_world/modeling/logs/lp_r04_swcomp_plan_v54_20261025.log), 2,202 bytes, SHA-256 `71312623c70d89832c5cf4229130c74b33bd1f453c932d7f89bc98967e8214a2`, reports one P5 pass complex, **1,536 released pass cells** and **69 held crest cells**, consistent with the earlier P5 case. Three tiles take the installed v32 fine-isotropic path, one stays native. There is **no terrain output directory or checkpoint**; the work directory is empty.

| Planned tile | Owned growth cells | Bounding box, local `[y0,y1,x0,x1]` | Crop edge |
|---:|---:|---|---|
| 0 | **258,003** | `[0,611,0,707]` | **All four** |
| 1 | 16,546 | `[0,540,159,534]` | North |
| 2 | 15,679 | `[240,530,490,707]` | East |
| 3 | 7,699 | `[522,611,346,556]` | South |

## Independent source/plan readback and blocker

The [separate-process readback](evidence/LP_R04_20261025/swcomp_stage_d_plan_readback_v1.json), **1,746 bytes**, SHA-256 `9ee7b04a0ed950514829ae31f7a9ae58052287894cc310962e0fc7f11f1c6f09`, rehashed and parsed the field, plan and log, checked four sequential tile IDs, valid boxes and 64-digit input hashes, reconciled the plan's 297,927 owned-cell sum and confirmed no terrain output. It binds both the original producer-plan hash and the normalized evidence hash. It recomputed the **296,439-cell pre-pass source growth domain** from the saved `u_shape`, `protect`, `source_cls` and `lem_extra` arrays. The post-pass increase of 1,488 cells is consistent with the logged 1,536 releases and other pass-related holds; the saved plan does not expose an owner mask, so **exclusive post-pass ownership has not been independently proven**. This is a structural plan readback, not terrain or route qualification.

The full southwest class-4 source component has **139,984/139,984 cells** within the crop and is 24 native cells from its nearest crop edge. That alone is insufficient: the active **growth domain** already has **278 north, 298 south, 285 west and 218 east edge cells**. Its largest pre-pass connected component contains **256,271 cells and touches all four edges**. The plan accordingly gives tile 0 the **entire crop** as its model box. The partial northeast class-4 component (15,953 cells) touches the north/east edges. The [readback](evidence/LP_R04_20261025/swcomp_stage_d_plan_readback_v1.json) records `structural_checks_passed=true`, `fit_context_sufficient=false` and `terrain_run_allowed=false`.

**G2 decision:** hold the full-duration southwest erosion run. The field is valid exact source input, but the driver would route and fit a connected growth group at truncated crop boundaries; no complete southwest morphology, drainage or P5 interaction verdict can be derived from that run. This is a **context/representation finding**, not evidence that the Carry source is wrong or that terrain equations need retuning. The prior small west-front and P5 diagnostics retain their bounded local claims. Do not expand the crop, raise the author-set 256 MiB Stage C cap, change tile math or run a 600-step diagnostic in the same cycle.

**Next work:** read-only reassessment of the actual growth-group extent and existing source/field representations. Determine whether an existing same-line full-source route can give the driver complete group context at bounded memory and recovery cost, or whether a versioned field/runner interface repair is required. Measure a candidate cost and retain the prior exact-source regression before proposing a new field or terrain run under separate §2/§3 gates. The full R04 northeast and LP-8 context, whole LP and GIS remain pending.

**Process issues and correction:** one broad text search matched a giant repository inventory JSON, returned truncated noise, and was narrowed to named documents and saved reports. A later `git diff --cached --check` reported CRLF whitespace in the generated plan, but my chained shell command continued to commit it. I normalized only the plan's line endings, proved its parsed JSON and tile rows unchanged, updated the readback and all pins, and retained the original bytes in Git history. Neither issue changed a source array, terrain equation or scientific result. Future close-out commands must stop on a nonzero diff-check before committing.

**§7 wall-clock spent:** 51.424 s plan-only command, seconds of separate readback and minutes of source/code review; exact session start not captured.
**§7 compute and disk consumed:** no erosion; 3,156-byte normalized plan, 2,202-byte log and 1,746-byte readback, no terrain arrays or checkpoint.
**§7 files added:** plan, log, readback and this result record; decision queue and operating law updated.
**§7 product value:** the actual LP-R04 growth graph exposed a crop-context failure before a costly, scientifically ambiguous full-duration run.
