# Cëaroi S12 handoff for Opus (written 2026-09-24, end of S11; integrator-maintained, R14-5)

**Who this is for.** The next session, run at the Opus level (R84-2), continuing the physical-model track. Read
this file first, then the documents in §1 in the order given. Nothing below is a substitute for them.

**Where the project stands in one paragraph.** The topography of record (heights v14 / LP v16) has approved
coastlines, ranges, lakes and channels, but its mountains are domes (height = distance to the stamp edge) and its
plains are planar ramps: measured 5–10× short of the reference relief texture at continent scale. The author has
ruled (R82–R84) that the topography is not final until it carries reference-grade fine detail on every sheet and
world island, that the fix is a physical carve consumed by L3 and L8 (the climate loop is not re-run for it), that
the lake shores and sea coasts are feathered organically without massive change, that drawn lake islands are kept
and none invented, and that the fix is architected and conducted at the Opus level. The architecture is written;
the method is proven on two windows; **no production generation of the new topography exists yet.** The wind-model
repair (winds v10) is built and proven as a candidate and is deferred with pass 3 until the topography is signed
off (R83). Production climate is still R71-2 / freeze v16 with pass-1 L8; pass 2 (levers A–D) is experiment-only.

---

## 1. Read first, in this order

1. **`prompts/CEAROI_MASTER_PROMPT_physical.md`** — the law for this track. §1 (Opus plans, subagents produce and
   never ratify, pre-flight before wide compute, show every intermediary), §2 (art vs geography: ASK, do not decide),
   §2b/§2c (habitability read-out and drift flags), §3a (search prior work; analyse, report, wait), §3b (map-derived
   numbers are invalid until re-derived), §3d / R73-1 (every generation tracked), §5 (±3% on authored numbers),
   §7 (plates: tint × hillshade, 1:1 crops), §8 (middle-ground option), §9 (track debt).
2. **`AGENTS.md`** — the project index: the ruling chain (R2 → … → R84), the S11 entries at its head, the
   coordination files. Integrator-only files are listed there (R14-5).
3. **`AUTHOR_RULINGS_2026-09-24_R84.md`**, then **R83**, then **R82** — the three rulings that define this work
   (in that order: the latest wins; R84 amends nothing in R82/R83 but adds the shoreline stage and the Opus level).
4. **`CEAROI_S11_TERRAIN_DETAIL_ARCHITECTURE_2026-09-24.md`** — THE WORK PLAN: stages A–I, the data contract, the
   family recipes, the gates, the order of work, and the assumption each stage runs under until its ADQ is answered.
5. **`CEAROI_S11_MOUNTAIN_FIDELITY_PLAN_2026-09-24.md`** — the diagnosis (measured), the prior-work table (§3a), the
   method fork and the seven proof runs (§4), the per-sheet inventory and cost (§6), the references requested (§7).
6. **`AUTHOR_DECISION_QUEUE.md`** — batch 5 (ADQ-75…83) is what the author must answer before the mountain stage
   runs at production scale; batch 4's plains items (ADQ-55 plains lever, ADQ-70…73) stand; batch 3 (ADQ-67…69, the
   wind decisions) is deferred by R83. **Ask them; do not decide them.** Every stage in the architecture states the
   assumption it runs under meanwhile.
7. **`CEAROI_S11_CARVE_PILOT_DOSSIER_2026-09-24.md`** (+ `CEAROI_S11_CARVE_DOSSIER_2026-09-24.md`) — the plains /
   floor / lake-bed pipeline (`l3_carve_windows_v5.py`), its five versions, its gates and its decision plates; it
   becomes Stage F of the architecture.
8. **`CEAROI_S11_WIND_REPAIR_DOSSIER_2026-09-24.md`** — winds v8→v10 (G01/G02 repaired, the balance turning, the
   boundary layer, the air2d thermal anomaly, blocking, the free wind for L6), the ladder, the Earth anchors; deferred
   by R83 but it is what pass 3 will run on.
