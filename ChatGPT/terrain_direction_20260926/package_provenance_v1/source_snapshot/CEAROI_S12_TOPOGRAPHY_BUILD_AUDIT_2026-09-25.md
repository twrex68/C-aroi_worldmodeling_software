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
`_s12_patchers/blocks/`; scratch probes and test drivers are in `_s12_patchers/scratch_2026-09-25/` and `_s12_patchers/scratch_2026-09-26/`.

| stage | script (current) | lineage | purpose |
|---|---|---|---|
| C | `l3_uplift_field_v15.py` (ET), `_v14.py` (LP) | v2 → … → v11 → v13 → v14 → v15 (v12 rejected, F26; patchers `make_uplift_field_v4…v15`; blocks `uplift_v9_uplands.txt`, `uplift_v11_canyons.txt`, `uplift_v13_canyons.txt`) | uplift / erodibility / channel-initiation / diffusion fields; R91 margins; enclosed holes; the upland regions (R94/R95/R98); v10 upland pass cols and the authored-island exclusion; v11 the R99 canyon plateaus with antecedent trunks; v13 the entrenched-meander canyon course, outline, rough start, varied caprock, islands with size-scaled peaks and highland centres, `--lc-sigma-km`/`--lc-k`; v14 the 2,000 m cap on stamp-less islands; v15 `--canyon-apron` and `--hole-max-margin-km2` |
| D | `l3_mountain_lem_v13.py` (ET), `_v14.py` (LP) | v1 → … → v14 (patchers `make_mountain_lem_v8…v14`; block `lem_v13_gorge.txt`) | landscape evolution on group tiles; isotropic fine-axis tiles; rescales; upland fitting; chunked checkpoints; v11 parallel tiles; v12 the transient (raise-then-carve) uplands, plateau stamps, canyon base level and strata benches; v13 the soft ceiling, the canyons' inner gorge, family roughness v2; v14 the one-summit rule for plateau lones |
| integrity | `l3_drainage_integrity_v3.py` | v1 (window test, superseded) → v2 → v3 (`make_drainage_integrity_v3`) | the hybrid breach-fill flood; sanctioned Riftlands and endorheic basins; the seal ring; residual list; v3 water gaps through mountain barriers ≤ 800 m |
| QA | `c1_terrain_routing_qa_v2.py` | v1 → v2 (`make_terrain_routing_qa_v2`) | raw vs conditioned surface, network, agreement, density, orders, grid alignment, seams; v2 sanctioned/unresolved/other conditioning and long profiles |
| baseline | `c1_alignment_baseline_v1.py` | new | the Earth baseline (ETOPO anchors) for the QA's grid-alignment index and drainage density |
| engine | `cearoi_erosion_v6.py` (kernels from v4) | v4 → v5 → v6 | implicit stream power, uplift, per-cell channel initiation, nonlinear diffusion (illiriac K × 0.75, S_c 45°) |
| E | `l3_glacial_v2.py` | v1 → v2 (`make_glacial_v2`, edits `edit_stageEF_*`) | glacial troughs, overdeepening, cirques, infill; fjord trough set |
| F | `l3_plains_stage_v6.py` | v1 → … → v6 (`make_plains_stage_v2…v6`; blocks `plains_v3_*`, `plains_v4_super_rivers.txt`) | plains pre-relief B 3, variety (R98, domain-warped in v4) with the v4 antecedent carve, dissection, fans, floors, meanders, conservation, deltas, super rivers (R97, v4 traced on this surface), cliffs (R96, v4 by physical length), lake beds; the v3 canyon stamp is legacy; v5 the carve's land floor; v6 the spread bounded by the channel bed and the land floor after the super rivers |
| regions | `c1_fjord_regions_v1.py` | new | fjord regions: axis, position along the axis, inland taper |
| plates | `plates_sheet_build_v3.py`, `plates_review_v1.py`, `plates_fjord_review_v1.py`, `plates_before_after_v1.py` | v1 → v2 → v3; before/after new | sign-off plates (v3: `--heights` plates the final post-integrity surface), review crops beside ETOPO, the R94 fjord review (profiles by t, cross-sections, the Scandinavia posters) |
| scores | `c1_v17_window_score_v1.py` | new | the confirmation instrument on full-sheet crops |
| review | `c1_review_sites_v1.py`; scratch `texture_coherence_probe.py`, `v3_summary.py` | new | review sites chosen from the build; the texture-coherence measure against the ETOPO ranges (F30); one-page numbers per set |
| chains | `c1_s12_chain_{l,l2,l3,m,n,n2,n3,n4,n5,p,q,p2,q2,q3}_v1.sh` (copies in `_s12_patchers/`) | | the tracked run order; the candidates come from p2 (ET) and q3 (LP) |
| handoff checks (2026-09-26) | scratch `r07_measure.py`, `../scratch_2026-09-25/fjord_metrics.py`, `hill_cap_check.py` (new), `make_archive_catalogue_v2.py` (new); `_s12_patchers/archive_scratchpad_v2.py` (new); `c1_archive_scratch_data_v1.py`; `c1_generation_registry_v5.py` | new | the F30 measurements, the LP v5 fjord band, D27, archive catalogue v2, the patcher manifest over subfolders, the archive top-up, registry v2 |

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
- **F15 — Closed depressions everywhere, and a breach stage that could not remove them (spec point 8).**
  - *Symptom:* the routing QA found 12% of the record's land in closed depressions, 11% after Stage D and 21% after
    Stage F (LP window). The first integrity stage (`l3_drainage_integrity_v1`) left 1.76%, and its V widening
    touched no cell.
  - *Cause:*
    - v1 carved along steepest paths of the epsilon-filled surface, which are straight lines across flats.
    - The R12 lake seal ring was locked, so every valley reaching a lake stayed dammed.
    - Riftlands sub-basins were treated as defects.
    - The widening half-width never exceeded one cell.
  - *Change:* `l3_drainage_integrity_v2`:
    - A hybrid breach-fill priority flood (after Lindsay 2016) takes the smallest entry raise that keeps every cut
      ≤ 150 m, every fill ≤ 150 m and every trench ≤ 50 km, with a near-flat 0.001 m/km minimum gradient. A trace
      over those limits is abandoned (never partly notched) and listed.
    - Riftlands sub-basins (R80-2: underground river and lake systems) and endorheic basins become sanctioned sinks.
      Nothing is forced to the sea.
    - The seal ring may be lowered only to 1 m above its lake.
    - Locks come from Stage C's own protect field.
    - No widening: at 0.9–2.3 km cells a gorge of ≤ 150 m is narrower than one cell.
  - *Evidence:*
    - Old LP window: depressions 20.7% of land → unresolved 0.48%.
    - ET prototype: 29.5% → 0.87%.
    - Locks bit-exact, floors and caps respected.
    - The routing QA v2 classes all remaining conditioning as sanctioned or declared unresolved ("other" = 0).
  - *Limits:* the unresolved basins it lists come from upstream artifacts (F22, F24), fixed at their source.
