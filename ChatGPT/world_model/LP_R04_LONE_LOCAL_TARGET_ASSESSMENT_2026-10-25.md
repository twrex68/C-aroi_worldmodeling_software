# LP lone summits: local target and prepared-start assessment — 25 October 2026 MDT

**Status: read-only source/fit diagnosis; no terrain or source edit.** This follows the independently verified [five-step R04 diagnostic](LP_R04_COMPLETE_GROUP_PREFIX_RESULT_2026-10-25.md). Its red one-summit gate compared four peaks with the highest `lone_target` anywhere in each connected lone footprint. The author asked whether the mountains came in low, then directed the source/fit assessment to continue. No full-duration R04 or LP sheet was launched.

## Source authority and reuse

**REUSE CHECK:** `AUTHOR_RULINGS_2026-10-05_R135.md` §R135-1 says the mountain summit rises with its base, without an old R22/range-type cap; the sole planetary cap is 8,424 m. Installed Stage C v34 retains v25's pointwise `--stamp-base-rise`: it adds the same local rise to the base and ceiling/target. The S13 handoff §2.3 already called nonuniform within-lone targets a watch item, **not** a source defect. Installed Stage D v54 retains v26's plateau-lone cone and v43's partially local one-summit gate. The generation registry, [full-native source receipt](evidence/LP_R04_20261025/lp_full_native_source_verified_v1.json), complete-group plan, saved prefix report and readback were used. This is a same-line Stage D contract finding; no replacement generator, source tool or checker was built.

The immutable full-native LP source field is SHA-256 `2f2a5c194f56d9bbb623d5d7ae5618571169d3122373140349560725d2c94c98`. The Stage D v54 prefix report is SHA-256 `5708e2d8cea78cdc75d13e81dd3e8f4c10e6ab78a57fa04848d7e5177a32fb9f`; its independent saved-file receipt is SHA-256 `ed8e1dc64207774f6c3651e481d84c463eacbe7ee66f78f93154a9d2b5307162`. These bind LP crop `[2560,2816,2816,2048]`, not a planet-general count.

## Saved-array measurements

The source's `source_cls==5` components were relabelled with the driver's 8-connectivity, then compared in the same crop against source `z_start`, `ceiling`, `lone_target`, `source_reference_m` and the saved Stage D start/raw/final arrays. The source has **zero** lone cells with `z_start` above their own ceiling. After Stage D's preparation, **26,298 of 121,769** lone cells, in **25 of 32** components, stand above their own local ceiling; all 26,298 are in the growth domain. The excess has median **571.4 m**, 95th percentile **1,678.6 m**, and maximum **3,025.7 m**. Twenty-eight of the 32 components have more than 1 m of variation in `lone_target`; in 26, the component maximum target exceeds the target at the source-reference summit by more than 100 m. These are broad input-contract effects, not four isolated gate labels.

| Lone in this LP crop | Source-reference summit (m) | Local target at that summit (m) | Highest target anywhere (m) | Saved prepared start above local ceiling (cells) | Final maximum (m) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4 | 3,175.7 | 3,175.7 | 4,606.2 | 786 | 3,227.2 |
| 9 | 3,403.0 | 3,403.0 | 4,905.7 | 303 | 3,405.7 |
| 10 | 4,017.1 | 4,029.1 | 5,970.1 | 1,266 | 4,263.0 |
| 14 | 4,519.4 | 4,519.4 | 4,774.2 | 0 | 4,704.4 |

For these four, the highest target lies **16–35 native cells** from the source-reference summit, often over much lower reference ground. At lone 10, for example, the reference summit is at global `[3099,4267]` with a **4,029.1 m local ceiling**, while the highest target is at `[3087,4234]` with **5,970.1 m** ceiling but **1,504.3 m** reference height. The prepared start at the reference summit becomes **5,969.1 m**, exceeding its own ceiling by **1,940.1 m**. The five-step final maximum is **4,263.0 m** at a cell whose own target/ceiling is 4,263.0 m. Similar local-target equality holds at each of the four reported final maxima. This makes the built-in global-target failure a poor test of the approved local rule; it does **not** itself establish that the finished mountains have acceptable relief, crest position, H7 morphology or drainage.