9. **`CEAROI_S11_HANDOFF_2026-09-23.md`** — the S10→S11 handoff: §0 the climate state, §1 the original carve brief,
   §2 preservation, §3 L9, §4 the world map, §5 the globe, §6 the debt register, §7 the project map. Still the
   authority for §2–§7.
10. **`CEAROI_S10_COMPLETE_RECORD_2026-09-23.md`** (§2 is the guide to running every climate layer; §5–§8 the
    mistakes and lessons) and **`CEAROI_S10_COMPLETE_RECORD_2026-09-22.md`** (part 1).
11. **`CEAROI_CURRENT_STATE_MANIFEST.md`** — the ⭐ CURRENT box only; the tables below it are history.
12. **`ChatGPT/environmental_gap_audit_20260923/AUDIT.md`** — the Codex audit; G01–G04 are verified/confirmed
    (dossier 8 above); its §8 data contract is adopted (architecture §0).
13. **`ChatGPT/map_style_synthesis_20260923/STYLE_GUIDE.md`** + `styles_v1.json` — the three render styles the
    author confirmed (R82-6); the globe switches between them.
14. **`CEAROI_SOURCE_LIST.md`** — §3c: check it before asserting physics; §B5 (boundary layer, orographic flow) was
    added this session.
15. **Memory index** `~/.claude/projects/C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding/memory/MEMORY.md`
    — the host pitfalls (an unstable i9-14900F, SuperLU, heredocs, the zero-iteration dilation trap), the
    preservation-gap routine, the model-change method.