- **F16 — Stage D cost at the fine axis (defect D8).**
  - *Change:* driver v11 runs the independent group tiles in parallel worker processes, largest first. Checkpoints
    are written atomically, and a broken pool (host crash) is rebuilt with its unfinished tiles resubmitted. Driver
    v12 adds `--upland-steps`: a tile that is ≥ 90% upland may run fewer steps with its upland clock rescaled, so its
    carving time T is unchanged.
  - *Evidence:* v11 is bit-identical to v10 on a 26-tile window (max difference 0.0) and 3× faster with 6 workers.
  - *Limits:* one giant connected group (a whole fjordland) still bounds the wall time.
- **F17 — The fjord upland was a uniform low-contrast texture (R94).**
  - *Symptom:* on the LP fjord prototype (v10 grow mode) the upland was busy but flat-looking, with no deep valleys.
  - *Cause:* the upland grew from the record plain to near steady state (600 steps), overshooting its ruled relief
    tenfold. The mean fit then scaled it by 0.08–0.12, which flattened every valley wall tenfold.
  - *Change:* driver v12, TRANSIENT UPLANDS, follows the author's own words ("raise heights … then carve"):
    - The upland starts on a raised pre-carve surface.
    - Its erodibility, diffusivity and uplift are time-compressed so it is carved for its own time T (fjord 15 Myr
      after the calibration below, lone clusters 2, islands 2).
    - Knickpoints run inland from the fjords while plateau remnants survive.
    - The fit then scales by about 0.8–0.85 instead of 0.1.
  - *Evidence (coarse calibration on the LP fjord window):* the share of the upland carved deeper than 500 m is
    5.7% at T = 4 Myr, 11% at 8, 26% at 15 and 47% at 25; plates `p12_T_compare*.png`.
  - *Limits:* the fine-grid candidate and its Scandinavia review decide T.
- **F18 — Ring and crater scarps at lone footprints on the plateaus.**
  - *Cause:*
    - Lones were rescaled with their own factor while the plateau around them took the upland fit.
    - Lones ran on the fast clock while the plateau ran on the slow one, which cut a moat at the footprint.
    - Stage C starts lones as low domes (300–900 m), so a plateau lone began flat and was stretched from a valley-floor
      base.
  - *Change:*
    - A lone touching an upland starts as its record cone standing on the plateau, up to its target.
    - It shares the plateau's clock and its local effective fit.
    - It rescales about its footprint-edge median.
  - *Evidence:* the one-summit gate is green (it failed on the first v12 test); no rings on the plates.
- **F19 — Incision stalled on the plateau.**
  - *Cause:* additive seeded noise made closed basins on the pre-carve plateau, which stalled the knickpoints.
  - *Change:* the fjord plateau rises from its nearest water with a steep coastal rise (4 km) plus a gentle regional
    dome (40 km), so every point drains toward water. The 25 km undulation warps the distance (depression-safe); only
    a light 8 km relief is additive.
  - *Evidence:* at T = 8 the share carved deeper than 100 m rose from 21% to 36%.
- **F20 — Authored passes became pits in the raised uplands.**
  - *Cause:* passes (P_PASS) held at record heights (~940 m) inside a ~2,000 m plateau.
  - *Change:* Stage C v10 `--release-upland-passes` releases a pass inside an upland to become a col on the plateau.
    Per R15-8, a pass is judged against its base terrain. LP releases 46 components (9,754 px) and ET 23 (530 px).
  - *Limits:* this is a canon consequence and goes on the author's queue (keep the record heights and carve
    through-valleys to them instead?).
- **F21 — Authored volcanic islands took the generic R98 recipe (defect D9).**
  - *Change:* Stage C v10 matches islands to the island gazetteer's special-geology entries and excludes them. On LP
    that is LP-ISL-017 and LP-ISL-032; Titha (W-ISL-01) is world-only and not on these sheets.
  - *Limits:* LP-ISL-003 and LP-ISL-004 (Anasura) did not match inside the recipe's size range. They are to be checked
    at the rollout.
- **F22 — The R99 canyons were a pedestal with a groove.**
  - *Symptom:* on the ET prototype (Stage F v3) the systems read as lobed discs with rasterised stepped grooves, and
    left closed pits 1.7–2.0 km deep.
  - *Change:* Stage C v11 builds each system as upland type 4 carved by the landscape model (driver v12):
    - an organic, asymmetric plateau (lobed and noise-warped outline; a gentle backslope on the inflow side,
      escarpments elsewhere; low mesa relief);
    - an antecedent trunk river crossing it from the higher plain to the lower, held as base level;
    - side canyons, spurs and remnants carved by the model;
    - strata benches, a function of elevation as flat-lying layers make them.
  - *Evidence:* pending the ET v2 prototype.
- **F23 — The R97 super river was a straight canal ending in a bowl.**
  - *Cause:* v3 took the course from the L8 record path, a D8 line across the flat record plains, and graded a circular
    delta.
  - *Change:* Stage F v4 traces the course on the current surface (largest-area tributary from the mouth) and gives
    it:
    - a smoothed floodplain centreline;
    - quasi-periodic meanders with a wavelength of about 11 channel widths, varying ±30%;
    - oxbow scars at bend apices;
    - a lobate fan delta with wandering distributaries.
  - *Evidence:* pending the ET v2 prototype.
