# Cëaroi S12 — topography and erosion build: audit trail

Opened 2026-09-25 by the integrator (S12, Opus) under R93-5, the author's instruction to "preserve data and
intermediates and an audit trail of decisions, fixes, successes, and issues". It is a living document, updated as the
work proceeds. The numbers live in the dossier (`CEAROI_S12_STAGES_G_A_B_DOSSIER_2026-09-24.md` §11–§13); this file is
the trail.

## 0. The governing specification (the author, 2026-09-25, verbatim in substance)

The objective: *"produce a continuous, physically legible landscape with the references' hierarchy of ridges, valleys,
tributaries and trunk rivers, while retaining Cëaroi's authored heights and illiriac sharp relief. Detail must remain
convincing at continent, regional and native-pixel scales. Numerical gates and visual acceptance are both required."*

Its fourteen points, condensed (the full text is in the session transcript of 2026-09-25):
1. **Authority.** Start from the latest authority and record the exact build.
2. **References.** Use each for what it demonstrates; ETOPO for quantitative comparison at equal scale, mask and light;
   never elevation from image brightness.
3. **Landforms before texture.** Stage C → D → E → F kept; seeded heterogeneity, not pixel noise.
4. **Family geometry.** Different families, different geometry; calibrate the families that have not passed.
5. **Heights and relief.** Keep heights and illiriac relief; fix causes, never diffusion (R93), smoothing, clipping or
   noise; recheck drainage and seams after every rescale, ceiling or restore.
6. **Resolution is physical.** Physical units; report feature widths in cells; verify what survives the fine-axis
   return; mark under-resolved bands; grid-bias checks with rotated fixtures.
7. **Continuity.** No cut-outs, steps, rectangles, rings or tile seams; re-verify tiling independence with the
   uplands.
8. **Terrain, water and display agree.**
   - Re-route after every operation.
   - Report raw vs conditioned surfaces and their difference.
   - Long profiles.
   - Valid outlets; endorheic systems and the Riftlands stay as they are.
   - Potential drainage lines vs perennial and seasonal rivers.
9. **Connected reaches.** Graded then rerouted; bends and widths vary with discharge, confinement, slope and family;
   oxbow scars placed where bends were; fans and deltas connected; distributaries remain geomorphic candidates until
   flow splits are modelled.
10. **Fjords as a regional landscape** (R94–R99).
    - Branching troughs connected to the drawn fjords.
    - Cross-sections and upland remnants validated.
    - Mean and high-point profiles shown before and after Stage E.
    - Trough lakes stay infilled; the shoreline is unchanged.
    - Sironia and Maris extents stay open.
11. **Plains, islands, canyons, super rivers** (R96–R99).
    - Titha and the authored islands take precedence.
    - Cliff shares by physical coastline length, with mainland and islands reported separately.
    - Super rivers as whole systems with headwater-to-mouth profiles.
    - Canyons with an organic perimeter, outlet, side canyons, benches and remnants — not a pedestal with a groove.
12. **Bathymetry and water.** Keep them coherent; keep bed, water level, ice surface and ice thickness distinct;
    render-only lake beds are never the drainage surface.
13. **A review set that can expose failure.**
    - Overview, catchments, 1:1 crops, neutral hillshade, tint and the routed network.
    - Regression, transition, seeded and worst sites.
    - Earth DEMs at equal scale.
    - Drainage density as channel length per area.
    - Reach, order, spacing and sinuosity distributions.
    - Tolerances frozen before use.
14. **Completion means demonstrated fidelity.** Named defects stay named; bounded proofs come before rollout; keep
    every generation, checkpoint, hash, seed and plate; each fix is recorded as symptom → cause → change → evidence →
    limits.

## 1. Authority reconciliation and the exact inputs

**The rulings chain in force:**
- R85–R92 (S12);
- R93 (`AUTHOR_RULINGS_2026-09-25_R93.md`);
- R94 (`_R94.md`);
- R95–R99 (`_R95_R97.md`, which carries R95, R96, R97, R98 and R99).

AGENTS.md was brought up to R99 on 2026-09-25 (entry S12-6).

**Status vocabulary:**
- **approved:** signed off by the author;
- **candidate:** built, and awaiting sign-off;
- **superseded:** kept as a record;
- **in development:** code, or a scratch output not yet tracked.

**Inputs to the S12 fix round** (for LP and Ela Tarëm unless stated):