The saved report marks **four** `one_summit_per_lone` failures, while **26** components' final maxima are more than 1 m below their component maximum targets. The difference follows Stage D v43's two gate branches: a tight near-top cluster compares with the component-wide maximum, while a spread-out near-top cluster compares each near-top cell with its own local target. The four red rows have `height_off_target` and near-top spread zero. Thus the gate is inconsistent under a nonuniform local-target field. The author-approved local rule calls for one consistent local-target reading, with separate one-summit, prominence and physical-shape checks.

## Mechanism and author ruling

Stage D v54 lines 2420–2458 seed a lone cone on a neighboring upland background. Its summit height uses `max(lone_target)` for the **whole connected component**, but the cone is written into cells with **different local ceilings**. The saved source respects every local ceiling; the prepared start does not. The five-step raw model inherits this high terrain before Stage D's final soft ceiling and clamp at lines 4259–4280 cut it down. The final clamp can make the output satisfy `ceiling_zero_exceedance` while erosion has already seen an oversized start. This is a Stage D numerical/geographic interface defect; changing only the gate would hide the input problem. The source's R135 pointwise variation was known and approved as a watch item; it should not be rewritten merely to satisfy this driver.

**Author ruling, verbatim, 25 October 2026:** **“Keep each summit tied to its local base and height limit (recommended)”**. Apply R135 pointwise. A high permitted flank elevation is not a demand to raise the original summit to that flank's maximum. This resolves the geographic choice for the next code proposal. It preserves the verified Carry and full-native Stage C field as inputs. Any later visual change still needs author review.

## Critical-path repair proposal; no code run released here

1. Extend the installed Stage D line through its parent-pinned patcher. First bound the opt-in plateau-lone cone against **each cell's own** finite ceiling before it changes the prepared start. The flag-off path must be byte-exact to v54. Add a source-derived assertion that no unprotected class-5 prepared-start cell exceeds its local ceiling. This is the terrain-math lever; qualify it first on an exact Carry crop containing a complete affected lone, then on the saved complete-group window.
2. In a separate same-line version, make the one-summit height gate use the realized summit's **local** target for both compact and spread-out tops, while keeping the spatial one-summit and prominence checks. Its terrain arrays must be byte-identical to the preceding version. Test a nonuniform target positive case and a deliberately under-target negative control; a green gate alone is not physical acceptance.
3. Compare start, raw and fitted arrays and morphology before accepting the changed terrain. Preserve all old v54 diagnostic artifacts as evidence; do not relabel them as accepted. R04 front relief, H7 all-lones, pass/catchment and full LP remain held. Record any natural enclosed basins for the later hydrology stage under the author's <250 km² direction.

The first code cycle should price two focused one-worker code-path trials and at most one repeat of the measured **127.842-second**, **107.1 MB** complete-group prefix after the local bound passes; it must carry its own §2.3 points-exhausted confirmation and §3 resource/recovery gates. If the local-bound premise is wrong, these incomplete trial outputs and minutes of compute are reopened; **zero approved Carry tiles, full-native source arrays, P5 historical terrain or GIS data** are invalidated. A full-duration R04 or whole-LP launch remains separate. The alternative of spreading the high flank rise through each whole lone was **not** selected; it would alter Stage C geography, snowline exposure and dependent source/terrain results.

**§7 wall-clock spent:** roughly six minutes of read-only code, ruling and saved-array review; exact start time not captured.
**§7 compute and disk consumed:** three short saved-array scans, each seconds; no producer run and no terrain output; this Markdown record only.
**§7 files added:** this record and an author-queue entry; no new code, arrays or plate.
**§7 product value:** the four red peaks are now traced to a widespread Stage D local-ceiling conflict and an inconsistent gate, with the author’s geographic interpretation bound before repair.