- **F24 — The plains variety made giant closed basins and straight escarpments.**
  - *Cause:*
    - Independent noise lows of up to −170 m over 200 km dammed the lowlands; the largest ET basin was 154,000 km².
    - Terraced lattice value noise drew N-S and E-W escarpments.
  - *Change:* Stage F v4:
    - The variety noise is domain-warped.
    - An antecedent carve keeps the pre-variety trunk channels (≥ 300 km²) on their courses through the rises
      (cut ≤ 350 m, unheld plain only). The dissection then widens them.
  - *Evidence:* pending the ET v2 prototype.
- **F25 — The Stage F v3 report crashed on canyon runs.**
  - *Cause:* the canyon rasteriser's `hw` shadowed the window height, and the report tried to serialise an array.
  - *Change:* renamed in v4. The heights of the failed run were already saved and were unaffected.
- **F26 — Canyon v2 (Stage C v12): a failed attempt, not adopted.**
  - *Aim:* beside the Colorado Plateau ETOPO window at 0.7 km/px, the v11 canyon systems still read as isolated
    tablelands, and the trunk lacked a deep entrenched gorge.
  - *Change tried:* a regional swell (a quarter of the height out to 1.8 R), softer escarpments, stronger entrenched
    meanders, and an inner gorge pre-cut to the trunk floor with four flat benches.
  - *Evidence:* the regional blend improved. But the smooth swell apron and the flat benches carried straight,
    axis-aligned D8 channels (the smooth-ramp failure of F19 and the lone-cluster ramps), and the gorge did not read as
    one deep canyon. Plate `canyon_v12_vs_colorado.png`, scratch `pcan2_D`.
  - *Decision:* chain N keeps v11 with the caprock (F22 as refined).
  - *Limits:* a v13 would need undulation on the swell, sloped benches, and a narrower, deeper gorge.
- **F27 — The dissected ranges combed into straight D8 scratches (defect D2 confirmed on the full ET sheet).**
  - *Symptom:* at 1:1 on the chain N ET plates (ET-R07, y5991 x3461), the dissected family's flanks were fields of
    straight horizontal, vertical and diagonal valley segments. The Andean and alpine ranges branched normally. The
    dissected family is about 40% of ET's range cells.
  - *Cause:* the families without a directional fabric (dissected, plateau, volcanic) start from a smooth dome with
    nearly uniform erodibility, so the network freezes onto D8 lines.
  - *Change:* driver v12 `--family-rough`: seeded 3–12 km start relief (±40 m dissected, ±30 m plateau/volcanic) and
    uplift variation (±30% / ±25%) on those families. No diffusion change (R93-4).
  - *Evidence:* native 1:1 hillshade of ET-R07: the stripe fields are gone (`pdis_hs.png`). ET is rebuilt from Stage D
    in chain N4.
  - *Limits:* the new texture is hummocky, with a weaker nested-valley hierarchy than an Allegheny-type plateau. D14
    (the family calibration) stays open.
- **F28 — Stage F v4 put 28,009 ET land cells below sea level and misreported a protection gate.**
  - *Cause:* the antecedent carve had no land floor. The later floor took min(start, 0.5), and the start was already
    negative. The R99 trunk cells are protected but hold their own graded profile, so the gate compared them with the
    record.
  - *Change:* Stage F v5 floors the antecedent carve at 1 m, keeps the trunk out of the record gate (reported
    separately) and de-duplicates super-river mouths. Chain N's v1 Stage F generations are superseded by v2 (chains N3
    and N4).
- **F29 — Deep intermontane basins behind rescaled ranges (ET south).**
  - *Symptom:* integrity v2 left 0.44% of ET's land unresolved, up to 26,800 km² and 700–1,200 m deep.
  - *Cause:* the Stage D envelope rescale lifts the ranges across the valleys' old outlets.
  - *Change:* integrity v3 lets mountain-class barriers take water gaps up to 800 m (plains stay at 150 m; trenches
    ≤ 80 km). On the chain N ET surface: 0.22% unresolved and 40 gorges deeper than 150 m, listed for review.
  - *Limits:* the root cause is in Stage D; an outlet-preserving rescale is the proper fix (named defect D16). The
    remaining basins are the author's call (ADQ-109).

**The critical review of the v2 candidates (2026-09-26, 00:40-02:00).** The author asked for a critical comparison with
the references before the candidates are shown. The ET v2 plates (chain N4) and eleven window tests found the following;
each was fixed at source in a new producer version (chains P and Q, the v3 candidates).

- **F30 — The v12 family roughness crumpled the dissected ranges instead of branching them.**
  - *Measure (new):* `_s12_patchers/scratch_2026-09-26/texture_coherence_probe.py` — the structure-tensor coherence
    of the high-pass relief (parallel scratches -> 1), on rough ground only, everything resampled isotropically to the
    build's coarse axis; ETOPO anchors at the same spacing: Alps 0.30, Andes 0.29, Himalaya 0.27, Norway 0.36,
    Southern Alps 0.37 (structural: Appalachian VR 0.78; radial: Hawaii 0.48).
  - *Symptom:* ET-R07 v1 0.48 (the comb, F27); v2 0.39 but "crumpled" — no trunk valleys, many small independent basins
    (window 0.40). The Andean and alpine sites were already Earth-like (0.28-0.30). All the comb was set in Stage D.
  - *Cause:* v12's +-30% uplift variation at 12 km put a local uplift high every ~12 km, each with its own radial drainage.
  - *Tests* (R07 window 6060/3480/380x470, `r07_tests/`): start relief only 0.38 (hierarchy kept); + lithologic
    erodibility variation 0.36; K x1 0.38 (a puffy, little-dissected upland); extra uplift noise, tributary-scale noise
    0.38; iso-mode coarse 0.22 (a busy crumpled texture).
  - *Correction (handoff check, 2026-09-26):* the entry first listed "channel heads at 30 km2" and "flat start" among
    the 0.38-0.39 results, but those two tests had not been measured. Measured from the archive with `r07_measure.py`:
    channel heads 30 km2 (test C) **0.515**, WORSE (fewer, wider, rounded valleys running in parallel); flat start (test D)
    **0.407**, no better than the v12 roughness alone (test A, 0.402). All twelve values are in
    `archive_s12_20260925/handoff_checks/r07_measures.json`: A 0.402, B 0.383, C 0.515, D 0.407, E 0.394, F 0.382,
    G 0.224, H 0.380, I 0.360, J 0.381, K 0.385, V13 0.375. The conclusion stands: the levers are start relief and
    erodibility variation.
  - *Change:* driver v13 `--family-rough-v 2`: the start relief as v12, NO uplift variation, and erodibility x exp(0.5 n)
    (16/8/4 km) on the dissected family; tile signature '|fr:2'. Window: 0.375 with the valley hierarchy kept.