| input | generation | status |
|---|---|---|
| partition + heights of record | `partition_20260924_v17d_lp` (`lp_elev_feathered.npy`); `partition_20260925_v17e_ela_tarem` | approved (R86/R87, R90-3 promotions) |
| pre-feather heights (for the feather band) | LP `heights_v16_20260923_v12` (R78-2); ET `heights_v14_20260921_v2` (R39) | approved |
| v13 base, protection bits, cliff arcs, channel mask | LP `heights_v13_20260920_v3`; ET `heights_v13_20260921_v5` (`*_elev_v13_aux.npz`) | approved (R40 lineage) |
| ranges / owners | LP `ranges_20260918_v3`; ET `ranges_20260925_v4_ela_tarem` + `partition_20260925_v17e_ela_tarem/promotion.json` | approved (R90-3) |
| range types and fronts | `range_types_ruled_20260925_v4`; atlas `range_atlas_20260924_v1` | approved (R89/R90) |
| districts | the loader chain `cearoi_districts_loader_v1` (purpose terrain; LP resolves to v9/v10) | approved |
| glacial overlay | `glacial_overlay_20260920_v1` (R33-1) | approved |
| Earth anchors | `dem_anchors_20260924_v1`; `etopo2022_windows_20260924_v1` | approved (R85) |
| hydrology forcing (runoff, river class, Q, rcv, lake flags, SWE) | `l8_routing_20260924_v16_p2d_{lp,ela_tarem}` | **experiment status** (pass 2, ADQ-53). Every use here is provisional until the L8 rerouting on the new heights and climate pass 3 |
| climate baseline | R71-2 / freeze v16 | approved; **it does not describe the R94–R99 height changes** |
| marine / bathymetry | `bathymetry_20260922_v7` | untouched (no marine revision is authorized) |
| fjord regions | `c1_fjord_regions_v1`: LP one region (merge 800 km, closing 400 km, wobble 90 km, taper 150 km, axis snapped E–W) | in development (scratch) |

**Candidates and superseded builds in this line:**
- **superseded:** chain L (`uplift_field_20260925_v6_*`, `mountain_lem_20260925_v1_lp`, `glacial_20260925_v1_lp`,
  `heights_v17_20260925_v1_lp`, `plates_v17_20260925_v1_lp`);
- **superseded by R93:** chain L2/L3 (`heights_v17_20260925_v2_lp`, `heights_v17_20260925_v3_ela_tarem`, with their C/D/E
  generations and plates);
- **stopped before completion:** chain M (ET `uplift_field_20260925_v8_ela_tarem` complete; its Stage D was stopped when
  R95/R98 arrived). Its partial tracked runs are in the RUN_LEDGER.

## 2. Code inventory (S12 topography and erosion)

Every production run stores its whole code closure content-addressed in `registry/code_store/` (tracked runner v2).
Patchers and in-development edits are in `v3_new_world/modeling/scripts/_s12_patchers/`; inserted code blocks are in
`_s12_patchers/blocks/`; scratch probes and test drivers are in `_s12_patchers/scratch_2026-09-25/`.

| stage | script (current) | lineage | purpose |
|---|---|---|---|
| C | `l3_uplift_field_v9.py` | v2 → … → v9 (patchers `make_uplift_field_v4…v9`) | uplift / erodibility / channel-initiation / diffusion fields; R91 margins; enclosed holes; the upland regions (R94/R95/R98) |
| D | `l3_mountain_lem_v10.py` | v1 → … → v10 (patchers `make_mountain_lem_v8…v10`) | landscape evolution on group tiles; isotropic fine-axis tiles; rescales; upland fitting; chunked checkpoints |
| engine | `cearoi_erosion_v6.py` (kernels from v4) | v4 → v5 → v6 | implicit stream power, uplift, per-cell channel initiation, nonlinear diffusion (illiriac K × 0.75, S_c 45°) |
| E | `l3_glacial_v2.py` | v1 → v2 (`make_glacial_v2`, edits `edit_stageEF_*`) | glacial troughs, overdeepening, cirques, infill; fjord trough set |
| F | `l3_plains_stage_v3.py` | v1 → v2 → v3 (`make_plains_stage_v2/v3`) | plains pre-relief B 3, variety (R98), canyons (R99), dissection, fans, floors, meanders, conservation, deltas, super rivers (R97), cliffs (R96), lake beds |
| regions | `c1_fjord_regions_v1.py` | new | fjord regions: axis, position along the axis, inland taper |
| plates | `plates_sheet_build_v2.py`, `plates_review_v1.py` | v1 → v2 | sign-off and review plates |
| scores | `c1_v17_window_score_v1.py` | new | the confirmation instrument on full-sheet crops |
| chains | `c1_s12_chain_{l,l2,l3,m}_v1.sh` (copies in `_s12_patchers/`) | | the tracked run order |