**Reference art.** `Review/Cearoi reference images/` (the author's 8K sheets; "flat no grid" = the working source),
`Review/3rd party Reference images/topography and bathymetry/` (44 images; the three 2026-09-24 additions are the
continent-scale targets: `us-topography-map`, `Detailed+Topography+Map+of+Asia`, `shaded-relief-map-of-europe`) and
the eight thematic subfolders (the layer-map style table, carve dossier §6).

---

## 2. The state being carried (exact names)

| what | generation / file | status |
|---|---|---|
| heights of record | `rf1/heights_v14_20260920_v1` (nine sheets), `heights_v14_20260921_v2` (Ela Tarëm), `heights_v16_20260923_v12` (LP, R78-2 rim) via `cearoi_sheet_geom_v2.elev_path()` | approved (R40), **to be superseded by heights v17** |
| partitions | `partition_20260920_v3` (nine), `_v4` (Polnaria), `partition_20260923_v16` (LP) | approved, **to be superseded by partition v17 (Stage G)** |
| districts / targets | `districts_20260920_v10` (chain v10→v9→v8→v7), `district_targets_20260924_v2` (452 instances, 12 ASK rows) | targets awaiting ADQ-73 |
| structure | `opstruct_20260920_v1` (theta, coherence, uplift_blk_m per 96-px block) | approved |
| climate, production | freeze `climate_stage_freeze_20260922_v16.json` (R71-2), loader `cearoi_climate_loader_v1` | production |
| climate, pass 2 | `climate_stage_freeze_20260924_exp_p2c_f7.json`; hydrology `l8_routing_20260924_v16_p2d_<slug>` | EXPERIMENT (ADQ-53 → (b) by R82-5) |
| winds candidate | `l5_winds_20260924_v10_p3c` (+ nulls `v10_null7_p2c` = v7, `v10_null8_p3a` = v8) | EXPERIMENT, deferred (R83) |
| carve pilot | `carve_windows_20260924_v4a` (six windows, plains lever 1), `v4p3` (quiet windows, lever 3), `v5r` (Riftlands floor, release corrected) | pilot; decision plates in `Review/overlays and ai output/S11_carve_pilot/DECISION_*` |
| mountain proofs | `Review/overlays and ai output/S11_mountain_plan/lem_proof_v1…v7` (+ `DECISION_*`), scripts `scripts/_s11_patchers/lem_proof_v*.py` | proof-of-method only (no generation) |
| stitch | `world_stitch_20260921_v1` (LP v15, stale) | to be rebuilt as v2 (Stage I) |
| registry | `registry/GENERATION_REGISTRY_20260924_v3` (refreshed at the end of S11, after the handoff was written), `SET_ASIDE_REGISTER.json` (29 folders) | current |
| patchers | `scripts/_s11_patchers/` (30 files, `PATCHER_MANIFEST.json`) | archived |

**Code built this session (all in `scripts/`, every version kept):** `c1_l5_winds_v8/v9/v10.py` (+ `test_c1_l5_winds_v8/v9/v10.py`,
`c1_l5_winds_v8_null_check_v1.py`, `c1_l5_winds_null_check_v2.py`, `c1_l5_winds_plate_v1/v2.py`),
`cearoi_carve_families_v1/v2.py`, `l3_carve_windows_v1…v5.py`, `l3_district_targets_v1/v2.py`; patcher-built and NOT
yet run: `c1_l6_precip_v11.py` (free wind for uplift; `make_l6_v11.py`).

---

## 3. The order of work for S12 (the architecture's "order of work", with the gates that stop it)

0. **Settle the open ADQs with the author** (batch 5 first; then batch 4's plains items). Post the pre-flight
   (scope, assumptions, cost) before any full-sheet run (master prompt §1). Each stage below names the assumption it
   runs under if the author has not yet answered.
1. **Stage G pilot on LP** — `l3_shoreline_feather_v1.py`: feather the sea coasts and lake shores (the Carrand system
   with its 11 drawn islands, the fjordland, the Minith throat held); three amplitude plates (0.5× / 1× / 2× of
   0.25 world cell RMS); the per-body area ledger; the island count per lake unchanged. Author picks → **partition
   v17** rollout to all eleven sheets (sequential tracked runs), each with its diff plate.
2. **Stage A** if ADQ-81 allows: `c1_dem_anchors_v1.py` on ETOPO 2022 → `rf1/dem_anchors_20260924_v1/anchors.json`
   (per-family band relief, valley spacing, divide continuity, the dissected-vs-hull mean deficit). Opus subagents
   may compute the per-window statistics with cited numbers; the integrator spot-checks.
3. **Stage B** — `cearoi_erosion_v5.py`: `uplift`, `ceiling`, `stop`, `acc_crit_km2`, per-family D; **null
   regression** (uplift None, ceiling None, acc_crit 0) = v4 bit-for-bit on the v14 LP pilot inputs; the synthetic
   fixtures (steady-state slope within 2%, ceiling bit-exact, protection bit-exact) in `test_cearoi_erosion_v5.py`.
4. **Stage C** — `l3_uplift_field_v1.py` (+ derivation 46): U, K, z_start, ceiling, family raster per sheet from
   partition v17, ranges, v13, districts + targets v2, OP-STRUCT; the family recipe table of architecture §C.
5. **Stage D pilot on LP + Ela Tarëm** — `l3_mountain_lem_v1.py`: grow, balance, per-range rescale, ceiling, lone
   identity, gates, plates at the R21 anchor sites and the six pilot windows beside the references, long profiles.
   The ADQ-55 amplitude candidates become (K, U, acc_crit, D) candidates per family. **Author sign-off.**
6. **Stage E** — `l3_glacial_v1.py` (scope ADQ-83), on the pilot sheets first.
7. **Stage F** — the carve pilot pipeline as a sheet driver (`l3_carve_sheet_v1.py` from `l3_carve_windows_v5.py`):
   plains pre-relief, dissection, meanders, fans, floors, lake beds, deltas; its mountain sub-stage retired.
8. **Rollout** D→E→F on the nine sheets, overnight batches (≈ 15–25 h engine time, one tracked run at a time), each
   sheet's plates for the author's sheet sign-off → **heights v17** of record.
9. **Stage H** — the world-island sheets (after ADQ-77/78): `l3_island_sheet_v1.py`; Titha per R45-5.
10. **Stage I** — `c1_world_stitch_v2.py`, physics mask v2, the L8 stage-B re-route on every sheet and island (route
    driver v16 on the pass-2 climate), the connectivity and Titha rechecks, the preservation routine, the registry.
11. **Then** the deferred wind decisions (ADQ-67…69), the L8-side repairs (G03/G04/G06) and pass 3 on winds v10 and
    the new topography (R83; the wind dossier §6 is the pre-flight), the S11 handoff's §2 preservation, §3 L9, §4 the
    32,768 × 15,360 map and continent images (three switchable styles), §5 the globe.

**Gates that stop the chain (architecture):** protection bit-exact · ceilings zero exceedance · at-ceiling share
< 5% per range · shoreline area ±0.5% per body · lake–sea contact zero · drawn-island count per lake unchanged ·
outlet-connected 1.0 · band relief per family inside the Stage-A band (or the author-signed pilot band) · one summit
per lone · block-mean report written · PROVENANCE.json present. A red gate refuses the generation; the folder is set
aside (`_FAILED_aN`), never deleted.

---

## 4. Standing reflexes (unchanged; the ones that bit this session are starred)

1. Every producer through `c1_tracked_run_v2.py --authority "<ruling>" --why "<reason>" -- <producer> <args>`; **one
   tracked run at a time**; a chain's done-check requires `PROVENANCE.json`; failed folders → `_FAILED_aN`.
2. Never overwrite a generation; never edit a producer in place — a new `_vN` via a patcher written as a file
   (★ inline Python in the shell broke twice); patchers into `scripts/_s11_patchers/` with `archive_scratchpad_v1.py`
   at the end of every block (★ 30 files this session).
3. A null regression for every new code path (★ winds v8/v9/v10 each proved bit-exact against their predecessor
   before their new option was judged).
4. The host is unstable (★ one native crash mid-fixture this session); retry, and adopt only what a second run or a
   reference reproduces exactly.
5. Plates before tables; fixed light, 1:1 and a coarse view, beside the reference at matched km/px (★ the per-image
   percentile normalisation in `cearoi_render_v1.hillshade01` makes contrast incomparable across plates: use a fixed
   transfer for comparisons, as the proof plates do).
6. ★ `scipy.ndimage.binary_dilation(iterations=0)` dilates to the whole array; guard every derived iteration count;
   run per-feature transforms on a bounding box.
7. ★ Engine units: accumulation is in km², distances in m; the v14 K table (4–6e-6) is a texture pass, three orders
   below the balance regime (architecture §B). Do not reuse it for landscape evolution.
8. End every block with the preservation routine: archive the scratchpad; backfill sidecars for anything made outside
   the wrapper; run `_s10_patchers/provenance_audit_pass2.py`; run `c1_generation_registry_v5.py`, then
   `c1_set_aside_register_v1.py`.
9. Canon is edited only in the one-pass update after sign-off (R52-5). No climate number is canon yet.
10. Subagents (Opus only on this track) produce material with inline sourcing; the integrator spot-checks and
    ratifies; no subagent writes a generation, a ruling, canon, the manifest or this file.

---

## 5. Open debt carried (beyond the ADQs)

The wet overshoot and the 10 deficit great lakes (pass 3); the L8-side repairs G03 (PET pressure), G04 (terminal-lake
budget), G06 (ET lake 2's declared source); the Riftlands falls notches (exception-ledger rows, ADQ-72); lone-mountain
and plateau LEM recipes (proof v7 flat-topped the lones); the valley-spacing controls (`acc_crit`, D); the four
direct-path reads (M2); the freeze tool's stale "D08" authority string; the terrain-freeze library drift; the R7/b1
working-copy removal (author's decision); the hardware test; ADQ-6/26/31/32 and the gazetteer rows; the 32,768 ×
15,360 size confirmation (ADQ-57a).