- **F31 — Flat summit mesas at every range envelope and on the hill cap.**
  - *Symptom:* white flat squares on the summits (ET-R06 zoom); exactly 1.01% of every range's cells sat AT the ceiling
    (up to ~2,900 cells, ~5,000 km2, at 5,393 m on one range), and 9.2% of the hill cells on the R19 cap.
  - *Cause:* the envelope fit maps the p99 of the free relief to the ceiling; the hard clamp flattened the top 1%.
  - *Change:* driver v13 soft ceiling (tanh knee; ranges and margins: band min(600 m, 15% of the headroom); hills
    min(60 m, 50%)); the clamp stays as the guard; `--hard-ceiling` = v12. On the R07 window 1,538 cells had been at the
    ceiling; after the knee the highest cells approach it without a flat top.
  - *Limit found at the handoff check (2026-09-26):* the RANGE part holds (at-ceiling max 0.43% ET v4, 0.15% LP v5), but
    the HILL part did not change the Stage D report's hill-at-cap share (cells within 5 m of the ceiling: ET v4 10.8%,
    LP v5 9.3%; v12 9.3%). About 91% of those cells are PLATEAU HILLS, which the knee excludes: named defect **D27**.
- **F32 — Stage F v5 still put 9,939 ET plain cells below sea level.**
  - *Cause:* the antecedent carve's LATERAL SPREAD subtracted the channel's cut from low neighbours whatever their
    height (a trunk cut 100 m through a variety rise; the plain beside it lost 100 m too); integrity then filled most
    patches to ~0 m (8,760 cells at <= 0.5 m on the v2 final surface).
  - *Change:* Stage F v6 bounds the spread by the bed of the nearest carved channel cell and the 1 m land floor. The
    first v6 test still left 1,332 cells at -3.4..0 m around the super river's mouth (the floodplain texture and oxbow
    scars), so v6 also re-applies the land floor after the super rivers (regenerated before any tracked use).
  - *Evidence:* ET v3 (`heights_v17_20260926_v3_ela_tarem`): every Stage F gate green, land above sea included; the
    spread bound acted on 1,815,850 cells.
- **F33 — The R99 canyons read as raised tablelands with no trunk canyon.**
  - *Symptom:* at the sheet's own 1.9 km/px beside the Colorado Plateau ETOPO resampled to it, both systems were
    pale "cookies" on the plains; the trunk was a one-cell line with bends of 110-340 km; the medium plateau a diamond.
  - *Change:* Stage C v13 (block `uplift_v13_canyons.txt`): an entrenched-meander trunk course (band-passed direction
    noise, 35-70 km bends, two slow large bends, within 0.35 R of the chord, no self-crossing; sinuosity 1.25 / 1.51),
    more lobes and warp with outliers, a rim whose escarpment width varies 0.5-1.5x, a 2.5% multi-scale rough start, and
    a caprock with lithologic variation. Driver v13 cuts the INNER GORGE after the fit (floor on the trunk profile,
    half-width 4.4 km per km of depth, clipped 3-10 km, a stepped monotone wall to the local rim; only lowers).
  - *Evidence (window 1300/2060/480x560):* gorge depth p50 1,537 m, half-width p50 6.8 km, 1,163 cells lowered (p50
    535 m); the trunk reads as a meandering canyon with the side canyons joining it.
  - *Limits:* the plateau still stands as a tableland above the plains (a regional apron was F26's failure mode); the
    canyon approach is on the author's queue (ADQ-106).
- **F34 — The R95 lone-cluster uplands were narrow, barely carved skirts.**
  - *Symptom:* 25-50 km rings around each lone group with the plain left flat between groups; 16% of upland cells cut
    more than 100 m (T 8 Myr).
  - *Tests* (window 1700/100/480x480, `lc_tests/`): T 20 / 30 carved the rings (38% / 51% > 100 m) but left the gaps;
    erodibility x3 at T 30: 55% > 300 m; membership scale 45 km: one upland spanning the cluster, 56% > 100 m, 40% > 300 m.
  - *Change:* Stage C v13 `--lc-sigma-km 45 --lc-k 3.0` (v11: 25, 1.5) and driver `--upl-t 2:25`. ET: 642,633 upland cells
    in 12 clusters (v11: 361,658 in 21).
- **F35 — The R98 islands were low smooth domes.**
  - *Symptom:* island 6 (100,000 km2, "hilly") peaked at 556 m, one smooth dome; Iceland, Ireland, Britain, Hokkaido
    and Tasmania peak at 1.0-2.5 km.
  - *Change:* Stage C v13 scales the rolling / hilly / rugged peak ranges by clip((area / 5,000 km2)^0.25, 1, 2.2) and
    stands 1-5 seeded highland centres over a lowered coastal dome; driver `--upl-t 3:12` (v12: 4 Myr).
  - *Evidence (window 880/4130/440x520):* island 6 peak 1,175 m with three highland massifs; at 12 Myr river valleys
    drain the highlands to the coast (at 4 Myr: 1.5% of cells cut > 100 m).
- **F37 — The size scaling lifted a stamp-less LP island to 4,284 m.** Chain Q's Stage C v13 field
  (`uplift_field_20260926_v3_lp`) put island 32 (110,322 km2, "rugged", no mountain stamps) at 4,284 m and islands 2, 4
  and 17 at 2,100-2,800 m. R98 asks for variety "even where mountains don't exist": hills and highlands, not major
  peaks the author never drew. Stage C v14 caps islands without mountain stamps at 2,000 m (the top of v11's rugged
  range); islands with stamps keep 0.6 x the stamp top. ET is unaffected (its highest stamp-less island peak is 1,878
  m), so chain P keeps its v13 field: a null test ran Stage C v14 on ET with chain P's arguments and all 21 field arrays
  are bit-identical to `uplift_field_20260926_v3_ela_tarem` (scratch `ufv14_null_et`). Chain Q was stopped two minutes
  into its Stage D and LP is rebuilt as v4 (chain Q2).
- **F38 — The canyon plateaus still stood as tablelands; the apron (D21) is adopted; the margin-valley change is not.**
  - *Review of ET v3 (chain P):* every gate green and the texture in the Earth band, but at 1.9 km/px both R99 systems
    still stood as pale tablelands on flat plains, and a radial starburst stayed in the largest dissected range.
  - *Change tried (Stage C v15, window tests `can15`, `star15`):* (1) `--canyon-apron 0.3`: the plains rise to 30% of
    the plateau height at the escarpment foot and fade over 0.6 R, rough (12/6/3 km, 2.5%) and softer than the caprock
    (erodibility >= 1.0). The canyon country now rises from the plains with buttes standing on the apron; a few short
    straight channel segments remain on it. (2) `--hole-max-margin-km2 5000`: the starburst's margin patch (943 px) joined
    the enclosed holes; the hub vanished but the smoothed uplift carried long straight D8 lines and a new radial fan
    (worse). 
  - *Decision:* ET is rebuilt as v4 (chain P2) with (1) only; (2) stays off (the default 1,000 km2 = v14) and D22 stays
    open. On LP v15 would equal v14 (no canyons; default hole limit), so LP v4 is unaffected.
- **F39 — Two twin-topped plateau lones on LP v4 (the one-summit gate red).**
  - *Symptom:* `mountain_lem_20260926_v4_lp`: every Stage D gate green but one summit per lone — lone 47 (y855 x2275,
    3,421.1 m) kept tops 107.5 km apart, lone 148 (y1966 x6133) 18.9 km apart.
  - *Cause:* the v8 rule (R22: secondary tops within 1 m of the summit and > 5 km away are lowered) sat inside the
    linear-rescale branch, which plateau lones skip since v12. The v13 lone-cluster uplands put more lones on plateaus.
  - *Change:* driver v14 runs the rule for every lone. The tile arithmetic is unchanged (same signature), so LP is
    re-fitted from chain Q2's tile checkpoints as LP v5 (chain Q3). ET v4 passed the gate with v13 (its plateau lones
    had one top) and is kept.
  - *Also seen on LP v4 (declared, ADQ-111):* 16 of LP's 159 generic islands drew the "flat" character, including four
    large ones (20,000–99,000 km2). A flat island keeps its record surface (its cap is record + 5 m) and only takes the
    carved valleys, so it reads as a low smooth island.
  - *Evidence (LP v5, `mountain_lem_20260926_v5_lp`):* v14 lowered 3 secondary-top cells and lone 47 passes; lone 148
    still fails (D24). A driver v15 for "a start above the target" was generated and window-tested
    (`scratch/lone148`): it does not reach lone 148, which is a plateau lone; v15 is NOT used.