The sha256 manifest of the whole script set is written at each milestone (§7).

## 3. Decisions (rulings and ADQs)

| date | ruling | decision |
|---|---|---|
| 2026-09-25 | R91 (ADQ-97) | circle margins become foothills or hinterland, informed by their surroundings |
| 2026-09-25 | R92 (ADQ-98) | GO; "build full sheet, include plains uplifts, cliffs, carving, and all" |
| 2026-09-25 | R93 (ADQ-99/100/101) | a fix round; trough lakes stay infilled; the implementation values confirmed; maximum detail with the heights and illiriac relief kept; preserve everything |
| 2026-09-25 | R94 | fjord coasts raised (2,000 / 2,500 → 1,500 / 2,000 → 700 / 1,000 m) and carved to the Scandinavia references |
| 2026-09-25 | R95–R99 | every fjord coast; lone-cluster uplands; cliff shares; super rivers; variety on islands and plains; ET canyon systems |
| 2026-09-25 | spec | the 14-point fidelity specification (§0) |

## 4. Fix log (symptom → cause → change → evidence → remaining limits)

- **F1 — Hills pressed flat against their cap.**
  - *Symptom:* hills sat 99 m above record, nearly all at the cap (window test 1).
  - *Cause:* the free hill relief is 20–50× the authored R19 variance.
  - *Change:* driver v6 rescales each hill component to its record p99 (clip [0.002, 5]).
  - *Evidence:* at-cap share 0.4–1.6%.
  - *Limits:* hill texture depends on the hill channel-initiation area (R93: 10 km²).
- **F2 — Below-base amplification.**
  - *Symptom:* a lone at 1,010 m reached −81 m.
  - *Cause:* the linear rescale also scaled growth below the component base.
  - *Change:* rescale only the part above the base; floor at min(start, 1 m), capped at the ceiling (driver v7).
  - *Evidence:* land-above-sea gate green.
  - *Limits:* none known.
- **F3 — Cirques below sea level; pre-existing hollows listed as basins.**
  - *Change:* cirques only at or above 500 m; basins only where the pass deepened the fill; the local metric.
  - *Evidence:* Stage E gates green.
  - *Limits:* the created-depth report was fixed in E v2.
- **F4 — 270 m trunk valleys on mountain-district plains.**
  - *Cause:* the pilot capped depth before the ×3 lever.
  - *Change:* cap after the lever at 2 × the partition cap (180 m).
  - *Limits:* the value is ruled (R93-3).
- **F5 — Isolated block deficits survived the conservation.**
  - *Cause:* σ-1 smoothing of the block corrections.
  - *Change:* iterative aligned-block conservation.
  - *Evidence:* plains block p99 of 48 m on a sliding 64 km window.
- **F6 — E-W combing on high-latitude sheets.**
  - *Symptom:* lones striped E-W; ranges hatched.
  - *Cause:* the native cell is up to 2.4:1 (0.93 × 2.25 km). With free incision (acc 0) and channel spacing near
    the coarse cell, D8 aligns the network to the short axis.
  - *Change:* lones take their family's initiation area; Stage D tiles run isotropic; v9 made them isotropic at the
    FINER axis.
  - *Evidence:* probe 4 comb index 0.40 → 1.06–1.12; plates.
  - *Limits:* E and F still route on the native grid (see D5).
- **F7 — Square pits inside ranges.**
  - *Cause:* brush gaps and their plain cores sat in an uplift funnel (the dome prior treated gaps as edges); D8 drew
    straight radiating lines on the smooth funnel floor.
  - *Change:* enclosed holes (≤ 1,000 km²) continue the range; hole-filled q; closing of the v13 dips; funnel fill.
  - *Evidence:* plates.
  - *Limits:* the v6/v7 fill left rings and square plateaus, fixed in v8 (F11).