- **F36 — The chains' review step failed on CRLF crop lines.** `crops.txt` is written with Windows line ends and bash
  kept the carriage return in the reference name (`allegheny_plateau\r.npz`); chain N4's review crops failed three
  times. Chains P and Q strip it; the ET v2 review plates were rerun by hand (tracked).
- **Process note — producers regenerated before their first tracked run.** Stage C v13, Stage F v6 and the canyon block
  were regenerated several times after SCRATCH tests (the tests' outputs are evidence only); none had been used by a
  tracked run. Driver v13 was generated once (`make_mountain_lem_v13.py 0.5`).
- **Process note — three tracked chains at once** (01:50-): chain N5b (LP v2), chain P (ET v3), chain Q (LP v3).
- **Process note — a host crash that the runner did not retry.** LP v4's Stage D (chain Q2) died at 04:02 with
  0xC0000409 (a fail-fast crash, one of the host's known modes) seconds after its last tile, in the fits. The tracked
  runner retries a native crash only when the attempt created no output, and it counted chain P/P2's ET generations,
  created meanwhile, as this run's "new" entries, so it did not retry. The chain's second pass resumed all 195 tile
  checkpoints and redid the fits (04:02-04:08, green). Every generation's PROVENANCE was checked afterwards: each names
  its own run and producer (the runner skips entries that already carry one). Overlapping tracked runs also defeats the
  retry rule; the memory note on host pitfalls says so.
- **Process note — two tracked chains ran at once** (2026-09-26, about 00:12 to 01:45): chain N (LP Stage D) and
  chain N4 (ET from Stage D). Their generations are independent, and the ledger is append-only per run. This bends the
  one-at-a-time reflex to fit the night.
- **Process note — a driver regenerated while two runs used it.**
  - v12 was regenerated in place while the scratch prototypes were running. The per-tile arithmetic of those runs was
    unchanged: the new keys default to the old behaviour.
  - The as-run text is kept as `_s12_patchers/scratch_2026-09-25/l3_mountain_lem_v12_as_run_pf2_pet.py`.
  - From here on a driver in use is never regenerated; a new file name is used.

**The handoff checks (2026-09-26, after the candidates; `CEAROI_S12_HANDOFF_2026-09-26.md`).** Nothing was rebuilt. The
evidence is in `archive_s12_20260925/handoff_checks/`.
- **F30 corrected:** R07 tests C and D measured for the first time (C 0.515, D 0.407; see F30).
- **The R94 fjord band on the LP v5 candidate** (`fjord_metrics.py`, calibration window 560/3380/260x560 at 0.9 km/px;
  `fjord_metrics_lp_v5.json`). The calibration run `p12bT35` reproduces its recorded values (349.3 m, 33.5%, 24.3%).

  | surface | hull deficit 30 km | carved > 300 m | carved > 500 m | relief 10 km p50 / p90 | upland mean / p99 |
  |---|---|---|---|---|---|
  | Norway ETOPO | 311 m | 27.3% | 10.5% | 702 / 1,287 m | 879 / 1,711 m |
  | LP v5 Stage D | 252 m | 25.0% | 15.9% | 1,004 / 1,551 m | 1,430 / 2,581 m |
  | LP v5 final (after the glacial pass) | 328 m | 31.0% | 22.5% | 1,241 / 1,787 m | 1,365 / 2,586 m |

  The full-sheet Stage D (fine axis) carves less than the coarse calibration window did; the glacial trough pass brings
  the final surface just past Norway in absolute terms. Relative to the upland's height (1.55x Norway's) it is about 0.7
  of Norway's dissection (ADQ-104).
- **A new named defect, D27** (plateau hills held on the R19 cap), found by following F31's hill number to its cells
  (`hill_cap_check.py`, `hill_cap_check.json`, `hill_cap_{ela_tarem,lp}.png`).
- **Preservation:** every `*_20260926_*` generation in rf1 carries PROVENANCE.json (51 folders, all return code 0).
  `PATCHER_MANIFEST.json` and `CODE_INDEX_20260926_v1` match the files on disk. 65 archive folders had no catalogue
  description; catalogue v2 now describes them (§7.2).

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
  - *Update 2026-09-25:* the transient uplands (F17) are calibrated against the Norway ETOPO window at 0.9 km/px.
  - The frozen band is:
    - hull deficit 30 km: 311 m;
    - carved share: > 300 m on 27% of the upland, > 500 m on 10.5%;
    - local relief 10 km: p50 702 m, p90 1,287 m.
  - At T = 35 Myr the coarse window gives 349 m, 34% and 24%.
  - The R94 upland is about 1.5× higher than Norway's, so its dissection relative to height is still about 0.75 of
    Norway's.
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
  - *Resolved in Stage F v4:* coastline length is taken from each coast cell's sea-shared edges with the per-cell metric.
  - On the ET prototype the islands reach 20.1% by length, which is 34% by pixels.
- **D11 — Passes inside raised uplands** (F20): released as plateau cols; a canon reading of R15-8, on the author's queue.
- **D12 — R94 pre-carve vs final targets** (spec point 10):
  - The build reads "average" as the FINAL mean (the fit) and draws the pre-carve plateau on the review plate.
  - The literal alternative, a pre-carve plateau at the ruled numbers, would leave final means 15–25% lower. It is on
    the author's queue.
- **D13 — Grid alignment, measured against Earth.**
  - The frozen Earth baseline, `c1_alignment_baseline_v1` on the ETOPO anchors (D8, A0 = 10 km²):
    - at 2 km/px the index is 1.47–3.65 (median 1.95);
    - at 1 km/px it is 1.68–4.77 (median 2.24);
    - drainage density at 2 km/px is 0.18–0.29 km/km².
  - ET prototype v3: 1.90 and 0.29, both inside the band. The v2 antecedent carve had pushed the index to 5.2 (F24).
  - Still open: rotated fixtures (spec point 6) are not yet run, and the high-latitude LP figures come from the full
    build.
- **D14 — The families not yet calibrated** (spec point 4): dissected upland against the Allegheny anchor, volcanic,
  trellis and rift/plateau. The three mountain windows' pass does not validate them.
- **D15 — Land-to-seabed sections** at fjords, deltas, islands and canyon mouths (spec point 12) are not yet drawn.
  Bathymetry is untouched (no marine revision is authorised).
- **D16 — The envelope rescale can dam intermontane valleys** (F29). Integrity v3's water gaps drain most of them; the
  rest are listed. The source fix is an outlet-preserving rescale in Stage D.
- **D17 — The fjord upland lacks Norway's knobby ice-scour texture.** At LP north the native N-S cell is 2.25 km, so
  1–3 km scour texture is under-resolved in that axis (spec point 6). It is declared, not faked.
- **D18 — The R99 canyon trunk lacks a Grand-Canyon-scale inner gorge.** The candidate is the v11 caprock tableland.
  The v12 attempt (F26) failed on straight channels.
  - *Update 2026-09-26:* addressed by F33 (the v13 meander course and the post-fit inner gorge: depth p50 1,537 m,
    half-width p50 6.8 km on the window). What remains is D21.
- **D2 update 2026-09-26 (F27, F30):** the dissected family is now measured with the texture-coherence probe against the
  ETOPO ranges at the same spacing (0.27-0.37): v1 0.48-0.51, v2 0.39-0.41 (crumpled), v13 window 0.375 with the valley
  hierarchy kept. The volcanic and plateau families take the same v2 roughness without a window test of their own.
- **D19 — (withdrawn 2026-09-26.)** The flat tan polygons on the ET worst-basin crops were first read as filled
  intermontane plains; a class check showed they are HELD PASS CORRIDORS (class 9, exact constant heights): see D23.
  The flat green intermontane plains beside them are the unresolved basins of D16 (ADQ-109).
- **D20 — Anisotropic native cells at high latitude** (ET south 1.05 x 1.93 km, LP north 0.93 x 2.25 km). A tile runs at
  the fine axis and returns by interpolation, so rendered at physical proportions the texture is N-S elongated; at the
  coarse axis the coherence probe shows no directional comb (R07 window axis lock 0.96-1.02). Declared, as D17.
- **D21 — The canyon plateaus still stand as tablelands above the plains.** The escarpment varies and outliers now
  break the rim, but there is no regional apron (F26's apron carried straight D8 channels). ADQ-106 asks the author.
- **D22 — Radial "starbursts" at enclosed margin valleys.** An R91 margin patch enclosed by a range but larger than the
  1,000 km2 hole limit keeps the low foothill uplift and a record-height start, so the range drains radially into one
  point along straight consequent lines (ET v2 dissected range, near y5264 x3952). ET has 67 enclosed margin patches
  (17,249 px) and LP 101 (22,953 px); most are under the hole limit and continue the range. R7 reads enclosed gaps as
  valleys, so the proper fix is a longitudinal valley (a trunk along the gap, out through its lowest rim), not more
  uplift. Open.
  - *Tests 2026-09-26 (window 5090/3770/340x360):* joining the patch to the enclosed holes (Stage C v15
    `--hole-max-margin-km2 5000`) removed the hub but drew long straight lines on the smoothed uplift (F38); a rough start
    (60 m, 12/6/3 km) with erodibility noise on the patch and an 8-cell ring changed nothing visible (`star_tests/S1`).
    The radial pattern is set by the uplift FUNNEL (0.27 in the patch, 0.66 around), not by the start or the rock.
- **D23 — Pass corridors and authored passes are held as FLAT polygons.** Classes 7 (pass, authored) and 9 (pass
  corridor) are protected at their record height, so inside ranges they read as flat tabletops with straight edges
  (ET v3 worst-basin crop at y3422 x3893: cells at exactly 1,062.3 m and 1,522.8 m). ET: 582 px in 24 authored passes
  and 5,278 px in 5 corridors; LP: 11,183 px in 51 and 9,276 px in 27. A pass is a saddle: its authored height should be
  the crossing's highest point with the approaches descending on both sides. ADQ-102 released the passes inside uplands
  as cols; the same treatment for passes in ranges is on the author's queue (ADQ-112).
- **D24 — A small lone lower than the lone-cluster upland around it (LP v5: the one-summit gate red on one lone).**
  Lone 148 (30 px, y1966 x6133) has an authored summit of 314.2 m, but the R95 upland raised around it (its height set
  by the envelope of the larger lones within 60 km) stands at 340-400 m. The lone is treated as a plateau lone, its
  additive summit correction lowers its top to the authored 314.2 m while its edge stays on the higher plateau, and the
  ceiling clamp leaves all 30 cells flat at 314.2 m. R95 wants the lones to be the upland's outlying HIGH points, so
  either such a lone stands above the upland (its summit raised) or the upland dips around it; which one is the
  author's call (ADQ-113). The v13 membership of 45 km makes this possible (more small lones join big-lone clusters).
  ET v4 has no such lone (its gate is green).
- **D25 — Smooth, level plateau remnants in the R94 fjord upland (LP).** The uncarved parts of the raised fjord plateau
  keep the pre-carve surface (its undulation is 1.2% of the height) and sit at the transient upland ceiling (start
  + 1 m), so the fjord review's transect E-W 880 runs level at about 1,950 m for about 90 km, and the review crop at
  the x-quantile 0.8 shows broad smooth white plateau between short valley heads. Norway's fjell is also a plateau,
  but knobby at every scale (D17). The fix is a rougher pre-carve plateau (multi-scale relief of several percent) and
  a longer carving reach; it needs a Stage D rerun of LP (about 2 h).
- **D26 — Tiny lone stamps stand as spikes, and isolated lones as rings.** Lone stamps of 1–4 px keep their authored
  summits and show as single-cell white needles on the plains (LP review crop "lone-cluster upland 10095"); an isolated
  lone in a cluster reads as a "fried egg" (summit, a regular carved ring, then plain). A small lone should widen into
  a cone of a few cells, and the ring should break up (membership noise); both are Stage C changes for the next build.
- **D27 — Plateau hills held on the R19 cap as smooth, uncarved ground (found at the handoff check, 2026-09-26).**
  - *Numbers:*

    | sheet | cells on the cap (≤ 0.5 m) | share of hills | in patches ≥ 50 px | largest patch | share that are plateau hills |
    |---|---|---|---|---|---|
    | ET v4 | 19,109 | 8.3% | 16,693 | 1,628 px near y6947 x3142 | 91% |
    | LP v5 | 32,564 | 6.7% | 27,208 | 1,924 px near y2454 x6307 | 92% |

    About 17,900 (ET) and 30,700 (LP) of these cells are still on the cap in the final surface.
  - *Cause (driver v12 onward, `l3_mountain_lem_v13.py`):* hill components that touch an upland (within 3 cells) but lie
    outside it are lifted onto the plateau: their start becomes the local plateau level plus the stamp's authored
    relief (lines 458-468). Their ceiling stays the R19 cap (record + 100 m), because the ceiling lift at line 488
    covers only the upland mask. On those cells the start stands a median 94 m (ET) / 83 m (LP) above the record, and up
    to 213 m (p90); that is 144 / 151 m above the Stage C start. The v13 knee excludes them (they are on the upland
    clock), so the guard clamp holds 55% (ET) / 51% (LP) of all plateau-hill cells ON the cap. There they take the
    record's smooth stamp shape plus 100 m, with no carved texture (plates `hill_cap_*.png`).
  - *Fix (proposed, not built):* driver v16 lifts the plateau hills' ceiling with their start, for example to the
    plateau level plus the stamp's record relief plus the R19 100 m. The ceiling enters neither the tile jobs
    (`make_job`) nor the tile signature (line 537). A v16 run with the same arguments and work folder therefore resumes
    every tile and redoes only the fits, then Stages E to the plates: about 45 minutes per sheet, as chain Q3.

## 7. Data and intermediates

To be completed at each milestone: the generation list with status, the Stage D tile checkpoint archives (moved from
the session scratchpad into `intermediates/archive_s12_20260925/` by a tracked archiver), and the code sha256 manifest.

### 7.1 The R93–R99 generations of 2026-09-26 (status per set)

All generations are under `v3_new_world/modeling/intermediates/rf1/`, tracked (PROVENANCE.json, the code closure in
`registry/code_store`).

**The candidates (status: CANDIDATE, awaiting the author's sign-off): ET v4 (chain P2), LP v5 (chain Q3).**

| stage | LP (chains Q2 / Q3) | Ela Tarëm (chain P2) |
|---|---|---|
| fjord regions | `fjord_regions_20260926_v1_lp` (chain N) | — |
| C (fields; v14 / v15) | `uplift_field_20260926_v4_lp` | `uplift_field_20260926_v4_ela_tarem` (`--canyon-apron 0.3`) |
| D (driver v14 LP / v13 ET) | `mountain_lem_20260926_v5_lp` (+ `_lem_start.npy`, `_lem_raw.npy`) | `mountain_lem_20260926_v4_ela_tarem` |
| E (glacial v2) | `glacial_20260926_v5_lp` | `glacial_20260926_v4_ela_tarem` |
| F (plains v6) | `heights_v17_20260926_v5_lp` | `heights_v17_20260926_v4_ela_tarem` |
| integrity v3 (**the candidate surface**) | `drainage_integrity_20260926_v5_lp` | `drainage_integrity_20260926_v4_ela_tarem` |
| routing QA v2 | `routing_qa_20260926_v5_lp` | `routing_qa_20260926_v4_ela_tarem` |
| sheet plates v3 | `plates_v17_20260926_v5_lp` | `plates_v17_20260926_v4_ela_tarem` |
| review sites / crops | `review_sites_20260926_v5_lp`, `plates_review_20260926_v5_lp` | `review_sites_20260926_v4_ela_tarem`, `plates_review_20260926_v4_ela_tarem` |
| R94 fjord review | `plates_fjord_review_20260926_v5_lp` | — |

**Superseded (status: RECORD).**
- Chain N (v1): ET `uplift_field` … `plates_v17_20260926_v1_ela_tarem` (Stage F v4 put 28,009 cells below sea level,
  F28); LP `uplift_field_20260926_v1_lp` only (its Stage D was killed in the double launch).
- Chain N4 (v2, ET): `mountain_lem` … `plates_review_20260926_v2_ela_tarem` — the set the critical review measured
  (F30–F35); its Stage F v5 failed the land-above-sea gate (F32); the review crops were rerun by hand (F36).
- Chain N5 / N5b (LP v2): no generation (Stage D stopped at 192 of 196 tiles when chain Q took over).
- Chain P (ET v3): `uplift_field` … `plates_review_20260926_v3_ela_tarem`, all gates green — the set the second review
  measured (F38); superseded by v4 for the canyon apron only.
- Chain Q (LP v3): `uplift_field_20260926_v3_lp` only (the 4,284 m island, F37); its Stage D was stopped.
- Chain Q2 (LP v4): `mountain_lem_20260926_v4_lp` (two twin-topped plateau lones, F39) and `glacial_20260926_v4_lp`;
  the chain was stopped in its Stage F at 04:13 once chain Q3 took over. Its field `uplift_field_20260926_v4_lp` and
  its tile checkpoints carry into LP v5.

### 7.2 Scratch prototypes of the fix round (archived, status: EVIDENCE)

`intermediates/archive_s12_20260925/` (tracked run 2026-09-26 05:0x: 2,206 files, 8.1 GB, none refused; the whole session
scratchpad, including every chain's Stage D tile checkpoints, so any tile-resumed refit can be replayed), copied by
`c1_archive_scratch_data_v1.py`:
- MANIFEST.json holds the sha256 of every file.
- CATALOGUE.json says what each folder is: the LP fjord-window T sweep (`p12*`, `pf2*`, `pf3*`), the ET prototypes
  (`pet*`, `pcan*`), the integrity tests (`int*`), the v10/v11 bit-identity tests (`v11t_*`) and the Earth baseline
  (`align_base`).
- The descriptions come from `_s12_patchers/scratch_2026-09-26/archive_catalogue_20260926.json` (98 folders: the
  2026-09-25 catalogue plus the review round's `r07_tests`, `lc_tests`, `isl_tests`, `star_tests`, `can13`, `can15`,
  `star15`, `ufv13_*`, `ufv14_null_et`, `ufv15_et`, `fv6_test_et`, `ba_*` and the chain work folders).
  - *Correction (handoff check):* `lone148` was NOT in that catalogue.
  - 65 of the 162 archived folders had no description: mostly S12-1…S12-5 prototypes and Stage D work folders.
- The registry is refreshed: `registry/GENERATION_REGISTRY_20260926_v1` (956 generations; every candidate generation
  grades A) with `CODE_INDEX_20260926_v1`, `FILE_INVENTORY_20260926_v1` and `GAPS_20260926_v1` (the routing QA's
  unseeded numpy RNG is listed there, as before). `_s12_patchers/PATCHER_MANIFEST.json` now lists all 134 files.
- The as-run texts of in-development drivers are kept in `_s12_patchers/scratch_2026-09-25/*_as_run_*.py`.
- **The handoff top-up (2026-09-26 09:33).**
  - *Catalogue:* `archive_catalogue_20260926_v2.json`, built by `make_archive_catalogue_v2.py` from v1 plus 66 new
    descriptions, each read from the folder's own report and log. v1 is kept.
  - *Archiver run:* tracked run `20260926T093346_c1_archive_scratch_data_v1_b2b58a`. It copied the 10 handoff-check
    files, skipped the 2,206 identical files and refused none.
  - *The archive now:* 2,216 files, 8.62 GB; **all 163 folders are described**, including `handoff_checks/`. Its
    MANIFEST `runs` list records both runs.
  - The runner writes PROVENANCE only for new top-level entries, so this second run's record is the ledger line and the
    manifest entry.
  - *Patcher manifest:* `_s12_patchers/archive_scratchpad_v2.py` (v1 plus subfolders) refreshed PATCHER_MANIFEST.json
    to 138 files: 4 new, none changed, none missing.
  - *Erratum E004* (`registry/PROVENANCE_ERRATA.json`): the `.provenance.json` sidecars beside the chain logs `n5`,
    `n5b`, `q` and `q2` were written by unrelated ET Stage D runs that were active when the logs appeared (an overlap
    artifact). The files are untouched; the registry does not index `logs/`.
  - *Registry:* tracked run `20260926T093449_c1_generation_registry_v5_04c696` wrote
    **`registry/GENERATION_REGISTRY_20260926_v2`**: 15,307 files, 205.03 GiB, 956 generations; grades A 348 / B 158 /
    C 341 / D 103; the candidates grade A. With it: `CODE_INDEX_20260926_v2` (2,490 code files),
    `FILE_INVENTORY_20260926_v2` and `GAPS_20260926_v2`.
- **The candidates' Stage D tile checkpoints are in this archive:** `_work_chain_p2/ela_tarem/` (52 files) and
  `_work_chain_q2/lp/` (195 files). Their PROVENANCE names the old session scratchpad as `--work`. To refit (D27),
  copy them to a new work folder; never point `--work` at the archive.

### 7.3 Superseded in this line

- Chain L, L2/L3, and chain M's ET field v8 (see §1).
- `l3_drainage_integrity_v1` (window test only).
- The Stage F v3 canyon stamp (legacy flag).
- Stage C v12 canyon v2 (F26, not adopted).