- **F8 — Parallel E-W foothill channels.**
  - *Cause:* the planar exponential uplift ramp plus the dense 6 km² initiation area.
  - *Change:* seeded ramp noise (±50% / ±30%), 15 m start roughness, 12 km² initiation (Stage C v7).
  - *Evidence:* front plates.
  - *Limits:* none known.
- **F9 — One Riftlands hill broke the ceiling gate.**
  - *Cause:* the floor exceeded a negative ceiling.
  - *Change:* the floor is capped at the ceiling (driver v7).
- **F10 — A twin-topped ET lone (two tops 0.5 m apart, 43 km apart).**
  - *Change:* driver v8 lowers secondary tops within 1 m of the summit and more than 5 km away by 1 m.
  - *Evidence:* gate green.
- **F11 — Rings and square plateaus around filled gaps.**
  - *Cause:* the 49-px square grey closing.
  - *Change:* normalized Gaussian interpolation with a smoothstep blend (Stage C v8).
  - *Evidence:* pending the v9/v10 plates.
- **F12 — Comb in dissected uplands; D8 diagonal texture.**
  - *Cause:* the 6 km² initiation area (about 2 px).
  - *Change:* ≥ 10 km² for dissected, volcanic and hill ground (Stage C v8).
  - *Evidence:* pending.
- **F13 — Straight D8 channels on mountain-district plains.**
  - *Cause:* recipe pre-relief 0.
  - *Change:* the intermontane pre-relief floor (Stage F v2).
  - *Evidence:* pending.
- **F14 — Patchy fjord districts.**
  - *Symptom:* the D15 marks are 96-px blocks with gaps; the upland would have been a checkerboard.
  - *Change:* gap-filled organic region (closing 400 km, wobbled outline 90 km, taper 150 km).
  - *Evidence:* the regions plate.

## 5. Successes

- **Calibration holds on full sheets.** The v2 full-sheet builds kept the ADQ-96 calibration on all three calibrated
  windows (relief-relative ratios):

  | window | 2–6 km | 6–15 km | 15–40 km | hull |
  |---|---|---|---|---|
  | LP himalayan | 0.97 | 0.93 | 0.88 | 0.93 |
  | LP alpine | 0.99 | 0.89 | 0.95 | 1.02 |
  | ET alpine | 0.82 | 0.87 | 1.11 | 0.82 |

- **Hard gates green** on LP v2 and ET v3 in every stage:
  - protection bit-exact;
  - ceilings;
  - one summit per lone;
  - outlet connectivity;
  - cliffs bit-exact (R23-3 shares met: 4.49% and 3.99%).
- **The Riftlands floor** was released and carved.
- **Stage D group tiling with checkpoint resume** survived repeated host crashes.

## 6. Named defects (open until resolved or accepted)

- **D1 — Fjord family over-dissected** on the LP fjord window (1.48 / 1.16 / 1.52, hull 0.58), never calibrated. Now
  superseded in scope by R94's fjord upland; to be re-measured.
- **D2 — Dissected, volcanic and hill texture** (the F12 fix pending evidence).
- **D3 — Straight channels on mountain-district plains** (the F13 fix pending evidence).
- **D4 — Filled-gap rings** (the F11 fix pending evidence).
- **D5 — Stages E and F route on the native anisotropic grid.** Their channel geometry can still align with the raster
  axes at high latitude; this must be checked (spec point 6).
- **D6 — Final routing is not yet re-derived.** No raw-versus-conditioned surface report exists yet (spec point 8).
- **D7 — Distributaries, anabranches and oxbows are geomorphic candidates**, not validated active waterways (spec
  point 9).
- **D8 — Stage D cost at the fine axis.** At LP north (fine grid 0.93 km) window tiles take about 0.8 s per step and
  run to the 600-step cap. A full-sheet fine solve of the fjordland would take about 17 h, so a two-phase refinement is
  being evaluated.
- **D9 — Titha and other authored islands must be excluded** from the generic R98 island recipe (spec point 11). The
  current Stage C v9 does not yet exclude them.
- **D10 — Cliff shares are measured in coastline PIXELS**, not physical coastline length (spec point 11).

## 7. Data and intermediates

To be completed at each milestone: the generation list with status, the Stage D tile checkpoint archives (moved from
the session scratchpad into `intermediates/archive_s12_20260925/` by a tracked archiver), and the code sha256 manifest.
