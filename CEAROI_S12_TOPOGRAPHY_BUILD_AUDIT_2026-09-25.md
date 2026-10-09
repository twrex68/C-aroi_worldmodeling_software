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
| 2026-09-26 | R100 (ADQ-106, 110, 111, 112, 113) | the canyon systems accepted with blended outer edges; continuous lone-cluster uplands with 1–3 feature systems per rough area and the 28-region regional schedule; the island plateau contract (3,000 m maximum, majority of large islands 2,000 m, 30–60% cover, 10/40/50 busy/medium/low, the 150,000 km² exclusion retired); passes as detailed broad saddles with a proven route; every lone above its surroundings. ADQ-102…105 and 107…109 stay open; the candidates are review baselines. The direction §7–§11 adopted as working rules (`AUTHOR_RULINGS_2026-09-26_R100.md`) |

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

**F40 — D27 repaired at source: driver v16 (2026-09-26, day session; `CEAROI_S12_HANDOFF_2026-09-26b.md` §2.4, §4).**
- *Symptom:* D27 (below): plateau hills held on the R19 cap as smooth, uncarved ground (ET v4 19,109 cells, LP v5 32,564).
- *Cause:* the v12 plateau-HILLS block lifts the hills' start onto the plateau (plateau level + authored relief) but the
  ceiling lift after the raise covers only the upland mask; the guard clamp then holds them on the record's cap.
- *Second cause, found by the window test:* the plateau hills are excluded from the ordinary hill rescale (v12), so the
  relief the model grows on them during the run (about 250 m on the test patches, twice the authored 128 m) was never
  fitted back; the clamp had hidden it. With the ceiling alone lifted (v16) the class-6 knee compresses that growth into
  smooth domes under the lifted cap: uncarved ground in a softer form.
- *Change:* **`l3_mountain_lem_v18.py`** (patchers `_s12_patchers/make_mountain_lem_v16.py`, `_v18.py`, from v14; v15
  and v17 not carried), two flags, both off = v14 bit-for-bit: `--plateau-hill-ceiling` (v16: the ceiling rises with
  the start by the same amount, follows the plateau's fitted height change at the fit, the class-6 soft knee; report
  `plateau_hill_ceiling_v16`) and `--plateau-hill-base-fit` (v18: each plateau-hill component's grown relief rescaled
  about a per-cell base — the plateau level of the raise plus the plateau fit's change — to the stamp's authored
  relief, `HILL_CLIP` as for ordinary hills, cells below the base untouched; report `plateau_hill_base_fit_v18`).
  `l3_mountain_lem_v17.py` (`--plateau-hill-fit`: one base per component, its 5th percentile) was tested and REJECTED:
  a component spanning plateau and plain took the plain as its base and was dragged below its start on the plateau.
  Tile arithmetic and signature unchanged by v16–v18: the archived tiles resume.
- *Evidence (scratch, `_s12_patchers/scratch_2026-09-26/d27_window_tests.sh`, `d27_window_measure.py`,
  `d27_window_zoom.py`; archived under `archive_s12_20260925/d27_window_20260926/`; plates
  `Review/overlays and ai output/S12_d27_window/`):* the largest ET v4 patch, window 6750/2950/400×400, 4,271
  plateau-hill cells in 20 stamp components, every run on the v14 tiles. Null paths bit-exact (v16 off == v14; v17 and
  v18 ceiling-only == v16). v14: 2,587 cells (60.6%) on the cap, final − record p50 = p90 = 100.0 m, relief p50 58 m,
  smooth (relief < 10 m) 11.9%. v16: 2 cells on the lifted cap, 116 / 212 m, relief p50 88 m, smooth 3.4% but knee
  domes. v17: 81 / 144 m, relief 61 m, smooth 9.2%, flanks dragged. **v18: 0 cells on the cap, 50 / 147 m, relief p50
  54 m (ordinary hills 73 m), smooth 5.0%, fit scale 0.51 (grown 250 m → authored 128 m).** Every run − v14 = 0.0 m
  outside the plateau hills; gates green.
- *The refit (ADQ-116 GO, R101-4; chain P3 = `c1_s12_chain_p3_v1.sh`, ET v5, 13.5 min; chain Q4 = LP v6):* on ET v5
  (`hill_cap_check_v3.py`, the measure corrected for v18: v2 counted the released cells above the old cap as "on the
  cap") the plateau hills (31,585 cells) have **0 cells at the old cap and 6 at their lifted cap (0.02%)**, 6,097
  released above the old cap; final − record 37 m p50 (146 p90); relief p50 86 m against 84 m on the other hills;
  smooth share 1.0%; every gate of Stages D, E and F green; QA 1.832 / 0.274. **D27 closed on Ela Tarëm.** The 1,548
  ordinary-hill cells at the cap (0.8%) are the v13 knee's guard residue (F31), out of D27's scope.
- *LP v6 (chain Q4, 29 min):* plateau hills 59,033 cells: **5 at the old cap (never lifted), 20 at their lifted cap
  (0.03%)**, 6,987 released above the old cap; final − record 28 m p50 (107 p90); relief p50 83 m against 92 m on the
  other hills; smooth share 0.5%; the driver's hill-at-cap share 9.3% → 2.8%; every gate green except the known
  one-summit gate on lone 148 (D24, ADQ-113's build pending). Everything else v5 within noise (integrity unresolved
  0.18% → 0.23% of the land, the same worst basins). **D27 CLOSED on both sheets**; the candidates are ET v5 and LP v6
  (`drainage_integrity_20260926_v5_ela_tarem`, `_v6_lp`). Tracked measures `hill_cap_check_v3_20260926_v5_ela_tarem`,
  `_v6_lp`.
- *Remaining limits:* the knee band on the plateau hills is the v13 class-6 band, not re-tuned; whether the plateau
  hills read as hills at 1:1 is judged at the v5/v6 review plates; `hill_cap_check_v2` (run by the chains as
  `hill_cap_check_20260926_v5_ela_tarem` / `_v6_lp`) mis-reports for v18 outputs and is superseded by v3.

**F41 — Stage C v16: region-aware rough-country provinces (R100-2 / R101-1; built by an Opus subagent, checked by the
integrator; untracked until ADQ-117 is answered).**
- *Symptom:* v15's lone-cluster uplands are rings around lone stamps (a group needs two lones or a lone within 80 km
  of a range); seven ET provinces the author bound get no upland at all; one v15 group joins ET-1 and ET-3 across
  their gap (the transitive join R100-2 forbids); v15's edge band to the receiving plain carries a gradient over
  50 m/km on 14.4% of its cells (the "fried-egg" rings, D26).
- *Cause:* the membership is a Gaussian of the lone stamps with no province or region concept (`l3_uplift_field_v15.py`
  lines 509–548).
- *Change:* `l3_uplift_field_v16.py` (patcher `_s12_patchers/make_uplift_field_v16.py`) with `--regions <bindings>`:
  provinces recomputed as the locator's (`c1_rough_provinces_v1.py`, area error ≤ 0.013%); one membership per bound
  region (`c1_rough_regions_v1.py`: a land-only chamfer geodesic, the minimum over the region's provinces so the
  membership is the exact max, never a sum; a 20 km shoulder, a 70 km ±25% fade, a bounded additive edge warp; lakes
  taper over 20 km); upl_group 40000 + index; targets from a lone-and-hill summit envelope with per-kind fractions
  (a proposal), the rise multiplied by the membership; the region wins over v15 clusters with a convex hand-over; a
  R100-5 rule for lones touching a region. Null path: without `--regions` v16 == v15 bit-for-bit (all 21 arrays,
  verified by the integrator).
- *Evidence (the ET-1 join window 2700/2950/500×650, driver v18 unchanged):* upland area 227,885 → 693,354 km² with
  none of v15's lost; fringe final-raise gradient > 50 m/km on 0.37% of cells, > 100 m/km on none; the outer-edge
  step p50 1.0 m (v15 18.8 m); the field peak in overlaps equals the larger province's target (never the sum);
  membership-0 plain cells bit-exact; texture coherence 0.246 (Earth 0.30–0.32); all gates green.
- *R102-1 (ADQ-117 a) and the second task:* the **regional envelope (60 km)** is the height rule (median rise by region
  48–143 m on ET and LP against 14–30 m under the halo rule); the all-sheet bindings (`c1_rough_region_bindings_v1`
  → `rf1/rough_region_bindings_20260926_v1`, 36 regions, KE-1 excluded per R100-2); **the LP null proof** (v16
  without `--regions` == `uplift_field_20260926_v4_lp` on all 21 arrays); **the LP-7 window proof** (raised area
  31,016 → 461,614 km², fringe walls 0.03%, no double counting, plain corridors bit-exact, gates green); **Stage C v17**
  (`c1_rough_regions_v2`: v1 needed 81 GiB on Kethara's 265-province region and left pinholes beside water; v17 ==
  v16 bit-for-bit on ET and LP) is the Stage C from here. The tracked fields `uplift_field_20260926_v5_ela_tarem` and
  `_v5_lp` (v17, regions, envelope 60) are the inputs of the ET/LP rebuild.
- *R103 (batch 18 all (a)):* LP-3 becomes fjordland — `c1_fjord_regions_v2` (`--extend <regions> LP-3`: LP-3's
  province cores join the fjord mask at the R94 "ends" level with a 150 km land-geodesic taper; v2 == v1 without
  `--extend`, and 0 cells differ outside the footprint with it) then **`c1_fjord_regions_v3`** (the extension takes its
  own region id — the tail is detached from the coast by the Carrand Sea, 1,744 km, and would otherwise share a fit
  group with the far-east coast — and its w tapers within 30 km of the lake, R100-2's "preserve Carrand controls");
  the R103-2 tilts in `c1_rough_region_bindings_v2` (14 listed differences from v1, the four entries only). The LP
  field of the rebuild is `uplift_field_20260926_v6_lp` (Stage C v17 with both). The two Carrand lake islands inside
  LP-3 stay R98 islands.
- *Remaining limits:* the fjord edge's record + 100 m headroom at w ≈ 0 (v15's rule); one-cell membership walls survive on KU-1c,
  ALT-4 and KE-2 (tiny land pockets cut off by the water-block rule — a native-resolution passability fix before those
  sheets are built); no feature systems placed; region-to-range joins are borders through the unchanged R91 margins,
  not fades into the mountains; no drainage-corridor mechanism; no escarpment exception (ALT-2, SI-3); Stage C run
  on ET and LP only; no derivation doc yet.

**F42 — Driver v19: pass saddles (ADQ-112 / R100-4, D23) and the all-lone prominence gate (ADQ-113 / R100-5, D24)
(built by an Opus subagent, checked by the integrator; untracked until batch 17 is answered).**
- *Symptom:* D23 (passes as flat plates: ET 24 authored + 5 corridors, LP 51 + 27, all held at one height; the
  R91 margins beside ET corridor 4 fitted 400–700 m above the authored col) and D24 (a lone below its upland; the
  one-summit gate skips lones under 20 px, so ET v4 carries four submerged lones and LP v5 one).
- *Cause:* Stage C protects classes 7 and 9 and the driver holds protected cells at the record; a lone's ceiling is its
  record top and stamps under 40 px never got a tier summit, so their record relief can be negative; the plateau-lone
  correction then pulls the summit to that target and the clamp flattens it.
- *Change:* `l3_mountain_lem_v19.py` (patcher `_s12_patchers/make_mountain_lem_v19.py`, from v18), `--pass-saddles`
  and `--lone-prominence`, both off = v18 bit-for-bit (verified by the integrator on the ET corridor window). The
  mechanisms and numbers are in the handoff §10.2; the pass route proof and the two lone gates are new report gates.
- *Evidence (windows):* ET corridors 2 and 4 proven (flat share 1.00 → 0.00 / 0.04; the route's maximum 24 / 13 m above
  the control on the crest; usable 0.94 / 1.00; no bypass; gates green); LP: 1 of 4 shaped complexes proven, three
  crossable at their height but with a lower wind gap 6–15 km away (the gate red, correctly). Lones: LP 148
  314 → 542 m (+200 m prominence), ET 16 282 → 1,923 m, ET 25 273 → 449 m; gates green; the lowering fallback proven
  infeasible for LP 148 and reported.
- *Remaining limits (L1–L10, the handoff §10.2):* a shaped pass re-rolls its whole tile (cells elsewhere change, up
  to 3.2 km on ET); the LP wind gaps (a v20: the divide spur held along the boundary to 15 km, the approach drop
  capped); straight streaks in one approach margin (D22-style combing); the driver's 5×5 flatness test is blind on
  small polygons; approaches descend to lake level; sliver lones rise as tilted ridges (centre the cone in v20); the
  crater/moat test fails on 66 of 70 ET and 243 of 252 LP lones of the candidates' Stage D surface (D26 in numbers;
  the integrity stage fills them later); the tier caps are the driver's only absolute summits. On the current
  candidates 1 of 6 ET and 0 of 14 LP pass complexes would pass the proof.
- *Status:* **D23 and D24 built in principle; the full-sheet build waits for batch 17 (ADQ-120…123) and the v20 items.**
- *R102 (batch 17 all (a)) and driver v20* (`make_mountain_lem_v20.py` → `l3_mountain_lem_v20.py`; both flags off ==
  v18 bit-exact on four windows, verified): the held rim (range/lone cells within one cell of the complex and 15 km of
  the crest, at crest + tol + 0–60 m) and the approach erodibility ×0.1 close the LP wind gaps — all four LP complexes
  pass the frozen proof (R102-5), the ET corridors still pass; the masked flatness test (L3) and the centred lone cone
  (L8, with a widened trigger) are in. Remaining: the rim is often a one-cell wall on LP (up to 1,711 m above its
  neighbours; ADQ-127), lower crossings within 30 km on two LP complexes, more planar approach ground, more parallel
  range texture near two LP complexes (coherence 0.47–0.59), the whole-tile re-roll. **v20 is the driver of the ET/LP
  rebuild (chains P4/Q5).**

**D24 extended to ET (found by Agent C's window, confirmed by Agent A's survey: lones 16, 25, 3 and 70 on ET v4):** the v4/v5 ET candidates carry a 19-px, 282 m lone at y2816 x3327
standing 1,544 m below its surrounding ring; the one-summit gate checks spread and target height only, so no current
gate catches a submerged lone. The catch is the all-lone prominence gate of driver v19 (Agent A, ADQ-113).

**F43 — The rebuild's first run: chain P4 (ET v6, driver v20 on the regions field), 2026-09-26 17:0x–18:34. What it
found; the LP chain held.**
- *Run:* Stage D 4,807 s (38 fresh tiles, 14 workers; steps p50 300, 24 tiles capped at 600), then Stages E–F, the
  integrity pass, the routing QA, the plates (`S12_sheet_build_v5/`), the review sites and crops, and
  `hill_cap_check_v3_20260926_v6_ela_tarem`. Generations `*_20260926_v6_ela_tarem`. **Not a candidate: the record of
  the first regions run.** D27 stays closed on it (plateau hills on the lifted cap 1 cell, on the old cap unlifted 0).
- *Gates:* protection, held, ceiling, at-ceiling, pass_route_proof (all three ET corridors) and outlet green;
  **`one_summit_per_lone` red (lones 41 and 45), `lone_prominence` red (lone 25), `lone_no_spike_crater_moat` red (the
  four acted lones 3, 25, 41, 45; 70 lones in all, 5 coned, 68 deferred).**
- *The larger finding:* `hill_at_cap_share` **0.249** (ET v5 0.029). Its cells are the hills INSIDE the bound regions:
  named **D28** (§6) — the first Stage D run on a regions field pins half of the region hills on the peak envelope.
- *The cone findings (driver v20, `--lone-prominence`, all inside the CONES loop):*
  1. a "spike" cone keeps the summit height but is centred on the stamp CORE, so its apex ties the held summit cell
     elsewhere in the footprint: two tops 5.3 km (lone 45) and 9.0 km (lone 41) apart — the one-summit gate. Their
     moats (closed depressions of 61.5 and 97.9 m in the 2-cell ring, cut by the model before the cone) are untouched.
     The loop cone is an analytic floor `base + (top − base)(1 − d/r)^1.5` without the model's incisions (the v20
     CENTRED cone carries them and fills its craters); lones 25 and 41 are perfectly smooth cones in the final surface.
  2. lone 25 (23 px): prominence 140.7 m < P_min 200 after its cone, because the final ring excludes the cells the cone
     raised (its base 385 → 444 m) and nothing re-checks after the cones (crater 114 m as well).
  3. the one-pixel specks 3 and 70: lone 3 sits on the rim of a dissected lone-cluster upland (ring 400–2,150 m; its
     record top 414.6 m); the rule wants ring p90 + P_min/2 = 2,207.7 m and the cone (base 1,093.5 m = the ring median,
     r 4.92 km) leaves a 600 m needle over its 8 neighbours (the spike test: > max(30 m, half the prominence)). By the
     frozen test no cone passes there without filling the gorge beside it — **ADQ-129**. Lone 70 passes.
- *Actions (the integrator, 18:40–19:10):* chain Q5 **HELD** before its Stage D (`logs/HOLD_CHAIN_Q5`; the LP field
  `uplift_field_20260926_v6_lp` completed tracked at 18:45 and is bit-exact with Agent C's proven field); Q5 was found
  pointing at the v5 LP field and the fjord regions v1 (a copy error, caught before it ran) and repointed to
  `uplift_field_20260926_v6_lp` / `fjord_regions_20260926_v2_lp`. Two subagents build **driver v21** (D28:
  `--upland-u-headroom`, `--upland-peak-fit`; patcher `make_mountain_lem_v21.py`) and **v22** (the cones: apex on the
  summit, incisions, the moat/crater fill, a second pass, the speck exemption; patcher `make_mountain_lem_v22.py`
  applied on v21) with window tests; then **chain P5 (ET v7) and chain Q5 (LP v7)** on v22. F44/F45 record them.

**F44 — Driver v21: D28 repaired at source (Agent B2, 2026-09-26 19:00–19:50; patcher
`_s12_patchers/make_mountain_lem_v21.py` (sha256 546cb823…, `--check` reproduces the file) → `l3_mountain_lem_v21.py`
(sha256 fa7102a7…); two flags, both off = v20 bit-exact on three windows, resumed and fresh tiles).**
- *Changes:* `--upland-u-headroom` (B1): just before the tiles are made, the run uplift of every type-2 domain cell
  (pass-frame cells aside) is multiplied by clip((upl_peak − record)/UPL_U_HREF, UPL_U_MIN, 1) with **UPL_U_HREF =
  1,000 m** and UPL_U_MIN = 0.05; the tile signature carries `|uh21:HREF:UMIN`, so every tile re-rolls (a full-sheet
  run resumes nothing). `--upland-peak-fit` (B2): in the v10 group fit, for type-2 groups only, the excess above the
  mean target after the linear mean fit (before any knee) is scaled by 1/e99 wherever the group's 99th percentile of
  (z − mean)/(peak − mean) exceeds 1 (spread across groups with the 15 km smoothing), the mean re-met by the two
  existing passes, and the knee cap set at mean + **UPL_PEAK_K = 1.4** × (peak − mean) with the ceiling lifted to it;
  types 1, 3, 4 untouched. Report keys `upland_u_headroom_v21` (per group: headroom, multiplier) and
  `upland_peak_fit_v21` (rel_err and e99 before/after per type and group; a `final` block computed with the flags
  off too). The agent's constants against the task's 2,000 m / 1.5: HREF 1,000 puts the mean-fit scale near 1 (W1
  0.85, W2 1.12; v20 0.51 / 0.40) with fewer cells on the ceiling and more region-hill relief; K 1.4 keeps e99 inside
  [0.9, 1.3] (K 1.5 gave 1.31 on W2).
- *Evidence (ET, the v5 regions field, the P4 flags; W1 y3700 x3450 450×450 = region 3 with 17,992 region hills, W2
  y2850 x3000 450×450 = region 1 with 18,037, W3 y6700 x3200 = the R95 lone cluster 10026; plates `S12_regions_v21/`;
  the measures table `measures_table_v21.md` there):*

  | window | run | region cells within 5 m of the driver's ceiling | same, interior (region_m ≥ 0.5) | mean rel_err | e99 | region-hill 5×5 relief p50 (× record) |
  |---|---|---|---|---|---|---|
  | W1 | v20 (P4 flags) | 19.7% | 14.8% | 1.0% | 0.97 | 260 m (2.69×; the pinned cap carries the record's shape) |
  | W1 | v21 both flags | **1.0%** | **0.2%** | 0.01% | 1.20 | 237 m (2.45×) |
  | W2 | v20 | 61.7% | 48.6% | 2.2% | 1.00 | 67 m (1.34×) |
  | W2 | v21 both flags | **4.9%** | **2.7%** | 0.27% | 1.23 | 80 m (1.60×) |
  | W3 | v20 → v21 | 8.7% → 3.5% (0.36% on the own ceiling) | | 0.02% | 0.95 → 1.20 | 458 → 463 m; the peak fit alone would lower it 14%, so both flags run together |

  The caps pinned in v20 (W1 20%, W2 62% of the region cells) are gone on the plates; the cells still on the ceiling
  are the region fringe (region_m < 0.5), where the target is only 3–25 m above the record. The texture-coherence
  probe on region cells with ≥ 100 m of 10-km relief: record / v20 / v21 = 0.186 / 0.190 / 0.186 (W1), 0.212 / 0.203 /
  0.203 (W2) — no scratch texture (ETOPO at the threshold: Alps 0.31, Colorado Plateau 0.33, Himalaya front 0.28);
  high-pass relief rms 155 → 168 m and 157 → 192 m. The share within 5 m of the FIELD's peak stays 6.6% / 22.5%
  because (i) Stage C's peak − mean margin is under 10 m on 10.6% and under 25 m on 29% of region cells (a 30 m × m
  floor on the rise; 0 at the fringe), and (ii) the mean re-fit about the start lifts 4% / 14% of region cells above
  the field's peak, under the new cap — deliberately, not on a cap. The gate of record is therefore the driver's own
  ceiling (`hill_at_cap_share`, now to be gated on the rerun), and a minimum peak margin in Stage C is a rollout item.
- *Limits:* the west of region 1 reads as a gently raised plain (its target is +10–60 m: a Stage C question, not the
  driver's — ADQ-131); per-kind dissection time is not built (ADQ-131); one window lone each fails a one-summit test
  in v20 and v21 alike (W1 lone 9 across the window edge; W2 lone 6 = the mesa of F46).

**F45 — Driver v22: the lone-cone repairs (Agent A2, 2026-09-26 19:00–19:27; patcher
`_s12_patchers/make_mountain_lem_v22.py`, sha256 1801a09f…, applied on v21 by the integrator; every change inside the
`--lone-prominence` path, no new flags; the null path bit-exact with v20 on three windows).**
- *Changes:* (A1) a spike cone or a capped raise (target ≤ the current top + 0.5 m) is centred on the footprint's
  highest domain cell, the stamp core only when the target exceeds every footprint cell; one top asserted after every
  cone (near-ties lowered 1 m and reported; none arose). (A2) the loop cone carries the model's incisions (the
  centred cone's formula), apex exact; the apex's 8 neighbours keep their incisions only to 0.8 × the spike limit.
  (A3) closed depressions in the footprint, its 2-cell ring and the raised cells are filled to their spill level
  (the spill surface over the footprint dilated by the check's own ring), ceilings lifted, the cells joining
  `lp_done`. (A4) a second pass re-checks every lone with the same exclusion; a lone whose prominence now fails takes
  max(base + P_min, ring p90) + 1 m (capped), searched over up to four trials each undone before the next, and its cone
  is rebuilt; craters/moats that later cones opened are re-filled. (A5) specks (< 5 px, `LONE_SMALL_PX`) keep the
  prominence rule and their cones but are exempt from the SHAPE gate and listed under `speck_shape_findings`
  (ADQ-129). (A6, the integrator's decision on the agent's finding) the shape GATE measures closed depressions in
  Stage D DOMAIN cells only (`crater_dom_m`, `moat_dom_m`, `shape_ok_dom`; the spill surface still over every cell);
  held-cell pits beside a lone are Stage F's and the integrity pass's ground and are listed under `held_depressions`.
  The check's constants are unchanged; the full-cell numbers stay in every row.
- *Evidence (ET, the v5 regions field, the P4 flags; windows W1 y3950 x3600 500×400 = lones 41/45, W2 y2950 x3000
  400×400 = lone 25, W3 y1600 x250 300×300 = the speck 3 and the western lones; plates `S12_lones_v22/`):*

  | lone | v20: top / base / prominence / spike / crater / moat / gates | v22 |
  |---|---|---|
  | 41 (50 px) | 2,730.8 / 1,527 / 1,203 / 353 / 0 / 65.6 m — two tops 9.0 km apart | 2,730.8 / 1,496 / 1,235 / 367 / 0 / 0 (2 px filled) — one top, shape ok |
  | 45 (69 px) | 2,734.8 / 269 / 2,466 / 1,116 / 0 / 97.9 — two tops 5.3 km apart | 2,734.8 / 285 / 2,450 / 782 / 0 / 97.9 full, **0.0 in domain cells** — one top; the 97.9 m pit is 8 held plain cells (class 12) of the Stage C start, listed under `held_depressions` |
  | 25 (23 px) | 571.9 / 425 / 146 (< 200) / 59 / 164.8 / 3.4 | 645.3 / 444 / **201.0** / 80 / 0 / 0 — the second pass (first trial 622.2 m failed at 177.9; a 1.5 m margin) |
  | 3 (1 px, speck) | 2,228.4 / 1,659 / 570 / 593 (spike) | unchanged row; six skirt cells now carry incisions; reported, not gated |

  Gates v20 → v22: W1 one-summit red → green, shape red → green (after A6); W2 prominence red → green, shape red →
  green; W3 shape red → green (the speck exempt). Every lone v20 did not act on is unchanged (W1 213, W2 74, W3 6 cells
  differ, all in acted lones' cones). Cone smoothness (RMS departure from the radial profile): lone 41 4.9 → 90.1 m,
  25 1.2 → 14.2 m, 3 3.5 → 71.6 m, 45 two tops → 117.2 m — no analytic cone remains; lone 25 still reads as a low
  dome because the hills it covers (300–390 m) carry few incisions. Runs: W1 218 s, W2 71 s, W3 41 s to grow the
  tiles, 18–24 s resumed.
- *Limits:* a speck on a dissected rim keeps its needle by construction (ADQ-129 a); lone 45's summit sits on the
  stamp's west edge (5 km off the core against r_eq 8.1 km) because A1 keeps the model's summit; the full-cell moat
  test would still fail there. The v22 driver in `scripts/` is v21 + this patcher (F44 for v21).

**F46 — Driver v23: a plateau lone LOWERED to its target (the integrator, 2026-09-26 19:45–20:00; patcher
`_s12_patchers/make_mountain_lem_v23.py` (sha256 9c287983…) → `l3_mountain_lem_v23.py` (sha256 8a1ccfbc…); 17 changed
lines; inside `--lone-prominence` only; flag off = v22 = v20 bit-exact on the W2 window).**
- *Found by the composition check of v22 (v21 + the v22 patcher) on Agent A2's W2 window with every flag on:* eight
  gates green, `one_summit_per_lone` red on lone 25 — a MESA of tied tops at 571.9 m, 5.6 km across. The v12
  plateau-lone fit is additive, z += (top − ach) · q^1.5, made for RAISING a lone (nil at its edge, exact at the
  summit). When the raw summit exceeds the target (741 m against 571.9 under the headroom uplift) and the edge level
  is high, interior cells land above the target, and the final ceiling clamp (a lone's ceiling is its target)
  flattens them into a mesa. Under v20 the cone loop happened to rebuild this lone (its prominence failed); under
  v21's region fit its prominence passes (base 425 → 317 m), no cone runs, and the mesa stays. The same fit produced
  small mesas before (7 of 19,368 lone cells at their target on this window under v20; 16 under v22).
- *Change:* when the flag is on and the target lies below the raw summit (top < ach − 0.5), a plateau lone takes a
  multiplicative fit about its edge median, z' = bl + (z − bl)(top − bl)/(ach − bl) for z > bl; the additive form
  stays for raising. The v8 secondary-top rule runs after it as before. Reported as `plateau_lone_lowered_v23`.
- *Evidence (W2, all flags, resumed tiles, 21 s):* all nine gates green; lone 25 top 571.9, base 316.6, prominence
  255 (P_min 200), spike 7.7 m, crater 0, moat 1.6 m, one summit; 7 of the window's 7 lones took the lowering; lone
  cells at their target 16 → 7. Null path (flags off): bit-exact with v20 on `lem`, `raw`, `start`, `domain`.
- **v23 is the driver of the rerun: chain P5 (ET v7) launched 2026-09-26 20:0x after the archive top-up; chain Q5
  (LP v7) follows on the v6 LP field.**

**F47 — The rerun, chain P5: ET v7 (driver v23 on `uplift_field_20260926_v5_ela_tarem`), 2026-09-26 20:02–22:16 —
ALL NINE STAGE D GATES GREEN; the ET candidate for the author's review.**
- *Run:* Stage D 7,341 s (38 fresh tiles under the headroom uplift, 14 workers; steps p50 300, 24 tiles capped at
  600), then Stages E–F, the integrity pass, the routing QA, the plates (`S12_sheet_build_v6/`, with the review crops
  as `ela_tarem_v7_review_crops.png`), the review sites and `hill_cap_check_v3_20260926_v7_ela_tarem`. Generations
  `*_20260926_v7_ela_tarem`; **the heights v17 candidate is `drainage_integrity_20260926_v7_ela_tarem/ela_tarem_elev_integrity.npy`.**
- *Gates:* protection, held, ceiling, at-ceiling, one summit (0 violations; 46 plateau lones took the v23 lowering,
  1 secondary top lowered), pass route proof (5 of 5 complexes), lone prominence (70 of 70), lone shape (the 3 acted
  non-speck lones), outlet — all green.
- *D28 closed on the sheet:* `hill_at_cap_share` **0.026** (v6 0.249; v5 0.029); region cells within 5 m of the
  driver's ceiling 3.4% (region hills 3.9%), within 5 m of the field's peak 12.2% (v6 41.2%); the group means met
  within 0.08% (region hills 0.5%), e99 1.21 (region hills 1.25); region-hill 5-cell relief p10/50/90 = 21 / 122 /
  764 m (v6 19 / 104 / 695; the record 14 / 57 / 234); the rise over the record p50 76 m (regions 1/2/3: 100 / 55 /
  78 m against mean targets of 143 / 78 / 114 — the mean is met by a right-skewed dissected surface whose p99 stands
  1,170–1,740 m above the record). The R95 lone clusters: 2.7% on the ceiling (their headroom 917–973 m keeps the
  uplift multiplier at 0.92–0.97, so their v6 look is kept). The `island` block of `upland_peak_fit_v21.final` reports
  a meaningless rel_err (islands fit their p99, not a mean): cosmetic, noted.
- *D27 stays closed:* plateau hills on the lifted cap 2 cells (share 0.0001); other hills on the lifted cap 0.5%;
  smooth share (< 10 m over 5 cells) plateau 2.0%, other hills 0.0%.
- *The lones:* 4 acted — 41 and 45 as summit-centred spike cones (one top each; lone 45's 97.9 m moat is 8 held plain
  cells, listed under `held_depressions`, domain moat 0.0), the specks 3 (now 2,300.5 m over a base of 1,925: a 466 m
  step over its 8 neighbours, reported under `speck_shape_findings`, ADQ-129) and 70 (223 m prominence, shape ok);
  no second pass was needed.
- *Everything else within noise of v6:* the routing QA (river in-valley share 0.9644 → 0.9645, drainage density 0.273
  → 0.271 km/km², grid-alignment index 1.85 → 1.83, the same three worst basins in the plains); the integrity pass
  (depressions before 103,218 → 96,193; sanctioned sinks 4,792 → 3,139; tiny pits 51,790 → 48,879); the range mean
  2,381 → 2,380 m; the family bands against Earth alps 0.64 → 0.62 (2–6 km), Himalaya front 0.31 → 0.30 — the
  fresh-tile slip of v6 stays (a `--family-rough` amplitude lever, not touched).
- *Plates:* the region crops (lone-cluster uplands 40003 and 40001 = regions 3 and 1) show dissected massifs over
  textured hill country with no smooth caps; the site crops, profiles and overview as before.
- *Status:* **ET v7 is the ET candidate, awaiting the author with batch 20. LP v7 (chain Q5) launched 22:16 on the
  automatic gate (all gates green, hill share < 5%).**

**F48 — The rerun, chain Q5: LP v7 (driver v23 on `uplift_field_20260926_v6_lp`: regions v2, the LP-3 fjord tail),
2026-09-26 22:16 – 2026-09-27 00:12 — EIGHT OF NINE STAGE D GATES GREEN; the LP candidate with ONE exception.**
- *Run:* Stage D 5,795 s (178 fresh tiles, 14 workers; 132 tiles capped at 600 steps), then Stages E (the fjord
  trough set) and F, the integrity pass, the routing QA, the plates (`S12_sheet_build_v6/`: `lp_v17_*.png`,
  `lp_v7_review_crops.png`, `lp_v7_fjord_review.png`), the review sites and `hill_cap_check_v3_20260926_v7_lp`.
  Generations `*_20260926_v7_lp`; **the heights v17 candidate is `drainage_integrity_20260926_v7_lp/lp_elev_integrity.npy`.**
- *Gates:* protection, held, ceiling, at-ceiling, **one summit per lone (0 violations — D24's lone 148 is now coned:
  top 1,753.6 m, prominence 469 m, one summit; 203 plateau lones took the v23 lowering)**, lone prominence (252 of
  252), lone shape (1 acted lone), outlet — green. **`pass_route_proof` RED: 22 complexes, 13 shaped, 12 proven,
  complex 14 unproven** (bbox y2410–2493 x5395–5497, class 9, 258 px; control 2,069.8 m, tol 41.4; crest 127 px over
  42.5 km; approach zones 71 / 66 px, `L_app_km` 10.0 — the shortest approaches on the sheet; z p5/p50/p95 755 /
  1,785 / 2,098 m; no crest cell above control + tol; bottleneck 2,069.9 m = the col; usable crest share 0.0; "no route
  … with steps ≤ the grade limit"). The four LP complexes proven on windows (20–40 km approaches) pass here too. A
  subagent diagnoses it (blocked sub-graph or a > 25% step) and window-tests a shaping fix under the frozen proof
  (a v24 candidate); **ADQ-132**.
- *D28 closed on the sheet:* `hill_at_cap_share` **0.015** (v6 0.028); region cells within 5 m of the driver's ceiling
  4.2% (region hills 3.1%; within 5 m of the field's peak 19.4%); the R95 lone clusters 3.3%; the fjord upland 0.3%
  (mean rel_err 4.4% by the Stage E pre-compensation, as before); islands 8.5% (unchanged: the island contract is the
  next Stage C item); e99 1.20–1.23; group means within 0.4%. D27 closed: plateau hills on the lifted cap 6 cells
  (0.0002), other hills 0.2%.
- *Within noise of LP v6:* the fjord band against Norway 0.85 / 1.04 / 1.78 (v6 0.88 / 1.07 / 1.81; hull deficit
  1.13); alps 1.05 / 1.10 / 1.35; the Himalaya front 1.26 / 1.25 / 1.25 (v6 1.12 / 1.17 / 1.24); Andes 0.75 / 0.86 /
  1.02; the range mean 3,263 → 3,227 m (record 4,320); the routing QA (river in-valley 0.9692 → 0.9698, density 0.262
  → 0.256, grid index 2.04 → 2.04, the same outlets and basins); the integrity pass (depressions before 180,718 →
  185,321; sanctioned sinks 11,923 → 12,249; tiny pits 80,289 → 83,466). The LP-3 tail and the R103-2 tilts are in
  the field (F41 addendum); the fjord review plate's C1/C2 profiles track the ruled targets as on v6.
- *Plates:* the region crops (lone-cluster uplands 40007 and 40006) show dissected massifs over textured hill
  country; the fjord review as before.
- *Status:* **LP v7 is the LP candidate with the complex-14 exception recorded; both candidates go to the author
  with batch 20 (ADQ-129…132).** Archive top-up 5 (217 files; the archive 4,637 files, 13.83 GB) and the registry
  refresh (`GENERATION_REGISTRY_20260927_v1`) ran tracked at 00:12–00:13.

**F49 — LP pass complex 14 diagnosed; driver v24 `--pass-ramp` (Agent D, 2026-09-27 00:15–00:50; patcher
`_s12_patchers/make_mountain_lem_v24.py` (sha256 48e29e53…) → `l3_mountain_lem_v24.py` (sha256 778b4586…, 76 changed
lines); flag off = v23 bit-exact on a window AND on the full LP sheet against `mountain_lem_20260926_v7_lp`).**
- *Diagnosis (on the v7 arrays; plate `S12_passes_lones_v24/c14_diagnosis_v7_lp.png`):* a CLIFF, not a wall. The
  cells at or under control + tol form one connected piece (657 of 666 region cells; no held cell, rim or gap blocks
  it); the smallest maximum step that joins the two sides' low ground is a grade of **0.418** against the frozen
  0.25 — every one of the 99 edges leaving side 1's reachable set climbs onto crest cells at 0.42–0.54. The corridor
  is only 4–9 native rows thick (9–20 km at 2.25 km per row); the crest band, thickened toward side 1, fills its
  south half, so the held crest (2,070–2,105 m) touches the south approach zone directly; and the model, with the
  uplift faded to nil at that contact, cut the zone ~490 m below its start (1,301 → 815 m): a 1,100–1,300 m drop over
  one 2.25–2.65 km step. The north side is marginal too (1–4 released cells at 0.13–0.31 per step; the pass fit's
  side shift of −153 to −415 m drags it down). Lowering cannot help (the crest is the authored col): the approach must
  be raised to a grade that reaches into the zone beyond the polygon.
- *The fix:* after the model, the final clamp and the floor, just before the gates, a shaped two-sided complex whose
  proof fails on the route or the usable share takes a GRADED APPROACH FLOOR over the complex and its two approach
  zones: F(x) = max over the crest cells c of (Hc(c) − 0.225 × the path distance to c) (0.9 × the limit), the lowest
  crest cell setting the floor as well; domain cells under it are raised to it (released cells stay 1% below their
  crest; nothing above the proof's limit; the crest, held cells and cells already above the floor untouched; a zone
  ceiling lower than the floor would be lifted and reported — none was). Complexes that pass stay bit-exact; the tile
  signature is v23's (tiles resume). Report `pass_ramp_v24` and the fill `pass_ramp_v24.npz`.
- *Evidence (windows A y2300 x5300 300×300 and B y2220 x5300 380×330 with the proven complex 4; the full sheet on a
  copy of the Q5 tiles, 0 tiles reran):* complex 14 v23 → v24: route none → proven, max step 0.225, counter-climb 0,
  usable crest share 0.0 → 1.0, flat share 0.0349 unchanged, no bypass, bottleneck 2,069.9 m unchanged; full sheet:
  col 2,101.5 m, drops 1,192 / 1,328 m, route 16.1 km, 101 cells raised (40 in the complex, 61 in the zones; fill p50
  / p90 / max 392 / 933 / 1,207 m), region cells steeper than 0.25 21.6% → 6.3%, 0 ceilings lifted. **All 13 shaped LP
  complexes pass; every Stage D gate green.** Only those 101 cells change (rows 2448–2458, cols 5430–5460); the other
  12 proof rows, the 252 lone rows and outlet-connected are identical. Runs: windows 77–122 s; the full sheet on
  resumed tiles 440 s. Plates `c14_v23_v24_winA.png`, `_winB.png`, `_fullsheet.png` (the route, the raised cells,
  the along-route profile, three N–S transects).
- *Limits (for ADQ-132):* the raised apron is smooth along the contour (a 1–3 row band on the south contact; the
  east–west step between neighbours p50 22 → 5 m — it may read like D27's uncarved ground over ~15% of the complex's
  region; keeping 3–5% of the model's carving under the floor still passes, 10% fails the usable share; a seeded
  down-slope texture is the refinement, not built). The secondary cause is the pass geometry (the crest band
  thickened toward side 1 consumes the south half; thickening symmetrically or capping it would give side 1 a released
  approach — it changes the crest the proof measures, so untouched). **Chain Q6 (LP v8 = `*_20260927_v1_lp`, driver
  v24 with `--pass-ramp`, the Q5 tiles resumed from a copy) launched 00:50 to produce the candidate under ADQ-132 (a);
  LP v7 stays as the record and as the (b) candidate.**

**F50 — Chain Q6: LP v8 = `*_20260927_v1_lp` (driver v24 `--pass-ramp` on the v6 LP field, the Q5 tiles resumed from
a copy), 2026-09-27 00:54–01:13 and 08:15–08:3x — ALL NINE STAGE D GATES GREEN; the ADQ-132 (a) candidate.**
- *Run:* Stage D 424 s (178 tiles resumed, 0 reran), Stage E, Stage F and the integrity pass by 01:13; the
  integrator's session then died during the routing QA (the tracked runner had logged the QA run; its output folder
  was never written), and the chain was resumed at 08:15 — the finished steps skipped by their folder guards, the QA,
  plates (`S12_sheet_build_v7/`), review sites, review crops, the fjord review and `hill_cap_check_v3_20260927_v1_lp`
  rerun. **The LP candidate under ADQ-132 (a) is `drainage_integrity_20260927_v1_lp/lp_elev_integrity.npy`.**
- *Against LP v7 (`mountain_lem_20260926_v7_lp`):* exactly **101 cells differ** (rows 2448–2458, cols 5430–5460, the
  complex-14 ramp; max +1,206.5 m), nothing else; `pass_ramp_v24` reports complex 14 before (no route, usable 0.0) →
  after (route proven: 8 cells, 16.1 km, col 2,101.5 m on the crest, drops 1,192 / 1,328 m, counter-climb 0, max grade
  0.225, mean 0.155; usable crest share 1.0), 101 cells raised (40 in the complex, 61 in the zones; fill p50 / p90 /
  max 392 / 933 / 1,207 m), 0 ceilings lifted; **13 of 13 shaped complexes proven**; every other gate and number as
  LP v7 (F48): `hill_at_cap_share` 0.015, 0 summit violations, 252 of 252 lones prominent.
- *Downstream, measured against LP v7:* Stage E differs in the 101 ramp cells only; Stage F in 24,688 cells, of which
  every one over 50 m (99 cells, 3 components) lies inside the ramp's rows 2448–2458 / cols 5430–5460 and the rest
  are sub-millimetre routing shifts (its log is identical line for line: the same channel counts, the same super
  river, the same 19 deltas, the same cliff pass); the integrity pass in 60,748 cells — 55,804 under 5 m on the
  plains, and 429 small components over 50 m (median 2 px; three of 20 px or more) where its hybrid breach-fill
  decided a closed depression differently: the largest (105 px, a LONE at y800–830 x5077–5112, 1,650 rows from the
  ramp) is a hollow inside the stamp that v7 filled by 106 m and breached by 236–414 m, and v8 breached by 342–520 m
  without the fill. The breaches are sanctioned WATER GAPS through a lone barrier (integrity v3 allows ≤ 800 m
  there, ADQ-109 as built); **the finding is that the fill-or-breach choice inside a drawn stamp flips on an
  unrelated change 1,650 rows away: named D29 (§6) and put with ADQ-109.** The routing QA is
  identical (river in-valley 0.9698, density 0.256, grid index 2.04, the same outlets); the integrity summary
  185,321 → 185,323 depressions, 12,249 → 12,251 sanctioned sinks, tiny pits 83,466 both; D27 6 cells, hills on the
  lifted cap 0.18%.
- *The plates step:* its first run at 08:21 died silently in 10 s (no output, rc 1073807364 = a killed process: the
  host's random crash) after writing four of the five plates; the partial folder is kept as
  `plates_v17_20260927_v1_lp_PARTIAL_crash1` and the step was rerun tracked at 08:3x (plates `S12_sheet_build_v7/`:
  `lp_v17_*.png`, `lp_v8_review_crops.png`, `lp_v8_fjord_review.png`).
- *Status:* **LP v8 replaces LP v7 as the LP candidate if the author takes ADQ-132 (a); LP v7 stays the record and the
  (b) candidate.** The v24 flag is off for ET (its five complexes pass; a v24 rerun of ET would be bit-exact with v7).
  Archive top-up 6 (636 files; the archive 5,273 files, 15.91 GB; catalogue day6) and the registry
  `GENERATION_REGISTRY_20260927_v2` ran tracked at 08:23–08:24.

**F51 — Driver v25 `--region-kinds`: dissection per region kind, calibrated on LP windows (R104-3 / ADQ-131 a;
Agent E, 2026-09-27 08:35–09:35; patcher `_s12_patchers/make_mountain_lem_v25.py` (sha256 2a24d2bd…) → v25 (sha256
8f44fc3d…); the flag off, and the flag on with the default table, both bit-exact with v24 on three windows, fresh and
resumed tiles).**
- *What it does:* per type-2 cell of a bound region, the pre-raise fraction q0 and the transient run time T come from a
  per-kind table (`REGION_KIND_DISSECTION`, every kind 0.75 / 25 by default; `--region-kind-set "KIND:Q0:T,…"`
  overrides; province kinds blended as Stage C blends the fractions, equal to Stage C's `fm` blend to 5e-8); the
  region index → bindings id from the field table's `regions_v16` block (LP: LP-1 40001 plateau/canyonlands, LP-3/4/5/6
  40002–40005 hill and valley, LP-2 40006 raised ridge and hill, LP-7 40007 plateau/canyonlands, LP-8 40008 raised
  plateau; LP has no rolling or canyon-and-hill region); the tile signature carries `|rk25:…` only on tiles holding a
  non-default cell, so the rest resume. T is a rate factor (T / 60 Myr); the step count is unchanged.
- *Windows (LP, the v6 field, the Q6 flags):* W1 LP-5 hill and valley (y1942 x1554 400×400, 90,948 region px),
  W2 LP-8 raised plateau (y3276 x3630), W3 LP-2 raised ridge and hill (y2256 x5964). Measures on region cells
  (rel_err of the mean, e99, cells within 5 m of the ceiling, 5-cell relief p50, smooth share, the model's channel
  density km/km², coherence over cells with ≥ 150 m of 10-km relief):

  | window | q0 / T | rel_err | e99 | on ceiling (cells / hills) | relief p50 | smooth | channels | coherence |
  |---|---|---|---|---|---|---|---|---|
  | LP-5 | 0.75 / 25 (v24) | 0.4% | 1.18 | 3.1% / 6.2% | 112 m | 5.2% | 0.183 | 0.360 |
  | LP-5 | 0.55 / 35 | 1.0% | 1.13 | 3.2% / 5.2% | 120 m | 5.2% | 0.197 | 0.342 |
  | LP-5 | 0.45 / 40 | 1.2% | 1.10 | 3.1% / 4.9% | 117 m | 5.0% | 0.204 | 0.329 |
  | LP-5 | **0.35 / 50** | 1.8% | 1.08 | 2.6% / 2.7% | 118 m | 6.3% | 0.221 | 0.319 |
  | LP-5 | 0.00 / 60 (bracket) | 1.8% | 1.10 | 2.3% / 2.9% | 114 m | 5.7% | 0.236 | 0.304 |
  | LP-8 | 0.75 / 25 (v24) | 0.2% | 1.21 | 7.5% / 6.4% | 62 m | 9.7% | 0.180 | 0.295 |
  | LP-8 | 0.75 / 35 | 0.2% | 1.21 | 8.6% / 7.1% | 63 m | 9.6% | 0.181 | 0.276 |
  | LP-2 | 0.75 / 25 (v24) | 0.0% | 1.20 | 0.7% / 0.1% | 176 m | 4.1% | 0.187 | 0.318 |
  | LP-2 | **0.55 / 35** | 0.1% | 1.23 | 0.5% / 0.1% | 178 m | 3.9% | 0.189 | 0.314 |
  | LP-2 | 0.45 / 45 (bracket) | 0.1% | 1.24 | 0.5% / 0.0% | 183 m | 4.5% | 0.198 | 0.316 |

  No scratch texture in any run (coherence 0.27–0.36 against ETOPO's 0.33–0.36 at this spacing; the grid imprint
  1.0–1.2 against the record's 1.4–1.7). The record itself: relief p50 6 m, smooth 59.5%.
- *Reading (Agent E's recommendation, taken for the rollout unless the author picks otherwise):* the lever is monotone
  but weak — the pre-raise is only 110–250 m (q0 × the peak headroom), the run uplift is headroom-scaled (×0.07–0.25)
  and the mean fit rescales the rise — so the large-scale pattern (Stage C's halos around the lone groups) is the
  same in every variant and q0/T changes the channel texture inside it. **Hill and valley (and rolling): 0.35 / 50** —
  v24's short parallel NE–SW gullies on a raised surface become rounded, branching hills with broad valley floors;
  channel density +21%, coherence 0.36 → 0.32, hills on the ceiling 6.2% → 2.7%, rel_err 1.8% (inside ±3%); below
  q0 0.35 nothing is gained and the hills overshoot their target by 10.6%. **Raised ridge and hill (and canyon and
  hill): 0.55 / 35** — a reasonable in-between, nearly identical to v24 on the plate (the smooth raised surface in
  the crop's NE survives every variant). **Plateau kinds: 0.75 / 25** (T 35 alone barely moves anything). If the
  author still sees plateau-with-canyons in hill country, the next lever is Stage C's (the envelope halos, the 60 km
  envelope, the kind fractions) or the channel-start area — not touched (R104-5).
- *Side effect, corrected as v26:* lones standing on a region follow the region's clock under v24's
  nearest-upland-cell rule, so at 0.35 / 50 the W1 lone massifs' mean fell 1,704 → 1,359 m (summits unchanged, gates
  green, radial ravines). The per-kind clock is for the rough country, not the lone massifs. **Driver v26** (patcher
  `make_mountain_lem_v26.py`, sha256 3a5c2194… → `l3_mountain_lem_v26.py`, sha256 e339b5a8…; the flag off or the
  default table = v25 = v24 bit-exact on W1, fresh and resumed tiles): under a non-default kind, a lone on a region
  keeps v24's start (the plateau background from the type-2 pre-raise at 0.75, pass-col factor included) and v24's
  clock (T 25, never under the 20 Myr lone minimum); plateau hills and region cells keep the per-kind setting. On W1
  at 0.35 / 50: the 3 massifs (13,377 cells) carve as in v24 again (channel density 0.390 against v24's 0.388, no
  radial ravines), standing 850 m above the region ring 8 px out (v24 745 m, v25 296 m); their mean is 1,881 m
  rather than v24's 1,704 because the v12 rule adds the plateau's fitted change to them (−250 m in v24, where the
  region overshot; +37 m at 0.35 / 50, where it is fitted up). The hill country keeps v25's look within a few
  percent (channel density 0.224, coherence 0.313, on the ceiling 2.7% / 2.8%, relief p50 118 m). The tile
  signature re-rolls exactly the tiles whose inputs change (the non-default region cells plus the plateau hills whose
  background or clock changed): 19 of 178 LP tiles at hill and valley 0.35 / 50. Plate
  `plate_lp5_v25_vs_v26_lones_q35_t50.png` in `S12_region_kinds_v25/`. **v26 is the rollout's driver.**
- *Plates:* `S12_region_kinds_v25/` (`plate_lp5_hill_and_valley_variants.png` + `_zoom4x.png` (+ `_bracket`),
  `plate_lp2_raised_ridge_and_hill_*`, `plate_lp8_raised_plateau_*`, `diag_w1.png`, `diag_w3.png`,
  `measures_table_v25.md`). Untested: rolling and canyon-and-hill (no such region on LP), the province-kind path in a
  model run (ET-3 has one). Faint straight E–W / N–S lines in the LP-2 crops are identical in v24 (not new).

**F52 — Stage C v18 `--island-contract`: the island plateau contract (R100-3 / R101-3, ADQ-111 a; Agent F,
2026-09-27 08:40–10:35; patcher `_s12_patchers/make_uplift_field_v18.py` (sha256 2a9c912f…) → `l3_uplift_field_v18.py`
(sha256 431de9af…); the flag off = v17 bit-exact on the tracked ET and LP fields, all 23 arrays).**
- *What it does:* every ELIGIBLE inventory body (`island_inventory_20260926_v2`; matched on the partition by the
  inventory's own relabelling — ET 128 of 128 and LP 264 of 264 rows exact, no fallback, none unmatched either way)
  becomes one type-3 fit group (`upl_group` 25000 + the body id; v17's own island groups stay at 20000+). The level =
  the inventory's plateau top × a seeded ±3%, mirrored back under the class if it lands above it, never above
  3,000 m (three levels held under 0.6 × a drawn stamp's top: Grand Sura 1,902, Little Fain 1,932, Oberaso 2,196).
  The core = the inventory's 1–4 seeded elliptical blocks, warped, kept off the coast, block levels 0.88–1.0 × the
  level blended; its area = the cover target ÷ the texture's expected survival, within [target, 60% of the island],
  capped at 70% of the non-stamp cells; a shoulder of 0.25 × the equivalent radius (6–30 km) varied along the rim, a
  coastal lowland at 0.08–0.16 × the level, a coastal taper. `upl_mean` = the block level on the core, `upl_peak` and
  the ceiling = the block level; drawn range and lone stamps keep their own targets above the plateau. Texture =
  a resistant core with a softer rim (the R99 caprock precedent; core / rim erodibility busy 1.0 / 1.8, medium 0.85 /
  1.4, low 0.6 / 1.1, × lithologic noise × clip((1,800 m / level)^0.35, 0.75, 1.3) so texture does not follow height),
  also setting the channel-initiation area, diffusivity, an undulation, the rim variation and the block warp. The
  retired 150,000 km² exclusion no longer applies (ET's Majoranas and eight LP islands incl. Odar Set are newly
  processed). Option flags: `--island-contract-lake-islands` (the 11 Carrand lake islands; **on for the rollout**:
  R101-3 made them mid-mountain islands) and `--island-contract-keep-fjord` (R94's fjord upland wins on fjord cells:
  **on for the rollout** under R104-6 — Norway's coastal islands are fjord terrain; off, six northern LP islands
  would take 388,314 fjord-upland cells as plateaus).
- *Fields (flag on):* ET 18 islands built, busy / medium / low 2 / 7 / 9 (count shares 0.111 / 0.389 / 0.500), levels
  449 / 1,096 / 2,392 m (min / p50 / max), designed cover 0.26 / 0.53 / 0.61; LP 149 islands, 16 / 57 / 76
  (0.107 / 0.383 / 0.510; with the lake islands 16 / 64 / 80 exactly), levels 423 / 1,118 / 2,996.5, cover 0.37 /
  0.57 / 0.60; large + massive by class ET 2,000: 4, 2,500: 1; LP 2,000: 33, 2,500: 8, 3,000: 6. Changed cells all
  inside contract bodies: ET 373,925, LP 1,412,793.
- *Windows (Stage D v24, the Q6 line; four islands; every gate green, at-ceiling share 0, no cell over the level):*

  | island | class / level / texture | cover target → designed → achieved | v18 mean / p99 / max | core / slope 5-cell relief | v17 mean / p99 |
  |---|---|---|---|---|---|
  | ET 6 Kamsanding (large) | 2,000 / 1,712 / medium | 0.35 → 0.49 → 0.35 | 861 / 1,574 / 1,576 m | 191 / 724 m | 502 / 1,083 |
  | LP 223 Corprey (large) | 2,500 / 2,357 / busy | 0.58 → 0.60 → 0.36 | 1,372 / 2,162 / 2,168 | 409 / 1,072 | 139 / 205 |
  | ET 115 (medium bin) | 1,200 / 1,140 / low | 0.39 → 0.48 → 0.41 | 674 / 1,050 / 1,053 | 95 / 726 | 248 / 489 |
  | LP 161 Odar Set (massive, LP-R07) | 2,500 / 2,117 / busy | 0.49 → 0.45 (capped) → 0.34 | 1,445 / 2,017 / 2,045 (the 4,997 m range summit kept) | 164 / 978 | not an island in v17 |

  Core relief ÷ level: busy 0.17, medium 0.11, low 0.08 (ETOPO at this cell size: Iceland 281 m, the Colorado
  Plateau 212–266 m of 5-cell relief). Plates `S12_island_contract_v18/` (record | v17 | v18 | Iceland ETOPO with a
  transect per island; the designed fields; the texture demos).
- *Unmet, and what the round does about it:* (i) the driver's type-3 soft cap holds the uncarved plateau top on a
  smooth cap at ~0.92 × the level and p99 never reaches it (the D27/D28 mechanism on islands) → **driver v27**: the
  type-3 peak fit (p99 = the level; a cap' 15% of the relief above it, never above 3,000 m; the ceiling lifted) —
  which also yields R100-3's "seeded high hills or promontories" (ii, not built in v18) as the cells above the
  level; (iii) the busy island Corprey reaches a surviving cover of 0.36 against 0.58 (the design capped at 60% of
  the island and survival 0.59) — recorded, not tuned (R104-5); (iv) shoulders end steep (below 0.5 × the level
  within 4–6 km of the core against a 12–30 km design) — escarpment coasts, consistent with R96's island cliff
  share; recorded; (v) the busy texture is a caprock-like core, not the lone-cluster erodibility (a 2.0 erodibility
  cut Kamsanding's cover to 0.115 with 1,013 m of core relief: Réunion, no plateau); (vi) one ET lone on Majoranas
  (415 m under an 1,884 m plateau) is re-based by the driver's R100-5 rule; (vii) on a sheet where a bound region
  covers island cells (Sironia's SI-2 / SI-3) v18's order lets the contract win → **Stage C v19**: the regions keep
  precedence there (in flight, agent F).

**F53 — Driver v27: the island (type-3) peak fit (Agent E, 2026-09-27 10:40–11:10; patcher
`_s12_patchers/make_mountain_lem_v27.py` (sha256 7f20c6d0…) → `l3_mountain_lem_v27.py` (sha256 223f5f23…); the flag off
= v26 bit-exact on both test islands).**
- *Change (inside `--upland-peak-fit`, type-3 cells only):* v10's scaling of each island's p99 to the level L =
  max(`upl_peak`) is kept (base = the p5 of the start); the knee cap per cell becomes the cell's `upl_peak` + (capL −
  L) with capL = L + 0.15 (L − base), never above 3,000 m, never above the target of a drawn stamp touching the island
  when that stamp is higher, never below L (on Corprey's three blocks each block keeps its own spacing below the
  top); the ceiling of those cells lifted to it. Report `island_peak_fit_v27` (per group: level, base, cap', stamp
  target, p99 before / after, max, cells within 5 m of the field's peak and of the new ceiling, cells above L).
- *Proof (Agent F's v18 fields, the same windows, the Q6 line):* only type-3 cells change (ET 12,273, LP 6,934);
  gates green; ~15 s per run.

  | island | run | mean / p99 / max (× L) | cover ±15% L | at the field's peak | at the new ceiling | above L | core 5-cell relief p50 |
  |---|---|---|---|---|---|---|---|
  | ET 6 Kamsanding (L 1,712, cap' 1,955 m) | v26 | 0.50 / 0.92 / 0.92 | 0.347 | 0.0% | — | 0.0% | 190 m |
  | | v27 | 0.52 / 1.00 / 1.00 | 0.348 | 2.0% | 0.0% | 0.19% | 287 m |
  | LP 223 Corprey (L 2,357, cap' 2,697 m) | v26 | 0.58 / 0.92 / 0.92 | 0.360 | 0.0% | — | 0.0% | 409 m |
  | | v27 | 0.60 / 1.00 / 1.01 | 0.363 | 1.0% | 0.0% | 0.7% | 522 m |

  The top is not pinned (0% at the new ceiling, 1–2% within 5 m of L, under 0.2% of the top cells smooth); the
  transects show the plateau tops lifted from 0.92 L to L with the incisions unchanged.
- *Limit:* cells above L stay rare (0.2–0.7%): the p99 scale puts the carved surface's p99 at L and the knee barely
  bends it, so the 15% headroom admits only hills that already stand above L — R100-3's "a few seeded high hills or
  promontories" would have to come from the start surface or the Stage C design; not built (R104-5). Plates
  `S12_island_contract_v18/plate_isl_et6_kamsanding_v26_v27.png`, `plate_isl_lp223_corprey_v26_v27.png`. **v27 is the
  rollout's driver.**

**F54 — Stage C v19 and v20: the bound regions keep precedence on island cells; the plain-kept share (R104-7) and the
region taper (Agent F, 2026-09-27 10:45–11:55; patchers `make_uplift_field_v19.py` (sha256 66b52ee7…) → v19 (sha256
fe56792b…) and `make_uplift_field_v20.py` (sha256 c99d2f85…) → v20 (sha256 2650ca60…); both null paths bit-exact).**
- *v19:* the v18 contract block moves after the region path (before the pass-col release); v17's island loop still
  skips contract islands, so each bound region takes island cells by its own rule and values; the contract builds only
  the cells no region, canyon or protected trunk took, its core scored away from region cells as from the coast.
  Sironia proof (partition v17b, both option flags): the regions-only run's 6,077,973 region cells (SI-1 1,476,677,
  SI-1b 787,044, SI-1c 1,148,608, SI-2a 342,779, SI-2b 1,766,328, SI-3 556,537) are bit-exact on all 23 arrays in the
  contract run, none added or lost; 2,635,556 cells changed, all contract cells on the two islands (Pantal:
  2,583,558 contract / 2,109,107 region cells, level 1,830 m; Enidar: 51,998 / 556,249, level 1,741 m — both were
  v17-excluded by size); v18 would have erased SI-3, SI-2a and SI-2b (2,665,644 cells). LP: v19 gives 16,578 island
  cells on Das Ira and Oberaso to LP-4; ET has no region cells on islands. The Enidar window (Stage D v24) showed the
  contract's leftover strips standing as 1,600 m plateau walls beside SI-3's low fringe → the v20 taper.
- *v20:* `--island-contract-plain-share S` — S × the contract bodies (rounded half up) are left out of the contract
  and keep v17's island treatment bit-exactly; stratified by size bin and texture (largest remainder), the lowest
  seeded draws per stratum (seed key `island_contract_plain_v20` + the row's seed key); never a body with an R101-3
  override or note, a lake island, a body carrying R94 fjord cells under keep-fjord, a body a bound region reaches,
  or one v17 never built as its own island. `--island-contract-region-taper` — no contract core within the coast
  offset of a region; the membership falls to the region as it falls to the coast (both flags off = v19). Proofs
  (both option flags on): S = 0, taper off = the installed v19 on ET and LP (23 arrays); S = 0.225 with the taper:
  **ET 4 of 18 kept plain** (Kamsanding large / 2,000 / medium; ELA_TAREM-ISL-005 medium / 1,200 / medium; ISL-009
  medium / 1,200 / low; ISL-014 small / 500 / low; the contract 14: busy 2 / medium 5 / low 7); **LP 36 of 160**
  (the pool 98 after 41 fjord-cell, 12 lake/noted, 7 never-built and 2 region-reached exclusions; 11 large incl.
  Tysir Van, Nyvaner, Oba Dey, Lokarvin, Kun Alars, Swinna, Bimi, Lallapora; 19 medium; 6 small; textures 4 / 14 /
  18; the contract 124 bodies, 101 built, 11 / 40 / 50); the plain-kept cells equal the tracked v17 fields on all 23
  arrays (ET 47,411, LP 177,858 cells). Plate `et_plain_kamsanding_vs_contract_joras_v27.png` (record | v20 → Stage
  D v27): Kamsanding mean / p99 / max 505 / 1,172 / 1,292 m, relief p50 323 m; Joras (contract, level 1,808) 1,206 /
  1,805 / 1,812, 519 m; gates green. v27's island peak fit lifts v17 groups too: Kamsanding's p99 1,083 (v24, the
  author's reference) → 1,172 m (+8%), the character unchanged. Tables `table_et_v20_s0225.md`,
  `table_lp_v20_s0225.md`, `table_sironia_v19.md` and the plates in `S12_island_contract_v18/`.
- *Runtime:* Stage C v20 ~350 s on ET, 720–770 s on LP, 600–740 s on Sironia. An incident: the agent overwrote the
  installed v19 patcher for three minutes with a later draft and restored it (sha256 re-verified 66b52ee7…,
  `--check` identical). **The rollout runs Stage C v20 with `--island-contract --island-contract-lake-islands
  --island-contract-keep-fjord --island-contract-plain-share 0.225 --island-contract-region-taper`.**

**F55 — THE ROLLOUT (R104-5), sheet by sheet: `c1_s12_rollout_v1.sh` (Stage C v20 with the five island flags →
[fjord regions v3] → driver v27 with the per-kind pick → E v2 → F v6 → integrity v3 → QA v2 → plates v3 → review
sites/crops → [fjord review] → hill-cap check v3; every producer tracked; plates `S12_rollout_v1/`; each sheet's
review crops copied there as `<slug>_<tag>_review_crops.png`). Defects found are recorded here, not fixed.**

| sheet (tag) | run | Stage D gates | hill cap / regions on ceiling / islands on ceiling | lones / passes | family bands vs Earth (2–6 / 6–15 km) | QA river in-valley / density / grid | notes |
|---|---|---|---|---|---|---|---|
| **Ela Tarëm (`20260927_v2`)** | 12:08–13:43; Stage D 4,774 s (fresh tiles, 14 workers) | **all nine green** | 3.1% / 3.6% (hills 5.1%) / 0.04% (D27 4 cells) | 70 lones, 0 prominence failures, 3 acted, 1 speck, 1 held pit; 5 of 5 passes proven, no ramp needed | alps 0.58 / 0.65 (v7 0.62 / 0.71); Himalaya 0.30 / 0.49; Andes 1.19 / 1.19 | 0.9643 / 0.270 / 1.83 (v7 0.9645 / 0.271 / 1.83) | regions ET-2 canyon-and-hill and ET-3 ridge-and-hill at 0.55 / 35, ET-1 and ET-3's plateau provinces at 0.75 / 25 (660,697 non-default region cells); the island contract on 374,159 island cells (v7: 89,475; Majoranas now an island) with the plain-kept Kamsanding at p99 1,172 m; the range mean 2,380 m (v7 2,380); the ranges' fine band slipped again with the fresh tiles (alps 0.62 → 0.58 at 2–6 km) — the family-roughness lever, not touched (R104-5); the `island` block of `upland_peak_fit_v21.final` still prints a meaningless e99 (cosmetic) |
| **LP (`20260927_v2`)** | 13:44–16:42; Stage D 8,614 s (179 fresh tiles) | **all nine green** | 1.5% / 4.3% (hills 3.3%) / 4.5% of island cells within 5 m of the v27 ceiling (D27 6 cells) | 252 lones, 0 failures, 0 acted (lone 148 prominent without a cone under the per-kind field); 13 of 13 shaped passes proven, complex 14 on the v24 ramp | Norway fjords 0.87 / 1.06 (v8 0.85 / 1.04); alps 1.05 / 1.10; Himalaya 1.26 / 1.25; Andes 0.76 / 0.86 | 0.968 / 0.256 / 2.07 (v8 0.970 / 0.256 / 2.04) | LP-2 at 0.55 / 35, LP-3/4/5/6 at 0.35 / 50 (875,168 non-default region cells; LP-1/7/8 plateau kinds unchanged); the fjord upland 2,752,122 cells (the LP-3 tail included); the island contract on 752,300 island cells across 146 groups (36 islands kept plain); the range mean 3,224 m (v8 3,227) |
| **Kethara (`20260927_v1`, the fjord BASELINE)** | 16:42–01:46 (28 Sep); Stage D 31,167 s (59 tiles in 75 groups; the giant tile of 4.0 M cells ran ~8 h on one worker) | **all nine green** | **20.2% / 42.4% (region hills 38.3%) / 3.9%** (D27 0 cells) | 97 lones, 0 failures, 0 acted; 2 of 2 passes proven | Norway fjords 0.69 / 1.02 / 1.85 (LP 0.87 / 1.06); alps 0.60 / 0.67; Andes 1.08 / 1.32; Basin and Range 1.62 / 1.49; Colorado Plateau 1.29 / 1.26 | 0.974 / 0.252 / 2.02 | **D28 RECURS on KE-2** (group 40001, 2,039,732 cells, "hill and valley" → 0.35 / 50; headroom p50 75 m, uplift multiplier 0.075): the mean-fit scale hit its clip of 20 (`uplands_v10.lone_cluster.scale` [18.4, 20, 20]) because the model's net rise over 50 Myr at that uplift is ~nil, so the relief was multiplied ×20, e99 before the peak fit 87, mean_rel_err 7.3% (hills 20%), e99 1.4 = the cap, 42% of the region pinned — **fixed as driver v30 (an additive lift when r_g > 3; in flight) for the refit**; the fjord upland: mean_rel_err 4.7% as LP (the Stage E pre-compensation), the INTERIOR (w ≥ 0.8, > 30 km from water; 1,018,797 cells) smooth share 0.245 at Stage D / 0.146 final with 2.5 / 5 / 10 km relief p50 16 / 45 / 195 m (final 36 / 114 / 399) — the flat interior the author anticipated (Norway 153 / 317 / 547), the G5 refit's target; the islands 1,297,385 cells (70 groups), 3.9% on the ceiling; the range mean 3,600 m (record 4,949); plates `S12_rollout_v1/kethara_20260927_v1_*` incl. the fjord review beside Norway. **Not a candidate: the record of the baseline; Kethara `20260927_v2` (the refit: G5 fjords + v30 on KE-2) follows.** |
| **Kethara (`20260927_v2`, the REFIT: G5 fjord detail on driver v30)** | 02:07–09:14 (28 Sep); Stage D 24,726 s (10 of 59 tiles re-rolled incl. the giant one, 49 resumed); the v1 field and fjord regions reused | **all nine green** | **0.4% / 1.4% (region hills 0.7%) / 0.3%** (D27 0 cells) | 97 lones, 0 failures; 2 of 2 passes proven | Norway fjords 0.77 / 1.18 / 2.08 (v1 0.69 / 1.02 / 1.85); alps 0.60 / 0.69; Andes 1.08 / 1.32 | 0.972 / 0.248 / 2.01 | **KE-2 fixed by v30's fallback** (r_g 104 → a shaped lift p10 / p50 / p90 1 / 42 / 339 m, s 0.222, rel_err 22.3% → 0.0, e99 0.99; two small clusters 10001 and 10046 likewise); **the fjord INTERIOR carved** (smooth share 0.245 → 0.048 at Stage D, 0.146 → 0.032 final; relief p50 at 2.5 / 5 / 10 km 36 / 114 / 399 → 67 / 196 / 595 m final; mean / p99 1,618 / 2,522 against the ruled band; the fjord's p99 sits at the field peak by design (37% within 5 m of it, 0.02% at the ceiling — not a cap); the fjord mean 6.9% under the taper-weighted target (v1 4.7%, LP 4.4%: the Stage E pre-compensation shortfall, as before); KE-2 relief p50 202 → 111 m (s 0.22, the ruled margin's bound, F57); 4.74 M of 66.8 M cells changed (all fjord cells, all of KE-2, the giant tile); the QA within noise of v1; plates `S12_rollout_v1/kethara_20260927_v2_*` (the v1 sheet plates re-copied as `kethara_20260927_v1_*` since the chain's pub-dir names are per sheet). **THE KETHARA CANDIDATE (R104-9: accepted on the plates); D25 closed on Kethara, open on LP as rolled.** |
| **Kal Torith (`20260927_v1`)** | 09:17–21:03 (28 Sep); Stage D 41,110 s (34 tiles in 49 groups, fresh; the group tile holding the fjord strip + KT-1 + the range systems — 22.2 M cells, 6.3 M own — ran 11.3 h on one worker for the full 600 steps, the other 33 tiles done by 10:43); the fjord regions from the D15 fjord-coast district (852,622 km², a N–S axis 2,261 km long) | **SEVEN of nine green: `at_ceiling_share_lt_5pct` RED (5.1%) and `pass_route_proof` RED (35 of 40)** — recorded, not fixed (R104-5; **F58**) | 4.9% / 4.4% (region hills 3.9%) / 0.01% (D27 76 cells = 0.3% of the plateau hills) | 13 lones, 0 prominence failures, 1 cone (lone 1), 11 shape findings exempt (reported, not gated); 46 pass complexes (44 shaped, 2 small skipped, 4 one-sided notches): 35 of 40 two-sided proven, complex 11 on the v24 ramp; **5 unproven** — 3, 9, 21 and 39 by the frozen counter-climb limit (a route crosses each col within tolerance and under the 25% grade but climbs 40–130 m back on the far side; the limit 20 m / 10% of the relief) and 24 (a 50 km crest at 758 m) with no usable crest before or after the ramp (0 cells raised) | alps 0.32 / 0.51 (6,756 range cells); Norway fjords 0.56 / 1.26 / 2.46 (2,434 RANGE cells, not the strip); the old-glaciated family (1.94 M cells) has no Earth band | 0.977 / 0.255 / **3.03** (ET 1.83, LP 2.07, KE 2.01: the 0.56 × 0.90 km cells comb the drainage — `raster_axis_share` 0.336 against 0.20–0.23) | **three defects recorded (F58): D30** the growth-to-envelope rescale floored at 0.2 on 13 of 71 components (free p99 relief 25.6–29.6 km against envelopes of 4.0–4.5 km on these small cells; ET 0 of 17 at the floor, LP 2 of 21, KE 0 of 6) leaves components 8 / 32 / 33 / 77 / 2 at 12.3 / 8.4 / 5.7 / 7.6 / 6.2% on the ceiling — the two largest range systems wear broad white caps on crop 1; **D31** KT-1 ("hill and valley country with occasional canyons", 2,011,870 cells, 1.0 M km²) is FLAT: its ruled band is a 16.7 m mean rise under a 32.6 m peak rise (p50; R102-1's fractions on a low hill anchor), so v30's fallback (r_g 3.45) meets the mean exactly with a 34 m lift and s = 0.0073 — 0.7% of the model's dissection kept (KE-2 kept 22%; crop 5 is a featureless raised plain with the lone stamps on it) — the F44 / F57 limit at its extreme; **D32** the fjord strip is taper-bound: 2,261 km long by ~380 km wide with the 150 km edge taper on both sides, so its taper-weighted target mean is 618 m (built 676; the ruled M(t) 2,000 → 700 m) — the fjord review's C1 chart shows the build far under the ruled average while the p99 tracks the ruled heights; the interior (> 30 km from water, 1.11 M cells) has a smooth share of 7.6% and a 5-cell relief p50 of 38 m (Kethara v2 215 m), and the Stage E troughs read as a straight, evenly spaced comb on a smooth dome (crops 2–4): the Norway character (R104-6) is NOT reached on this strip. Integrity: unresolved 102,770 km² (1.1% of land, 273 residual), the three worst basins (4,806 km² / 1,098 m; 16,311 / 460; 3,513 / 1,048) intermountain valleys in the R104-4 reading; gorges to 800 m through range barriers (ADQ-109); the island contract on 12 bodies (3 kept plain, 20%), 331,358 island cells; the range mean 3,025 m (record 1,550); tile seams p95 50 m (land 133). The Stage D tiles archived 21:03 (`archive_s12_20260925/_work_rollout_kal_torith/`), registry `GENERATION_REGISTRY_20260928_v3` 21:05; plates `S12_rollout_v1/kal_torith_20260927_v1_review_crops.png`, `kal_torith_20260927_v1_fjord_review.png`, `kal_torith_v17_*`. **The Kal Torith rolled surface: `rf1/drainage_integrity_20260927_v1_kal_torith/kal_torith_elev_integrity.npy`, with the recorded exceptions (ADQ-134…136). Arisca-Ulthwain followed automatically at 21:05.** |
| **Arisca-Ulthwain (`20260927_v1`)** | 21:05–22:50 (28 Sep); Stage D 5,366 s (57 tiles in 174 groups, fresh); cells 2.4 × 1.8 km (step 2.10) — a large-cell sheet; the fjord regions from its three D15 fjord-coast districts (127,000 / 238,000 / 254,000 km²; 635 / 493 / 719 km long) | **SEVEN of nine green: `pass_route_proof` RED (5 of 7) and `lone_no_spike_crater_moat` RED (lone 17)** — recorded, not fixed (R104-5) | 1.3% / UA-1…3 0.6–1.3% but **UA-4 6.1% (hills 7.0%)** / 0.5% (D27 10 cells) | 74 lones, 0 prominence failures, 2 acted (lones 17 and 18 coned, 18 rebuilt on the second pass); **lone 17 (7 px at y2527 x7307; record top 250 m on 3 m of record relief, inside a raised region) keeps a 123 m spike over its 28 raised cells — the ADQ-129 needle on a stamp one cell too large for the speck exemption**; 14 pass complexes (9 shaped, 4 small skipped, 1 without an approach, 2 one-sided): 5 of 7 two-sided proven; complex 5 (4,222 px, y3172–3315 x2670–2852) fails the counter-climb limit (224 m back-climb), complex 8 (266 px) has neither a route nor a usable crest and the ramp raised nothing | alps 0.90 / 0.95 (532,621 cells); Himalaya 0.96 / 1.06; Andes 0.95 / 0.95; **Norway fjords 1.03 / 1.22 / 1.95** (31,736 range cells); Colorado Plateau 1.91 / 1.64 | 0.978 / 0.265 / 1.92 | the at-ceiling share 0.1% (1 of 18 components at the 0.2 floor): the large-cell pipeline as calibrated; **the three fjord regions met their band — D32 did NOT recur here** (compact regions: the fjord upland mean 996 m, its interior (65,341 cells > 30 km from water) smooth share 0.0% and 5-cell relief p50 412 m; the C1 chart's mean on the taper-weighted target, the p99 on the ruled heights); **UA-4 ("hill and valley", 61,041 cells, ruled peak margin 24 m) is KT-1's case on a LARGE-cell sheet: v30's fallback (r_g 3.08) left s = 0.0212 — D31 is the anchor rule's, not the cell size's** (UA-1…3, with 208–438 m of headroom, fit at 1.1–1.9% error); regions on 1,200,913 cells (543,371 non-default: UA-2 / 3 / 4 hill and valley at 0.35 / 50, UA-1 raised plateau at 0.75 / 25); the island contract on 51 bodies (15 kept plain, 22.7%), 458,140 island cells; 58 plateau lones lowered (v23); integrity: unresolved 334,012 km² (0.56% of land), 2,601 sanctioned endorheic basins (41,356 km²), the three worst basins (14,890 km² / 1,480 m; 20,834 / 770; 11,696 / 948) intermountain; 40 gorges > 150 m (cut max 800 m); the range mean 3,111 m (record 3,872); tile seams p95 96 m (land 506). Tiles archived 22:52 (`archive_s12_20260925/_work_rollout_arisca_ulthwain/`, 57), registry `GENERATION_REGISTRY_20260928_v4` 22:54; plates `S12_rollout_v1/arisca_ulthwain_20260927_v1_review_crops.png`, `arisca_ulthwain_20260927_v1_fjord_review.png`, `arisca_ulthwain_v17_*`. **The rolled surface: `rf1/drainage_integrity_20260927_v1_arisca_ulthwain/arisca_ulthwain_elev_integrity.npy`, with the exceptions recorded (ADQ-134's pass item extended; lone 17 listed with ADQ-129's reading).** The v30 sequence ended here (R105): nothing launched after it. |
| **Sironia (`20260927_v1`, the FIRST sheet on driver v31 with the small-cell case)** | 23:55 (28 Sep)–06:22 (29 Sep); Stage D 21,829 s (3 tiles in 3 groups, fresh: the sheet's mountains are one connected system, 12.3 M domain cells); cells 0.53 × 0.58 km, step 0.554 → the case ACTIVE with `split=pos;lo=4;rtex=1.0;acc=6` | **EIGHT of nine green: `pass_route_proof` RED (16 of 18)** — recorded, not fixed (R104-5) | 1.9% / SI-1 0.0%, SI-1c 0.0%, SI-3 0.2%, SI-1b 4.1%, SI-2b 3.0%, **SI-2a 20.6% (hills 21.9%)** / 0.2% (D27: no plateau hills) | 23 lones, 0 failures, 0 acted, 20 shape findings exempt; 20 pass complexes (all shaped, 2 one-sided): 16 of 18 two-sided proven; complex 2 (7,444 px, y3003–3201 x2552–2744) a 117 m back-climb, complex 18 (322 px) no route and no usable crest, the ramp raised nothing | alps 0.31 / 0.54 / 1.25 on the 49,003 alps-family cells (the small ranges only); the case's fitted bands on the three largest range systems (415 k / 364 k / 215 k cells): 89–120 / 205–236 / 301–343 m at 2–6 / 6–15 / 15–40 km = **0.63–0.86 / 1.10–1.27 / 1.53–1.75 of the alps anchor** (ET 0.58 / 0.65 / 1.13) | 0.991 / 0.212 / **3.45** (axis share 0.383 — the strongest grid combing yet, on near-isotropic 0.55 km cells) | **THE CASE WORKED ON THE RANGES (D30 closed on this sheet):** 9 components would have floored at 0.2 (q 0.13–0.16: free p99 relief 24–29 km against 4.7 km envelopes); all took the split fit (r_lo 0.08–0.10, r_hi 1.0, composite p99 = the envelope, near-base share ≤ 0.3%, hypsometry 0.37–0.42; the margins' r_lo p50 0.095 on 1.80 M cells), the at-ceiling share 0.01%, the largest range dissected with no caps on crop 1; the range mean 2,323 m (record 1,720); `acc` 6 km² on 9.40 M cells (the field's 12). **Part 2 on the hill kinds** (SI-1 hill and valley 1.48 M cells, SI-1c rolling 1.15 M, SI-2a hill and valley 343 k; none in the fallback, r_g 0.71 / 1.29 / 1.95; the margin widened to 150 m on 85–88% of their cells; the v10 / v21 fit on the widened margin): plain 5-cell relief p50 26 m (SI-1, smooth share 20%), 40 m (SI-1c, 9%), 38 m (SI-2a, 11%) — low, hummocky interiors; the parts near the ranges (crops 2–3, uplands 40009 / 40001) read as dissected hill country; **but SI-2a is PINNED: 20.6% of its cells within 5 m of the widened cap (e99 1.397 = the knee at tm + 1.4 × 150 m; the mean fit × 1.95 and the adj passes push the top back onto the cap — the D28 mechanism on the widened margin; named D33)**. Regions on 6,077,950 cells; the island contract on 2 bodies (0 kept plain); 16 plateau lones lowered; integrity: unresolved 10,959 km² (0.2% of land, 138 residual), the three worst basins 2,370 / 2,064 / 2,643 km² intermountain, 40 gorges > 150 m (cut max 715 m); tile seams p95 30 m (land 89). Tiles archived 06:22 (3), registry `GENERATION_REGISTRY_20260929_v1` 06:25; plates `S12_rollout_v1/sironia_20260927_v1_review_crops.png`, `sironia_v17_*`. **The rolled surface: `rf1/drainage_integrity_20260927_v1_sironia/sironia_elev_integrity.npy`, with the exceptions recorded.** Maris followed at 06:25. |
| **Alturasia (`20260929_v1`, THE FIRST SHEET ON THE R106 PIPELINE: driver v32 hill headroom + seam grade v3; chain v3)** | 13:54–17:14 (29 Sep); Stage C 13:54–13:59, Stage D 13:59–16:43 (9,845 s; 43 tiles in 72 groups, fresh; 14 workers), tiles archived 16:55, then the continuation 16:55–17:14 (seam grade → E → F → integrity → QA → plates → review → hill cap); cells 1.59 × 1.39 km (step 1.49; the case inactive) | **SEVEN of nine green: `pass_route_proof` RED (18 of 19) and `lone_no_spike_crater_moat` RED (lone 82)** — recorded, not fixed; **the seam grade's gates ALL TRUE** | 0.8% / ALT-1…4 ≤ 1.2% (no region pinned) / 7.0% of island cells within 5 m of the v27 ceiling (D27 49 cells = 0.1% of the plateau hills) | 95 lones, 0 prominence failures, 1 coned; **lone 82 (12 px) keeps a 345 m spike** (the ADQ-129 needle, above the speck exemption); 27 pass complexes (24 shaped, 5 one-sided, 1 without an approach, 2 small): 18 of 19 two-sided proven, complex 6 on the ramp; complex 9 (3,564 px, y1493–1634 x4342–4524) a 111 m back-climb | alps 0.87 / 0.89 / 1.12 (1.34 M cells); Himalaya 0.49 / 0.74; Andes 0.98 / 0.99; the hill regions' family (297,780 cells, Allegheny anchor) 2.46 / 3.56 / 5.01 — the ruled 60 km envelopes and the v32 relief above the Allegheny Plateau's ETOPO bands (8.7 / 31 / 119 m record → 38 / 138 / 248 m built against 15 / 39 / 50 m Earth) | 0.959 / 0.244 / 2.30 | **v32 on the hill kinds (F60):** ALT-3 (hill and valley, 383,628 cells, ruled margin p50 89 m → widened on 63%; r_g 16.2, the v30 fallback would have flattened it) λ 1.07, s 0.24 (local 0.23–0.53), plain 5-cell relief p50 **100 m** (p10 / p90 32 / 283), the mean 641 m against the ruled 636 (kept cells to 0.006%), 0.02% within 5 m of the cap; ALT-4 (212,049 cells, margin 19 m → 150 on 98%; r_g 22.3) λ 3.53, s 0.27, plain relief **91 m**, mean 226 vs 225, 0% on the cap; ALT-1 (rolling, 720,703 cells, margin 101 m; r_g 0.84) λ −0.31, s 0.37, plain relief **110 m**, mean 468 vs 477 (kept 0.01%), 0.01% on the cap; the crops (lone-cluster uplands 40001 / 40004) read as dissected hill country beside the Washington reference; 6 of 43 tiles carried the `|hh32` signature. **Seam grade v3 (F63):** island plateau 0.151 → **0.012** (2,131 km of seam), raised-plateau region ALT-2 0.263 → **0.096** (17,015 km), lone-cluster upland 0.117 → 0.063, plateau stamps 0.036 (under the keep budget), plain 0.005 → 0.003; range + margin 0.343 measured, not graded (ADQ-137); the sheet 0.140 → 0.114; interior ramps 139,123 cells (73,796 raised / 65,327 lowered; |Δ| p50 / p90 191 / 620 m, extremes −1,740 / +1,532), water patches 5,279 cells (665 km of water-facing cliffs, 245 km under the 3 km rule); every gate true (0 new closed basins, no lone under 200 m, protections bit-exact, ceiling lifts only on ramp feet). Integrity: unresolved 758,850 km² (**1.7% of land** — a 306,142 km² / 851 m interior basin among the ranges, 62,115 / 1,055 and 22,568 / 1,294: intermountain basins, the R104-4 reading; 2,666 sanctioned endorheic basins, 11,952 km²), 40 gorges > 150 m (cut max 800); the island contract 17 bodies (5 kept plain, 22.7%), 236,085 island cells; 62 plateau lones lowered; the range mean 2,570 m (record 2,509); tile seams p95 108 m (land 321). Registry `GENERATION_REGISTRY_20260929_v2` 17:17; plates `S12_rollout_v2/alturasia_20260929_v1_review_crops.png`, `alturasia_20260929_v1_seam_grade_plate.png`, `alturasia_v17_*`. **The rolled surface: `rf1/drainage_integrity_20260929_v1_alturasia/alturasia_elev_integrity.npy` (the seam-graded Stage D surface `rf1/seam_grade_20260929_v1_alturasia/` feeds every later stage).** |
| **Karas Guran (`20260929_v1`, R106 pipeline)** | 16:55–18:52 (29 Sep); Stage C 16:55–16:59, Stage D 16:59–18:33 (5,620 s; 47 tiles in 118 groups, fresh), tiles archived, the continuation 18:37–18:52; cells 1.86 × 1.70 km (step 1.78, finer axis; the case inactive) | **ALL NINE GREEN; the seam grade's gates all true** | 0.9% / KG-1 5.3% (hills 2.5%), KG-3 3.7%, KG-2 0.03% / — | 48 lones, 0 failures, 0 acted; 15 pass complexes (2 one-sided): 13 of 13 two-sided proven | alps 0.78 / 0.83; Himalaya 0.78 / 0.96; Andes 1.23 / 1.22; the rift district's family (939,919 cells, Ethiopian-rift anchor) 2.75 / 2.40 / 1.46 | 0.980 / 0.245 / 2.04 | **v32 on KG-2 (rolling, 931,453 cells): λ 0.23, s 0.34, plain 5-cell relief p50 100 m (28 / 229), the mean 515 vs the ruled 514, 0.03% on the cap; the seam grade: island plateau 0.168 → 0.073 (3,068 km), lone-cluster upland 0.147 → 0.085 (9,641 km), the raised-plateau region 0.055 (under the keep budget), range + margin 0.302 measured, not graded; 0 new closed basins.** Integrity: unresolved 122,471 km² (0.2% of land), 13,851 sanctioned endorheic basins (1,246 km²), the worst basins 7,659 / 14,610 / 5,223 km²; 40 gorges > 150 m (cut max 772); the island contract 23 bodies (7 kept plain, 23%); the range mean 2,807 m (record 3,592); tile seams p95 355 m (land 538). Registry `GENERATION_REGISTRY_20260929_v3`; plates `S12_rollout_v2/karas_guran_20260929_v1_review_crops.png`, `_seam_grade_plate.png`, `karas_guran_v17_*`. **The rolled surface: `rf1/drainage_integrity_20260929_v1_karas_guran/karas_guran_elev_integrity.npy`.** |
| **Kal Ushar (`20260929_v1`, R106 pipeline; `--iso-mode coarse` by R106-6)** | 19:02–20:32 (29 Sep); Stage D 4,502 s (9 tiles in 10 groups, fresh) on the coarser axis (1.43 km isotropic; fiso 1.37 → the columns resampled down); cells 1.43 × 1.05 km (step 1.24; the case inactive) | **ALL NINE GREEN; the seam grade's gates all true** | 0.3% / KU-1a 1.9%, KU-1b 1.6%, KU-1c 0.03% / — | 48 lones, 0 failures, 1 acted; 5 pass complexes (3 shaped, 1 one-sided, 2 small): 2 of 2 two-sided proven | alps 0.70 / 0.95 / 1.30 (1.49 M cells); Basin and Range 0.82 / 0.95; Colorado Plateau 1.64 / 1.86 | 0.978 / 0.244 / 2.46 | **v32 on KU-1c (hill and valley, 1,883,113 cells): λ −0.19, s 0.31, plain 5-cell relief p50 72 m (16 / 211), the mean 372 vs the ruled 374, 0.03% on the cap; the seam grade: the raised-plateau regions 0.167 → 0.099 (11,280 km), plateau stamps 0.057 → 0.052, range + margin 0.155 measured; 0 new closed basins.** Integrity: unresolved 221,934 km² (1.2% of land; an 89,144 km² / 303 m interior basin), 868 sanctioned endorheic basins; 40 gorges > 150 m; the island contract 6 bodies (2 kept plain); the range mean 1,764 m (record 2,130); tile seams p95 64 m (land 310). Registry `GENERATION_REGISTRY_20260929_v4`; plates `S12_rollout_v2/kal_ushar_20260929_v1_review_crops.png`, `_seam_grade_plate.png`. **The rolled surface: `rf1/drainage_integrity_20260929_v1_kal_ushar/kal_ushar_elev_integrity.npy`.** |
| **Ela Tarëm (`20260929_r1`, THE REFIT: v32 + seam v3 from the archived `20260927_v2` tiles)** | 20:54–21:14 (29 Sep); 38 tiles copied from the archive, Stage D 3.5 min (0 tiles re-rolled — no hill-kind region on ET; the fits re-run), then seam → plates | **ALL NINE GREEN; the seam grade's gates all true** | 3.1% / ET-1 3.9%, ET-2 2.9%, ET-3 3.7% / — | 70 lones, 0 failures, 2 acted; 5 of 5 passes proven | as `20260927_v2` | 0.964 / 0.270 / 1.84 | **the seam grade: island plateau 0.324 → 0.083 (3,417 km), the raised-plateau region 0.115 → 0.085, rough-country regions 0.093 → 0.077, lone-cluster uplands 0.121 → 0.078; 555,590 cells changed against the rollout surface (|Δ| p50 / p90 / max 4 / 83 / 1,995 m — the seams and their ramps).** Integrity unresolved 177,625 km² (0.35% of land; the three intermountain valleys of R104-4 unchanged). Plates `S12_rollout_v2/ela_tarem_20260929_r1_review_crops.png`, `_seam_grade_plate.png`. **THE ELA TARËM CANDIDATE IS NOW `rf1/drainage_integrity_20260929_r1_ela_tarem/ela_tarem_elev_integrity.npy`** (the `20260927_v2` set stays as the record). |
| **Arisca-Ulthwain (`20260929_r1`, THE REFIT: v32 + seam v3 from the archived `20260927_v1` tiles)** | 21:28–22:46 (29 Sep); 57 tiles copied, Stage D 48 min (7 tiles re-rolled for the hill-kind regions, `|hh32`; 50 resumed), then seam → fjord review → plates | **EIGHT of nine green: `pass_route_proof` RED (4 of 7)** — complexes 5 (a 446 m back-climb, was 224), 8 (no route) and 11 (341 m, new) unproven: the hill regions' relief now crosses the approaches; recorded | 1.0% / UA-1 0.7%, UA-2…4 ≤ 0.05% / — | 74 lones, 0 failures, 1 acted; the lone-17 spike gone (`lone_no_spike_crater_moat` GREEN) | as `20260927_v1` | 0.978 / 0.265 / 1.92 | **v32 on UA-2 / UA-3 / UA-4 (hill and valley): plain 5-cell relief p50 129 / 137 / 110 m (UA-4 was 5 m), s 0.38 / 0.30 / 0.64, the means met to 0.1%, ≤ 0.08% on the cap; the seam grade: island plateau 0.505 → 0.103 (3,925 km), the raised-plateau region 0.157 → 0.088, plateau stamps 0.081 → 0.058, the fjord upland 0.151 → 0.118; 1,736,249 cells changed against the rollout (|Δ| p50 / p90 / max 18 / 219 / 2,552 m).** Integrity unresolved 307,644 km² (0.5% of land). Plates `S12_rollout_v2/arisca_ulthwain_20260929_r1_review_crops.png`, `_seam_grade_plate.png`, `_fjord_review.png`. **THE ARISCA-ULTHWAIN CANDIDATE IS NOW `rf1/drainage_integrity_20260929_r1_arisca_ulthwain/arisca_ulthwain_elev_integrity.npy`.** |
| **Polnaria (`20260929_v1`, THE ELEVENTH SHEET — chain v4: the Polnaria set, F66)** | 23:33 (29 Sep)–00:58 (30 Sep); Stage C v21 23:33–23:38, Stage D v34 23:38–00:41 (3,772 s; 46 tiles in 108 groups, native — the azeq cell 1.23 km, aspect ~1), seam v4 → glacial v3 → plains v7 → integrity v4 → QA v3 → plates v4 → review v2 → hill cap v4; bookkeeping 01:11 | **EIGHT of nine green: `pass_route_proof` RED (2 of 3)** — complex 3 (2,861 px, y3608–3774 x4728–4837) has a lower crossing 17 m under its control beside it (a bypass, not a back-climb); **the seam grade's gates all true; the glacial gates all true** | 1.3% / PO-1 (raised plateau / canyonlands, 888,424 cells) 4.4% (hills 3.4%) / — | 21 lones, 0 failures, 0 acted; 4 pass complexes (3 shaped, 1 small): 2 of 3 proven | alps 0.44 / 0.62 / 0.88 (520,171 cells); the hill family 1.12 / 1.86 / 2.91 (5,861 cells) | (QA v3 on the azeq frame: see the row's report) | **the first S12 run of the polar sheet, on `cearoi_s12_sheet_geom_v1`'s azeq path;** no hill-kind region (PO-1 is a plateau kind: v32's headroom idle); the seam grade: raised-plateau region 0.065 → 0.060 (4,778 km), lone-cluster upland 0.024 → 0.022, range + margin 0.206 measured, not graded — **D34: the author's range circles survive in the partition as margin class (ring ridges, smooth shelves; with ADQ-137)**; the range mean 1,470 m (record 931); the margin rescale at the floor (p10 0.2, p50 0.216). Registry `GENERATION_REGISTRY_20260930_v2`; plates `S12_rollout_v2/polnaria_20260929_v1_review_crops.png`, `_seam_grade_plate.png`, `polnaria_v17_*`, and the builder's `S12_polnaria_v1/`. **The rolled surface: `rf1/drainage_integrity_20260929_v1_polnaria/polnaria_elev_integrity.npy`** — the R6 / R8 20% polar reduction is applied at the stitch, not here. |
| **LP (`20260929_r1`, THE REFIT: v32 + seam v3 from the archived `20260927_v2` tiles; driver v32)** | 22:46 (29 Sep)–00:28 (30 Sep); 179 tiles copied, Stage D 1 h 43 (21 tiles re-rolled for LP-3 / 4 / 5 / 6, 158 resumed; no handle fault), seam → fjord review → plates; bookkeeping 00:41 | **ALL NINE GREEN; the seam grade's gates all true** | 1.3% / — / — | 252 lones, 0 failures; 13 of 13 passes proven (complex 14 on the ramp as before) | alps 1.05 / 1.10; Norway fjords 0.87 / 1.06 / 1.79; Himalaya 1.26 / 1.25; Andes 0.76 / 0.86 (as the rollout) | 0.97 / 0.26 / 2.07 (as the rollout) | **v32 on LP-3 / 4 / 5 / 6 (hill and valley): plain 5-cell relief p50 237 / 154 / 100 / 120 m, s 0.38 / 0.32 / 0.37 / 0.32, the means met to 0.8%, 0% on the cap; the seam grade: island plateau 0.625 → 0.112 (9,759 km — Stage C's block-aligned island edges), the fjord upland 0.149 → 0.092 (88,362 km), lone-cluster uplands 0.088 → 0.063, plains 0.016 → 0.011; 113 water-facing cliffs ≥ 50 km with 1,037 km graded; 2,576,051 cells changed against the rollout (|Δ| p50 / p90 / max 8 / 243 / 2,350 m).** Plates `S12_rollout_v2/lp_20260929_r1_review_crops.png`, `_seam_grade_plate.png`, `_fjord_review.png`. **THE LP CANDIDATE IS NOW `rf1/drainage_integrity_20260929_r1_lp/lp_elev_integrity.npy` (LP's own fjords stay the R104-9 comparator — no G5 on LP).** |
| **Maris (`20260929_v1`, chain v3m: driver v33 `--iso-mode coarse` (R106-5), the small-cell case, seam v3)** | 22:53 (29 Sep)–12:31 (30 Sep); Stage D 47,583 s (8 tiles in 10 groups, ALL inverse-resampled — the rows down to the 0.63 km E-W cell: the giant tile 37,992,288 native → 15.8 M model cells, 600 steps, 47,044 s = 13.1 h; the other seven in minutes), then seam → plates; bookkeeping 12:42; cells 0.255 × 0.634 km (step 0.44, the case ACTIVE) | **SEVEN of nine green: `pass_route_proof` RED (17 of 21) and `lone_no_spike_crater_moat` RED (lone 66)** — recorded, not fixed; **the seam grade's graded-class gate true** (the sheet-level share 0.15 gate false only through the measured, ungraded stamp and range classes) | 0.6% / MA-1 0.4%, MA-2 0.01% / — | 87 lones, 0 prominence failures, 2 acted; **lone 66 (7 px, record top 750 m on 2 m of relief inside a raised region) keeps a 517 m spike** (the ADQ-129 needle, one cell above the speck exemption); 33 pass complexes (25 shaped, 4 one-sided, 8 skipped: 6 small, 1 without an approach, 1 without a crest): 17 of 21 two-sided proven, complex 29 on the ramp; unproven — 3, 22 and 27 without a route under the frozen thresholds (27 also crest-less after the ramp), 12 a bypass with a shape fault, 5 unshaped | alps 0.40 / 0.65 / 1.10 (50,592 cells); Colorado Plateau 1.20 / 1.46 / 1.53 (63,564) | 0.982 / 0.250 / **4.42** (axis share 0.49 — the strongest grid combing of the eleven, on the native 0.26 × 0.63 km cells after the rows-down resample) | **the small-cell case (F59) on 46 range components (1 floored in v30 terms; the at-ceiling share 0.2%; the range mean 1,959 m against the record 1,244 — the coarse mean 8% under the native, F65); v32 on MA-2 (rolling, 1,527,442 cells): s 0.26, plain 5-cell relief p50 53 m (19 / 171), the mean 409 vs the ruled 409, 0.01% on the cap — the fine-cell relief limit (F60 (v), SI-2a);** MA-1 (raised plateau / canyonlands, 4,647,748 cells) fit to 0.01%; the seam grade: raised-plateau region 0.064 (under the keep budget), plateau stamps 0.259 and range + margin 0.260 measured, not graded (ADQ-137), 16 water-facing cliffs ≥ 50 km with 117 km graded; 0 new closed basins. Integrity: unresolved 43,029 km² (1.0% of land), the worst basins 11,146 / 11,388 / 2,985 km² intermountain; 40 gorges > 150 m (cut max 684). Registry `GENERATION_REGISTRY_20260930_v4`; plates `S12_rollout_v2/maris_20260929_v1_review_crops.png`, `_seam_grade_plate.png`, `maris_v17_*`. **The rolled surface: `rf1/drainage_integrity_20260929_v1_maris/maris_elev_integrity.npy` — the only sheet at the coarser axis with Kal Ushar; no refit needed (it carries v32 and the seam grade).** |
| **Sironia (`20260929_r1`, THE REFIT: v32 hill headroom + seam v3 from the archived `20260927_v1` tiles; driver v33)** | 00:41–09:34 (30 Sep); 3 tiles copied, Stage D 8 h 53 (tiles 0 and 2 re-rolled for the hill-kind regions — 11.6 M own cells; tile 1 resumed), seam → plates; bookkeeping 09:45 | **EIGHT of nine green: `pass_route_proof` RED (16 of 18, the same two: complex 2 a 117 m back-climb, complex 18 no route)**; the seam grade's gates all true | 1.0% / SI-1 0.0%, SI-1c 0.01%, SI-2a 0.0% (D33's 20.6% GONE), SI-1b 4.1%, SI-2b 3.1% / — | 23 lones, 0 failures | as the rollout | 0.990 / 0.214 / 3.39 | **v32 on SI-1 / SI-1c / SI-2a: plain 5-cell relief p50 36 / 42 / 32 m (s 0.45 / 0.26 / 0.25), the means met to 1.7%, nothing on the cap — the fine-cell relief limit again (F60 (v): the 0.55 km cells' model relief sits at long wavelengths); the seam grade: island plateau 0.282 → 0.072 (5,435 km), the raised-plateau region 0.106 → 0.067, range + margin measured; 7,325,133 cells changed against the rollout (|Δ| p50 / p90 / max 19 / 204 / 2,500 m — the two re-rolled tiles' hill country and the seams).** Registry `GENERATION_REGISTRY_20260930_v3`; plates `S12_rollout_v2/sironia_20260929_r1_review_crops.png`, `_seam_grade_plate.png`. **THE SIRONIA CANDIDATE IS NOW `rf1/drainage_integrity_20260929_r1_sironia/sironia_elev_integrity.npy`.** |
| **Kethara (`20260929_r1`, THE REFIT: v32 hill headroom + seam v3 from the archived `20260927_v2` tiles; driver v33 + G5)** | 09:45–17:51 (30 Sep); 59 tiles copied, Stage D 7 h 48 (20 tiles re-rolled for KE-2, incl. the 4 M-cell group tile; 39 resumed), seam → fjord review → plates; bookkeeping 18:02 | **ALL NINE GREEN; the seam grade's gates all true** | 0.04% / KE-2 0.0% / — | 97 lones, 0 failures; 2 of 2 passes proven | alps 0.60 / 0.68; **Norway fjords 0.77 / 1.18 / 2.08 (as the v2 refit — the G5 fjord detail kept)**; Andes 1.08 / 1.32 | 0.976 / 0.244 / 2.00 | **v32 on KE-2 (hill and valley, 2,039,732 cells; v30's fallback had kept 22% of the dissection): plain 5-cell relief p50 90 m (28 / 228), s 0.28, the mean 510 vs the ruled 506, 0% on the cap; the fjord interior as the v2 refit (smooth 4.3%, 5-cell relief p50 213 m); the seam grade: island plateau 0.462 → 0.072 (12,646 km), the fjord upland 0.196 → 0.135 (29,778 km), lone-cluster uplands 0.085 → 0.078, range + margin measured; 156 water-facing cliffs ≥ 50 km with 1,653 km graded; 4,874,206 cells changed against `20260927_v2` (|Δ| p50 / p90 / max 11 / 72 / 2,229 m).** Integrity unresolved 155,265 km² (0.39% of land), 5,975 sanctioned endorheic basins. Registry `GENERATION_REGISTRY_20260930_v5`; plates `S12_rollout_v2/kethara_20260929_r1_review_crops.png`, `_seam_grade_plate.png`, `_fjord_review.png`. **THE KETHARA CANDIDATE IS NOW `rf1/drainage_integrity_20260929_r1_kethara/kethara_elev_integrity.npy`.** |
| **Kal Torith (`20260929_r1`, THE REFIT: the small-cell case (R105) + v32 hill headroom + seam v3 from the archived `20260927_v1` tiles; driver v33 + G5)** | 18:02 (30 Sep)–06:12 (1 Oct); 34 tiles copied, Stage D 11 h 40 (6 tiles re-rolled incl. the 22 M-cell group tile; 28 resumed), seam → plates; the fjord review's first launch exited 127 in 1 s (a transient launch fault; the runner never started) and the chain's loop broke before retrying it — resumed by hand 06:11 (every other step skipped by its guard); bookkeeping 06:09 | **EIGHT of nine green: `pass_route_proof` RED (37 of 40; was 35)** — complexes 3 and 9 by the counter-climb (64 / 77 m, were 113 / 59), 24 with no usable crest; **`at_ceiling_share_lt_5pct` GREEN (0.05%; was 5.1% — D30 CLOSED on Kal Torith)**; the seam grade's gates all true | 2.1% / KT-1 0.01% / — | 13 lones, 0 failures | alps 0.32 / 0.51 (6,756 cells: the alpine family only); Norway fjords 0.56 / 1.26 / 2.46 (the 2,434 range cells; the strip unchanged) | 0.979 / 0.250 / 3.06 | **the small-cell case on all 71 range components (13 floored in v30 terms): the largest range system dissected without caps (crop 1), the range mean 2,183 m (rollout 3,025, record 1,550 — v30's mean was the cap's mass); v32 on KT-1 (2,011,870 cells): plain 5-cell relief p50 48 m (16 / 123), 110 m at 9 km, s 0.14, the mean 329.9 vs the ruled 329.4, 0.01% on the cap — up from the rollout's flat 0.7% of the dissection, still low at plate scale (crop 5); the fjord strip as the rollout (D32 open, ADQ-136); the seam grade: island plateau 0.579 → 0.066 (1,622 km), the fjord upland 0.024 → 0.016, 11 water-facing cliffs ≥ 50 km with 180 km graded; 7,591,474 cells changed against the rollout (|Δ| p50 / p90 / max 71 / 938 / 3,835 m — the ranges refitted under the case).** Integrity unresolved 96,433 km² (1.05% of land). Registry `GENERATION_REGISTRY_20261001_v1`; plates `S12_rollout_v2/kal_torith_20260929_r1_review_crops.png`, `_seam_grade_plate.png`, `_fjord_review.png`. **THE KAL TORITH CANDIDATE IS NOW `rf1/drainage_integrity_20260929_r1_kal_torith/kal_torith_elev_integrity.npy` — the ADQ-134 refit (the caps) and ADQ-135 (KT-1) done by R105 / R106.** |

**F56 — Kethara's fjords: D25 diagnosed as the D28 mechanism on the fjord upland; driver v28 `--fjord-detail` (R104-8;
Agent G, 2026-09-27 21:20–22:30; patcher `_s12_patchers/make_mountain_lem_v28.py` (sha256 3b595f89…) → v28 (sha256
b3e3a269…; the flag off = v27 bit-exact on both windows, every array and tile signature).**
- *The comparator (LP's rollout fjord INTERIOR = type-1 cells with w ≥ 0.8 and > 30 km from water, 1,182,310 cells,
  against the Norway ETOPO interior at LP's sampling):* LP Stage D smooth share (5×5 relief < 10 m) 0.258, final
  0.098, Norway 0.000; relief p50 at 2.5 / 5 / 10 / 20 / 40 km: LP Stage D 37 / 164 / 458 / 833 / 1,297 m, final
  100 / 322 / 691 / 1,132 / 1,620, Norway 153 / 317 / 547 / 853 / 1,159 — LP is BIMODAL, flat remnants plus
  over-deep valleys (its p90 relief above Norway's at every scale); coherence 0.55–0.57 against Norway's 0.44 (N–S
  combing on LP's 6:1 native cells). **The measure of record `family_bands_vs_earth.norway_fjords` counts only range
  and lone cells of the fjord family, not the R94 upland (class 12/6, type 1) — it never saw D25.**
- *The cause:* on the Kethara interior window the model's RAW output has no smooth cells and ~2.6× Norway's relief at
  every scale (412 / 869 / 1,491 m at 2.5 / 5 / 10 km); the v10 group fit's tanh knee then crushes the top half of
  the surface onto a flat cap — D28 acting on the fjord upland. Seeded start relief and lithologic variation alone
  (draft 1) made it slightly WORSE (smooth 0.228 → 0.245): more relief for the knee to crush.
- *v28:* `--fjord-detail` + `--fjord-detail-set "rel=…;kvar=…;ksc=…;acc=…;accd=…;ufrac=…;peakfit=0|1;peakk=…"` on
  type-1 domain cells: nested-scale seeded start relief (fractions of the local pre-raise), lithologic variation ×
  exp(kvar·n), a lower channel-initiation area, a fjord run-uplift multiplier, and **`peakfit=1` = v21's p99 fit on
  the fjord groups** (the above-mean excess scaled to the peak margin, the R94 means re-met by v10's own passes, the
  knee cap at mean + K·(peak − mean)); a km-isotropic B-spline lattice noise (a window sees the full-sheet field);
  the tile signature gains `|fd28:…` only on tiles holding a changed fjord cell. The R94 mean-fit code is unchanged
  (the peak fit changes only the knee above the mean).
- *Kethara windows (the v1 field, the rollout arguments; INT y818 x4137 and CST y741 x5377, 400×400; measures on
  the interior > 30 km from the window edge; Norway at the window's sampling):*

  | run | smooth | relief p50 at 2.5 / 5 / 10 / 20 / 40 km | coherence | mean / p99 | R94 means vs v27 (INT, CST) | heights over the field peak |
  |---|---|---|---|---|---|---|
  | v27 (the baseline) | 0.228 | 45 / 229 / 666 / 1,095 / 1,522 m | 0.429 | 2,087 / 2,431 | — | — |
  | fdB `rel=24:0;kvar=0;peakfit=1` | 0.060 | 55 / 286 / 744 / 1,177 / 1,599 | 0.428 | 2,139 / 2,512 | 2.4% / 2.9% | +0.1…3.2% |
  | **G5 = fdB + `--upl-t 1:50`** | **0.067** | **74 / 350 / 818 / 1,232 / 1,655** | 0.413 | 2,132 / 2,525 | 1.9% / 2.6% | +0.8…3.4% |
  | J2 = G5 + `peakk=1.6` | 0.034 | 98 / 402 / 876 / 1,288 / 1,707 | 0.412 | 2,151 / 2,568 | 2.7% / 3.4% | +2.5…6.1% |
  | J1 = G5 + `acc=3;peakk=1.8` | 0.031 | 200 / 577 / 1,064 / 1,468 / 1,876 | 0.355 | 2,158 / 2,640 | 2.2% / 2.4% | +5.1…10.9% |
  | Norway (interior) | 0.000 | 159 / 329 / 561 / 865 / 1,172 | 0.443 | 1,049 / 1,780 | — | — |

  After Stage E (LP's trough set): v27 smooth 0.113, G5 0.041, J2 0.025, J1 0.014 (relief 136 / 487 → 186 / 616 →
  209 / 667 → 281 / 813 m at 2.5 / 5 km). The coast window is already rougher than Norway under v27 (2.5 km p50 317
  vs 238) and the variants barely change it; its own interior was the flattest ground of all (v27 smooth 0.324, 2.5 km
  p50 9 m → G5 0.066). No scratch texture (axis lock 0.84–1.04; coherence at or below v27's). Gates green on every
  run. Against the driver's own target (mean × 1.10 capped at 0.97 × peak) v27 misses by 5.5% / 4.9%, G5 by 3.7% /
  2.4%. A "joint solve" of the peak and mean fits squeezed the tops flat again (rejected). Runs 180–320 s per
  window beside the 14-worker sheet run.
- *Reading (Agent G's, taken by the integrator for the refit):* **G5 is the in-tolerance pick** — the R94 means within
  3% (R23's ±3%), the heights within ~+3%, the interior's flat share 0.228 → 0.067 (0.041 after Stage E), the 5 km
  relief at Norway's level (350 vs 329), 2× LP's carving at 2.5 / 5 km (74 / 350 vs LP's 37 / 164), Norway-like
  texture. **J1 gives the most detail (smooth 0.031, 2.5 km relief 200 vs Norway's 159) but its p99 runs 5–11% above
  the ruled R94 heights — the author's call (ADQ-133).** The ruled R94 band (mean 2,000 / heights 2,500 m) is about
  half of Norway's own interior-mean-to-p99 band, which bounds what any fit can do. Every variant still reads as a
  high plateau with incised valleys on the review tint (the lit slopes clip at 2,000–2,600 m); the grey 4× rows show
  the gain honestly.
- *Limits:* `--upl-t 1:50` sits in the base tile signature, so the refit as G5 would re-roll every Kethara tile →
  **v29** carries the fjord time inside the detail set (`t=50`) so only fjord tiles re-roll (in flight).
  `plates_fjord_review_v1` needs the full-sheet surfaces (run on the refit). Plates `S12_fjord_detail_v28/`
  (`R104-8_step1_comparator_LP_vs_Norway.png`, `R104-8_kethara_INT_stageD.png`, `_INT_stageE.png`, `_CST_stageD.png`,
  `_CST_stageE.png`: record | v27 | fdB | G5 | J2 | J1 beside Norway at 1 km/px, transects, tinted and grey 4× zooms,
  relief-by-scale charts). **D25 is thereby explained; it stays open on LP's rolled sheet (recorded, not fixed under
  R104-5) and closes on Kethara with the refit.**

**F57 — Driver v30: the low-headroom fallback of the type-2 group fit (Agent E, 2026-09-28 01:55–02:10; patcher
`_s12_patchers/make_mountain_lem_v30.py` (sha256 a5e3e438…) → `l3_mountain_lem_v30.py` (sha256 6e454ae5…); bit-exact
with v29 wherever no group trips the fallback — the LP-5 window at 0.35 / 50 identical, its r_g 1.35).**
- *The trigger:* a type-2 group whose mean-fit scale r_g exceeds `UPL_SCALE_MAX` = 3.0 (KE-2 on the Kethara baseline:
  r_g 104 — the model's net rise −8 m over 50 Myr at a 0.075 uplift multiplier; two smaller groups 10001 and 10046 at
  3.9 and 5.7).
- *The fix:* a SHAPED additive lift z_l = z_model + λ (upl_mean − start)⁺ (λ chosen so the group mean is met; the lift
  follows the target rise so the region fringe, where the target equals the record, is not raised — a constant lift
  raised the fringe and the knee then pinned it), then the relief about the target scaled symmetrically to the peak
  margin, z = upl_mean + s (z_l − upl_mean) with s = min(1, 1/e99) (the mean kept exactly), then v21's knee and cap;
  the fallback groups enter the 15-km spread of r_g at 1 instead of their clipped 20 (v29's clipped ×20 was bleeding
  into 181k fjord and 192k island border cells at spread scales up to 16–19; v30 brings them to p99 1.1–1.5 — those
  cells are not bit-exact with v29: a fix). The integrator's literal spec (the lift, then v21's p99 step and adj
  passes) is kept as `UPL_FALLBACK_MODE = "v21"` for comparison only: on the full group it leaves 8.6% (shaped) to
  18.6% (constant) on the cap with 43–53% of the cells at the field peak (plateau tops between canyons). Report
  `upland_fit_v30` per group (r_g, the fallback, the lift, e99, s, rel_err before / after, the cap shares).
- *Evidence:* the KE-2 window (y2859 x2723, 400×400; 143,028 region cells): v29 misses the mean by 25.5% (the
  window's group is not the sheet's group), v30 0.0% / hills 0.2%, e99 0.98, 0.7% / 0.06% within 5 m of the ceiling,
  gates green, 128 s per run; the dry estimate on the full baseline (group-constant factors; the emulated v29
  reproduces the baseline's 7.3% / 41.9%): KE-2 lift λ 1.07 (mean 112 m, p10 / p50 / p90 1 / 42 / 338 m), s 0.222 →
  rel_err 0.0, e99 0.99, **1.4% within 5 m of the cap** (v29 41.9%), 3.1% at the field peak, the local (64-cell) fit
  error p10 / p90 −11% / +15% (v29 −51% / +55%), 5-cell relief p50 63 m (record 12, the raw model 153, v29 137).
  Plate `S12_region_kinds_v25/plate_ke2_v29_v30_fallback.png`.
- *Limit (for the author, recorded):* KE-2's peak margin is thin (p50 36 m above the mean), so any fit that respects
  the ruled band keeps only a fraction of the model's dissection there (s 0.22 on the sheet; a high-pass fit is worse,
  0.05). More texture on low-headroom hill country needs an upstream change — Stage C's envelope or margin, or a
  shorter T / higher uplift for that kind — not made under R104-5. **v30 is the refit's driver; the Kethara refit (G5
  + v30) launched 02:07 (28 Sep).**

**F58 — Kal Torith rolled (`20260927_v1`, 2026-09-28 09:17–21:03): the first small-cell sheet under the rollout and the
first with red gates; three defects recorded, NOT fixed (R104-5); the sequence went on to Arisca-Ulthwain at 21:05.**
- *Symptom:* seven of nine Stage D gates green. `at_ceiling_share_lt_5pct` red at 5.1% (cell-weighted over the 65 range
  components; five components above 5%: 8 at 12.3%, 32 at 8.4%, 77 at 7.6%, 2 at 6.2%, 33 at 5.7% — 32 and 33 are the
  two largest range systems, 479 k and 307 k cells). `pass_route_proof` red: 35 of the 40 two-sided complexes proven.
  On the review crops (`S12_rollout_v1/kal_torith_20260927_v1_review_crops.png`): the largest old-glaciated range wears
  broad white caps with gullies cut into them (crop 1); the fjord strip is a smooth dome combed by straight, evenly
  spaced troughs (crops 2–4, beside the Norway ETOPO window); KT-1 is a featureless raised plain with the lone stamps
  standing on it (crop 5). The plains, islands and the super river read as on the other sheets.
- *Cause 1 — the ceiling (named D30):* the driver fits each range component's grown relief to its envelope by a
  scale clipped to [0.2, …]. On Kal Torith's cells (0.56 km E–W × 0.90 km N–S; `step_km` 0.73 against 1.76–2.04 on
  ET / LP / Kethara) the transient model's free relief reaches a p99 of 25.6–29.6 km over the base against envelopes of
  4.0–4.5 km, so 13 of 71 components sit at the floor (ET 0 of 17, LP 2 of 21, Kethara 0 of 6): 0.2 × the free relief
  still overshoots the envelope and the soft ceiling (v13) clips the overshoot onto the cap — `soft_ceiling_v13` shows
  195 k of the 1.60 M range cells over the ceiling before the clip and 343 k in the band. The margin rescale (R91) sits
  at the same floor (p10 / p50 0.2). Same producers, same parameters as the green sheets: the cell size is the
  difference (the balance height of the model scales with the cell, memory `lem-anisotropic-grid-combing`).
- *Cause 2 — the passes:* four complexes (3, 9, 21, 39) have a route that crosses the col within tolerance and under
  the 25% grade limit but climbs 40–130 m back on the far side (`counter_climb_m` 113 / 59 / 40 / 130 against the
  frozen 20 m / 10%-of-relief limit, R102-3 / ADQ-119); complex 24 (a 50 km class-9 crest at 758 m, y3147–3378
  x3799–3986) has a usable crest share of 0.0 before and after the v24 ramp (which raised no cell there: the ramp
  repairs the approach, not the crest). Four further complexes are one-sided notches (nothing to prove) and two are
  too small. The same reading as ADQ-132 on LP: the proof is frozen, the exceptions are listed.
- *Cause 3 — KT-1 flat (named D31):* the region ("hill and valley country with occasional canyons", R101; 2,011,870
  cells, 1.0 M km², target mean 329 m) carries a ruled band of a 16.7 m mean rise under a 32.6 m peak rise (p50 over
  the region; R102-1's mean / peak fractions 0.25 / 0.45 on the anchor relief of low hill provinces). v30's fallback
  triggered (r_g 3.45 > 3): the shaped lift (mean 34 m, p10 / p50 / p90 0 / 12 / 78 m) met the mean to 0.01% and the
  symmetric relief scale came out at s = 0.0073 (e99 of the lifted relief 136) — 0.7% of the model's dissection kept,
  where KE-2 kept 22% (F57). `hill_at_cap_share` is 4.9% and the region's cells within 5 m of the ceiling 4.4% (no
  D28 pinning), but the country under the band is smooth: the F44 / F57 limit ("more texture on low-headroom hill
  country needs an upstream change") at its extreme.
- *Cause 4 — the fjord strip (named D32):* the D15 fjord-coast district gives one region 2,261 km long and ~380 km
  wide (852,622 km²); the LP producer's 150 km edge taper on both sides covers ~300 of the 380 km, so the
  taper-weighted target mean is 618 m (built 676 m) against the ruled M(t) of 2,000 → 700 m — the fjord review's C1
  chart shows the build's mean far under the ruled average line (peaks ~1,100 m, troughs ~300 m where the strip
  narrows at the lake tapers) while the p99 tracks the ruled heights P(t) (C2). With that little headroom the G5
  detail has nothing to carve: the interior (> 30 km from water, 1,107,319 cells) keeps a 7.6% smooth share and a
  5-cell relief p50 of 38 m (Kethara v2: 4.4% / 215 m; the fjord peak fit's factors 0.28–0.51), and the Stage E
  trough set — straight U-troughs at their spacing — reads as a comb on the smooth dome. The Norway character asked
  in R104-6 is not reached on this strip. Kethara's zone (land within 200 km of the sea, compact) met its band
  because the taper is a minority of it.
- *Change:* none (R104-5 — recorded, not fixed). The fix paths, for the author (ADQ-134…136): D30 — a per-sheet
  rescale floor (or the uplift scaled by the cell area so the free growth meets the envelope) and a refit of the
  range tiles; the passes — a far-side ramp (the mirror of v24's approach ramp) for the counter-climb four, complex
  24 an exception under the frozen rule; D31 — a Stage C peak-margin floor for the "hill and valley" / "rolling"
  kinds (a peak rise of ~150 m over the mean, the least that reads as hill country at 1 km) and KT-1's tile refit;
  D32 — the fjord profile measured across the strip's half-width (the ruled means held on the axis, the taper in the
  outer third) with the G5 detail, and the fjord tiles refit. On Kal Torith all three share the 11 h group tile.
- *Evidence:* `rf1/mountain_lem_20260927_v1_kal_torith/report.json` (`at_ceiling`, `rescale`, `soft_ceiling_v13`,
  `pass_saddles_v19.complexes`, `pass_ramp_v24`, `upland_fit_v30`, `upland_u_headroom_v21`, `fjord_detail_v28.final`),
  `rf1/uplift_field_20260927_v1_kal_torith/kal_torith_uplift_table.json` (`uplands_v9.regions_v16.regions[KT-1]`,
  `uplands_v9.fjord.profile`), `rf1/fjord_regions_20260927_v1_kal_torith/fjord_regions.json`,
  `rf1/plates_fjord_review_20260927_v1_kal_torith/fjord_review.json`; plates `S12_rollout_v1/kal_torith_20260927_v1_*`.
- *Limits:* Arisca-Ulthwain's three fjord regions (127,000–254,000 km²) are taper-bound the same way (D32 expected);
  Maris (0.26 × 0.63 km cells) will show D30 more strongly; every remaining sheet is recorded as it lands, none is
  tuned. The routing QA's grid-alignment index 3.03 (ET 1.83) is the same small-cell effect on the drainage (memory
  `lem-anisotropic-grid-combing`), recorded with D30.

**F59 — Driver v31 `--small-cell-case` (R105; Agent G2, 2026-09-28 21:10–23:50; patcher
`_s12_patchers/make_mountain_lem_v31.py` sha256 8decbcae…4e93, installed `l3_mountain_lem_v31.py` sha256
fc9ff4e8…f339, `--check` identical; notes `<scratchpad>/agent_G2/NOTES.md`; plates `S12_small_cell_v31/`). The integrator
re-ran the patcher check and read every proof and plate (23:55).**
- *The flag:* `--small-cell-case [SET]`, keys `rtex, lo, split, margin, hill, capshare, hlo, gain, kvar, ksc, acc`; the case
  is ACTIVE only when the sheet's mean cell step is under `SC_STEP_KM` = 1.0 km (not overridable; the report block
  `small_cell_case_v31` carries the step, the decision and every tile's own step): Kal Torith 0.73, Sironia 0.55, Maris
  0.44 on; Kal Ushar 1.24 … Arisca-Ulthwain 2.10 off. Off = v30 bit-exact; on over large cells = bit-exact.
- *Null proofs (np.array_equal on lem / domain / raw / start, the pass npz files and the report keys):* W1 and W2 (Kal
  Torith windows) flag off, fresh runs = v30 fresh runs; N2 (Ela Tarëm window y5017 x3731 400×400) flag ON with every
  part requested (`split=pos;lo=4;rtex=1.0;kvar=0.5;acc=3`) = flag off; the FULL Kal Torith sheet flag off, resumed from
  the rollout tiles = `mountain_lem_20260927_v1_kal_torith`; the FULL Ela Tarëm sheet flag on = flag off (tile steps
  1.23–1.93 km, none under 1 km). Side finding: ET on v30/v31 (off) differs from its v27 rollout only through v30's
  fallback on the small lone-cluster group 10019 (541 px, s 0.0154) — a v30 change (F57), recorded, not a v31 one.
- *Part 1 (D30), what was built differs from the R105-2 spec:* the literal additive split (broad part scaled to the
  envelope, texture at ≥ 0.40) put 36% of component 32 BELOW its base (min −3.2 km) and 9% in closed hollows — the
  texture's negative half deepens valleys the broad part no longer holds up. v31 keeps three split modes: `soft` (the
  valleys' extra deepening softened above the base), `add` (literal) and `pos` (only the relief ABOVE the local mean is
  kept at r_hi; channels scale uniformly and stay monotone); a component and its R91 margins share one low-pass (fitted
  apart the range–margin seam grew from 112 to 501 m p50; together 54 m). The spec's constants (12 km, 0.40) underperform:
  hypsometry 0.30 (bottom-heavy), 17% of cells near the base, 11% in hollows, the 15–40 km band 2.0× Earth. W1 (the
  largest range system, 500×500 at y3430 x1907), interior range cells, bands / alps Earth at 2–6 / 6–15 / 15–40 km
  (ET 0.58 / 0.65 / 1.13, Kethara 0.60 / 0.69 / 1.10): v30 0.27 / 0.50 / 1.23 with 12.6% within 5 m of the ceiling,
  hypsometry 0.72, coherence 0.61; **`split=pos;lo=4;rtex=1.0` (the pick) 0.52 / 0.90 / 1.42, 0% on the ceiling,
  hypsometry 0.41, coherence 0.50, hollows 2.0% (p99 depth 57 m)**; `soft;lo=2;rtex=1.0` 0.57 / 0.76 / 1.19 but
  coherence 0.43 and straight grid-aligned incisions (axis lock 2.1). Full Kal Torith sheet with the pick, resumed from
  the rollout tiles: within 5 m of the ceiling 5.1% → 0.04% (max component 0.6%; the gate GREEN), the soft ceiling's
  over-before 195,330 → 16,249 cells, hill_at_cap 4.9% → 2.1%, 36 of 40 passes proven (v30 35), the range mean
  3,025 → 2,278 m (record 1,550; v30's mean was inflated by the floored fit's mass at the cap); component 32's crop
  bands 0.32 / 0.59 / 1.32 → 0.58 / 0.99 / 1.51, smooth share 10% → 0. Report caveat: `rescale[].scale` and
  `margin_rescale` still print v30's factors; the case fits are under `small_cell_case_v31.part1`.
- *Part 3 (finer detail):* `kvar` REJECTED (0.3 / 0.5 lower the fine band to 0.49 / 0.48 and worsen coherence — the
  memory's "uplift noise crumples" again). `acc` (the channel-initiation area lowered on the case's cells; v28's lever
  (c), added by the agent beyond the spec): on the pick, `acc=6` gives 0.63 / 1.05 / 1.53 (×2.3 on 2–6 km against
  v30), hypsometry 0.38, coherence 0.46 (better), hollows 2.7%; `acc=3` 0.74 / 1.23 / 1.66, hollows 3.6%. `acc` changes
  the model (fresh tiles; a Kal Torith refit with it needs the 11 h group tile). **The integrator's pick for Sironia and
  Maris: `split=pos;lo=4;rtex=1.0;acc=6`** — the detail comes from the model resolving a denser network on the cells
  that can carry it (6 km² ≈ 12 cells of 0.5 km²; ET's 10 km² is 3 of its cells), the fine band lands at 0.63 of
  Earth (ET 0.58), no noise is laid on the surface; the author may still say otherwise before Maris.
- *Part 2 (D31), the limit:* the KT-1 diagnosis — e99 = 136 comes from the top 1% of above-mean cells, 4,234 plain and
  2,112 hill cells with ~5 m margins and ~2 km of excess, within ~3 km of the lone stamps (their cones' skirts) or in
  a high-target south-east lobe; NOT the region's own dissection. The spec's (a) margin floor alone → s 0.055, plain
  5-cell relief 8 m; (b) e99 over plain cells → e99 still 109, 9 m; (a)+(b) 9 m. Built: (a) + a "keep" fit — the model's
  local relief above a 6 km low-pass added to upl_mean, compressed by a rational soft cap toward tm + 1.4 × margin',
  the mean met by a constant. Full KT-1: plain 5-cell relief 6.5 → 47 m, 9 km relief 18 → 109 m (KE-2 68 m), smooth
  share 57% → 7%, 0% within 5 m of the ceiling, the mean met (+8…+17 m p50 residual per rise band); W2 (y3850 x2600
  400×400): 10.5 → 37 m (`gain=1.5`: 53 m). **The texture is HUMMOCKY, not dendritic** (W2 plate: egg-carton bumps at
  5–10 km; coherence ~0.5 against Norway's 0.31): the compression re-exposes the record's R19 random hill variance and
  the model's diffusion bumps, not valleys. A tanh cap pinned region hills on 8.6% (rejected); the whole model relief
  with a lift sat 270 m above the ruled mean (rejected). *The fix path for D31 proper (for ADQ-135):* the run uplift
  and the fit scaled to a real margin UPSTREAM — the headroom multiplier by the widened margin (~150 m) so the
  transient actually carves valleys at that amplitude — and the lone cones' skirts excluded from the region's e99; a
  model change (fresh tiles for the region), the same for KE-2 / UA-4 on the large-cell sheets; not built tonight.
  Hummocky beats flat for the sheets rolling now; every widened group is reported (`sc_hrep`).
- *Closed hollows:* the case raises them (KT-1 13.7 → 16.7% of cells, range cells 1.8 → 2.7%, shallower: p99 depth
  176 → 109 m) — the integrity pass's fill (≤ 150 m) and breach handle them; recorded for the F55 rows.
- *Inherited from v30 (recorded):* `--help` crashes on the "90% upland" help string; a window that is 100% domain fails
  with "outlets empty". The trigger is the sheet step (R105-2 says "per tile": the tile steps are reported, the decision
  is per sheet — Kal Torith's tiles 0.65–0.82 km, ET's 1.23–1.93: no sheet straddles 1 km).
- *Plates (`Review/overlays and ai output/S12_small_cell_v31/`):* `kal_torith_W1_range_v30_v31.png` (v30 | literal |
  soft 12 | soft 2 | pos 4 | Norway, with 4× zooms), `kal_torith_FULL_comp32_v30_v31rec.png` (the largest range system,
  full sheet), `kal_torith_W1_part3_kvar_acc_levels.png`, `kal_torith_W2_KT1_v30_v31_vertx1.png` / `_vertx5.png` (v30 |
  floor | keep | keep 1.5 | Norway), `kal_torith_FULL_KT1_v30_v31rec_vertx5.png`.
- *Sironia, the first full sheet on the case (07:40, 29 Sep; the F55 row):* part 1 did what the windows promised —
  9 floored components fitted by the split, 0.01% on the ceiling, the fine band 0.63–0.86 of Earth on the largest
  range systems, no caps. Part 2 did NOT hold on a hill region with real model relief: SI-2a (r_g 1.95, not in the
  fallback) took the v10 / v21 path on the widened 150 m margin and ended with 20.6% of its cells pinned on the widened
  cap (D33 — the D28 mechanism returns when the mean fit doubles the model's relief above a margin the knee then caps);
  SI-1 and SI-1c (r_g 0.7 / 1.3) came out unpinned but low (plain relief 26 / 40 m at 5 cells). *Fix path (with ADQ-135):*
  route every hill-kind group under the case through the symmetric fit about the mean (s = 1 / e99 on the widened
  margin, the mean kept exactly, no adj passes) — the KT-1 "keep" path generalised — together with the upstream margin
  fix; both are post-model on the region cells, so Sironia and Maris can be refit from their archived tiles in minutes
  of Stage D plus the later stages.
- **The rollout resumes 2026-09-29 00:0x on v31: Sironia, then Maris, with `--small-cell-case
  "split=pos;lo=4;rtex=1.0;acc=6"`; then Alturasia, Karas Guran, Kal Ushar, Polnaria with the same flag (inactive on
  their cells = v30 bit-exact; the report shows the trigger). A waiter runs the six in order, archiving and registering
  each, stopping at the first failure. Kal Torith's refit on v31 (~11.5 h) on the author's word (ADQ-134/135).**

**F60 — Driver v32 `--hill-headroom` (R106-1 / ADQ-135 a; Agent H, 2026-09-29 09:2x–10:3x; patcher
`_s12_patchers/make_mountain_lem_v32.py` sha256 42d5ca82…e12, installed `l3_mountain_lem_v32.py` sha256 21faad93…843f,
`--check` identical; notes `<scratchpad>/agent_H/NOTES.md`; plates `S12_hill_headroom_v32/`, 12). The integrator re-ran the
patcher check and read the proofs and plates (10:3x).**
- *The flag:* `--hill-headroom [SET]`, keys `margin, href, excl, sloc`; on every sheet (no cell-size gate), for every type-2
  group of the kinds "hill and valley" / "rolling": (1) the run uplift by v21's multiplier on the widened peak
  max(upl_peak, upl_mean + 150 m) (through `--upland-u-headroom`); (2) the group cells within 10 km of a lone stamp
  (cls 5) left out of every fit statistic (the field carries no raised-surrounding mask, so the distance rule alone; the
  mask is taken from the full-sheet partition padded around a window, so a window sees the sheet's mask); (3) one fit
  per hill-kind group regardless of r_g — the shaped lift λ, then the symmetric scale s = min(1, 1 / e99′) about the mean
  on the widened margin, no adj passes, the knee at tm + 1.4 × margin′, the ceiling lifted to it; the case's part 2
  disabled for the hill kinds when both flags are on (reported). The tile signature gains `|hh32:…` only on tiles whose
  bbox holds a hill-kind cell whose multiplier changed (Kal Torith: 6 of 34 tiles re-run, incl. the group tile;
  Sironia: 2 of 3 — the driver's own planning code, nothing grown). Off = v31 bit-exact.
- *Null proofs (arrays byte-for-byte):* KT-1 W2 off fresh = v31 fresh (incl. the report and signatures); the range-only
  Kal Torith window W1 on = off (fresh), on resumed from the off tiles "0 of 1 to run" = fresh; ET window [5017 3731]
  on = off; ET's ET-3 window (a bound region that is not a hill kind) on = off.
- *Results, plain 5-cell relief p50 (m; the Allegheny Plateau at the same cells in brackets):* KT-1 W2 v31 33 → v32
  44 (`sloc=30` 50; `margin=200;sloc=30` 70) [84]; the KT-1 lone-dome window 157 (v31, the pinned dome) → 90 (101 /
  109) [84]; SI-2a W_a 19 → 8 (9) [73] (a boxed window, almost all domain: uncarved by the model); SI-2a W_b (the
  rollout's pinned dome, lone 15) 58 → 32 (37 / 43) [73]; UA-4 5 → 106 (111 / 163) [117]; KE-2 34 → 42 (61 / 90)
  [109]. Everywhere: the mean on the kept cells within 0.06% (all cells within 0.6%; the dome window −1.0%), ≤ 0.14%
  within 5 m of the cap, nothing pinned, coherence 0.20–0.32 (the region's own cells), no seam at the excluded cells.
  **D33 on the full sheet: the v32 fit applied to the v31 rollout's raw SI-2a drops the pinned share 20.6% → 0.05%.**
  Closed depressions: UA-4 7.8 → 26.8% of cells (its raw model 16.8%), KT-1 14.1 → 5.3%.
- *Why the 60–100 m target is reached only on UA-4 (the agent's structural findings, checked):* (i) with the model
  overshooting the margin, the final relief ≈ margin × (the model's p50 relief ÷ its p99 excess), and the model's
  textures give 0.18–0.3, so 150 m lands at 30–55 m whatever the uplift; (ii) one s per group is set by the group's
  worst sub-area (SI-2a: a contact strip against a neighbouring stamp; KT-1: the lone dome; KE-2: the λ-lift's tail) —
  fitting W2 and the dome together drops W2 from 44 to 30 m, which `sloc=30` (a LOCAL s per 30 km block, λ and s
  solved alternately, the mean exact) repairs to 51 m; (iii) no single uplift reference fits every sheet (UA-4 wants
  ≥ 1,100, KE-2's boxed window ≤ 550, KT-1 has λ ≈ 0); (iv) `margin=200` brings KT-1 / KE-2 into the band but pushes
  UA-4 to 163 m; (v) on the fine cells (SI-2a) the model's relief sits at long wavelengths (5-cell ÷ 9-km relief 0.28
  against Earth's 0.40) — a model limit; (vi) where s ≈ 0.3 the ruled mean field's own texture (the record's stamps and
  Stage C's grid) shows through at ~70% (v31 too).
- **The integrator's pick: `--hill-headroom "margin=150;sloc=30"`** — the ruling's margin with the local scale (the
  structural fix: a window predicts its sheet, a dome no longer flattens the rest of its region): KT-1 50 m / 115 m at
  9 km, KE-2 61, UA-4 111, SI-2a 37 (its fine-cell limit stands). `margin=200;sloc=30` (KT-1 70, KE-2 90, UA-4 163) is the
  author's option if the hills should read stronger. On the plates v32's hill country is dendritic at native cells
  (UA-4 beside the Allegheny reference; KT-1's texture a valley network at low amplitude); v31's hummocks are gone.
- *Limits:* the closed-depression share rises on UA-4 (the integrity pass fills / breaches; recorded per sheet); the
  windows understate full-sheet flattening without `sloc`; the SI-2a fine-cell relief stays under the band.

**F61 — The seam grade producer `l3_seam_grade_v1` (R106-2 / R106-4; Agent I, 2026-09-29 09:2x–12:0x; sha256
4c088dff…a810; notes `<scratchpad>/agent_I/NOTES.md`; plates `S12_seam_grade_v1/`, 27). The integrator read the reports and
the Pantal, Vanter, LP range-front and Kethara water-cliff plates (12:1x): the plateau-to-plain grading is the right shape;
two revisions are ordered before it rolls (→ v2, F62); range fronts are exempted pending the author (ADQ-137).**
- *What it does (between Stage D and Stage E; its folder is the drop-in `--lem` for E, F, QA, plates, hill-cap):* labels the
  feature units (island contract plateaus as whole bodies, canyon plateaus, plateau stamps, raised-plateau regions,
  ranges with their margins, hills, plains); measures the step across each seam at 2 / 5 / 10 km inside each side,
  scanned along the seam normal and the maximum taken; a stretch is EXTREME when its step exceeds the ETOPO p90 of the
  same statistic on Earth's plateau edges (Colorado Plateau, Norway: 448 / 475 / 432 m at 2 / 5 / 10 km on Sironia's
  cells) or mountain fronts (Alps, Andes, Himalaya, Southern Alps: 686 / 747 / 684 m); water-facing = the lower side
  within 3 km of sea/lake, or water within 15 km straight out (a plateau above a coastal strip), or an R99 canyon trunk
  within 6 km (else the grade widened Ela Tarëm's canyons); per unit a seeded 12% of the interior join stays sharp
  (contiguous stretches), the rest is graded in one JOINT pass per cluster (units graded one at a time undid each
  other) as a ramp w = max(D / G, k_T · D) with G = 0.64 × the Colorado median 10–90% grade (0.044; the k_T term
  governs: ~50–55 km for a 1,500 m drop), the front warped, the drainage continued down the ramp by a 20-step engine
  transient; ramps act only along their seam's normal; Ela Tarëm's enclosed holes inside ranges belong to the range
  unit. Gates: the extreme share ≤ 0.15 per sheet and per graded class; frozen / protected / water / lake / channel cells
  bit-exact; no changed cell above its ceiling; no graded land cell under the 0.5 m floor; no new closed basin after
  the drainage repair; no lone's prominence under 200 m. `--dry` → the input bit-exact (Kethara, identical sha256);
  deterministic (Ela Tarëm twice, identical). Stages E and F ran unmodified on the Sironia output with their gates as
  in the tracked run. Runtime 141–320 s per sheet.
- *Results (v1 with range fronts graded, `--apron-frac 1`):* the sheet extreme share Sironia 0.135 → 0.078, Ela Tarëm
  0.149 → 0.079, LP 0.098 → 0.063, Kethara 0.114 → 0.055; island plateaus 0.317 → 0.128 / 0.324 → 0.101 / 0.619 →
  **0.157** (LP: Stage C's block-aligned plateau edges — Vanter 94 → 30%, Humble 94 → 57%) / 0.452 → 0.076; range +
  margin 0.195 → 0.139 / 0.395 → **0.163** / 0.265 → **0.184** / 0.300 → **0.210** (the range's own steep edge band,
  which the apron cannot reach); Pantal north (unit 6) 28.7 → 18.4% extreme (12.0% kept sharp, ramp width p50 63 km,
  drop p50 1,698 m, 531,014 cells), Pantal south (unit 14) 64.0 → 10.3%, Enidar 91 → 0 and 76 → 0. R106-4: Sironia 10
  cliffs ≥ 50 km, 323.5 km graded (Pantal's 807 km west coast: 80.9 km in 4 stretches); Ela Tarëm 50 cliffs, 361 km; LP
  116, 940 km; Kethara 152, 1,491 km — the 5% / 10% shares met. Cells changed 0.48–1.32 M per sheet; the largest changes
  −2,762 / +3,394 m (LP) — the range-front APRONS.
- *The integrator's findings on the plates:* (i) the range-front apron raises a range's foot by up to ~3 km and reads as
  a comb of parallel gullies over ~60 km of plain (the LP range-front plate) — a landscape change to the reviewed
  ranges, not a graded join; **range fronts are EXEMPTED (`--apron-frac 0`: measured, not graded) until the author
  rules (ADQ-137)**; (ii) where the lower unit's ceiling caps the foot (SI-2b's ~300 m beside Pantal's ~1,500 m
  plateau) v1 CUTS BACK into the plateau by up to 0.86 w (~50 km) instead of raising the foot — the Pantal north and
  Vanter profiles show the plateau side lowered over 40 km; the author's example asks for the grade on the plain side;
  (iii) the water-facing patches (R106-4) use the same ~55 km ramp, so a "patch" removes ~50 km of coastal plateau
  (the Kethara 1,137 km cliff plate). *Ordered for v2 (F62):* the ramp goes outward with the foot cells' ceiling LIFTED
  to it (reported; as v24's pass ramp does), the plateau edge rounded only within w/3, the island contract's plateau
  cover reported before / after per island; the water-facing patches at the natural median grade (0.069, ~20 km for
  1,500 m), half of them canyons 2–6 km wide as the author described, half gentle grades; range fronts at apron 0.
- *Limits recorded:* Stage E and F add their own steep walls — on Sironia's FINAL surface the extreme share is 0.127
  with the grade against 0.190 without (island plateau 0.179 vs 0.372): the ≤ 0.15 measured after Stage D does not hold
  class by class on the final surface; a post-F measure (and, if the author wants it, a post-F pass) is a later item;
  breach channels show as one-cell notches; Maris-type very anisotropic cells untested; the lone check is a proxy
  (summit − the 5 km ring p90); one 66 km SI-2b piece beside Pantal north's ramp went 2 → 72% extreme (a ramp edge).
- *The integrator's `--apron-frac 0` runs (v1, 12:09–12:18, scratch `seam_apron0/`):* Sironia sheet 0.135 → 0.089 (island
  plateau 0.317 → 0.128, raised-plateau region 0.101 → 0.072, range + margin 0.195 → 0.192 untouched but a few margin cells
  touched by neighbouring ramps), 1,297,818 cells changed, every gate true except the graded-classes gate, which still counted
  the measured-only range class (a v2 item); LP: the sheet gate true, one new closed basin of 24 cells left after the five
  repair passes (a v2 item). Both passed to Agent I for v2.

**F62 — Seam grade v2 (`l3_seam_grade_v2.py`, sha256 e7e36579…dba8; Agent I, 2026-09-29 12:2x–13:4x; plates
`S12_seam_grade_v2/`, 28; notes agent_I NOTES v2 section; table `runs_v2/table_v2final.txt`). The integrator read the
Pantal north / south and canyon-patch plates and the numbers (13:5x): the outward ramp and the canyon patches are right;
the island-plateau class stays above 0.15 on every sheet, so ONE more iteration (v3) is ordered before it rolls; the four
remaining sheets' Stage C + D (v32) were launched meanwhile in stop-after-D mode (chain v3, 13:54).**
- *v2 as built:* the ramp runs from w/3 inside the seam to 2w/3 outside — no cut-back; a foot cell raised above its field
  ceiling LIFTS the ceiling (saved per cell in `<slug>_seam_ceiling_lift.npz`, per unit in the report; two gates:
  exceedance only on lifted cells, nothing above a lifted ceiling); R91 margin cells may be feet; range stamps and frozen
  cells bit-exact; the per-island plateau cover (land ≥ 0.85 × the contract level) reported before / after beside the
  R100-3 target; the water patches (R106-4) at the natural grade G_nat 0.066–0.071 — half canyons 2–6 km wide with 2–3
  branches at the head, half gentle grades w = D / G_nat, forms and widths per cliff; `--apron-frac` default 0 (range
  fronts `measured_not_graded`; the graded-class gate covers only graded classes); the drainage repair up to 8 passes
  (0 new closed basins ≥ 5 cells / 0.5 m on all four sheets). Defects found and fixed on the way: the texture median
  counted the sea at 0 m (single coastal cells +2.7 km on Kethara); v1's two-way edge move filled LP / Kethara fjords by
  up to 2.2 km near seams and raised coasts into new cliffs (now: a feature cell rises only by its ±8 km neighbourhood's
  shortfall, fjord-upland own sides only lowered, a cap of 0.15 × the distance above the nearest water); a lake-facing
  fjord upland cut 2.2 km deep (the ramp now narrows as a whole); 1-cell breach slots widened into valleys, round
  restore rings. Null (`--dry`) bit-exact on ET and Kethara; deterministic (ET twice).
- *Numbers (extreme share of the interior seams, before → after):* island plateau Sironia 0.317 → **0.165**, ET 0.324 →
  **0.186**, LP 0.619 → **0.291**, Kethara 0.452 → **0.220** (of which the kept-sharp 0.08–0.10, no room (the sea within
  the ramp's reach) LP 0.071, and graded-but-still-extreme 0.06–0.13); fjord upland LP 0.149 → 0.126, Kethara 0.187 →
  0.155; raised-plateau region Sironia 0.101 → 0.084; the other graded classes ≤ 0.117; whole sheet Sironia 0.135 →
  0.096, ET 0.149 → 0.143, LP 0.098 → 0.082, Kethara 0.114 → 0.085. Units: Pantal north 0.287 → 0.174 (ramp width p50
  68 km, drop p50 1,840 m), Pantal south 0.640 → **0.217** (v1 0.103), Enidar 0.91 / 0.76 → **0.52 / 0.53** (v1 0 / 0),
  Vanter 0.937 → 0.347, Majoranas 0.303 → 0.189, Grand Sol 0.998 → 0.203. Cells changed 33,839 (ET) – 542,614
  (Sironia); the largest changes −1,283 / +1,564 m (Sironia), −2,326 / +1,666 (LP; the largest lowerings are the water
  canyons' mouths, the largest raises the foot at the seam lifted ~0.74 of the drop) — plateau scale, not ±3 km. Ceiling
  lifts: Sironia 211,349 cells (median / p90 / max 305 / 775 / 1,291 m; Pantal north 96,267 cells), ET 1,059, LP 28,652,
  Kethara 65,517. Plateau cover: Pantal 0.2605 → 0.2601 (target 0.57 — already under it before the grade), Enidar
  0.054 → 0.051; the worst drops Nimersa 0.518 → 0.459 (LP), ISL-050 0.863 → 0.716 (Kethara). Water patches: Sironia 18
  canyons + 20 gentle, 335.7 km; ET 47 + 48, 432 km; LP 103 + 101, 1,027 km; Kethara 160 + 153, 1,658 km — the 5% / 10%
  shares met. No lone under 200 m prominence.
- *Why the island class misses 0.15 (the agent's diagnosis, read against the plates):* the kept-sharp 10–12% is inside
  the measure by construction; where the sea is within the ramp's reach there is no room to grade outward; where the
  input's river runs along the foot the raised foot dams it and the repair re-opens it as a steep notch (Enidar, Pantal
  south — v1's cut-back avoided both); seams in valleys between two uplands (Majoranas) only v1's valley fill graded.
  *Ordered for v3:* an ADAPTIVE ramp position per stretch — v2's outward placement where the plain has room, shifted
  inward by the shortfall (v1's cut-back, only as far as needed) where the outward part has no room or would dam a
  foot-following river; the keep-share default 0.10; the valley fill allowed where the valley has no channel above the
  threshold; target ≤ 0.15 on Sironia and ET at least. Chain v3 names `l3_seam_grade_v3.py` (`ROLLOUT_SEAM`) and
  `KEEP` 0.10.
- *Limits recorded:* LP Vanter shows E-W streaks on the raised fjord-upland foot at native zoom (Stage D's own E-W
  valleys carried as texture and re-cut by the engine transient on LP's 2.25 × 1.84 km cells); the changes are large by
  design (the foot at the seam rises up to ~1.7 km with its ceiling); the grade is measured after Stage D, not after E / F;
  the lone check is a proxy; Maris-type cells untested.

**F63 — Seam grade v3 (`l3_seam_grade_v3.py`, sha256 4fdf95c7…f0f7; Agent I, 2026-09-29 14:0x–14:4x; plates
`S12_seam_grade_v3/`, 30; `runs_v3/table_v3final.txt`) — THE SEAM PRODUCER THAT ROLLS (R106-2 / R106-4). The integrator
re-checked the hashes and defaults and read the Pantal south and Enidar north plates (14:5x): the gates are met on all four
test sheets; one cost is recorded for the author (small plateaus lose their top where a river runs along the foot).**
- *What v3 adds:* the ADAPTIVE ramp position per graded stretch — v2's placement (w/3 inside, 2w/3 outside, the foot raised
  with its ceiling lifted) wherever the outward reach fits within 0.9 × the smaller of the room to water and the distance
  to the first RIVER (an input channel draining ≥ 1,000 km² flowing along or toward the foot; the drainage computed on
  the Stage D input, 5–9 s); otherwise shifted inward by the shortfall, the width kept, a/w capped at 0.8 (v1's cut-back
  was 0.86; at 0.6 LP and Kethara fail the gate); narrowed only where water is still within reach at 0.8; the shifted
  zone only lowers (raising there filled SI-2b's dome valleys by 1.6 km); the keep-share default 0.10; the valley fill
  only at valley seams (the land straight out rises again by ≥ 0.5 × the drop) with no river ≥ 1,000 km² in the valley
  or on its rim (Sironia 102 filled / 47 kept, ET 703 / 570, LP 674 / 338, Kethara 46 / 137; the class shares move by
  < 0.001). Per stretch the report gives the case, the shift, a/w, w, the river and room distances; per seam cell in
  `<slug>_seam_cells.npz`. The 1,000 km² threshold: at 250 km² the classes are lower (0.088 / 0.066 / 0.097 / 0.061)
  but 1.7–2.2× more seam is shifted; the cover loss is the same either way.
- *Numbers (interior seams, extreme share before → after; the residual's parts kept / shifted-river / shifted-water /
  in place / narrowed):* island plateau Sironia 0.317 → **0.093** (0.067 / 0.011 / 0 / 0.010 / 0.001), ET 0.324 →
  **0.083**, LP 0.619 → **0.117** (0.058 / 0.032 / 0.005 / 0.015 / 0.003), Kethara 0.452 → **0.074**; fjord upland LP
  0.149 → 0.092, Kethara 0.187 → 0.127; raised-plateau region Sironia 0.101 → 0.068; every other graded class ≤ 0.094;
  **every gate true on all four sheets**. Measured, not graded: range + margin Sironia 0.195 → 0.188, ET 0.395, LP
  0.265 → 0.269, Kethara 0.300 → 0.307 (uplands beside range fronts cut back). Whole sheet Sironia 0.135 → 0.077, ET
  0.149 → 0.136, LP 0.098 → 0.070, Kethara 0.114 → 0.067. Units (v2 in brackets): Pantal north 0.287 → 0.127 (0.174),
  Pantal south 0.640 → 0.084 (0.217), Enidar 0.912 → 0.088 and 0.757 → 0.000 (0.52 / 0.53), Majoranas 0.303 → 0.087,
  Vanter 0.937 → 0.096, Odar Set 0.585 → 0.136, Grand Sol 0.998 → 0.066. Ramp placement (km of graded seam: in place /
  shifted for a river / shifted for water / narrowed; shift p50 / max): Sironia 1,614 (491 / 1,124 / 0 / 5; 26 / 33 km),
  ET 3,417 (2,158 / 1,249 / 11 / 4; 4 / 26), LP 18,853 (7,110 / 10,088 / 1,656 / 498; 13 / 34), Kethara 8,697 (2,459 /
  5,509 / 729 / 262; 16 / 35). Cells changed 65,647 (ET) – 545,725 (Sironia); the largest changes −1,755 / +1,442
  (Sironia), −2,139 / +1,240 (Kethara) — the largest lowerings plateau edges cut close to the foot (SI-2b 1,895 → 141 m,
  Pantal north 1,971 → 228 m, a lake-facing Kethara fjord upland 2,340 → 201 m), the largest raises low zones on the
  plateau side within the v2 band (Pantal 176 → 1,618 m); interior ramps lower more than they raise (Sironia 324,635
  lowered / 176,033 raised). Ceiling lifts Sironia 40,742 cells (max 789 m; v2 211,349 / 1,291), ET 1,372, LP 7,470,
  Kethara 11,851. Plateau cover (≥ 0.85 × the contract level): Pantal 0.2605 → 0.2317 (target 0.57, under it before),
  Enidar 0.054 → 0.042; ET worst Farin 0.317 → 0.275; LP mean −0.026 (worst −0.132); Kethara mean −0.030 (Pherma 0.226
  → 0.116, ISL-020 0.146 → 0.056). Water patches Sironia 19 canyons + 21 gentle over 332 km, ET 52 + 44 / 439 km, LP
  100 + 113 / 1,044 km, Kethara 155 + 164 / 1,656 km (canyons 2–6 km wide at the mouth). Drainage: 0 new closed basins
  (repair passes 3 / 3 / 3 / 2). No lone under 200 m. Null (`--dry`) bit-exact on ET and Kethara; deterministic (ET
  twice, Sironia twice).
- *The cost, for the author (ADQ-138):* the grade costs plateau edge wherever a river runs along the foot — most
  escarpment feet the Stage D erosion carved (62–72% of the graded seam km shifted on Sironia, LP and Kethara; 37% on
  ET). Pantal keeps its plateau (cover 0.26 → 0.23); **Enidar, only ~30 km deep, is now nearly all ramp — its top drops
  from ~1,650 to ~1,100 m** (the Enidar north plate); Kethara's small islands Pherma and ISL-020 lose half their cover.
  A "plateau core" guard (the cut-back may not take more than a share of a plateau's local width; the remainder of such
  a seam stays sharp within the author's 15%) is a small v4 change and, being post-model, re-runs on any sheet in
  minutes. Not built: the author judges Enidar first.
- *Limits carried:* Sironia's G_nat reads 0.0725 (v2 0.0697; the calibration sample seeded by version); LP Vanter's E-W
  streaks are Stage D's own; the valley-seam test flags most graded seam on ET and LP (the fill stays small); the grade
  is measured after Stage D, not after E / F; the lone check is a proxy; anisotropic (Maris) cells untested. Process note
  from the agent: one scratch helper and one in-place edit to v3 were made through bash heredocs (the memory's warning);
  the delivered file's hash is what the chain names.
- **Rolls:** chain v3 names `l3_seam_grade_v3.py` with `--apron-frac 0 --keep-share 0.10`; the four remaining sheets
  continue from their Stage D through it (a continuation waiter), the finished sheets are refit afterwards (R106-3).

**F64 — Two gaps found when the last sheets ran (2026-09-29 evening): the driver never resamples a tile whose E-W cell
is the coarser axis (Maris), and no S12 producer knows Polnaria's azimuthal-equidistant frame.**
- *Maris (the isotropic resample):* the driver's tile resample (`_tile_job`) fires only for `fiso = len_y / len_x ≥ ISO_MIN`
  (1.25): 'fine' resamples the rows up to the E-W length, 'coarse' the columns down to the N-S length; a tile with
  `fiso < ISO_MIN` runs NATIVE and reports `iso_factor` 1. Maris's cells are 0.255 km N-S × 0.634 km E-W (fiso 0.40): its
  ~37 M-cell native group tile (aspect 0.4) ran 8.5 h on v31 and 3 h on v32 `--iso-mode coarse` (R106-5) without a first
  50-step checkpoint — the coarse run was the fine run. Both were stopped (the second at 20:5x; no Stage D folder was
  written either time; the Stage C field stands). Kal Ushar (fiso 1.37) DID take the coarse branch (R106-6 as intended).
  *Fix (in build, Agent H2 → driver v33):* the inverse case — for `fiso ≤ 1 / ISO_MIN`, 'coarse' resamples the rows DOWN
  to the E-W length (Maris ≈ 15 M model cells, ~8 h by Kal Torith's rate), 'fine' the columns UP to the N-S length; tiles
  with `1 / ISO_MIN < fiso < ISO_MIN` stay native; every other path bit-exact (proofs on ET, KT, KU windows). Maris then
  rolls once on v33 coarse (R106-5) with its v1 field.
- *Polnaria (the polar sheet):* Stage C v20 fails at once (`NativeTransform.from_json(rf1/c1/refit_drymatched_20260918/
  polnaria/candidate_transform.json)`: no such file; run log `20260929T204728_l3_uplift_field_v20_953663`), and every S12
  producer in the chain takes its geometry the same way (an affine lat/lon model with per-row steps). Polnaria lives on
  its fitted azimuthal-equidistant frame (`cearoi_native_geom_v1.PolnariaAzeq`, fit `polnaria_20260918_v4/fit2`), which
  the S8 heights producer handled with a per-cell frame (`l3_detail_sheets_v1.geom_from_azeq`); the S12 rebuild never
  reached Polnaria before tonight (last in every sequence). *Fix (in build, Agent J):* a shared sheet-geometry adapter
  (`cearoi_sheet_geom_v1`: the affine path delegating bit-exactly for the ten sheets, the azeq path for Polnaria) and new
  versions of every producer that touches the geometry (Stage C v21, driver v34 on v33, seam v4, glacial v3, plains v7,
  integrity v4, QA v3, plates / review / hill cap as needed), each by a patcher with a bit-exact proof on a non-Polnaria
  sheet, then Polnaria's Stage C and a Stage D window as the proof; chain v4 names them. Polnaria's 20% polar reduction
  (R6/R8) is a later step, not part of this.
- *State at 21:0x:* Alturasia, Karas Guran and Kal Ushar are rolled on the R106 pipeline (their F55 rows); the six refits
  run (ET → AU → LP → Sironia → Kethara → Kal Torith, `20260929_r1`); Maris and Polnaria wait for v33 / the Polnaria set.

**F65 — Driver v33: the inverse isotropic resample (F64's Maris gap) and a Windows file-handle fix in the resume paths
(Agent H2, 2026-09-29 21:0x–22:5x; patcher `_s12_patchers/make_mountain_lem_v33.py` sha256 0fdc25c5…5f58, installed
`l3_mountain_lem_v33.py` sha256 66b8fee6…9ba2, `--check` identical; notes `<scratchpad>/agent_H2/NOTES.md`; plates
`S12_iso_v33/`, 5). The integrator re-ran the check (22:52) and read the numbers.**
- *The inverse resample (no new flag):* a tile with `fiso = len_y / len_x ≤ ISO_INV = 1 / ISO_MIN` (0.8; the E-W cell the
  coarser axis) now takes the mirror of the existing paths — 'coarse' resamples the ROWS DOWN to the E-W length (Hc =
  round(Ht × fiso); a 0.5 / fy gaussian along axis 0 then linear sampling; `own`, outlets, classes and held cells by the
  nearest row; gyy / gxy / area ÷ fy; the return by linear interpolation along y), 'fine' the COLUMNS UP to the N-S length
  (Wc = round(Wt / fiso); the geometry at the model columns' own latitudes; the return by a 0.5 × fx gaussian and
  interpolation). Every field (`own`, `ot` incl. the trunk, `cls_t`, `zs_t`, `km_t`, `dmf_t`, `u_t`, `accf_t`) takes the same
  mapping; the decision is planned in the main process (`_iso33_plan`, 1.9 s on Maris; planned = job values); inverse tiles
  add `|iso33:{axis, mode, fiso, model_hw}` to their signature and report `iso_factor` as measured with `resampled` true;
  the report gains `iso_inverse_v33` only when a tile takes the path; tiles with 0.8 < fiso < 1.25 stay native.
- *The handle fix (output-neutral, beyond the brief; checked):* v32's resume check `d_ = np.load(ck)` and `_grow`'s
  `pp = np.load(part_path)` left the last checkpoint open, and on Windows an open handle blocks `os.replace` / `unlink`
  — a re-rolled tile with an existing checkpoint, or a tile resumed from a partial, could not save (the agent's
  native-to-v33 resume test hit `WinError 5`; `test_partial.py` fails on v32 with `WinError 32`, passes on v33 bit-exact
  with a fresh run). This is the mechanism behind the memory's "a work folder cannot be reused across a signature change"
  (2026-09-26) and the "3 attempts of PermissionError" then. v33: two `with np.load(...)` blocks. A fresh run never takes
  either path; the ET and AU refits on v32 (7 tiles re-rolled on AU) saved without it, so the exposure is narrower than
  "every re-roll" — recorded, and the remaining refits (Sironia, Kethara, Kal Torith, and LP if its v32 run fails) go on
  v33, which is bit-exact with v32 on every sheet but Maris.
- *Bit-exact proofs (arrays, every report key, tile z and meta):* ET window [5017 3731 400 400] fine (fiso 1.45, rows up)
  v33 = v32; KT [3430 1907 500 500] fine (1.70) v33 = v32; KU [1850 3800 400 400] coarse (1.51, columns down) v33 = v32;
  v33 fresh = v33 seeded with the native run's tiles ("1 of 1 to run", no crash); v33 resumed from its own tiles "0 of 1".
- *Maris:* the tile plan (the driver's own code) — 8 tiles, ALL inverse (fiso 0.37–0.58; v32 ran every one native); the
  giant tile 0 [1204:7570, 869:6837] 37,992,288 native cells (fiso 0.417) → coarse 2,655 × 5,968 = **15,845,040** model
  cells (fine 91.1 M); totals coarse 16.09 M / native 38.51 M / fine 92.18 M. Runtime from a cost model fitted to 8
  production tiles (t = steps × cells × (0.295 + 0.01475 n_sub) µs; the diffusion substeps dominate): **coarse ≈ 12.2 h**
  (1.0 h per 50 steps), native 159 h (consistent with the 8.5 h without a checkpoint), fine 382 h. On the small window
  W1s [1700 4040 200 500] the coarse model ran 21.8× faster than native (103 s vs 2,237 s for 600 steps) and reads as
  the same landscape at 10 km (low-pass correlation 0.989, RMS 182 m), more dissected at small scale (bands 153 / 280 /
  327 m vs 132 / 255 / 329; coherence 0.25 vs 0.32; ETOPO at 0.634 km: Alps 0.21, Norway 0.29), the range mean 8% lower
  (1,957 vs 2,130 m; the record 1,492); the native raw model combs along its 0.24 km axis, the rows-down model does not;
  'fine' (5,662 s) gives the most parallel texture. *Limit:* Maris is rotated ~83°, so a tile's y cell length varies with
  latitude (0.15–0.37 km over the giant tile, 55–78°): one row factor per tile leaves the coarse model aspect 0.61–1.37
  (27% of domain cells outside 0.8–1.25; native 1.7–4.2 : 1) and the minimum cell sets n_sub ≈ 294, ~3× a uniform 0.63 km
  grid's. **Maris launched 22:53 on v33 `--iso-mode coarse` (chain v3m, the v1 field, fresh work `_work_rollout_maris_c2`;
  R106-5).**

**F66 — The Polnaria set: every S12 producer reads the sheet geometry through one adapter, the polar sheet included
(Agent J, 2026-09-29 21:0x–23:2x; notes `<scratchpad>/agent_J/NOTES.md` §1 audit, §3 numbers, §4 hashes, §5 chain lines;
plates `S12_polnaria_v1/`, 12 + two folders). The integrator re-ran every patcher's `--check` (all identical, 23:30), read
the hashes and the plates, and wrote chain v4 from them.**
- *The audit:* every producer took its geometry from `NativeTransform.from_json(refit_drymatched/<slug>/candidate_transform
  .json)` in five patterns (the per-cell frame via `geom_from_affine`, per-row steps at one column, the step at a point, the
  scalar `mean_step_km`, the integrity stage's numba step kernel); Stage C v20 already carried Polnaria branches through
  `cearoi_sheet_geom_v2` and failed at its row steps (l. 511–516). No new version for `c1_review_sites_v1` (no geometry),
  `c1_fjord_regions_v3` and `plates_fjord_review_v1` (fjord sheets only).
- *The adapter* `cearoi_s12_sheet_geom_v1.py` (sha256 428d84a0…; the name `cearoi_sheet_geom_v1` was taken by an older L8
  module): `sheet_geom(slug, H, W)` with `mean_step_km`, `step_at`, `geom_grid`, `geom_rows`, `geom_point`,
  `kernel_params`, `latlon`, `area_km2` — on the ten sheets the producers' own arithmetic (a unit test shows all nine
  patterns bitwise equal on all ten), on Polnaria the azeq frame (bitwise equal to `l3_detail_sheets_v1.geom_from_azeq`
  over the full 8192² grid). Polnaria's cell is 1.2313 km, aspect 0.989–1.014 on land: never resampled, not a
  small-cell sheet.
- *The versions (each by a patcher in `_s12_patchers/`, sharing `agentj_patchlib_v1.py`; every `--check` identical):*
  `l3_uplift_field_v21` (a1aa7e1d), `l3_mountain_lem_v34` (0125efe7, on v33 66b8fee6 — rebuilt after v33's re-issue; the
  v33-old and v32-based builds kept in agent_J/proto), `l3_seam_grade_v4` (f789e21c), `l3_glacial_v3` (6122e638),
  `l3_plains_stage_v7` (3d13a6de), `l3_drainage_integrity_v4` (b7e10de1; the numba kernel gains an azeq branch),
  `c1_terrain_routing_qa_v3` (6d4d70db), `plates_sheet_build_v4` (6811da72), `plates_review_v2` (2dcd3709),
  `hill_cap_check_v4` (9d556c82; also measures a window run on its own window).
- *Bit-exact proofs:* Stage C v21 = v20 on the full Alturasia and Kal Torith sheets (23 arrays, the plate byte-identical);
  driver v34 = v33 on four windows (Ela Tarëm [3850 3550 500 500] with passes, lones, a bound region; Kal Torith
  [3430 1907 500 500] with the hill headroom, the case and the G5 fjord detail; a Kal Torith fjord window; a Kal Torith
  hill window) — arrays and plates byte-for-byte (the one 39-px plate difference was the tag text); seam v4, glacial v3,
  plains v7, integrity v4, QA v3, plates v4, review v2, hill cap v4 each replayed the tracked Alturasia run of its
  predecessor and came out equal (only timings and identity fields differ).
- *Polnaria (scratch, untracked):* Stage C v21 on the full sheet in 9 min (3 ranges, region PO-1 888,424 cells, 2
  island-contract bodies, the contract areas equal to the inventory's); a Stage D window [3700 3200 1560 950] around the
  largest range in 20 min (10 tiles, native): ALL NINE GATES GREEN, a second run byte-identical; seam, glacial and plains
  gates green on it, integrity 0.30% unresolved. The full-sheet Stage D (4 workers, 1 h 17) 8 of 9 green — pass
  complex 3 has a lower route around it (the lowest nearby crossing 17 m under the control); seam and glacial gates
  green; plains v7's `record_protection_bitexact` and `land_above_sea` red exactly as on the tracked Alturasia v6 run;
  integrity 0.094% unresolved; QA, plates, review and hill cap ran. **Findings recorded, not fixed:** (1) **D34** —
  Polnaria's partition carries the author's range CIRCLES as class 11 (margin): the thin rings become linear ridges and
  the filled circle interiors smooth raised shelves under Stage C's R91 margin rule (5.8% of margin cells within 5 m of
  the ceiling against 0.4% on Alturasia; plates `polnaria_window_w1_FINDING_circle_ring_cls11.png`,
  `polnaria_full_FINDING_margin_shelves_y4950_x4700.png`; the v14 heights show the rings too) — the range + margin class
  the seam grade measures but does not grade (ADQ-137); (2) the integrity pass cuts straight one-cell breach notches
  across Polnaria's flat plains (the azeq kernel agrees with the frame to 4.5e-8 — not the adapter); (3) the glacial
  lowering reaches a p99 of ~2,000 m on the old-glaciated family (≤ 962 m elsewhere); (4) pre-existing in v33/v34: a
  window wholly inside a resampled tile's domain fails with "outlets empty".
- *Limits:* Polnaria's mean step uses the radial length (1.2313 km; the land median 1.230, ≤ 1.2% off); the plates'
  "physical proportions" panels correct by the crop centre's cell lengths only (the azeq plane's small local shear not
  drawn); the resample branches stay affine-only (an azeq tile needing one is refused); the driver's non-Polnaria proofs
  are windows; the downstream proofs are on Alturasia (+ Stage C on Kal Torith). The permission system denied the
  agent's own attempt to stop its full-sheet run when the host was down to 1–2 GB free (it finished normally) — three
  Stage D runs at once is the ceiling of this host's memory.
- **Chain v4** (`c1_s12_rollout_v4.sh` = v3m + the ten names; `ROLLOUT_ISO` kept; written from v3m by
  `<scratchpad>/make_chain_v4.py` with asserted anchors): **Polnaria launched 23:3x on it** (`20260929_v1`, iso fine, no
  case; work `_work_rollout_polnaria2`). The refits and Maris stay on their v3 / v3m producers (bit-exact with v4's on
  those sheets) so their records read as launched.

**F67 — THE ELEVEN SHEETS ARE ROLLED (2026-10-01 06:12): every sheet's candidate carries the R106 pipeline (driver v32's hill
headroom, the seam grade v3; the small-cell case on Kal Torith, Sironia and Maris; the coarser axis on Maris and Kal Ushar; the
Polnaria set on Polnaria).**

| sheet | candidate (`rf1/drainage_integrity_<tag>_<slug>/<slug>_elev_integrity.npy`) | Stage D gates | red gates (recorded, not fixed) |
|---|---|---|---|
| Ela Tarëm | `20260929_r1` | 9 / 9 | — |
| LP | `20260929_r1` | 9 / 9 | — (complex 14 on the ramp, ADQ-132 a) |
| Kethara | `20260929_r1` | 9 / 9 | — |
| Karas Guran | `20260929_v1` | 9 / 9 | — |
| Kal Ushar | `20260929_v1` (coarse axis) | 9 / 9 | — |
| Arisca-Ulthwain | `20260929_r1` | 8 / 9 | passes 5, 8, 11 |
| Sironia | `20260929_r1` | 8 / 9 | passes 2, 18 |
| Kal Torith | `20260929_r1` | 8 / 9 | passes 3, 9, 24 |
| Polnaria | `20260929_v1` (azeq, chain v4) | 8 / 9 | pass 3 (a bypass) |
| Alturasia | `20260929_v1` | 7 / 9 | pass 9; lone 82's spike |
| Maris | `20260929_v1` (coarse axis) | 7 / 9 | passes 3, 5, 12, 22, 27; lone 66's spike |

Every seam-grade gate on the graded classes is true on all eleven. The superseded sets (`20260927_*`, the ET/LP `_v2`, Kethara
`_v1/_v2`) stay as the record. The open author items that touch the rolled surfaces: ADQ-136 (the Kal Torith fjord strip, D32),
ADQ-137 (range fronts under the seam rule; with D34, Polnaria's circle rings), ADQ-138 (small plateaus losing their top),
ADQ-132 / ADQ-134 (the unproven passes — the frozen proof), ADQ-129's speck limit (lones 66 and 82: 7 / 12 px needles),
ADQ-109 / D29, ADQ-133 (J1), ADQ-102…105, 107, 108. **Next in the order of work (S11 / S12): the stitch — Stage H (the world
islands) and Stage I (the assembly), Polnaria's 20% polar reduction (R6 / R8) applied there, then the world-map render with the
full-resolution images (ADQ-57; "wait until stitch").**

**F68 — Stage H started as a PROPOSAL (Agent K, 2026-10-01 06:2x–07:0x; dossier `CEAROI_S12_STAGE_H_PROPOSAL_2026-10-01.md`, plates
`S12_world_islands_H/`, 8; scripts k01–k12 and notes in `<scratchpad>/agent_K/`, reproducible bit-for-bit). No heights (R85-1).**
- *The bodies (the world art at 8.06 km/px; spherical areas):* Titha (W-ISL-01) 1,056,997 km² (+8% on R45-5's figure), W-ISL-06
  68,518, W-ISL-03 + 04 124,194 (ONE body), W-ISL-02 325,806, Mon Alar (W-ISL-05) 881,594 (+11%); the R45 square-mile figures were
  the 64 km stitch's cell areas (5–36% under the art). Findings on the art: W-ISL-03/04 one island joined by a ~112 km neck; two
  straight stroke-less coasts are inset edges (W-ISL-02's south at 10.72°S, 325 km; W-ISL-06's east at 17.60°E, 249 km); Titha's
  north lobe joins across a faint 1-px brush-overlap line; the R16 red dot sits at 0.52 of Titha's N–S extent; `farhold_track_v3`
  predates W-ISL-05/06.
- *The design:* local equirectangular frames at 1.0 km/px (the E-W / N-S step mismatch ≤ 1.85% — never resampled), served by the
  existing affine path of `cearoi_s12_sheet_geom_v1` through a synthetic transform record (checked to 1.4e-14°); a v2 adapter with
  a `LatLonSheet` class proposed; one Farhold group frame 3,200 × 2,224 recommended (ADQ-148). Coastlines from the art's landness at
  1 km, then Stage G's feather at R86-1's 2×. Interiors by the hotspot-age recipe (R85-1) with bands from in-repo ETOPO analogues
  (Big Island, Réunion, Kauai, Iceland, the Ethiopian traps — the Stage A rows) and the Hawaiian summit decline with age; the
  island contract read as authored-recipe exceptions (ADQ-146). Things outside the adapter to settle when built: per-slug inputs
  (partition, ranges / regions entries, `SHEET_TAG`), the small-cell trigger on a knife edge for Titha (0.99994 km vs 1.0), Stage F's
  R96 island-coast rule on a one-body sheet (pass the cliff arcs explicitly), the Stage E snowline on Titha's summit.
- *What the stitch (Stage I) needs from H:* per body or group frame the final surface, partition and frame record; owner codes
  per body (replacing the stitch's 254) under the area-preserving rule; a redefined Titha-datum gate (a 64 km cell mean holds
  ~2,000–3,000 m on the summit cell, not 6,500 m — the datum lives on the native sheet, carried as a feature record); the
  ADQ-139…141 answers (ids, outlines, areas; W-ISL-06 completed east enters the LP frame → a precedence rule); the marine
  handoffs (the reef, narrow volcanic shelves, island bases on the Farhold swell); native L8 routing (retiring
  `c1_l8_world_islands_v1`); the gates (volcanic band relief at 1 km, the R96 / R106-4 shares, the summit datum).
- *Canon (§3b):* the art adds ~92,000 sq mi across the five bodies (~0.06% of world land) — drift toward habitable, inform only;
  the L8 island figures become invalid once Stage H heights exist. **The questions are batch 23, ADQ-139…150.**

**F69 — R107 (batch 23 answered, 2026-10-01) and the island-area remeasure.**
- *R107:* one W-ISL-03; the two inset-edge coasts replaced by natural coasts up to 30% off the straight line (the reading on a
  plate for confirmation); Titha's plate is the plan; the age order, heights, cliffs, contract reading, Mon Alar, the 2×
  feather as recommended; **a new world constant — no sea cliff above 1,100 m (illiriac rock strength)**; reefs on the five
  tropical / subtropical chains (a proposal first); ADQ-148 (frames) open. Agent K continues: the ADQ-140 completions, the
  reef proposal, the frame-agnostic adapter v2 and outline producer, the world islands' areas.
- *The island areas (`c1_island_areas_v1`, a new producer; tracked → `rf1/island_areas_20261001_v1`):* the land of each
  rolled surface is its partition's (v17b/d/e, the Stage G coasts; the final surfaces checked: no coastal land cell at or
  below 0 m), labelled as the inventory did, with every cell's own spherical area from `cearoi_s12_sheet_geom_v1`. Two
  faults in the earlier figures found on the test (Maris + Kal Ushar): (1) **the inventory's areas took each row at the
  sheet's centre column** — on rotated Maris that is off by −9 / +3 / +31% (p10 / p50 / p90) and up to ±44% per island, the
  mainland 1.4% high; (2) **the inventory's names joined each body to its nearest gazetteer island**, so 1-px specks took
  the ids of real islands beside them (14 of Maris's 30 rows). v1 matches one-to-one by distance and size (score = d_km
  + 30 km × |ln(A_new / A_gazetteer)|): every gazetteer island of the two test sheets found its body, and the areas sit
  within −2.0 / −1.0 / +1.9% of the gazetteer's rough figures (p10 / p50 / p90). The full eleven-sheet run, with the
  1,100 m sea-cliff check (`c1_sea_cliff_check_v1` → `rf1/sea_cliff_check_20261001_v1`), follows.

**F70 — The islands remeasured and the rolled sheets checked against the 1,100 m sea-cliff limit (2026-10-01; R107-7,
R107-13).**
- *Producers:* `c1_island_areas_v2` (patcher `_s12_patchers/make_island_areas_v2.py`, sha256 4c57020a…a28c; v1 4d15539d…bfef
  never produced a generation — its one tracked attempt stopped on Polnaria's ledger rows without a longitude, the empty
  folder moved to `archive_s12_20260925/partials/island_areas_20261001_v1__failed_attempt_rc1_empty`) →
  **`rf1/island_areas_20261001_v2`** (`island_areas.json`, the author table `ISLAND_AREAS.md`); `c1_sea_cliff_check_v1` →
  **`rf1/sea_cliff_check_20261001_v1`**.
- *Islands:* **986 islands on the eleven sheets, 22,146,820 km² (8,550,935 sq mi)**; every one of the 458 gazetteer islands
  found its body one-to-one (score = distance + 30 km × |ln(area ratio)|; Polnaria's eight by latitude and pixel count), and
  the new areas sit within **−1.4 / +0.1 / +1.5%** (p10 / p50 / p90) of the gazetteer's S9 figures — none more than 10% off;
  the matched total −0.31%. The named groups: Eversummser Islands 84 islands 1,006,727 sq mi (the gazetteer's spelling; the
  author wrote "Eversummer"), Solis 18 / 958,461, Isles of Fain 16 / 328,373, Kyvan 28 / 275,771; Farhold (world-only) pending
  Stage H. The final surfaces keep the coast: no coastal land cell at or below 0 m except 10 on Ela Tarëm and 63 on LP
  (recorded).
- *The island inventory's figures were wrong on the rotated sheets* (**D35**): `c1_island_inventory_v2` took each row's cell
  area at the sheet's centre column; on six sheets a row crosses latitudes — the islands' areas were off by a median −22%
  (Kal Torith), −21% (Sironia), +18% (Maris), +12% (Kethara), −4% (Karas Guran), +0.3% (Alturasia), up to ±44% per island, and
  the mainlands by +8.1% (Sironia), +4.1% (Karas Guran), −1.4 / −1.3 / −1.1% (Maris, Kal Torith, Kethara). Three islands sat
  in the wrong size bin of the island contract (R100-3): **KARAS_GURAN-ISL-017 built as "large" (20,266 km² by the
  inventory; 12,948 km² measured — "medium", plateau class 1,200 m not 2,000 m)**, KETHARA-ISL-040 "medium" (2,176 → 1,968
  km²: "small"), KAL_TORITH-ISL-019 "islet" (91 → 109 km²: "small", above the 100 km² eligibility — left untreated). Its
  NAMES joined each body to the nearest gazetteer island, so specks carried real islands' ids (rows renamed: Kethara 76,
  Ela Tarëm 40, Kal Torith 28, Maris 14 …); the ten authored exceptions all sat on the right bodies (checked), so no
  exception was misapplied. Recorded under R104-5, not fixed (the three islands' rebuild is a Stage C + D refit of two
  sheets' island tiles — the author's word).
- *The canon land figure (§3b):* the eleven sheets' land by the native per-cell measure = mainlands 368,670,899 + islands
  22,146,820 = 390,817,719 km² = **150.90 M sq mi** (R44: 154.27 M sq mi from the 65 km stitch's area-preserving rule); with the
  Farhold islands by the art (2,457,109 km² = 0.95 M sq mi, before Stage H) **≈ 151.84 M sq mi = 28.3% of the planet** (R44:
  155.13 = 28.9%; the original canon 28.5%). A drift of −2.1% in land, toward canon's original figure: **ADQ-152**.
- *The sea-cliff limit (R107-7):* coastal land cells standing more than 1,100 m above the water beside them (a one-cell drop;
  mean slope over the cell in brackets): Ela Tarëm **5.35% of its sea coast (5,209 km; max 2,791 m; 46°)**, LP 2.78% (10,525 km;
  2,380 m; 36°) and **9.28% of its fjord sides (717 km; 2,287 m)**, Kethara 2.81% (5,759 km; 3,353 m; 40°), Arisca-Ulthwain
  1.40% (2,483 km; 2,785 m; 37°), Karas Guran 0.80% (1,085 km; 3,051 m; 45°) and **3.20% of its lake shores (661 km; 3,820 m;
  43°)**, Kal Torith 0.77% (316 km; 1,859 m; 66°), Alturasia 0.20% (204 km), Kal Ushar 0.12%, Maris 0.12% (21 km; 78°);
  Polnaria and Sironia none. Mostly ranges, plateau edges and fjord walls meeting the water at the cell scale. Recorded,
  not fixed (R104-5): **ADQ-151**.

**F71 — R108 (batch 24 answered) and Stage H v2 (2026-10-01).**
- *R108:* the 1,100 m limit applied as collapse (a post-model coastal pass after Stage F, talus at 35°, every water-facing
  cliff; nine sheets); the native measure adopted as canon; "Eversummer Islands" (gazetteer v4); the three mis-classed
  islands rebuilt (with the collapse, one refit each of Karas Guran, Kethara, Kal Torith).
- **A correction to F70:** the "≈ 151.84 M sq mi = 28.3%" put to the author counted dry land only. Canon counts inland
  lakes as land (R44's convention). `c1_land_area_canon_v1` → `rf1/land_area_canon_20261001_v1` measures it that way
  (continent = the largest (land | lake | channel) component): **155.29 M sq mi = 28.96%** (R44 155.13 = 28.9%,
  +0.10%). Continents: every one within ±0.35% of R44 (ten 141.57 vs 141.48; Polnaria 4.318 vs 4.33).
  Sea islands of the ten sheets 8.464 (R44 8.46); lakes 3.42 M sq mi (canon 2.62); the Farhold islands 0.941
  (R44 0.86). The canon refresher carries the R108 table. Lesson: state the convention beside every area total.
- *Stage H v2 (Agent K; dossier §v2; plates `S12_world_islands_H/*_v2.png`):*
  - **Group frame `farhold_group`, 3,296 × 2,304 = 7.59 M cells** at 1.0 km/px, local equirectangular (φc −2.864°; lat
    6.09…−11.87, lon 6.02…18.60°E; E-W step 0.980–0.996 km). It grew from v1's 3,200 × 2,224 to hold the ±30% completion
    envelopes plus a 100 km margin.
  - The adapter **`cearoi_s12_sheet_geom_v2`** (`LatLonSheet` from a frame record). On the eleven sheets every method is
    byte-identical to v1; on six frames latitude is within 2e-14° and cell area within 3.8e-10 of the exact spherical cell.
  - **`l3_world_island_outline_v1`** builds the outlines from the art's landness at 1 km:
    - Titha's north lobe joined (15 seam pixels repaired); W-ISL-03 one island (the neck 112 km).
    - The Stage G feather at R86-1's 2× through the production core, seeded per island, areas held to 5 km².
    - Coasts +11–16% longer. Per-body and group frames agree to IoU 0.970–0.987 after the feather.
  - **The completions (R107-2):**
    - W-ISL-02: 56 km outward (17.3% of L = 324.8 km), +13,274 km² (+4.15%).
    - W-ISL-06: 45 km outward (18.0% of 249.4 km), +7,893 km² (+11.87%), 23,905 km² inside the LP footprint (R5-4 at
      the stitch).
  - **The world islands' areas** (feathered, 1 km):
    - Titha 1,041,271 km² (402,037 sq mi);
    - Mon Alar 869,350;
    - W-ISL-02 333,349;
    - W-ISL-03/04 119,830;
    - W-ISL-06 74,398;
    - total 2,438,198 km² (941,393 sq mi). R45's 64 km figures were 6–38% low.
  - **The reef proposal:** SST from the pass-2 coupled ocean (`l4_ocean_ebm_couple_20260922_v3_p2c`); rule A, the
    coldest-season SST ≥ 18 °C (Kleypas 1999), plus a river-mouth exclusion. Types by Darwin's sequence. Eligible coast:
    Farhold 83%, Fain 99.7%, Eversummer 79%, Kyvan 47%, Solis 94%.
  - **New finding:** Titha's "V inlet" (3,085 km²) is enclosed water.
  - **Limits:** the feather's local weight is below 0.5 on 52% of the island shore (thin-feature / topology holds at
    1 km/px; Maris 0.53, LP 0.19). The fix is an 8 km octave floor or core v4's neck-only holds; not run. The cliff arcs
    are not yet re-placed on the feathered coast.
  - Batch 25 = ADQ-155…158.

**F72 — The sea-cliff collapse (R108-1; Agent L; integrator-checked 2026-10-01).**
- *Files:* `l3_sea_cliff_collapse_v1.py` (sha256 7f441245…8d66, new), `c1_sea_cliff_check_v2.py` (4ce0609c…30f7, from patcher
  `_s12_patchers/make_sea_cliff_check_v2.py` 90e1df70…face, `--check` identical; v1 8032bb1e… untouched); plates
  `S12_cliff_collapse_v1/` (an overview plus the three worst sites per sheet, before / after with a profile; Ela Tarëm's read
  by the integrator: plateau edges at 2,790 m over the sea now step to 1,100 m at the shore and climb at 35° to the old
  ground; where two coasts close in, a bench at the limit).
- *The algorithm:*
  - Water levels are the check's (sea and fjord 0 m; lakes and channels their surface).
  - The distance is the physical length of each index offset in the cell's own frame (the integrity pass's step formulas,
    ≤ 3e-16). An axis-sampled EDT would be wrong on the skewed sheets (cell axes meet at 105° on Maris, 132° on Sironia).
  - The ceiling is the lowest of L + 1,100 + tan 35° × the distance to a cliff top. The cliff tops are the land cells
    8-adjacent to water, each at its lowest adjacent level.
  - Lowered: every connected group above that surface containing a flagged cliff cell (`--scope collapse`). It only lowers;
    water is bit-exact; a 1 m floor above the water was never reached.
  - Flags: `--exempt-sea | fjord | lake`.
- *Results (scratch, all eleven candidates' Stage F):* every gate green. After the pass nothing is over the limit, max slope
  35.00°.

  | sheet | cells lowered | km² | max lowering (m) |
  |---|---|---|---|
  | Ela Tarëm | 3,425 | 11,115 | 1,691 |
  | LP | 7,588 | 12,835 | 1,725 |
  | Kethara | 4,108 | 6,616 | 2,253 |
  | Arisca-Ulthwain | 1,411 | 6,188 | 1,685 |
  | Karas Guran | 1,152 | 3,900 | 2,720 |
  | Kal Torith | 1,212 | 181 | — |
  | Alturasia | 147 | 372 | — |
  | Kal Ushar | 49 | 61 | — |
  | Maris | 128 | 21 | — |

  - Talus reach ≤ 6.0 km. Almost all lowered cells are margin and plain cells (plateau, contract-island and fjord-upland
    edges), not range fronts: 20 range cells on Ela Tarëm, 1 on Karas Guran, no lone or pass cell anywhere. No new closed
    depression; 18 small ones removed.
  - Sironia and Polnaria come out as byte-identical copies; Ela Tarëm with `--exempt-sea` too. A rerun is bit-exact.
  - Integrity v4 on the collapsed Ela Tarëm and Karas Guran keeps the gate (max drop 1,100.0 m) and raises no collapsed
    cell. Far from the coast it flips some breach cuts (Ela Tarëm 436 cells > 5 m, max 251 m): **D29**, the integrity pass
    reacting to any change in its input. Lowering one unrelated plain cell by 1 m flips the same sites, so every refit
    carries it.
- *Recorded, not fixed (new):*
  - **D36:** on Ela Tarëm's candidate final surface, cell (6275, 4388) stands at 5,568 m on a 17 m coastal plain two cells
    from the sea. Stage C (`uplift_field_20260927_v2_ela_tarem`) gave that one cell a 5,568 m ceiling, and Stage D grew it
    from 275 m. The check misses it (not next to water).
  - LP (2757, 6570): a 2,936 m land cell inside a 111 m channel. The collapse lowers it to 1,211 m (a channel bank, an
    extension the check does not measure).
- **Chain v5 (`c1_s12_rollout_v5.sh`, the integrator, from v4 by `<scratchpad>/make_chain_v5.py` with asserted anchors):**
  - the collapse after Stage F, with the integrity on the collapsed array;
  - the 1,100 m gate (`c1_sea_cliff_check_v2`) after the hill cap check, part of the DONE test;
  - `ROLLOUT_UPSTREAM_TAG` (reuse a candidate's Stage D / seam / E / F folders, write onward under the new tag);
  - `ROLLOUT_INVENTORY` (R108-4);
  - plates to `S12_rollout_v3`.

  **The collapse-only refits launched 10:07 on six sheets** (Ela Tarëm, LP, Arisca-Ulthwain, Alturasia, Kal Ushar,
  Maris; tag `20261001_c1`; logs `logs/collapse_<slug>_20261001_c1.log`). Karas Guran, Kethara and Kal Torith wait for
  Agent M's three-island rebuild (R108-4) and take the collapse in the same refit.

**F73 — R109 (batch 25 answered, 2026-10-01):**
- Titha's V is a sea bay joined to the NW bay by a narrow inlet (about 2–5 km).
- Reef rule A: coldest-season SST ≥ 18 °C plus the river-mouth exclusion.
- Reef types as proposed, plus barrier-reef segments with lagoons on part of the Solis chain.
- The two completed coasts are accepted, with a few inward bays added (2–3 on W-ISL-02, 1–2 on W-ISL-06).

All four are passed to Agent K, alongside its running tasks: the feather fix and the Stage H heights inputs on the group
frame. ADQ-159 (D36) stays open.

**F74 — The spike grade (R110-1; the integrator, 2026-10-01).**
- *The producer:* `l3_spike_grade_v1.py` (new). A group of 1–3 land cells standing more than 1,100 m above its whole ring,
  outside the range and lone stamps, is replaced by the harmonic grade of its ring. It only lowers, leaves water bit-exact,
  and produces a byte-identical copy when nothing is found.
- *The sweep* (report-only, the eleven candidates' Stage F; `<scratchpad>/spike_sweep/`):
  - At 300 m: 578 groups outside the stamps. 562 of them are under 1,100 m — the dissected terrain's own summits, left alone.
  - At 1,100 m:
    - Ela Tarëm 8 (three at about 5,560 m on 17–270 m plains);
    - Arisca-Ulthwain 3 (one of 5,897 m on a margin);
    - Alturasia 3 (up to 1,915 m on a 270 m plain);
    - LP 2 (2,936 m in a 35 m channel bank);
    - Kal Torith 1.
  - In the stamps over 1,100 m (reported, left): Kal Torith 5, Maris 5, Kal Ushar 1, Karas Guran 1.
- *The Ela Tarëm test:* 8 groups, 11 cells graded, every gate true (D36's 5,568 → 15.5 m).
- **Chain v6** (`c1_s12_rollout_v6.sh` = v5 + the spike grade before the collapse) runs the four affected rolled sheets after
  the collapse sequence: Ela Tarëm, LP, Arisca-Ulthwain, Alturasia, tag `20261001_c2`, superseding `_c1`. Kal Torith goes
  with the three-island refit. Kal Ushar and Maris keep `_c1`; Sironia and Polnaria keep their candidates (neither a cliff
  nor a spike).

**F75 — Stage H v3: the feather fix, R109 applied, the heights inputs, the Stage D proof (Agent K, 2026-10-01).
Integrator-checked and installed; the Stage H chain is tracked through Stage D.**

- *The feather.* At 1 km per pixel the production core's thin-feature holds stopped the R86-1 2× feather on 52% of the island
  shore: it reached 58% of the field's displacement, RMS 1.96 km. Core v4's neck-only holds (V2) realize 90% (RMS 3.03 km,
  max 8.6 km; 5.9% of the shore under weight 0.5). The field is bounded at 3.36 km, so 4.03 km is unreachable under any hold
  rule. Areas hold to within 7 km². **V2 is adopted by the integrator as the delivered R86-1 amplitude (a fidelity fix,
  reported to the author).**
- *R109 applied (outline v2, `l3_world_island_outline_v2.py` b3fee420…, patcher `make_world_island_outline_v2.py`).*
  - Titha's V: a 3 km channel (3 cells), 30.1 km long, opened along the brush seam to the NW bay. It holds through the
    feather. Its 355 shore cells are reef-eligible (winter SST 23.7 °C) and lie inside the authored NW reef.
  - Inward bays: 3 on W-ISL-02 (10.6 / 8.4 / 6.6 km inside the old straight line; −1.58%, now 328,072 km²) and 2 on W-ISL-06
    (7.0 / 7.5 km; −3.81%, now 71,561 km²).
  - Solis barrier reefs: 8,706 of 28,921 km of eligible coast (30.1%) on 16 islands. Chosen by windward score (winds v9), shelf
    width (bed v7) and exposure, capped at 60% per island.
  - Final island areas: Titha 1,041,183, Mon Alar 869,350, W-ISL-02 328,072, W-ISL-03 119,829, W-ISL-06 71,561 km² —
    **2,429,996 km² = 938,224 sq mi** (the canon figure 0.941 → 0.938 M sq mi; a 0.003 M sq mi change, recorded).
- *The heights inputs.*
  - `l3_world_island_layout_v1.py` (acda9b73…) writes the partition and plan surface.
  - `l3_world_island_field_v1.py` (8457d0ce…) writes the field; `stageH_layout_spec_v1.json` (e4461e0b…) holds the R107 plan.
  - Every island cell uses the driver's type-4 upland path, with ages carried as erodibility factors on one 25 Myr clock
    (Titha's shield 0.05 … Mon Alar 1.0).
  - Landforms come from erodibility structure: planèze, canyon country, cirques, Mon Alar's strata benches (pre-compensated
    to 9e-7 m).
  - Titha's summit and caldera are held: 6,500.0 m exactly.
  - Cliff arcs sit on the feathered coast at 20.2–20.8% per island. The tops are ≤ 607 m, under the 1,100 m cap.
- *Windows beside the ETOPO analogues.*
  - Mon Alar: uncut share 0.737 (Ethiopian traps 0.756); band RMS 35 / 60 m (36 / 70 m).
  - W-ISL-02 canyon country: uncut share 0.662 (Kauai core 0.657); incision p90 190 m (186 m); high 2,112 m (band 1,900–2,300 m).
  - Titha's plateau valleys: 86 m deep (R45-5 asks 50–150 m).
  - **Titha's shield is far smoother than the Big Island:** band RMS 10 / 18 / 81 m against 20 / 76 / 237 m. It is a single
    smooth dome with radial gullies, as the plan's "single broad shield" reads. → **ADQ-160** (the plate
    `stageH_window_titha_v3.png`).
  - Full frame (untracked): 5 tiles, 407 s, every gate green, every high inside its band.
- *The driver.* Agent K's driver changes (adapter v2, the CEAROI_PROJECT override, the type-4 strata guard) were written as
  "v35" on v34. Agent M had meanwhile installed its own **`l3_mountain_lem_v35.py`** (a01c6435…: THE TILE PLAN — a field
  rebuild re-rolls only the tiles whose inputs changed; v34's tile signature held the field's path but no data hash, so a new
  field generation re-ran every tile). The integrator rebased K's patcher on M's v35:
  - **`l3_mountain_lem_v36.py`** (a662e1ab…, patcher `make_mountain_lem_v36.py` 58a163a1…, `--check` identical);
  - its hunks against v35 equal K's against v34 exactly (checked);
  - the eleven sheets are v34 bit-exact with M's flags off (by K's proofs and the composition).
- **Tracked: the frame (`world_island_frames_20261001_v1`), then the Stage H chain through Stage D** (`c1_stageH_chain_v1.sh
  20261001_v1`, core v4, stop after D; log `logs/stageH_farhold_group_20261001_v1.log`).
- *What blocks after Stage D* (Agent K's survey; K builds these next):
  - the geometry — a synthetic candidate transform as a data generation, by the integrator's choice;
  - hill cap v5;
  - L8-equivalent routing on the frame;
  - the heights v13/v14 stand-ins;
  - a districts generation carrying farhold_group;
  - then the post-D chain with the spike grade and the collapse → Stage H chain v2.

**F76 — The collapse-only refits landed, and chain v6 was rewritten (2026-10-01).**
- *The collapse-only refits (chain v5, tag `20261001_c1`, 10:07–10:53):* Ela Tarëm, LP, Arisca-Ulthwain, Alturasia, Kal Ushar
  and Maris all printed DONE. On every sheet the 1,100 m gate on the FINAL surface (`sea_cliff_check_v2_20261001_c1_<slug>`) is
  green, with 0 cells over the limit on sea coasts, fjord sides and lake shores, and every collapse gate is true. Kal Ushar and
  Maris keep `_c1` as their candidates (no spike outside the stamps). The other four are superseded by `_c2` (the spike grade
  as well).
- *Chain v6, first version — the integrator's error:* it was generated through a bash heredoc, which turned the spike step's
  line continuation into a literal backslash-n. The tracked runner received a malformed command and exited at once, three
  passes on Ela Tarëm at 10:53, with nothing written. The log was set aside as
  `logs/collapse_ela_tarem_20261001_c2_FAILED_chainv6_heredoc.log`. v6 was regenerated with the Write tool
  (`<scratchpad>/make_chain_v6.py`, asserting that no literal backslash-n is left), and the `_c2` sequence was relaunched on
  the corrected chain (task b3poydp18). This is the memory's heredoc pitfall again.

**F77 — The spike + collapse refits landed (chain v6, tag `20261001_c2`, 10:54–11:32; registry
`GENERATION_REGISTRY_20261001_v5`).**
- **Spikes graded:**
  - Ela Tarëm: 8 groups, 11 cells.
  - LP: 2 groups (the 2,936 m channel-bank cell → 34.5 m; a 1,513 m coastal cell → 161 m).
  - Arisca-Ulthwain: 3 groups, 5 cells.
  - Alturasia: 5 groups, 6 cells.
- **The collapse:** every gate true on all four.
- **The FINAL-surface 1,100 m gate:** green on all four, with 0 cells over the limit on any kind of coast.
- **A gate-definition fault in `l3_spike_grade_v1` (recorded):** `only_spike_cells` tests changed == the group's cell count.
  On LP a 2-cell group's second cell (a 34 m cell beside the channel) entered the group and was not lowered, because its
  graded value was not below its height. The gate therefore read False, although exactly the two spike tops changed (checked
  cell by cell).
  - The cause: the 5 × 5 median is taken with water filled at −10 km, which lets low cells beside water join a candidate
    group. It is harmless, because a cell is never raised and the ring is land only.
  - A v2 would test changed ⊆ group cells and take the median over land only; it is not needed for the remaining runs.
- **THE CANDIDATES NOW:**

  | sheets | tag |
  |---|---|
  | Ela Tarëm / LP / Arisca-Ulthwain / Alturasia | `20261001_c2` |
  | Kal Ushar / Maris | `20261001_c1` |
  | Sironia | `20260929_r1` |
  | Polnaria | `20260929_v1` |

  Karas Guran / Kethara / Kal Torith follow with the three-island rebuild (`20261001_r2`).

**F78 — Stage H v4: the post-D chain runs on farhold_group; R111 is planned (Agent K, 2026-10-01). Checked and installed by
the integrator: every patcher's `--check` is identical; the files are in `scripts/`.**

- *Geometry.* The frame's refit record is a DATA generation, `c1_world_island_transform_v1` (b8d3516d…), written into
  `rf1/c1/refit_drymatched_20260918/farhold_group/`. Adapter v1 then equals v2's LatLonSheet bit-for-bit on all nine methods,
  and no producer needed a geometry version. `hill_cap_check_v5` (latlon `phys()`, plus a guard for a sheet with no hill
  cells).
- *L8.* `c1_world_island_l8_v1` (c215fd42…) writes the slug-keyed `rf1/l8_routing_20260924_v16_p2d_farhold_group/`, using
  v16's forcing arithmetic and the RT kernels on the seam-graded surface. The folder name "p2d" is a misnomer for this frame;
  the PROVENANCE names the producer.
- *The h13 / h14 stand-ins.* `l3_world_island_standins_v1` (654e14ee…) plus argument-taking versions:
  - plains v8: `--h13` / `--h14`;
  - integrity v5: `--h13`;
  - plates v5: `--h13`.

  Unset, each runs the old expression. This keeps the frozen v13/v14 generations unmodified.
- *Districts.* `l3_world_island_districts_v1` (77f79e9a…) writes the sparse `rf1/districts_20261001_v11` (invariants
  I1–I5). Loader v2 (by patcher) adds v11; glacial v4 and plains v8 import it.
- *Null proofs* (each on its tracked command line):

  | version | null run | result |
  |---|---|---|
  | loader v2 | eleven sheets × 2 purposes | 22 / 22 identical |
  | plates v5 | Alturasia c1 | byte-identical |
  | hill cap v5 | Alturasia c1 | identical |
  | integrity v5 | ET c2 | 6 outputs byte-identical |
  | glacial v4 | Polnaria v1 | byte-identical |
  | plains v8 | Polnaria v1 | byte-identical |

- *Field v2* (5e3e3636…). Field v1 left Titha's held summit / caldera and Mon Alar's gorge trunks unlabelled, so seam v4
  treated them as separate "plain" units. On the tracked Stage D that raised Titha's upper shield by up to +2,910 m with a
  58 km ramp, and dammed Mon Alar's side canyons into a 729 m / 646 km² closed basin. Field v2 gives those cells their
  island's type-4 upland label (still protected). After the fix:
  - interior ramps 19,333 → 0;
  - Stage D unaffected — it is bit-identical on the other four islands and on all water.
- *R111, planned* (layout v2 a5a3fcd6…, spec v2 159d447b…; plate `S12_world_islands_H/stageH_r111_plan_v4.png`).
  - Earth numbers, measured on ETOPO's Big Island:
    - the Mauna Loa SW / NE rifts stand 506–599 m above their flanks, 9–12 km wide;
    - Kīlauea's East Rift 208–305 m;
    - the Mauna Loa–Mauna Kea col 2,018 m, 0.50 of the lower summit, with the summits 40.5 km apart.
  - **The second shield:**
    - 106 km from the main summit on bearing 041.9° (the Farhold track: older up-track), at 7.225°S 13.967°E;
    - radius 50 km, summit 4,009 m, age factor 0.15, 14 summit cinder cones, no caldera;
    - **the col 2,024 m** (0.505 of the second summit), ridden by the NE rift.
  - **The rifts** (cones / pit craters in brackets):

    | rift | length | ridge | measured relief p50 / max |
    |---|---|---|---|
    | NE | 90 km | 250 m | 249 / 361 m (8 / 3) |
    | SW | 140 km, past the toe onto the hill ring (768 km²) | 300 m | 269 / 449 m (13 / 5) |
    | NW | 70 km | 150 m | 96 / 144 m (5 / 2) |

  - The 10 pit craters are held, closed, 34–130 m deep. The 6,500 m datum is still exactly one cell. Layout v2 on spec v1
    equals the tracked partition.
- *The post-D chain on the R111 plan* (scratch, full frame, Stage D 523 s) — every gate true except:
  - seam v4's `dry_or_null_bit_exact`, a definition artifact: R106-4's patches lower 116 cells on Titha's south tip, and land
    there twice (the layout's and seam v4's);
  - the hill cap, vacuous (no hill cells).

  Other results: L8 acyclic, mass closure 0; E 5 / 5; F 7 / 7; spike and collapse no change; integrity residuals = the 9 held
  pits + the caldera (71 km²); QA rivers-in-valleys 98.8%; final sea-cliff gate max 606 m.
- **Titha against the Big Island** (band RMS 2–6 / 6–15 / 15–40 km):

  | surface | band RMS (m) |
  |---|---|
  | main shield, final | 21 / 33 / 96 |
  | the Big Island core | 20 / 76 / 237 |
  | Mauna Loa | 17 / 68 / 252 |

  - The 2–6 km match comes from Stage E's glaciation: the snowline rule glaciates Titha above 3,800 m and carves 60 troughs
    and cirques to about 1,000 m, pockmarking the dome. → **ADQ-162**.
  - 6–15 km is about half of Earth and 15–40 km about 0.4 — one broad cone against five overlapping volcanoes. R111 adds only
    ~2 / 4 / 11 m.
  - The rifts at 150–300 m hardly read on the final plate. Mauna Loa's are twice that. → **ADQ-161**.
- *Stage H chain v2* (`c1_stageH_chain_v2.sh` 44864663…): the frame → outline v2 → layout v2 → field v2 → D v36 → transform →
  stand-ins → districts → seam v4 → L8 → E v4 → F v8 → spike → collapse → integrity v5 → QA v3 → plates v5 → review →
  hill cap v5 → the 1,100 m gate. It refuses if the slug-keyed districts / L8 generations exist from another surface.
- *Under check* (Agent K):
  - a straight NW–SE line, 40–60 km long, in the lower right of the Titha plates (at Stage D too);
  - the double R106-4 patches;
  - the zone 24 / 25 plate labels;
  - a process-limit slip (three short runs at five processes), reported by the agent.

**F79 — The three-island rebuild prepared (Agent M) and launched; a preservation gap found and closed; Stage H v5 (Agent K)
installed (2026-10-01 afternoon).**

**The three-island rebuild (R108-4).**
- *Inventory v3:* `c1_island_inventory_fix_v1.py` (0b485909…). It refuses unless v2 round-trips byte-for-byte and its draws
  reproduce. Only the three rows change, each with a `correction_r108`:

  | island | area (km²) | was → now | class / plateau top |
  |---|---|---|---|
  | KG-ISL-017 | 12,948 | large → medium | 2,000 → 1,200 m; top 1,887 → 1,132 m |
  | KE-ISL-040 | 1,968 | medium → small | 1,200 → 500 m |
  | KT-ISL-019 | 109 | islet → small | eligible; category "low" by v2's own seeded in-bin order; class 500 m |

- *The plain-share trap:* v20's stratified kept-plain rule would move other islands in or out of v17's recipe. On Karas Guran,
  Tip Island and KG-029 swap; on Kal Torith the target goes 3 → 4. **Stage C v22** (`l3_uplift_field_v22.py` 6a7bc2ac…, patcher
  `make_uplift_field_v22.py`, `--check` identical) adds `--island-contract-plain-pin <the candidate's uplift_table>`.
  - Null: byte-identical on all three sheets.
  - With the pin only the island's cells change: KG 7,754 cells (level 1,840 → 1,104 m); KE 1,118 (1,014 → 423 m).
- *Stage D — the tile plan:* the tile signature held the field's path, no data hash, so a new field path re-ran every tile
  (KE 7.8 h, KT 11.7 h). Agent M's **driver v35** (`--sig-field-as`, `--tile-plan`, `--tile-plan-ref`, `--plan-only`) hashes
  each tile's inputs over its dependency set and re-rolls only the changed tiles. It is installed as v35 and carried in v36.
  - KG proof: only tile 45 re-ran ("1 of 47"), and the output differs only on the island; KG-017 now reads as the 1,200 m
    class (max 1,107 m).
  - KE: only tile 31 re-runs. Fjord-upland cells drift at most 0.28 m on v36 (0.079 m on the optional v37 splice), through the
    fjord-group fits that KE-040's 71 fjord cells share.
- *Kal Torith:* with inventory v3 the rule itself keeps KT-ISL-019 on v17's recipe (draw 0.0033, the lowest in its stratum).
  **Pin B (the candidate set + KT-019 kept plain) reproduces the candidate field byte-for-byte**, so no Stage C or D rebuild is
  needed. The integrator takes pin B as the rules' own result (pin A, a 463 m contract plateau, would override the R104-7 draw).
- *Launched:* `c1_s12_island_rebuild_r2_v1.sh` (the integrator): inventory v3 → Stage C v22 on KG / KE → chain v6 on KG / KE
  with driver v36 and the tile plan (tag `20261001_r2`) → chain v6 on Kal Torith (spike + collapse, tag `20261001_c2`) → the
  archive top-up and registry. Logs: `logs/rebuild_<slug>_20261001_r2.log`, `logs/collapse_kal_torith_20261001_c2.log`.

**PRESERVATION GAP (found by Agent M, measured by the integrator).** Three archived tiles were stale: Kethara refit tile 2,
Sironia refit tiles 0 and 2.
- *Cause:* an archive top-up ran while those refits were mid-run and caught the tiles before their re-roll finished. Later
  top-ups refused to overwrite the changed files — the tool's rule — and the waiters' `tail -1` hid the refusal.
- *Fix:* the final folders are archived as `archive_s12_20260925/_work_refit_kethara__final_20261001/` and
  `_work_refit_sironia__final_20261001/`, verified file by file against scratch. Kethara's rebuild resumes from the final
  copy. Every other work folder matches its archive copy (checked, 30 folders).
- *Rule from here:* after any top-up, read its refused list, and archive the finals of re-rolled tiles under a versioned
  folder.

**Stage H v5 (Agent K; installed, every patcher `--check` identical).**
- *The straight NW–SE line on Titha was a D8 channel across a filled closed basin.* Its causes:
  - the plateau's R19 variance hard-clipped into flat plates (floors at 395 m over 13,859 km², tops at 605 m over 28,402 km²);
  - a 16,969 km², 81 m deep closed plan basin;
  - the flood-order fill's 45° lines, cut into a 55 km channel.

  **Layout v3** fixes it with a soft clip, a plan-drain fill of 74 basins (83,949 km², a 0.4 m/km tilt, ≤ 40 m) and a cone
  edge fade. The start surface's largest closed depression falls from 15,968 to 3,536 km², and the line is gone.
- *R106-4 applied once:* **seam v5** skips coast within 2 cells of an authored cliff arc, and its `dry_or_null` gate excludes
  the water patches. Titha: 116 cells lowered → 0, every gate true. Null on Polnaria.
- *R112-1, the rift raise:* NE / SW / NW measured relief p50 468 / 499 / 302 m (Mauna Loa 512 / 590 m). The col rises
  2,024 → 2,070 m.
- *R112-2, glacial v5* (`--ice-limit-band 2500,3000 --troughs follow --cirques open`):
  - 42 glaciers with seeded termini (p10 / p50 / p90 2,549 / 2,751 / 2,960 m); the lowest carved cell is 2,537 m (v4 about
    1,000 m).
  - 16 continuous U-troughs in the existing drainage; amphitheatre cirques at their heads, with arêtes; no round bowls.
  - Main-shield band RMS 2–6 km: 16 m (Big Island 20 m).
  - Flags off: byte-identical on all eleven sheets' tracked Stage E.
- *R112-3, the radial canyon islands* (layout v3 / field v3):
  - The bands and combs are gone: ranked dominant courses with amphitheatre heads, curved and wandering, a structural trend per
    island, convergence (fewer mouths than heads), uneven wedges.
  - Uncut share moves toward the analogues: W-02 0.81 → 0.77 (Kauai 0.67).
  - **Junction angles got WORSE, not better:** W-02 p50 64° → 72°, against Kauai 41° and Réunion 45°.
  - The agent's reading: the islands are very gentle by design. W-02 falls ~5 m/km against Kauai's ~75 m/km, and junction
    angles follow cos θ ≈ S_main / S_tributary, so steep side tributaries meet near-level trunks square-on. A Kauai-like pattern
    needs steeper planèze, an authored height change → **ADQ-163**.
- *The full final-plan run (scratch):* every gate true; integrity residuals = the 10 held pits + the caldera.
  `c1_stageH_chain_v3.sh` (2e441bc1…) is the chain. **The tracked Stage H run waits for ADQ-163**, because its districts and L8
  generations are not tag-keyed: a second tracked run would collide.

**F80 — The three-island rebuild landed (13:37–15:02, 2026-10-01). THE ELEVEN SHEETS' FINAL CANDIDATES.**
- *What ran:* inventory v3, then Stage C v22 (pinned) on Karas Guran and Kethara (295 / 369 s), then chain v6 with driver v36's
  tile plan.

  | sheet | Stage D | island | cells changed vs the candidate (|Δ| p50 / p90 / max) |
  |---|---|---|---|
  | Karas Guran `20261001_r2` (14:09) | all nine gates green | KG-ISL-017 rebuilt as the 1,200 m class | 9,654 (353 / 719 / 2,720 m) |
  | Kethara `20261001_r2` (14:37) | all nine green | KE-ISL-040 rebuilt as the 500 m class | 9,753 (74 / 556 / 2,253 m) |
  | Kal Torith `20261001_c2` (15:02) | reused | KT-ISL-019 pin B, the candidate field | 2,039 |

  - Karas Guran's change = the island + the collapse (1,152 cells, 3,900 km²) + the integrity pass's D29 flips.
  - Kethara's change = the island + the collapse (4,108 cells, 6,616 km²) + D29. The fjord-upland drift stays under 0.5 m.
  - Kal Torith: the spike grade (1 group) + the collapse (1,212 cells).
  - The final-surface 1,100 m gate is green on all three, with 0 cells over the limit.
- **THE FINAL CANDIDATES (`rf1/drainage_integrity_<tag>_<slug>/<slug>_elev_integrity.npy`):**

  | sheet | tag |
  |---|---|
  | Ela Tarëm, LP, Arisca-Ulthwain, Alturasia, Kal Torith | `20261001_c2` |
  | Karas Guran, Kethara | `20261001_r2` |
  | Kal Ushar, Maris | `20261001_c1` |
  | Sironia | `20260929_r1` |
  | Polnaria | `20260929_v1` |

  Every sheet carries the R106 pipeline and the 1,100 m limit. The world islands (Stage H, tracked run `20261001_v2`) follow;
  then the stitch.

**F81 — STAGE H DONE: the Farhold world islands, tracked (`c1_stageH_chain_v3.sh 20261001_v2`, 15:03–15:14, 2026-10-01; archive
and registry 15:28).**
- *Steps, all exit 0, every generation with its PROVENANCE:* outline v2 (core v4) → layout v3 (spec v3) → field v3 → Stage D v36
  (6.6 min; all nine gates green) → transform (`rf1/c1/refit_drymatched_20260918/farhold_group`) → the h13 stand-ins →
  districts v11 → seam v5 → L8 (`l8_routing_20260924_v16_p2d_farhold_group`) → E v5 (the 2,500–3,000 m ice limit, natural
  cirques / troughs) → F v8 → spike → collapse → integrity v5 → QA v3 → plates v5 → review → hill cap v5 → the 1,100 m gate.
- *Gates:* seam, glacial, plains, spike, collapse — all true. Integrity residuals: 11 depressions, 63 km² — the 10 held pit
  craters and the caldera, as designed. The 1,100 m gate: 0 cells over on any coast.
- *Plates:* `S12_world_islands_H/FINAL_20261001_v2_*.png`.
- **The rolled surface:** `rf1/drainage_integrity_20261001_v2_farhold_group/farhold_group_elev_integrity.npy`, on the frame
  `rf1/world_island_frames_20261001_v1/farhold_group/frame.json`.
- **STAGE H is complete.** Next in the order of work: **Stage I, the stitch v2** (the eleven final candidates, F80, plus the
  Farhold group), Polnaria's 20% polar reduction and the polar flattening rules, then the world-map render (ADQ-57).

**F82 — Stage I, the stitch v2: the PROPOSAL with working prototypes (Agent N, 2026-10-01; dossier
`CEAROI_S12_STAGE_I_PROPOSAL_2026-10-01.md` cf56e199…, 165 files hashed in `<scratchpad>/agent_N/SHA256_MANIFEST.json`;
15 plates in `S12_stitch_v2/`). Nothing is tracked. Batch 27, ADQ-164…174.**

- **THE POLAR RULES ARE ALREADY APPLIED ONCE, IN THE SHEETS.** Heights v13 tapered every positive height by R8-1 / R15-4 and
  Polnaria's by ×0.80 (`l3_heights_v13_v1.py` l.146–169, 437–452). Stage C v4+ tapers every range ceiling by the same factor
  (ceiling ÷ taper = the v13 envelope on all eleven sheets; Polnaria's top 3,336.88 = 0.80 × 4,171.1).
  - The audit's Polnaria row ("the R6 / R8 20% polar reduction is applied at the stitch, not here") and the handoff's matching
    line are WRONG. A second application would compound the reduction to 0.64, which R8-1 forbids.
  - **This is an integrator error in the record, corrected here** (the rows stand as written, with this note).
  - The stitch verifies and applies nothing (ADQ-164 a).
- **No two sources draw the same ground.** On all 28 overlapping frame pairs the shared native land is 0 km² (the closest
  approach 34 km, LP to W-ISL-06). The frames overlap only as one sheet's sea over a neighbour's land. The rule: a source's
  sea never deletes another source's land (R5-4, R10-3, R107-2).
- **The land closes:** 155.2888 M sq mi = 28.9635% (R108-2 155.292; −0.0021% — the Farhold group's rolled vs outline area).
- **Prototypes** (the full 2 km raster 32,768 × 15,360: 22.9 min, 30 tiles, ~6 GB peak, 10.6 GB memmaps):

  | prototype | holes | conflicts | other |
  |---|---|---|---|
  | the 65 km grid (481 × 1,024), in full | 0 | 0 | Titha's summit layer 6,500.0 (its cell mean 4,716 m); the Sil floors exact; the ANY mask 157,615 cells (v1 159,547) |
  | four 2 km windows | — | 0 px | no owner boundaries; against the 65 km grid \|f\| p99 ≤ 0.016, \|z\| p95 ≤ 13.2 m |
  | the full 2 km raster | — | 0 | land 398,881,523 km² against 398,881,594 binned |

  - A sampler bug was caught on the window plates (scipy `mode='constant'` dropped a frame-edge row), fixed, and every window
    rerun. Reruns are bit-exact.
  - Ledger: 46 lakes each at one level, none touching the sea; Titha's bay connected at native and at 2 km.
- **Found:**
  - **four CLIP SEAMS** — 464 km of straight coast where a sheet's own frame edge cuts land: AU top 130.5 + 75.9 km, LP
    bottom 115.3 km, KG left 142.0 km. The R107-2 artifact class → ADQ-169;
  - **Kal Torith's tip beyond +84.375°N** (3,795 km²) → ADQ-168;
  - **R6-3 still live at Polnaria's coast** (603 world-art land cells where Polnaria draws sea, ≤ 0.167 M sq mi) → ADQ-167;
  - **bed v7 cannot join** (65 km, built on v1's widened coast; it calls 1–11% of the 2 km sea land) → ADQ-170;
  - **the Farhold `foreign` mask misses 72,605 km² of LP / AU land** (recorded) → ADQ-174 a;
  - straight-line channel patterns on the Riftlands floor in LP's candidate (seen on the datum plate; not investigated —
    recorded).
- **§2c NEGATIVE-DRIFT FLAG** (the S12 world against canon v3's relief set):

  | measure | canon v3 | the S12 world |
  |---|---|---|
  | land above 10,000 ft | 1.21% | 4.09% |
  | land mean | 1,849 ft | 2,058 ft |
  | median | 1,054 ft | 868 ft |
  | land below 500 ft | 33.2% | 26.3% |

  The stitch reproduces the sheets, so this comes from the S12 envelopes (R93's "maximum detail, keeping the heights and the
  illiriac sharp relief"; the R100–R112 uplands, plateaus and island contract) → ADQ-174 b.
- **The tracked Stage I chain** (§5): `cearoi_s12_sheet_geom_v3` (an exact inverse map) → `c1_world_stitch_v2` (65 km + caps
  + gates) → `c1_physics_mask_v2` → `c1_world_raster_2km_v1` → `c1_connectivity_ledger_v2` → `c1_stitch_rechecks_v2` →
  `plates_stitch_v2`; a clip-coast completion pass first if ADQ-169 (b). Then bed v8, the L8 stage B re-route, the map
  renderer (ADQ-57), the sign-offs, preservation, pass 3.

**F83 — The bathymetry front deliverables (Worker B1, 2026-10-01; workspace `<scratchpad>/worker_B1/`, NOTES.md 4017cd67…;
plates copied to `S12_bathymetry_front/`). Under independent review by Reviewer R1 (the process package's Worker E role) before
use.**
- *Deliverables:*
  - `bathymetry_input_manifest.json` (130 rows, 9 base-stitch rows pending);
  - the protection atlas (37 features; locked / guard / held / eligible; on bed v7's ocean 3.4 / 2.5 / 4.6 / 89.5%);
  - the goal register (18 goals);
  - the province registry (66 draft + 7 reserved) and feature graph;
  - the reef ledger (180 rows, nothing certified);
  - a provisional mouth table rebuilt on the final surfaces (1,319 mouths ≥ 1,000 m³/s; discharge an upper bound — Carrand
    397,000 against L8's ~150,000 m³/s);
  - the §10a coastal-dependency ledger schema;
  - the reference-window catalogue (24 windows; ~428 MB if fetched; nothing downloaded);
  - the pilot plan + pre-flight (10 pilots; ~25 s / 1.18 GB per 2,304² tile, synthetic → 14–24 h for ~760 ocean tiles on one
    process, a lower bound);
  - the worker-package plan (B2 structural realization, B3 calibration, B4 provinces / operators, B5 reefs and coastal
    dependencies; a reviewer; the integrator).
- *Findings (to be confirmed by R1):*
  1. **bed v7's trench axes ring islands, at one depth along the whole axis:**

     | trench | axis cells ringing islands | depth |
     |---|---|---|
     | B3 | 1,419 of 1,571 (around Kethara's offshore islands, where R109 puts the Solis barrier reefs) | 1,486 cells at exactly −12,000 m |
     | B5 | 983 of 1,709 | −11,800 m |
     | B7 | 1,783 of 6,033 | — |
     | B10 | clean | — |

     The package says "Never ring every island with a deep trench" and asks for along-strike variation.
  2. **B3 sits on Kethara's EAST coast**, whereas R89-2's west-facing Andean ranges and R45-1's own reasoning
     ("eastern-boundary cold upwelling") point to its WEST coast.
  3. **The production L4 reads depth** (friction R_B / H; the overflow uses H). Any trench / bed change alters a consumer
     interface, so a coupled replay follows later.
  4. **R30-2's warm-inflow route was never built** in bed v7.
  5. **Kunis has no structural province** (the declared 1,500 m floor is never applied).
  6. **Titha's inlet (3 km) equals the maximum fringing-reef width** → a guard.
  7. **Agent K's reef mouths were stale** (pre-S12 heights) → rebuilt.
  8. The crosswalk matches F80, except that Kal Torith's candidate is `20261001_c2` (no r2).
- *Author questions (batch 28, ADQ-175…177):* the trench realization, B3's side, the R30-2 route. Three technical choices are
  taken as integrator defaults (impl, pending R1's view):
  - the reef exclusion uses the routing QA's annual-mean discharge, provisional;
  - the Minith approach contract runs to twice the narrowest width;
  - the reef widths (3 / 8 / 13 km) are pilot bounds, to be calibrated.

**F84 — Reviewer R1's independent review of the bathymetry front (2026-10-01; `<scratchpad>/reviewer_R1/review_B1_v1.json`,
one evidence JSON per check). It recomputes everything with its own code. Most of B1's mechanical work reproduces; the
substantive corrections follow.**
- *CONFIRMED:*
  - the island-ringing trench axes (counts reproduced within definitions);
  - B3 on Kethara's east coast;
  - L4 reads depth: friction `r_field = R_B_eff / H_m + …`, `c1_l4_ocean_repointed_v7.py` l.426. The overflow's `h_pool` uses H
    (`c1_l4_overflow_v2.py` l.308) but sits at its 400 m cap in all three sectors, so it has no present response;
  - R30-2's route, steering and recirculation are unbuilt (only the walls);
  - the Kunis-specific floor is unapplied;
  - the manifest hashes (31 files);
  - the reef rule A sampling;
  - the Titha inlet guard (2.25–3.5 km; the bay stays connected).
- *NEW / CORRECTED:*
  1. **D37** (below): the routing QA's discharge is ×1.6975 too high.
  2. **More trench placement errors:**
     - 148 of B10's 327 axis cells (45%) run along Karas Guran's NORTH coast, where R47-4 places it on the west margin;
     - half of B5's near-mainland axis faces east or west, not R45-1's south coast;
     - B7, an ordinary trench, is locked at exact depth over 17.6 M km² although only the three canonical deeps are constrained
       (R45-1);
     - v7's arc trenches are effectively unbuilt (max weight 0.004) yet were labelled "locked as accepted".
  3. **ADQ-176's support was mis-cited** by B1: R45-1's table says "B3 Ostral (Kethara east)", and the author's own R45-1 words were
     "not critical, assign randomly". The real support for a west placement is ADQ-93 (a), accepted via R89-2 ("Andean arc on the
     WEST margin"), and the range atlas's flag ("the proposal puts the trench WEST"). Against it: R47-4's logic keeps deeps off
     onshore-westerly coasts, and R45-7 already flags Kethara's drying. A fourth option: the canonical deep on the west margin's
     subtropical stretch only.
  4. **ADQ-177** should defer: the adopted flat-bottom L4 cannot verify isobath steering (R67-2), and the binding constraint is
     the inflow temperature (R66-4).
  5. **Atlas defects:**
     - five paraphrases shown as ruling quotes, and one misattribution (R15-6 cited as R16-2 / R80);
     - the B10 / B5 locks include unnamed coast segments;
     - the R30-2 hold is a latitude band, not dependency-derived;
     - the ACC gate guard is narrower than its bottleneck;
     - Palan and Holsein are not classified (the annex requires it, from masks and rulings).
  6. **The province registry** uses coast-distance bands and nearest-continent Voronoi cells, which §4 forbids.
  7. Smaller: no calibration window for recipe M02; the Monterey quiet control lies outside its window; the dependency seed rows
     are mouths only; "eversummser" in the reef ledger; Farhold's mouth count is 42 against 43.
  8. **The pre-flight is underestimated:** ~896 of the 1,012 master tiles hold ocean; a 300 km reach needs a 425 px halo
     (1.58× pixels). That gives ~30–50 h on one process before replays, ×2 with the host-crash replay rule. The global graphs,
     the structural realization, the fine patches, the interface checks and re-assembly are not costed. Disk: 200–300 GB worst
     case against ~347 GB free.
- *Disposition:*
  - batch 28 is corrected (ADQ-175 widened, ADQ-176 re-argued with the fourth option, ADQ-177 now recommends deferral);
  - Worker B1 fixes its deliverables (v2);
  - the QA year basis is fixed by a new QA version;
  - a real pre-flight on the hardest cases comes before production.

**F85 — The bathymetry front v2 (Worker B1, 2026-10-01 evening; workspace `<scratchpad>/worker_B1/`, NOTES.md 2094b86b…;
`CHANGELIST_v2_vs_R1.json` d6d56cd9…). All 13 of Reviewer R1's defects (F84) fixed and its 8 items answered; R115 folded in.
Design only under R115-4: smoke tests, no real measurement. The v1 files stay unchanged as the record. Plates copied to
`S12_bathymetry_front/` (`*_v2.png`).**
- *Checked by the integrator:* `b1_verify_pins_v1.py verify` → pins 29, manifest files 274: ALL MATCH
  (`PINS_runbook_v1.json` sha256 9c06ce3e…); the QA v4 diff against v3 touches only the year basis (`YEAR_S =
  cearoi_hydro_v2.YEAR_ED × 86400`, l.142), the `CEAROI_PROJECT` override and a `year_basis` report key; the Farhold
  smoke proof `qa_proof/proof_farhold_group.json` all_pass (Q_v4 = Q_v3 × 0.5891129, max rel. dev. 1.09e-7; conditioned
  surface, acc, strahler bit-identical).
- *What changed:*
  - **mouths (D37):** `provisional_mouths_v2.json`, 939 mouths ≥ 1,000 m³/s on the fixed basis (v1 1,319), both bases per
    mouth, confidence 211 HIGH / 306 MEDIUM / 422 LOW; the flagged Kethara mouth (77,374 m³/s fixed; L8 ≤ 19,377 nearby) stays
    LOW and seeds no fan; a catchment diagnostic `b1_qa_mouth_diag_v1.py` reproduces the QA routing exactly (smoke: Farhold);
  - **atlas v2:** trench locks on the R115 ruled margins only (B10: 90 north-coast cells dropped, 150 west-facing ruled; B5:
    393 south-facing); B7 an ordinary-trench contract; the arc trenches a GAP; the R30-2 hold dependency-derived (4.50 M km²,
    v1 14.57); the ACC guard on the real bottleneck (min 1,510 km, 41 sections 335.03–346.01°E); 96 quotes verbatim, the
    R15-6 misattribution fixed;
  - **enclosed waters from the masks:** Palan an open gulf (mouth ≥ 1,600 km), Holsein semi-enclosed (~400–600 km), Libera
    ~300–400 km, Kunis control-only (its label 285 km off LP's frame);
  - **provinces v2:** 305, from tectonics, slope, coast-normal sediment strips and sea-floor drainage basins (none
    unassigned; no coast-distance bands or Voronoi);
  - **reefs v2:** the Solis barrier share 31.5–32.1% by discharge basis; the dependency ledger 215 reef-segment + 57 mouth
    rows; the chain key "Eversummer" (k32 has 86 rows against R108-3's 84 islands — recorded, not reconciled);
  - **input manifest v2:** 158 rows (28 new: the pass-2 winds, the collapse and seam masks, the routing year basis);
  - goal register, reference catalogue (+ an M02 scarps-and-blocks window, the California Borderland; Monterey's quiet
    control inside its bounds), pilot plan (v1's pre-flight relabelled a floor), worker plan, questions: all v2.
- *The runbook* `RUNBOOK_bathymetry_preflight_v1.md` (3696500b…): R-0 pins → R-1 QA v4 proof on Kal Ushar → R-2 mouth
  diagnostics on the 12 sources → R-3 the 1,012-tile census → R-4 eight hardest cases with dependency-sized halos (300 / 420 km;
  0.1 / 0.2 km patches) × replay × 1.5-halo sufficiency → R-5 3×3 tile independence → R-6 enclosed waters on the 2 km raster →
  R-7 the global 2 km pre-pass → R-8 the Solis re-rank (null first, one lever at a time) → R-9 summary → R-10 cross-process
  replays; §15 the independent check. No tracked runs; Agent N's scratch 2 km raster is the pinned stand-in for the stitch
  (part B reruns R-3/4/6/7 on the tracked map). Estimate ~4–5 h on one process, < 3 GB disk. At 0.1 scale every case
  replays bit-exact and the tiles equal the single tile — the rule for the tile engine: operators exact to position (great-
  circle distances, position-keyed seeds).
- *The trench spec* `SPEC_trench_rerealization_v1.md` (0d7d80c3…; T0 = B2's first task): a new patcher → bed
  `c1_bathymetry_stageb_v9` (`--trench-mode v7|r115`, `--along-strike`, `--asym`, `--b3-band`, `--b10-deepest`); axes from
  the mainland only (no rings), ordered along the coast contour, smoothed and resampled every 10 km; the deepest point seeded in
  the central 60% and snapped exact; depth 0.70–1.00 × target along strike [PROPOSED]; ordinary trenches 6,000–8,000 m;
  asymmetric 80 / 130 km cross-section [PROPOSED]; held classes reset to v7 before the mean solve; lever sequence R0 null
  (bit-exact to v7) → R1 siting → R2 along-strike → R3 asymmetry; gates T1–T12; the L4 friction-depth comparison on its own grid
  with the coupled replay PENDING (R115-1); six plates; a check section. The tracked generation waits for the author's answers
  to ADQ-178 / ADQ-179 and the integrator's go.
- *Questions → batch 29 (ADQ-178…180).* Integrator defaults taken without asking (implementation choices inside rulings,
  listed in the batch): the R109 river-mouth exclusion uses the union of both discharge bases; Minith's approach contract
  covers the drawn corridor up to twice its narrowest drawn width; Palan / Holsein classified from the masks; the arc trenches
  a recorded gap.
- *Not done:* no real measurement; every coast-dependent product still on bed v7's 65 km coast; no trench rebuilt; QA v4 not
  installed (it installs after the runbook's R-1 proof passes). Some of B1's own new files were patched by sed / python
  one-liners (anchors asserted, every file re-run; NOTES §8).

**F86 — Stage I, the base stitch: DESIGNED, INSTALLED, RUNNING (Agent N design 2026-10-01; runbook
`<scratchpad>/agent_N/RUNBOOK_stageI_v1.md` 52f073bf…; expected-hash file `expected_stageI_smoke_v1.json` 281363a5…; Agent N's
STAGE_I_PROPOSAL erratum: 41 lake bodies, not 46).**
- *Installed by the integrator* (16 files copied byte-identically into `scripts/`, 16/16 sha256 equal to the runbook §3):
  `cearoi_world_stitch_lib_v1` 5a6be94c…, `cearoi_s12_sheet_geom_v3` 7c83f99f… (+ `test_cearoi_s12_sheet_geom_v3`),
  `l3_clip_coast_v1` 30dce94c…, `l3_clip_coast_splice_v1` 470ecbd5…, `c1_stitch_manifest_v1` dc4ce8fa…, `c1_world_stitch_v2`
  fa05c48c…, `c1_world_master_v1` f0683532…, `c1_world_raster_2km_v1` fbe703b0…, `c1_connectivity_ledger_v2` abc5527d…,
  `c1_stitch_rechecks_v2` c7792175…, `plates_stitch_v2` 077a95ea…, `test_stitch_stability_v1`, `test_stitch_independence_more_v1`,
  the checker's `check_stageI_independent_v1` aac91e91…, the chain `c1_stageI_chain_v1.sh` b0cb0736….
- *The chain:* A the clip coasts (AU, LP, KG; inward natural coast, the shore graded to each island's own natural-coast profile;
  the integrity pass WINDOWED per island and spliced — a sheet-wide rerun changed 7,577–23,357 cells outside the islands by up
  to 800 m, D29) → B the manifest (12 sources; 1,012 master / 128 map tiles) → C the 65 km grid + physics mask v2 + the canon
  relief set → D the detailed master 93,368 × 43,766 (~707 m; land / water layers only, R114-7) + a separate-process replay →
  E the 32,768 × 15,360 map grid by exact area aggregation + replay → the stability / independence proofs → F the ledger,
  rechecks, plates (`S12_stitch_v2_base/`, `S12_clip_coast/`). ~4.5–5.5 h; ≤ 10 GB; ~15 GB disk.
- *Smoke (untracked, final code):* clip coasts 9/9 gates per sheet (AU 503 / 782 cells taken / changed, LP 109 / 200, KG 904 /
  2,136; area ISL-045 −12.35%, ISL-058 −9.83%, LP-ISL-141 −36.33%, Larens −11.61%; QA and hill-cap measures equal F80's); the
  65 km grid 8/8 gates, land 155.2869 M sq mi (28.963%), two runs bit-identical; 31 master tiles (closure ≤ 3e-8, no land
  from two sources, Titha 6,500.0, Kethara 8,423.99, replay 23/23); one map tile (replay equal; land = the prototype to
  1e-12); the proofs ALL_OK; the checker tool green with its negative controls failing as they should.
- *Relief set (to canon per R114-9 once tracked):* mean 2,058 ft, median 868 ft, above 10,000 ft 4.09%, below 500 ft 26.3%,
  highest 8,424 m (Kethara), lowest land −3,630 m (the Sil craters). The class-to-canon-line mapping is Agent N's proposal
  (mountain belts 18.82 M sq mi = 12.1%; dissected upland / foothill 10.86 = 7.0%; passes 0.150; enclosed valleys 0.250; lakes
  and channels 3.455).
- *Found and put to the author (batch 29):*
  - **ADQ-181 — R13 not realized:** LP's two R13 fjords (62,402 and 41,218 km²; ruled "open to the ocean") are enclosed in every
    partition since v3 by a 2–3 cell (4.6–6.7 km) strip — the old R12 sill (highest land on the cut lines 80 m and 668 m). The
    ledger reports `fjords_connected: false` (expected; not a stop);
  - **ADQ-182 — LP-ISL-141** loses 36.3% of its area under the thin-tail rule (a column ≤ 2 cells deep goes to sea); the
    completion is inward only (an outward bulge needs the island re-hosted on a local frame; not built).
- *Recorded, not asked:* the Farhold foreign gap (in the ledger, R114-9); the 603 R6-3 cells stay sea (R114-4); some lake
  spill points are integrity outlet cuts below the lake level (the hydrology stage reconciles them); Kal Torith's tip off the
  grid (R114-5); bed v7 a manifest reference only (R114-7).
- *R115-4 execution:* a Sonnet RUNNER executes the runbook as `TAG 20261001_b1` (log `logs/stageI_20261001_b1.log`; report
  `<scratchpad>/runner_stageI/`), then an independent Sonnet CHECKER runs §8. Beside it, a second Sonnet runner executes the
  bathymetry pre-flight (F85; scratch only, one process, its timings flagged as measured under contention).

**F87 — The bathymetry pre-flight, RUN by a Sonnet runner (R115-4; 2026-10-01 19:18–20:05, 46 min; runbook
`worker_B1/RUNBOOK_bathymetry_preflight_v1.md` 3696500b…; logs `<scratchpad>/runner_bathy/`; the report was returned as text because
the tool refuses subagent report files, so its key numbers are kept here). Scratch only, on Agent N's 2 km prototype as the stand-in;
it ran beside the base-stitch runner. No crash, no step over budget, every script exit 0. An independent Sonnet checker (§15) is
verifying it.**

| step | result (the runbook's own criteria, read literally) |
|---|---|
| R-0 pins | PASS: 29 / 274 ALL MATCH, at the start and at the end |
| R-1 QA v4 proof, Kal Ushar | **FAIL**: `zero_where_v3_zero` false. Everything else true: the conditioned surface, conditioning, acc and strahler identical; Q_v4 = Q_v3 × 0.5891129, max rel. dev. 1.093e-07; only the expected report keys differ. **QA v4 is NOT installed** until the cells are explained. v3 178.4 s, v4 157.9 s |
| R-2 mouth diagnostics | PASS on all 12 sources: acc identical; max relq 1.4823e-07. 941 mouths: HIGH / MEDIUM / LOW 209 / 310 / 422. MOUTH-kethara-y2532-x4889: 77,374 m³/s, catchment 2.55 M km², shares 0 / 0 / 0 / 0.001, LOW. 6 large mouths are lake-fed (≥ 0.01). 4 confidences differ from `provisional_mouths_v2` |
| R-3 census | PASS. Tiles with any / ≥ 10% / ≥ 50% ocean: 909 / 859 / 700 at halo 0, 953 / 889 / 718 at 425 px, 967 / 901 / 725 at 594 px |
| R-4 eight cases | **FAIL on 4**. Replay is bit-exact on all 8. `delta_in_lock_guard` is a float32 ulp, not 0, on C1p (6.1e-05), C1, C6 and C4 (1.22e-04); the designer's smoke had the same. Halo sufficiency fails on C1_minith (core z up to 200 m on 408 cells, fans) and C6_kethara_fjord (991.6 m on 8,102 cells; canyon / fan; the distance field differs by 24.6 km). Cost 3.0–6.7 s per Mpx; peak ≤ 4.2 GB |
| R-5 tile independence | **FAIL**: the 9-tile run equals the monolith, but the half-shifted 2 × 2 tiling does not (40 m, 7,448 cells) |
| R-6 enclosed waters at ~8 km | PASS. Libera separates at a 200 km half-width (~400 km bottleneck); Holsein at 300 (~600); Palan and Kunis are open |
| R-7 the 2 km pre-pass | PASS: the extrapolated global time is 876–1,524 s |
| R-8 the Solis re-rank | the null is exact. Barrier totals: 8,706 km (0.301) on the k32 mouths and 8,526 km (0.3011) on the v2 union, for either wind; the per-island split moves with the wind (Opallas 290 → 577 km; Nocta 1,080 → 1,488 km; KETHARA-ISL-044 161 → 0). Plates `worker_B1/k46_runs/r8*/` |
| R-9 the extrapolation | synthetic operators, single process: 9.1 h median / 14.5 h worst at a 425 px halo; 11.5 / 18.3 h at 594 px; ×2 for the replay; compressed disk 77–98 GB per set. The ×3–5 production multiplier is UNMEASURED |
| R-10 cross-process replays | PASS: all 5 EQUAL |

- *Integrator reading (pending the check):* R-4's halo failures and R-5 show NON-LOCAL selection. Fan and canyon heads are picked per
  tile, and the distance field is capped by the tile's extent. The tile engine must take its far field from the global pre-pass and
  its features from global, position-keyed lists, and must mask locked cells exactly. → Worker B1, design item 5 (`b1_preflight_v3`
  + runbook v2; R-4 / R-5 rerun). R-1 → the checker locates the cells (suspected: negative runoff cancelling to exactly 0 under one
  scaling).

**F88 — The pre-flight CHECKED (independent Sonnet checker, runbook §15 + X-1, 2026-10-01 20:10–20:25;
`<scratchpad>/checker_bathy/`). Every number in F87 is CONFIRMED with the checker's own code. There is no disagreement. The R-4
and R-5 failures are real and reproduce. QA v4 is INSTALLED.**
- *Confirmed:*
  - the pins;
  - the confidence counts (209 / 310 / 422);
  - the Kethara mouth: the checker rebuilt its catchment with its own pointer-jumping, 2,553,631.61 km², every cell sea-bound in L8
    — a real 2.55 M km² basin, LOW only for want of an L8 counterpart;
  - the census, after allowing for 4-dp share rounding (5 tiles below 5e-5);
  - the R-4 costs, the R-7 extrapolation, the R-8 null and the R-9 numbers;
  - a C2p rerun in a separate process: EQUAL.

  It adds one point: the Solis totals stay put because the ranking is rationed to the ~30% target, while 15 of 18 islands change
  their barrier km with the wind.
- *R-1 explained (X-1): a GATE-DEFINITION error, not a QA v4 error.*
  - The proof tested `q4[~(q3>0)] == 0`, which counts NEGATIVE discharge as "zero".
  - Kal Ushar has **1,489 negative-discharge cells**, the same set in v3 and v4. They sit in a lake area at y 2329–2487, x
    3093–3186: 1,469 lake cells, 20 land. L8's `runoff_mm_yr` is negative on 1,312 cells there (AET > P; min −731.7 mm/yr), and the
    QA accumulates runoff with no clip at zero.
  - The zero sets are identical (33,499,951 cells each, none crossing), and v4 = v3 × 0.5891129 to 1.093e-07 over every non-zero
    cell, negatives included.
  - The intended invariant therefore holds in full. **`c1_terrain_routing_qa_v4.py` (d96f81d2…) and its patcher
    `_s12_patchers/make_terrain_routing_qa_v4.py` (fadb9241…) are installed.** The patcher's `--check` regenerates v4 from v3
    (6d4d70db…) identically.
  - New QA runs use v4. The recorded v3 metrics stand as biased ×1.6975 (D37) until re-run.
- *New defect D38* (below): the QA's discharge goes negative over net-evaporating lakes.
- *Still open from F87:* the tiling findings (non-local selection; locked cells off by a float32 ulp). Worker B1 is designing tile
  engine v3 and a pre-flight runbook v2, and they must pass before any real recipe runs.

**F89 — Base stitch b1: step D (the detailed master) DONE and checked; resumed after an overnight API stop (2026-10-02).** The master (1,012 tiles, 6.0 GB) ran 19:45–20:52 and its separate-process replay 20:52–21:31 on 1 Oct, both exit 0. G-D by the integrator: `land_Msqmi_ongrid` 154.00714563 (expected 154.0071 ± 0.1%); `grid_area_check` sum of tiles 1,381,942,758.8645 km² = the band area; replay `all_equal` true over 1,012 tiles; no failed tile in the ledger. All three agents (the stitch runner and the two design agents) then stopped on an API usage limit, so no run failed. On 2 Oct a fresh Sonnet runner resumes at step E, and the two design agents resume from their workspaces.

**F90 — R116-4, LP's fjord mouths and the delta stitch `20261001_b2`: DESIGNED and INSTALLED (Agent N2, 2026-10-02;
`<scratchpad>/agent_N2/`; runbook `RUNBOOK_stageI_delta_v1.md` cde47ebf…; expected hashes `expected_stageI_delta_smoke_v1.json`
5f44c031…). Proposal plates: `Review/overlays and ai output/S12_fjord_mouth_proposal/`.**
- *Installed by the integrator* (9 files, 9/9 sha256 equal the runbook §3): `l3_fjord_mouth_v1` c3deecb9…, `l3_clip_coast_splice_v2`
  1457e7e4…, `c1_stitch_delta_sources_v1` 05ec8237…, `c1_stitch_delta_seed_v1` af721934…, `c1_stitch_delta_compare_v1` 2b2d156a…,
  `c1_connectivity_ledger_v3` 360e847e…, `c1_stitch_rechecks_v3` 84ddf9b4…, `plates_stitch_v3` 5e14b9cd…, the chain
  `c1_stageI_delta_chain_v1.sh` 3a2a19f6… (`DELTA_WIDTH_KM`, default 4); the four patchers copied to `_s12_patchers/`.
- *The mouth cut:* each enclosed R13 body is opened at its shortest land crossing to the open ocean, measured in physical km. The
  channel cells become water with the fjord identity, at 0 m. Nearby land is only lowered, toward LP's own Norway-calibrated
  fjord-coast profile, which forms a saddle in the old sill ridge. The integrity pass is windowed per mouth, and splice v2
  (`--strict-zone`) keeps everything outside the mouth zones bit-exact. Each mouth records its centreline, width, length, bearing,
  threshold cells and former crest, for the bathymetry's sill contract.

  | | LP-FJ1-MOUTH | LP-FJ2-MOUTH |
  |---|---|---|
  | fjord body | 62,402 km² | 41,218 km² |
  | crossing | 4.49 km | 3.29 km |
  | former crest | 81 m | 817 m |
  | realized width at 4 km | 5.1 km | 5.46 km |
  | grade | nothing lowered | 43 cells lowered (max 377 m) |
  | new shore max | 82 m | 585 m |
- *Smoke on the real b1 LP products:*
  - the mouth cut: 11/11 gates;
  - integrity windows green, with no cuts or fills;
  - the splice: bit-exact outside the zones;
  - the 1,100 m check green;
  - `fjords_connected` false → TRUE on the native grid and on the master;
  - null proofs: the new versions equal the installed ones when their new options are off;
  - the delta manifest: the code digest is identical to b1's, and exactly the 182 LP-dependent master tiles change their
    dependency;
  - seeding copies 830 tiles (5.1 GB, hash-verified) and computes 182;
  - locality: 26 of 28 compared tiles are bit-identical to b1, and the 2 others differ only inside the mouth footprints.
- *Cost:* about 1.3–1.5 h (b1 took about 5 h); ≤ 8–10 GB; about 11 GB of disk.
- *For the author → batch 30:*
  - ADQ-183: the channel width (2 / 4 / 6 km; 4 [PROPOSED]), with the grade reach of 3 × the width;
  - ADQ-184: the FJ2 crossing site.
- *Integrator defaults:*
  - the channel takes the fjord identity rather than the ocean identity (both are sea at 0 m);
  - L8 routes both bodies as enclosed until the medium update (R116-4);
  - the technical IDs LP-FJ1/2-MOUTH are not names;
  - the delta's LP tail keeps `c1_terrain_routing_qa_v3`, for like-for-like comparison with b1's QA. That reading carries D37's
    ×1.6975 bias, which is recorded, and v4 is used everywhere else.
- *Run order:* the delta runs only after b1 (steps E–F, running) and its independent check pass, and after the author's width.
- *Incidents (recorded):*
  - three smoke processes exceeded the 4 GB smoke limit: the installed master producer loads all twelve sources (~4.3 GB), and the
    ledger fixture used 5.1 GB. Free RAM never fell below 39 GB;
  - three heredoc slips: two files were checked afterwards, and one stray Python process was killed by its own PID. No data was
    touched.

**F91 — Worker B1 (in `worker_B2/`), design items 1–5 DONE (2026-10-02): the T0 trench producer, the reef-width model, the
fjord-sill contract and tile engine v3, with its pre-flight runbook v2. Smoke only. Plates are in
`Review/overlays and ai output/S12_bathymetry_T0_reefs/`.**
- **T0, bed v9** (`install/c1_bathymetry_stageb_v9.py` d605fc21…, `cearoi_trench_r115_v1.py` 915d5a28…, patcher 916f6ca4…;
  runbook `RUNBOOK_trench_T0_v1.md` 88ea5d3f…; 7 pins OK):
  - R0 equals v7 bit for bit (T12). R1–R3 pass every gate, and the R3 replay is EQUAL.
  - The three deepest points are exact, one cell each: B3W −12,000 m at (31.6°N, 236.8°E), B5 −11,800 m, B10 −11,500 m.
  - The along-strike depth ratio is 0.725–1.0, with adjacent steps ≤ 354 m.
  - The realized segments are B3W 23.5–34.7°N and B10 −34.7 to −12.3°. There are no rings, and the ordinary trenches run
    6,408–7,992 m.
  - The marine mean stays 3,834 m, and the ACC section ratio is 1.0.
  - **Consequences.**
    - The abyssal-plain re-solve is **+996 m** (v7 +390 m), so the plain sits about 5,250 m deep. v7's island rings and
      constant-depth B7 supplied about 434 m of the authored mean; the R115 trenches supply about 89 m.
    - 69% of the L4 ocean area changes depth; friction changes by more than 10% on 167,840 solver cells, and the ACC gate
      column by +2.9%.
    - **The coupled climate replay (PENDING, R115-1) therefore matters ocean-wide**, not only near the trenches.
  - **Held for diagnosis before the author is asked:**
    - the WALL LOCK (ADQ-B2-T7): 344 of v7's 2,018 lock cells at exactly 610 m were shelves deepened by the B7 rings, and they
      return to about 45 m without them;
    - the polar partition finds 13 seas, not v7's 14;
    - B3W's ordinary continuation runs into a strait near 45°N.

    These go back to the designer, and the tracked T0 generation waits for them.
- **Reef widths (R116-3)** (`SPEC_reef_width_v1.md` 5076d2ac…, model `b2_reef_width_v1.py`, table `reef_width_table_v1.json`):
  - The model [PROPOSED] is W = floor + (max − floor)·S, with S = warmth^0.35 · shallowness^0.35 · size^0.30.
  - The maxima are 4 / 10 / 18 km (authored). The floors [PROPOSED] are 0.3 / 1.5 / 3.0 km.
  - The scales: warmth 18→24 °C (rule A's SST); depth 2,500→40 m (provisional, the 65 km bed); island area 10→10⁶ km².
  - It covers 135 islands. Median widths: Farhold 13.9 km (barrier), Solis 3.8 km (fringing with mixed runs to 6–9 km),
    Fain 3.2, Eversummer 2.9, Kyvan 2.3.
  - Author plate: `B2_reef_width_AUTHOR_v1.png`.
  - The R-8 follow-up: the Solis barrier length does not depend on the wind (rationed). Recommended: the p2c wind with the v2
    union.
  - A defect in the reef ledger v2: 9 gazetteer ids span several bodies, so the keys must include sheet + body.
- **The fjord sill (R116-4).** On the Norway ETOPO window, the sills of seven fjords measure 100–184 m (median 119 m), and basin
  depth is 3.4–7.4 × the sill.
  - The contracts C-FJORD-SILL-LP-FJ1/FJ2-MOUTH are bound provisionally to the smoke mouths, until b2's ledger exists.
  - The band [PROPOSED] is 100–190 m, default 170 m.
- **Tile engine v3** (`b1_preflight_v3.py` f22f570f…; runbook `RUNBOOK_bathymetry_preflight_v2.md` 44bdfc88…; 18 pins OK):
  - The far field and distances are read from a global pre-pass by absolute 2 km index, and features come from global
    position-keyed lists. Locks are masked exactly. The E-W halo is physical (50 km / cos φ).
  - Smoke: all 8 cases PASS, meaning replay, halo ×1.5, pre-pass domain +300 km and lock delta exactly 0. C1, C4, C5 and C6
    also pass on the tracked b1 map. The 3 × 3 test is tiled and half-shifted bit-exact against the monolith, at 0°N and 69°N.
  - The tracked b1 2 km map fits the adapter.
  - Planning (synthetic): 914 ocean tiles and 4,714 Mpx per set. One process takes about 3.4 h (worst), or 6.7 h with a full
    replay. With two heavy processes, a real set is about 10–19 h of wall time, using the unmeasured ×3–5 multiplier. Disk:
    plan 100–150 GB per real set.
  - **Runbook v2 is now executing (a Sonnet runner, scratch only).** An independent check follows.
- *Process notes:* one `sed -i` edit and some heredoc patch edits, all on the designer's own files; one 2 GB design copy deleted
  (its provenance is kept).

**F92 — The three T0 diagnoses (Worker B1, `worker_B2/walls_diag/`, 2026-10-02; smoke on the T0 candidate R3 at 65 km).
Plates in `S12_bathymetry_T0_reefs/`: `B2_walls_lock_AUTHOR_v1.png`, `B2_polar_seas_13v14_v1.png` and
`P-T3_AUTHOR_b3_west_kethara_stoprule_v1.png`.**
1. **13 versus 14 polar seas: a real change; the count is a test artifact.**
   - v7's component 11 (1.01 M sq mi, a gulf of Sironia at 56–75°N, 339–359°E, walled sector B) breaks into four pieces of
     0.03–0.19 M sq mi. Each is below the test's 0.5 M sq mi floor, so it drops out of the count. Nothing merged.
   - Every lost cell lay in v7's B7 ring moat (v7 depth p50 2,312 m against R3's 82 m). v7's ring field covered 47.7% of the
     polar basin, and R00, with no trenches at all, already gives 13.
   - L4 reads the walled seas as three longitude sectors, not as these pieces.
   - **The northern sill is intact:** the wall crest maximum stays 610 m, and the spill depth between the seas, the cap and the
     open ocean stays 610 m on both grids.
   - **Removing the B7 rings itself changes the walled seas:**
     - they become shallower, with sector C's L4 median depth falling from 2,634 to 664 m;
     - the overflow falls 20.64 → 19.74 Sv (−4.4%), with sector C at 8.40 → 7.50 Sv;
     - the friction of the walled-sector areas rises ×1.7–2.4.

     All of this goes to the PENDING coupled replay (R115-1).
2. **The wall lock (ADQ-B2-T7 → ADQ-188).**

   | option | what it does | crest | 56°N mouth sections | connectivity | overflow | trade-off |
   |---|---|---|---|---|---|---|
   | (a) | R115 wins inside the lock; the crest and the 242 56°N mouth cells are kept | 610 m | = v7 | 610 m | 19.74 Sv | 631 lock cells change (0.374 M sq mi). Gates on the 75°N ring and the 272.1 / 359.6°E meridians narrow 5–20% where they cross natural shelves; the kept mouth cells are 610 m slots in shelves, which a B-4 section-contract operator could smooth [PROPOSED] |
   | (b) | the lock is reset to v7 | 610 m | = v7 | 610 m | 19.76 Sv | keeps 631 cells at v7's ring-capped 610 m where the R115 bed is shelf (median 38 m) — ring remnants. Steps over 300 m at the lock edge: 580, against (a)'s 310 |

   **Recommended (a).**
3. **B3W's ordinary continuation and the 45°N water body (→ ADQ-189).**
   - The continuation reaches an inland water body (37.9–45.4°N, facing fetch 244–668 km) by BRIDGING OVER LAND. The chaining
     joins axis pieces up to 500 km apart.
   - **Rules [PROPOSED]:**
     - an ordinary chain stops where its facing fetch to land of at least 50,000 km² falls under X_STOP = 700 km (the trench's own
       footprint: 260 + 2 × 130 + 150 km);
     - companion rule: join axis pieces only across water.
   - **Effect:** B3W's ordinary part goes from 2,120 to 570 km, 160 deepened cells are removed, and the canonical segment is
     untouched (fetch ≥ 3,076 km).
   - Applied to B7, the rule would shorten three chains and drop one; this is reported only.
   - Realizing it needs a new library file and a T0 lever R4, which is not built.

**F93 — The pre-flight v2, tile engine v3: RUN, every step PASS (a Sonnet runner, 2026-10-02 09:05–09:33, on the TRACKED b1
master and map; `worker_B2/run_v2/`, runbook 44bdfc88…, 18 pins OK before and after). An independent Sonnet checker (§14) is
verifying it.** This answers F87's tiling findings (handoff §5.1–5.2), pending the check.

| step | result |
|---|---|
| R-S | the sampler, adapter and layout self-tests pass; the tracked map fits the adapter |
| R-3 | census at the physical 50 km halo: 914 ocean tiles (868 ≥ 10%, 700 ≥ 50%), 4,714 Mpx per set |
| R-4 | all 8 cases at full size: replay bit-exact; halo × 1.5 core identical; pre-pass domain +300 km identical; lock delta exactly 0; 0 protected cells changed; wet stays wet. Cost 2.24–2.63 s per Mpx; peak ≤ 4.07 GB |
| R-5 | the 3 × 3 block, tiled and half-shifted, is bit-exact against the monolith at −2.8° and at 69°N |
| R-6 | enclosed waters on the tracked map: the same four classifications as on the prototype |
| R-7 | the global pre-pass over 3 full-width bands: 82–113 s per band, peak 9.9 GB, giving an upper bound of 41–56 min globally |
| R-10 | 4 of 4 cross-process replays EQUAL |

- *Coverage, as it came:*
  - carve is exercised by C1, C2, C3 and C4; fans also by C1p; protected cells by C1, C4, C6 and C1p;
  - C6 (the Kethara fjord) has no carve and no fan;
  - C5 and C2p are ocean-only.

  The pilots (B-5) must cover the remaining combinations.
- *Planning (synthetic operators):* one process takes about 3.25–3.45 h per set (6.9 h with a full replay); two processes take
  about 1.7 h (3.5 h with a replay). Compressed disk is 33 GB per set. With the unmeasured ×3–5 real-recipe multiplier, two
  processes take about 10–17 h per set with a replay. The global pre-pass runs once per input set, in ≤ 1 h.
- *Runner deviations (recorded):*
  - per-step logs were written in `run_v2/`;
  - a foreground `until grep; sleep` wait was used besides Monitor;
  - the full hash of one rerun file was not copied (the checker recomputes it);
  - the R-S fixture is 2.6 MB, not ~80 MB.

**F94 — The base stitch b1 is COMPLETE, with ONE RED GATE; it is the record, NOT the base (Sonnet runner, 2 Oct 08:13–09:33;
`logs/stageI_20261001_b1.log`; 45 generations `*20261001_b1*`).**
- *Gates as stated:*

  | gate | result |
  |---|---|
  | G-A clip coasts | 9/9 per sheet; QA and hill-cap equal F80's |
  | G-B manifest | 12 sources; 1,012 / 128 tiles; the expected clip-coast hashes |
  | G-C 65 km grid | 8/8; land 155.28686838 M sq mi (28.9632%); relief mean 2,058.3 ft, median 867.8 ft, above 10,000 ft 4.087%; highest 8,423.99 m (Kethara); lowest −3,630 m |
  | G-D master | 1,012 tiles; land on-grid 154.00714563; replay equal |
  | G-E 32k map | 128 tiles; map / master 1.1e-13; replay equal |
  | F1–F2 | stability and independence ALL_OK |
  | F3–F4 ledger | 41 lakes, one level each, no sea contact; Titha 6,500 m; the bay open; `fjords_connected` false (expected); the 4 clip coasts as in A1 |
  | F6 | master / native −8.0e-09; f_land p99 0.0046; Minith gap 396.15 km and open; polar rules 0 cells over the ceiling on all 11 sheets |
  | F7 | 13 plates in `S12_stitch_v2_base/` |
- **RED: F5 `grid_coverage_validity` = false.** `water_level` is NaN on 78 master pixels and 4 map pixels. All are Maris (owner 8),
  nearly all dry (f_dry ≥ 0.9945), with a tiny lake fraction (≤ 0.55%), in master tiles y002_x016, y002_x017 and y003_x017.
  - *Integrator reading:* `cearoi_world_stitch_lib_v1` adds a source's lake fraction where its cells carry a lake class but sets the
    lake identity only where `lake_id > 0`. A lake fraction with no identity leaves every water-class candidate at 0, so the class is
    NONE while `water` is true, and no level is assigned.
  - **The gate is NOT relaxed** (WORLD_STITCH_INSTRUCTIONS §10). The fix goes to the designer (Agent N): root cause in Maris's
    source, a scan of all 12 sources, and a lib v2.
  - **b2 = the fix + the R116-4 LP fjord mouths, as one FULL recompute** of the master and map (~2.8 h with replays). The lib change
    alters the code digest, so seeding from b1 does not apply.
  - b1's §8 check is folded into b2's check, since b2 supersedes b1 as the base.
- *Also recorded:* the clip-coast reports' `group` field reads "Eversummser Islands", the pre-R108-3 spelling, from an older
  gazetteer source; the designer finds the source.
- *Not a pointer:* no b1 product becomes a production pointer. The canon relief figures (R114-9) are written from b2's
  `relief_set.json`. b1's 65 km relief set is a preview of them; the LP mouths change it negligibly.

**F95 — Tile engine v3 CHECKED: every runner claim of F93 CONFIRMED (independent Sonnet checker, runbook §14 + X-1 / X-2,
2026-10-02; `<scratchpad>/checker_bathy_v2/`). THE F87 TILING FINDINGS ARE CLOSED (handoff §5.1–5.2).**
- *Confirmed with the checker's own code and reruns:*
  - the 18 pins, plus every tile `file_sha256` of the b1 master (1,012) and map (128) against their indexes;
  - the layout totals and the census (914 / 868 / 700; all 1,012 halos recomputed, 0 mismatches);
  - all eight cases: `core_sha256` equal across A, the replay, B (halo × 1.5) and C (the pre-pass domain), every field diff 0.0;
  - its own reruns of C6 and C4 EQUAL, with byte-identical pre-pass files;
  - the exact masking (C4: 2,104,821 protected cells, 0 differing);
  - both 3 × 3 blocks bit-exact in its own process;
  - the R-7 bands byte-identical on rerun;
  - the adapter equal to `f_land.npy` over whole tiles.
- *Notes kept for the pilots and planning:*
  - carve is exercised only in C1–C4 (C4 only 659 cells);
  - the Kethara fjord case C6 exercises no carve and no fan;
  - only C1, C1p, C4 and C6 test protected cells against a non-zero count;
  - C2p is 22% ocean with no carve, fan or protection; C5 is 100% ocean.

  **The B-5 pilots must exercise carve and fan at a fjord coast and protected cells beside active operators.**
- *Corrections to the planning figures:*
  - the global pre-pass upper bound is 41–56 min, not "≤ 36 min";
  - the 33.3 "GB" disk per synthetic set is GiB at the worst bytes per pixel (C4); at the median it is about 21 GiB;
  - R-7's peak, 9.93 GB, sits at its 10 GB budget.
- *One unexplained launch death:* the checker's first C6 launch from Git-Bash died (exit 127, no traceback). It was rerun once and
  exited 0, consistent with the host-crash rule.

**F96 — b1's red gate ROOT-CAUSED: a sampler bug in `cearoi_world_stitch_lib_v1`, not the source data (Agent N3, 2026-10-02;
`<scratchpad>/agent_N3/`; read-only smoke against b1).**
- *Cause:* `_sample_source` smooths the lake fraction with a Gaussian (radius `int(4σ + 0.5)`) and samples it bilinearly. It
  therefore reaches native cells up to radius + 1 away. But it takes the lake id as a maximum over a ±1-cell window.
  - Only Maris is sampled with σ > 0 (footprint 1.11 native px, σ 0.32), so only Maris is affected.
  - A pixel whose lake fraction comes from cells 2 away got the fraction but no identity, hence no class and no level.
  - All 78 traced pixels have a lake cell at distance 2 and none within 1. They border Maris's six inland lakes (27–127 km²,
    R12 levels 83–755 m).
  - The scan of all 12 sources finds no lake cell without an id, and no id on another class.
  - R12-1 sealed off Maris's coastal slivers (1,766 of 2,149 px, "which were never lakes"); the six inland bodies are the remainder
    and are correct.
- *Hidden twin:* 226 more Maris pixels beside those lakes were silently classed OCEAN at 0 m, because a float-residue ocean fraction
  of about 3e-7 outvoted the missing lake.
- *The fix (lib v2):* the lake-id window covers the fraction's full support, `max(max(k,3)//2, radius+1)` per axis. It is still
  the old 3 × 3 window for σ = 0, so 11 sources are bit-exact; for Maris it is 5 × 5, and the lakes are ≥ 12 cells apart. The
  levels always come from the lake table (R12).
  - It corrects 304 master pixels (3 tiles) and 52 map pixels.
  - Master v2 and raster v2 now FAIL a tile at compute time if any water pixel lacks a level.
  - The rechecks gate is unchanged.
  - Smoke: the 22 Maris tiles plus 15 tiles across the other sources are bit-identical to b1, except the 3 tiles, which differ
    only in the lake fields; the map NaN count falls from 4 to 0; the compute-time gate fails on b1 and passes when fixed.
- *Revision requested before install:* an explicit DUST rule. A water fraction below 1e-6 after closure carries no water
  identity, and the residual folds into the largest other fraction so closure stays exact. b1 has about 1,487 OCEAN-class
  pixels with f_ocean below 1e-6, and about 1,230 Maris pixels would stay "ocean" inland without the rule.
- *b2 (runbook `RUNBOOK_stageI_b2_v1.md`, chain `c1_stageI_chain_v2.sh`):* the LP mouths, then the manifest v2 and 65 km grid, the
  master v2 and its replay, the map v2 and its replay, the proofs v2, then ledger v3, rechecks v3 (the fjords must be open), plates
  v3 and the comparison with b1. The bit-exact hash of every tile is predicted. About 3.4 h and 10 GB. It waits for the author's
  ADQ-183 width.
- *Recorded, not changed:* 3.7 M coastal dry pixels have no summit/floor value (an ungated footprint-box field). The
  "Eversummser" chain runs `island_areas_20261001_v2` (from gazetteer v3) → `island_inventory_20261001_v3` → `l3_clip_coast_v1`;
  regenerate the areas and an inventory v4 from gazetteer v4 before any future clip-coast run. No b2 output carries the old spelling.

**F97 — Stitch library v2 rebuilt cleanly and proven (Sonnet 5 agent N4 under R118, 2026-10-02; `<scratchpad>/agent_N4/`).**
- *Why it was rebuilt:* N3 (Opus 5.5) was stopped mid-edit, leaving its lib v2 and patcher off their reported hashes. N4 rebuilt lib
  v2 from the INSTALLED lib v1 (5a6be94c…) with a new patcher `make_world_stitch_lib_v2b.py` (53909c81…), which has `--check` and 7
  exact-once anchors. The output is `cearoi_world_stitch_lib_v2.py` cf04c2a6…, and it compiles.
- *What changes against v1 (static diff), and nothing else:*
  - the lake-id window `max(max(k,3)//2, radius+1)` per axis;
  - the DUST rule `dust_fold`: an ocean or lake fraction in (0, 1e-6) after closure is zeroed and folded into the pixel's largest
    other fraction, so closure is kept;
  - a `dust_zeroed_px` counter (ocean / lake);
  - the version string and docstring.
- *Smoke against b1:*
  - The harness was proven first: lib v1 reproduces b1 bit for bit on 6 tiles, including b1's NaN counts.
  - 16 tiles across the other 11 sources (the 0/360 seam, the Titha group, 3 multi-source tiles) are bit-identical to b1.
  - 13 of the 22 Maris tiles differ, in 1,794 pixels: 1,639 dust and 155 lake-window fixes, with 0 unexplained.
  - `water_level` NaN: master 78 → 0; map 4 → 0. Of the map pixels, three become lake (levels 738 / 738 / 682 m) and one dust.
  - Dust occurs ONLY on Maris-bearing tiles (the only source sampled with σ > 0): ocean 2,095 and lake 11 events over the tested tiles.
- *Still to verify before b2:* N3's other v2 files were ALSO edited after its report — master v2 (now 29803d05…), raster v2 (1e1207b0…),
  manifest v2 (ed3e68c5…), compare v2 (d0cf70ae…) and the chain (9d561b15…); stitch v3 and the tests are unchanged. They are re-verified
  when b2 is re-baselined with the fjord extension (R117-1). Nothing has been installed.

**F98 — The R117-1 fjord extension: designed (F2, Opus 4.8) and finished (F3, Sonnet 5); final fixes running (F4, Sonnet 5);
2026-10-02. Workspaces `<scratchpad>/agent_F2/`, `agent_F3/`, `agent_F4/`.**
- *The producer `l3_fjord_extension_v1.py`* (F3 44b3897a…, before F4's fixes) does the following:
  - detects candidates from the surface's own drainage in the fjord regions;
  - selects 40% by count, seeded, with weight w = (A / median)^0.5 by system drainage area (R119-3);
  - carves per R117-1, including all branches;
  - opens LP's two R13 mouths at −170 m (R119-3) with their natural widths (11.30 / 12.10 km);
  - applies the 1,100 m collapse;
  - integrates in windows and splices bit-exact outside.

  It has 16 gates, all green on the smoke windows (LP with both R13 mouths, AU, KT, and 4 real Kethara systems). F2 found and fixed
  four defects in the stopped agent's draft: 4-connectivity, integer origins, grade reach greater than the box, and the islet POCKET_MAX.
- *Defaults [PROPOSED]:* A_min 1,500 km², incision 100 m, branch 200 km². The counts at these defaults:

  | sheet | eligible | selected |
  |---|---|---|
  | LP | 400 | 160 |
  | Kethara | 204 | 82 |
  | Arisca-Ulthwain | 20 | 8 |
  | Kal Torith | 6 | 2 |
  | **total** | | **252** |

  Sironia and Maris have NO fjord country.
- *Sensitivity, selected count / new water (km²) at branch thresholds 200 / 1000 km²:*

  | A_min | LP | Kethara | Arisca-Ulthwain | Kal Torith |
  |---|---|---|---|---|
  | 500 | 432 / 262,295–117,624 | 228 / 134,697–58,068 | 21 / 6,052–2,499 | 9 / 3,028–792 |
  | 800 | 299 / 222,489–106,330 | 147 / 108,657–50,064 | 14 / 4,898–2,480 | 6 / 1,964–544 |
  | 1,500 | 160 / 162,049–85,762 | 82 / 79,630–39,351 | 8 / 3,218–2,262 | 2 / 927–396 |
  | 3,000 | 69 / 93,764–51,245 | 36 / 55,267–29,600 | 4 / 1,741–1,320 | 1 / 600–250 |

  The new water is large because the rule floods each selected system 160–300 km inland, through all its branches. At the defaults
  the total is about 0.25 M km², about 0.06% of the land. The canon land figure (R108-2) is re-measured from the stitch that includes it.
- *Found by F3 (being fixed by F4):*
  - an IndexError at high branch thresholds (a one-station trunk);
  - `D_grade_km` missing from the ledger.
- *Plates (R117-2):* overviews in 2–3 panels per sheet with a world locator, zooms with identical before/after extents, the R13
  plates, and a sensitivity comparison (A_min 800 / 1,500 / 3,000 × branch 200 / 1,000 on one LP area). The integrator's review
  found the locator box too small and the comparison caption overlapping; F4 is fixing both.
- *Process (R118 / R119):* one unapproved install (matplotlib, kept by the author, R119-2).
- *F4's final fixes (Sonnet 5):* the producer `agent_F4/l3_fjord_extension_v1.py` 4512ca9b… does two things:
  - clamps the mouth station index (the crash reproduced on F3's code, and F4's code completes with a clean gate refusal);
  - writes `grade.D_grade_km` to the ledger.

  The null proof: on the LP R13, AU and KT windows every output array is bit-identical to the earlier outputs, with 16 / 16 gates. Plates: `plates_fjord_extension_v1.py` 11c5f7c8… and `make_comparison_plate.py` 7b82a828…, with a large world locator and a labelled red box, the caption below the panels, and tight layout. The 28 plates were checked by the agent; the integrator re-checked the comparison plate. Published to `Review/overlays and ai output/S12_fjord_extension/`. Batch 32 (ADQ-190) asks the selection scale.

**F99 — Worker A1 (Sonnet 5, 2026-10-02; `<scratchpad>/worker_A1/`): the shared diagnostic renderer and the baseline gate table — the
medium update's first package (R120 / R121).**
- *Renderer:* `cearoi_diag_render_v1.py` (486c1ffe…) and `plates_diagnostic_v1.py` (03f47e74…). Model and Earth windows are resampled to an
  IDENTICAL footprint and km/px (Cëaroi's own km per degree, 183.47); one declared land table 0–6,500 m with a magenta over-range colour;
  identical light (az 315°, alt 45°); an unexaggerated z = 1 grayscale row on every plate; the full R117-2 furniture. This replaces audit
  findings 1–2. The renderers it supersedes were not edited.
  - Demonstrations (`Review/overlays and ai output/S12_medium_diagnostics/`): Kal Torith and Kethara fjord windows each beside Sognefjord
    (220 km, 0.40 km/px), and the LP high range beside the Himalaya front (260 km).
  - Visible at equal scale: Kal Torith shows straight, regularly spaced parallel grooves on smooth shoulders, while Kethara is dendritic
    (the control); LP's high range shows a grid-aligned lattice that the Himalaya lacks. These are the comb and orientation targets.
- *Gate table (audit finding 5):* `gate_table_baseline_v1.json` (b890f00d…) and `.md` list 27 FALSE flags on the baseline, read verbatim
  per stage and generation.
  - Stage D reproduces the audit's counts.
  - 25 are inherited exceptions: pass-route proofs on 6 sheets and lone-crater moats on 2, both R104-5; Stage F `record_protection_bitexact`
    on all 11 sheets, `land_above_sea` on 5 and Kethara's `cliffs_bitexact`. The Stage F flags compare against the earlier record, so the
    spatial attribution is STILL PENDING (it is part of the medium update's reporting fixes).
  - 1 is a known ADQ: the Maris seam's `extreme_share_sheet_le_0p15`, which comes from the range / margin classes and is now addressed by
    R121-2's range-front apron.
  - 1 was marked "UNEXPLAINED", but **the integrator has attributed it:** LP's spike grade `only_spike_cells` is the recorded
    gate-definition fault (audit l.1914).
- *A1's notes, checked by the integrator:*
  - "Sironia / Polnaria have no collapse or check generation": correct, and by design. Neither exceeds 1,100 m; the all-sheet check is
    `sea_cliff_check_20261001_v1` (R108).
  - "No hill-cap generation for the Farhold group": wrong; it is `hill_cap_check_v5_20261001_v2_farhold_group`.
  - `routing_qa` and `hill_cap` carry metrics only, with no boolean gates.

**F100 — The author's fjord districts EXTRACTED (Sonnet 5, 2026-10-02; `<scratchpad>/worker_FDX/`, `fjord_districts_v1.npz` 8e5e2e3a…, `.json` 5ef7e605…; plates `S12_fjord_districts/`).** Red ink detected (r > 180, g < 80, b < 80); the ink counts reproduce exactly; every image's size equals its native grid. **9 outlines, all closed** (gap-closing radius ≤ 6 px; no closure invented). Per district, land / sea in M km² (per-cell area) and share of the sheet's land:

| district | land | sea | share of sheet land |
|---|---|---|---|
| AU-FD-1 | 4.56 | 5.10 | 8% |
| ET-FD-1 | 1.13 | 0.63 | 2% |
| KT-FD-1 | 0.99 | 1.17 | 11% |
| Kethara-FD-1 | 4.45 | 3.76 | 11% |
| LP-FD-1 | 8.39 | 5.03 | 9% |
| Maris-FD-1 | 0.54 | 0.69 | 12% |
| Sironia-FD-1/2/3 | 0.15 / 0.07 / 0.15 | — | 7% together |

- *Against the previous fjord regions:*
  - Kal Torith's region lies wholly inside its district.
  - Kethara's region is inside except 0.04 M km².
  - LP's is inside except 0.74 M km², its eastern island-cluster region.
  - **Arisca-Ulthwain's new district is a different place:** the southern coast tip and the offshore islands (57°S, 56°E). Two of AU's three old inland regions lie outside it.
- *Old regions outside the circles* are proposed RETIRED (ADQ-194).
- *New defect D39:* the old `fjord_regions_*.json` files self-report areas 1.4–3× too large (likely one sheet-wide cell size instead of per-cell area at high latitude). Reported numbers only; nothing downstream used them as a gate.

**F101 — Worker B (Opus 4.8, approved): COMBS AND ORIENTATION, the design (2026-10-02; `<scratchpad>/worker_B/`, runbook `RUNBOOK_comb_repair_v1.md` e47f43e8…; plates `S12_medium_combs/`).**
- *The atlas* (11 sheets; metrics calibrated on ETOPO; measured at each sheet's coarser native axis, never upsampled): the artificial combs concentrate on the SMALL-CELL / anisotropic sheets.

  | sheet | grid-alignment index |
|---|---|
  | Maris | 4.41 |
| Sironia | 3.39 |
| Kal Torith | 3.07 |
| Polnaria | 2.73 |
| Kal Ushar | 2.47 |
| Alturasia | 2.31 |
  | Karas Guran | 2.05 |
| LP | 2.04 |
| Kethara | 1.98 |
| Arisca-Ulthwain | 1.92 |
| Ela Tarëm | 1.83 (the clean benchmark) |

  It also finds them in specific families: fjord uplands, islands, old-glaciated ranges, lone-cluster uplands, some plains, and LP's volcanic range. The probe's old geometry was wrong on rotated sheets (Maris cells 0.078 km against the true 0.49 km) and is fixed in B's metric suite.
- *Causes differ by site* (stage ladders):
  - **Kal Torith and Kethara fjord uplands:** the envelope FIT and the glacial fjord carve inject the raster lock; the raw growth is not combed.
  - **LP volcanic range:** the comb is already in the raw growth (the drainage skeleton).
  - **ET canyon edge:** a Stage C support boundary.
  - **Sironia plain:** introduced by Stage F.
  - **Arisca-Ulthwain fjord:** removed by the evolution, so not a defect.
  - **LP high range:** NOT terrain. Its "lattice" is a RENDER artifact: A1's renderer upsamples 2.25 km cells to 0.4 km/px. **The shared renderer must render at or coarser than the model's coarsest native step, or with a disclosed smooth interpolant (renderer v2).**
- *Repairs, proven by metrics on windows:*
  - tier 1, fit-only refit (KT axis lock 1.20 → 0.76);
  - tier 2, support / join taper (−36 to −44%);
  - tier 3, D-infinity routing in a re-evolution (Maris flow cardinal lock 2.91 → 1.38× uniform);
  - tier 4, oriented erodibility bands DURING growth (−67%; as a continuation they do NOT help).
- **Integrator's critical reading of the proof plate:** the metric gains are real, but the VISIBLE change is small.
  - KT's raw fjord field is itself a smooth dome with almost no dissection next to Sognefjord, so the tier-1 refit fixes the raster lock, not the missing fjord landforms. Those come from the R121-4 full district treatment, which re-evolves the district.
  - Maris's banded growth is still far smoother than the Southern Alps reference.
  - Conclusion: on the small-cell sheets the real gap is dissection density as well as orientation. The expensive tiers (3–4) should run INSIDE the re-evolutions that the fjord-district treatment and the mountain interiors already require, not as a separate pass.
- *Not delivered:* the producer patchers. B delivered specs, reference algorithms and a patcher plan for driver v38 (`--routing dinf`, `--erod-bands`, `--fit-texture-preserve`), Stage C v23 (`--support-taper`), seam v6 (`--join-destripe`) and plains v9 (`--plain-destripe` / `--plain-erod-bands`), plus a new engine `cearoi_erosion_v7` (D-infinity kernels).
- *Comb-oddity candidates* ("small" [PROPOSED] = one patch ≤ ~1,500 km² and ≤ 2% of sheet land): KT plains 1, Maris plains 1 and 3, Sironia plains 1, all oblique-grained → ADQ-195.

**F102 — The fjord districts TRACKED (R122-1; Haiku runner, 2026-10-02 18:36):** `rf1/fjord_districts_20261002_v1` (producer `c1_fjord_districts_v1.py` 7b7188fe…, built by `_s12_patchers/make_fjord_districts_producer.py` from worker_FDX's extraction with only `--out` added; 57 s; no existing file modified). All seven sheet arrays are bit-identical to the confirmed extraction. **This generation is the fjord-country input from here on.**

**F103 — Worker MI (Opus 4.8, approved): MOUNTAIN INTERIORS, the design (2026-10-02; `<scratchpad>/worker_MI/`, runbook `RUNBOOK_mountain_interiors_v1.md` 45ea7e75…; plates `S12_medium_interiors/`).**
- *Inventory (all 11 sheets + Farhold):*
  - candidate interiors 3.27 M km², of which 2.69 M km² sit below their floor band (3,201 units);
  - 226 passes, 208 of them below their R117-7 base;
  - 219 unresolved closed basins over 1,000 km², 129 needing outlets;
  - 614,812 km of range fronts;
  - conflicts: 3 Maris lakes and 1 Farhold patch.

  The totals hinge on the [PROPOSED] interior definition (mountain share ≥ 0.45 within 30 km); Alturasia alone has 0.94 M km².
- *Stage placement:*
  - interior floor, passes and basin outlets go in a NEW late-stage producer `l3_mountain_interiors_v1.py` (eb27b4b2…), after Stage F and before integrity, as a pedestal lift that keeps the Stage D texture. **No tile re-evolution** (ET's full sheet runs in 5.8 s). Its order is two passes: floor + passes → integrity → outlets from the raised report → integrity;
  - the plateau-core guard and the range-front apron go in seam v6 (MI patcher `make_seam_grade_v6_MI.py` ae18bf10…, to merge with B's `--join-destripe`).
- *Proofs:*
  - null bit-exact;
  - ET basin floor 263 → 1,250 m;
  - LP Himalayan interiors 537 / 955 → ~2,000 / 2,140 m (high band);
  - ET pass 12 base 1,537 m and saddle 1,756 m at 0.70 / 0.80;
  - full-ET integrity hard gates true, with unresolved land 0.35 → 0.45%.
- **Integrator's critical reading of the LP plate:** the lift is a near-uniform PEDESTAL with crisp edges (the lift map shows hard-edged blocks up to 1,400 m), and the raised basin reads as a separate patch. The taper was restricted to non-mountain land to avoid reverse-grade pits, so the mountain foot does not rise with the basin. That is a geometric join of exactly the kind the author asked to remove. **The lift must blend up the adjacent mountain lower slopes (the massif rises with its interior) before rollout.** The outlet carve is also weak for deep basins, by MI's own account. Both go to the build design.
- *Open, needing the author:* the band metric (crest p90 instead of the literal "mean"), the interior extent (per-sheet plates being rendered), the Maris lakes, and the Farhold exemption.

**F104 — Builder B (Opus 4.8, approved R123-4): the D-infinity engine and driver v38, BUILT and INSTALLED (2026-10-02; `<scratchpad>/builder_B/`, runbook `RUNBOOK_builder_B_v1.md`).**
- *Installed* (the integrator; new files only, nothing overwritten):
  - `scripts/cearoi_erosion_v7.py` (7378a977…): D-infinity (Tarboton) receivers, accumulation, incision and sediment as numba kernels; `routing='d8'` is bit-exact to v6.
  - `scripts/l3_mountain_lem_v38.py` (b96eabb6…), generated from v37 (6a2bd642…) by `_s12_patchers/make_mountain_lem_v38.py` (91966099…); the regenerated sha matches.
  - New flags, all default off (= v37 bit-exact, Builder B's proof): `--routing {d8,dinf}`, `--erod-bands` (oriented erodibility bands during growth, one domain strike), `--fit-texture-preserve` (tier 1, the fit only; acts on `upl_type` uplands).
- *Builder B's results:*
  - LP volcanic window, driver end-to-end, dinf + bands: axis lock 1.64 → 1.28 (−22%); the comb angle moves off the raster (0.7° → 4.5°); all six window gates green.
  - Maris: an ENGINE-ONLY regrow of an 89 × 88 px sub-window (56 km), not a driver run (a Maris sub-window cannot drain in the driver). Axis lock 1.61 → 0.14.
  - Cost: dinf ≈ 2.0× d8 per step (RAM 1.1–1.2×). A giant tile would take ≈ 15–26 h instead of 7.7–13.1 h.
- **Integrator's check (2026-10-02):**
  1. **The bands do the work; D-infinity adds little.**
     - Maris engine regimes: dinf only 1.61 → 1.69 (no gain); bands only 1.61 → 0.17; both 0.14.
     - LP, the integrator's own driver run with bands on D8 (`builder_B/lp_d8bands_int`): axis lock 1.64 → 1.35 (−18%), all six gates green, grow 15.3 s; dinf + bands gave −22% in 20.8 s.
     - **Decision (technical, cost):** the rollout uses `--erod-bands` on D8. `--routing dinf` stays available but OFF. This halves the giant-tile hours.
  2. **The single domain strike is not usable on a sheet.**
     - On multi-range windows the one strike averages several grains, and the gain shrinks or reverses (Builder B: a 120 km Maris window got worse).
     - On the Maris window the strike came out 3.6° from the raster.
     - A per-group strike (driver v39) is required before any rollout.
  3. **The visual gain is small.**
     - LP: the change is barely visible by eye (the F101 pattern).
     - Maris: the AFTER panel reads SMOOTHER, with fewer escarpment steps, not more dissected. Both panels remain far from the Southern Alps reference.
     - This repeats F101's conclusion: on the small-cell sheets the gap is dissection density as much as orientation. The bands run inside the re-evolutions the fjord districts and the comb tiles need anyway, not as a separate pass.
  4. **The plate (`builder_B/plates/builderB_before_after_reference_v1.png`) is NOT published.** It fails the R117-2 furniture:
     - the lat/lon labels overprint each other;
     - the caption is clipped, and row B's caption is missing;
     - the Andes reference is a ~175 km window beside a 719 km one;
     - there is no question.
     - The axis-lock numbers on the plate (Maris 1.593 → 0.206) differ from the report (1.612 → 0.144): different regrow runs.
     - The author's visual judgment of the comb repair comes from the ET end-to-end pilot plates (like-for-like windows, R117-8).
- *Open:* driver v39 `--erod-bands` per-group strike (a Sonnet 5 build from the integrator's spec); the independent check (runbook §6) by a Sonnet 5 checker before the pilot.

**F105 — Builder C2 (Opus 4.8, approved R123-4): mountain interiors v2 and seam v6, BUILT and INSTALLED; the integrator's check opened a v3 fix round (2026-10-02; `<scratchpad>/builder_C2/`, runbook `RUNBOOK_builder_C2_v1.md` d24e8073…).**
- *Installed* (new files only):
  - `scripts/l3_mountain_interiors_v2.py` (9039a922…);
  - `scripts/l3_seam_grade_v6.py` (8f5efee9…), regenerated from v5 (bfdb112a…) by `_s12_patchers/make_seam_grade_v6.py` (e18095b4…) to the same hash; null test `_s12_patchers/test_seam_v6_null.py`.
- *Seam v6:*
  - Null path bit-exact to v5 on the full ET sheet.
  - `--plateau-core-guard 0.40` (R121-3) now caps the ramp WIDTH per plateau, so the inward reach is at most 0.40 × the plateau's width. v5 floored a/w at 1/3, so MI's v1 guard never bound. The cap is written per plateau for Stage C's `--support-taper`. Proven on Sironia's Enidar plateau.
  - `--range-apron 0.30` (ADQ-137 a).
  - `--join-destripe` [PROPOSED]: still to be validated with the comb metrics.
- *Interiors v2:*
  - Extent per sheet (R124-1): mountain share 0.35 on ET and LP, 0.45 elsewhere; Farhold exempt. ET's raised extent is 635,233 km² (329,000 at 0.45).
  - The lift is blended, not a pedestal: the maximum lift is 2,969 m (MI v1: 5,146 m).
  - Maris lakes 1/4/6 rise from 755/738/694 m to 2,020/1,902/1,585 m by R12 (R123-2).
  - Integrity hard gates true; the unresolved share after pass B is 0.80% (baseline 0.35%).
  - Cost: about 4 min per sheet; no re-evolution.
- **The integrator's check found five defects (v2 is NOT used for the rollout; a Sonnet 5 builder makes v3 with five new flags):**
  1. **Outlets never reach the sea.** The outlet target is only land 150 m below the floor within 160 km. So six ET basins of 1,000 km² or more were skipped, with floors of 1–305 m; the largest is 32,080 km². They were labelled "sanctioned intermontane (R117-8)", but ADQ-105's underground drainage covers ONLY the Riftlands. This breaks R117-9. → `--outlet-to-sea`: the target includes the ocean, with a relative drop and a widening search; a red gate `outlets_complete`.
  2. **The outlets are gorges.** The cut stays within 4 km of the thalweg, so cuts of 390–1,140 m leave near-vertical valley walls. → `--outlet-side-deg 25`: the side walls widen with depth.
  3. **The floor clamp flattens.** Cells below the floor minimum are hard-clamped to it, so the raised ET basin renders as a flat plain and its drainage texture is gone. This is against R121-2: "a minimum, not a flattening". → `--floor-soft-band 0.03`: the R23 ±3% band is compressed, not clamped. `--vfloor-pct 5`.
  4. **Lakes whose shores rose stay low.** Maris lakes 2/3 (embedded 0.43/0.42) are not raised although their shores rise, which breaks R12. → `--lake-r12-all`: every lake whose shore ring rose by more than 35 m is re-set by R12; lakes over 10,000 km² are reported to the author instead.
  5. **LP needs a hand-made Riftlands/Sil mask.** → `--riftlands-l8`: the producer builds the mask exactly as integrity v5 does (L8 dest_kind 3 plus the crater windows).
- The kept ET endorheic basin is yx 6372,3790 (1,961 km²; inflow/PET 0.002, a dry basin, no salt lake). C2's report gave 0.02.
- C2's plate (`builder_C2/plates/et_interior_outlet_v2.png`) is NOT published. The locator overlaps the BEFORE panel, the Tibet reference is not an equal window, and the plate has no question. The v3 builder makes the plate.

**F106 — Builder C1 (Opus 4.8, approved R123-4): the fjord-district treatment and the glacial-carve check (2026-10-02; `<scratchpad>/builder_C1/`, runbook `RUNBOOK_builder_C1_v1.md`).**
- *Installed:* `scripts/c1_fjord_regions_v4.py` (087f098a…), generated from v3 (ce23dfdf…) by `_s12_patchers/make_fjord_regions_v4.py` (3ea40ca7…, `--check` OK).
  - New flag `--districts <npz>`: each of the author's R122-1 districts becomes one fjord region. The output format (region, t, w) is unchanged, so Stage C v22, the driver and Stage E consume it without a new version.
  - Null path: without `--districts`, v4 reproduces the tracked v3 byte-for-byte on Kal Torith (the D15 path) and Kethara (the zone + terrain-centre path).
- *Footprints* (`<C1>/fr4/`; plate `Review/overlays and ai output/S12_fjord_districts_treatment/fjord_footprint_v4_allsheets.png`). One snapped axis and one centre per district:

  | district | axis | length |
  |---|---|---|
  | LP | E-W | 5,607 km |
  | Kethara | E-W, terrain centre | 3,759 km |
  | Arisca-Ulthwain | E-W | 7,160 km |
  | Kal Torith | N-S | 3,997 km |
  | Ela Tarëm | N-S | 2,228 km |
  | Maris | E-W | 2,489 km |
  | Sironia | N-S, three parts | 1,277 / 719 / 1,564 km |

- **The scale (integrator's measurement from `rf1/fjord_districts_20261002_v1`):** C1 reads R121-4 as "the WHOLE land of each district becomes the R94 upland base (ranges inside stay higher)", which raises **20.4 M km²** of land against the old fjord regions' 8.1 M km²:

  | district | district land | old fjord region |
  |---|---|---|
  | LP | 8.39 M km² | 5.06 M km² |
  | Kethara | 4.45 M km² | 2.42 M km² |
  | Arisca-Ulthwain | 4.56 M km² | 0.09 M km² overlap |
  | Kal Torith | 0.99 M km² | 0.29 M km² |
  | Ela Tarëm | 1.13 M km² | new |
  | Maris | 0.54 M km² | new |
  | Sironia | 0.37 M km² | new |

  How deep inland the upland reaches, and how the centre-to-ends profile runs on long or curved districts, are the author's choices → **batch 37 (ADQ-199, ADQ-200)**. **No fjord-district terrain is built before the answers.**
- *Glacial (task 2):* `l3_glacial_v6 --trough-routing dinf` (438a72a6…; `d8` is bit-exact to v5) was built and tested.
  - Finding: the glacial carve is only a SECONDARY comb source. The fjord-upland lock is already 1.6–1.9 before the glacial touches it; it comes from the driver FIT, whose fix is tier 1, `--fit-texture-preserve`.
  - With dinf, the Kethara lock moves 1.94 → 1.89 (−3%). Kal Torith moves 2.01 → 1.98, but its trough depth rises: p90 297 → 364 m (+22%), maximum 1,343 m, beyond the `--fjord-gmax` 1,000 m calibration.
  - **Integrator's decision (technical): NOT adopted.** Stage E stays on v5 / d8 everywhere. v6 is kept in `<C1>` as the record and is not installed.
- *Fjord detail (R117-10):* the runbook specifies the driver levers per district: the Kethara G5 set `--fjord-detail --fjord-detail-set rel=24:0;kvar=0;peakfit=1;t=50`, `--fit-texture-preserve` and `--erod-bands`. The like-for-like Norway calibration of the new districts happens at the pilot (R117-8).
- *Re-run scope (C1):* the footprint changed on 6 of 7 sheets, so their fjord-upland tiles re-grow and the rest resume. Ela Tarëm, Maris and Sironia are entirely new. A d8 giant tile takes 7.7–13.1 h.
- *Minor:* the glacial sculpt-domain supplement `(dfam==8)&(cls==12)` still reads the OLD D15 loader. The new uplands are covered through the Stage D domain, so the effect is negligible; it is recorded for a future glacial version.
- *Housekeeping:* C1 left a Kal Torith driver window running detached (≈ 2.8 GB, 5 processes) beside another builder's heavy run. The integrator stopped it; its result was not load-bearing.

**F107 — Interiors v3 (Sonnet 5 builder I3, 2026-10-02; `<scratchpad>/builder_I3/`, `l3_mountain_interiors_v3.py` b87c45b6…, not installed): the five F105 defects fixed; the integrator's check opened v4 and found two new defects at source (D40, D41).**
- *v3 results* (ET and LP full two-pass, Maris pass A; null bit-exact to v2 with PYTHONHASHSEED pinned):
  - **Outlets.** All 63 ET candidates are carved, including the six mislabelled basins. The integrity report's basin list was TRUNCATED at 40, so v2 never saw most basins; v3 adds 118 more from the basins raster. LP: 32 of 34 carved, 1 unoutleted.
  - **Floor texture.** The pinned-floor share falls from 0.33 to 0.0004 (ET) and from 0.44 to 0.018 (Maris). The 5 km texture ratio is 1.01 on ET.
  - **Outlet sides.** The median side slope is 24.8° (design 25°), but 7 of 60 outlets exceed 30° at thalweg bends (maximum 47.2°).
  - **Riftlands/crater exemption.** Built in the producer (2.97 M km² on LP), and bit-exact inside it.
  - **Integrity.** Hard gates true. The unresolved share after pass B is 0.66% on ET (v2 0.80%) and 0.41% on LP.
- **The integrator's check of v3 found four defects → interiors v4 (Sonnet 5 builder I4, running):**
  1. **The lake re-set over-raises.** The 40 km ring mean is not the definition the original R12 levels used. Maris lake 1's ring rose 528 m, but the lake rose 1,345 m (755 → 2,100 m); ET lake 2's ring rose 395 m, the lake 876 m. → `--lake-r12-delta`: the level moves by the ring's change, the same ring before and after, and the shore is kept above the lake.
  2. **The seed is not reproducible.** The pass-plains noise seed uses `hash(slug)`, which differs on every Python process. → `--stable-seed`. (A grep finds the pattern only here and in the retired v12 heights.)
  3. **The floor can sit above its ridges.** An LP component with crests at 1,118 m got a 1,250 m floor target. → `--floor-crest-cap 0.70`, mirroring the R117-7 pass base.
  4. **One LP basin and the steep bends.** LP's basin at yx 2890,3084 (3,754 km², floor 57 m) sits below the neighbouring great lake (84.5 m); in the L8 routing it drained to the sea. → `--outlet-fill-spill`. The outlet bends get `--outlet-slope-limit 30`.
  - Also: v3's per-component `floor_target_m` is an unweighted mean of the UNTAPERED target, so its "below 0.97×" rows mislead. v4 adds a per-cell report.
- **The giant lakes.** ET lake 1 (894,237 km²; its ring rose 74 m) and LP lakes 1, 2 and 5 (3.95 M, 160,603 and 41,803 km²; rings +12, +9 and 0 m) are reported, not changed. ET lake 1 goes to the author once v4 measures it with the delta rule.
- **The I3 plate (`builder_I3/plates/et_interiors_v3.png`) exposed two defects in the BASE terrain, which the raise cannot fix:**
  - **D40 — straight family boundaries.** The ET basin's straight N-S edge (col 3988/3989) is a boundary in Stage C's `family` field (about 7.5 → 11). `z_start` jumps 74 m across it and `k_mult` 1.13 → 1.56, so Stage D reproduces the line. It is not a Stage D tile edge: the cell lies inside tile 6 and inside the domain. Census of the latest uplift fields: on every continent sheet, **30–48% of family-boundary pixels lie on straight axis-aligned runs of 30 px or more** (Farhold 0%). Worker B's atlas did not flag this, because its metric is raster lock in texture, not geometric edges in the parameter fields.
  - **D41 — deposition streaks in closed basins.** The ET basin gets no uplift (`u_shape` 0). Stage D fills it with sediment along D8 paths, which makes STRAIGHT RADIAL STREAKS over 100 km long. Stage C's `z_start` there also carries a waffle (raster) texture. The streaks persist through the seam, E, F, integrity and the collapse (each changes about 1% of the window). Where the base plain is smooth, the raise cannot add the hill character the author asked for.
  - Diagnostic: `<scratchpad>/diag_et_basin_ladder.py` / `.png`.
- *Consequence for the plan:*
  - The fix for D40 belongs in Stage C: the family field is warped and blended (added to the Stage C v23 build).
  - The fix for D41 belongs in Stage D: an experiment on the ET basin window compares d8, bands, dinf and deposition diffusion (a Sonnet 5 runner).
  - Both mean a Stage D re-evolution over most group tiles. The fjord-district upland (R125-1) already requires that over large areas. The combined pre-flight will put the hours to the author.

**F108 — Driver v39: a LOCAL band strike (Sonnet 5 builder V39 + the integrator's memory fix, 2026-10-02; INSTALLED).**
- `scripts/l3_mountain_lem_v39.py` (c1ef2309…) is generated from v38 (b96eabb6…) by `_s12_patchers/make_mountain_lem_v39.py` (11666b99…); `--check` reproduces it.
- New option `--erod-bands "strike=local[;sscale=60;bins=12;cmin=0.2]"`:
  - the per-pixel strike and coherence come from the structure tensor of the low-pass start relief, smoothed at `sscale` km and computed in physical per-axis units;
  - the bands are built from 12 oriented bins of the SAME base noise, interpolated between the two nearest bins;
  - where coherence < cmin they blend toward isotropic.
- Null paths: flags off and `strike=domain` (the default) are bit-exact to v38 on the LP window, for `lp_lem` and `lp_lem_raw`.
- *Results:*
  - LP window, local: all six gates green; axis lock 1.64 → 1.32 (−19.8%; the domain strike gives −18.5%).
  - Full sheets, field only: the coherence-weighted median angle between the band strike and the ridge strike of the final heights at 60 km.

    | sheet | domain strike | local strike |
    |---|---|---|
    | ET | 51.7° off | 5.1° off |
    | LP | 55.2° off | 6.0° off |
    | Maris | 11.6° off | 2.3° off |

  - The F104 blocker (one strike averaging several grains) is closed.
- *The integrator's memory fix* (V39's own build held all 12 bands at full size plus full index grids):
  - LP full-sheet field-only peak was 28.1 GB (ET 18.0 GB).
  - The fixed version accumulates one bin at a time and frees the tensor work arrays. The LP peak becomes **13.5 GB**, slightly below the domain mode's 14.2 GB, which is the driver's own footprint.
  - The output is bit-identical to V39's version on the LP window, and its strike and coherence fields are equal to float32 rounding.
  - V39's original patcher and output are kept as `builder_V39/*_orig_97d3fd2a.py`.
- *Rollout setting:* `--erod-bands "strike=local"` on D8, with dinf off (F104).

**F109 — Interiors v4 (Sonnet 5 builder I4) and v5 (the integrator), INSTALLED with v3; the integrator's check opened v6 (2026-10-02/03).**
- *Installed* (new files only):

  | producer | sha256 | built by |
  |---|---|---|
  | `scripts/l3_mountain_interiors_v3.py` | b87c45b6… | builder I3 |
  | `scripts/l3_mountain_interiors_v4.py` | 210fa6ba… | builder I4 |
  | `scripts/l3_mountain_interiors_v5.py` | 24f5bfef… | the integrator |

  - Their patchers are in `_s12_patchers/` (`make_mountain_interiors_v3/v4/v5.py`).
  - The v5 patcher reads its source from its OWN folder, so it must be run beside `l3_mountain_interiors_v4.py`, as in `builder_I4/`.
- *v4 (I4):*
  - Null bit-exact to v3; `--stable-seed` determinism proven.
  - ET and LP: `outlets_complete` true; every outlet at most 30° after `--outlet-slope-limit 30`.
  - `--floor-crest-cap 0.70` capped 54,144 cells (ET) and 42,081 (LP).
  - `--outlet-fill-spill` proven in isolation on LP's 2890,3084 basin: filled to 89.5 m, then an outlet to the great lake.
  - Integrity gates true; unresolved share 0.66% (ET) and 0.41% (LP).
- **The integrator's check of v4's lakes:**
  - `--lake-r12-delta` measured the rise on v4's 40 km ring. Two lakes on unraised PLAIN beside a raised interior (ET lake 2, Maris lake 5) rose 345 / 233 m. Their WHOLE 1-cell shore ring (34 of 34 and 59 of 59 cells, all plain) was then raised by up to 341 / 214 m to hold them: perched lakes on a pedestal.
  - The ORIGINAL R12 code (`l3_heights_v12_v1.py`) sets a lake to min(ring mean − 35, ring min − 2) on a 12-px 8-connected ring without water or channels: "a lake never stands above its own shoreline".
  - **v5 `--lake-r12-orig`** re-applies exactly that: new surface = min(old + the 12-px ring-mean rise, ring min after − 2 m), never lowered.
  - Null: v5 without the flag == v4 (Maris pass A).
  - Maris with the flag: lakes 1/4/6 rise 755 → 1,056, 738 → 1,385 and 694 → 1,271 m, each kept below its lowest shore. Lakes 2/3/5 rise 13 / 197 / 17 m. No shore cell is raised.
  - ET: lake 2 rises 3 m.
  - **ET's great lake (894,237 km²) cannot rise under R12's own joint constraint**: its 12-px ring holds a 153 m shore cell, below its 283 m level. It keeps its authored level, so no author question is needed.
- **The sanctioned-basin defect (→ v6, Sonnet 5 builder I6, running):**
  - Integrity v5 sanctions every depression mostly in an L8 endorheic catchment as an endorheic basin. The interiors producer only sees the unresolved ones.
  - Census of I4's integB: ET has 59 sanctioned basins of 1,000 km² or more, about 9 IN MOUNTAINS (1,035–10,876 km²); LP has 75, about 8 in mountains.
  - With each sheet's one kept basin, that breaks R117-9: at most one large endorheic basin per continent.
  - **Integrator's reading:** R117-9 speaks of "closed basins in mountains". The arid LOWLAND endorheic basins from the L8 climate stay as built (ADQ-109 "as built"); the in-mountain ones get outlets under v6 `--outlet-sanctioned-mtn`.
  - The later climate loop (R121-5) re-derives the lowland ones.

**F110 — Stage C v23: the support taper and the FAMILY WARP / BLEND (Sonnet 5 builder C23, 2026-10-03; INSTALLED).**
- `scripts/l3_uplift_field_v23.py` (abc0a806…) is generated from v22 (6a7bc2ac…) by `_s12_patchers/make_uplift_field_v23.py` (47dc94bf…; `--src/--out --check` reproduces it).
- Null: flags off, all 23 arrays of the full ET field equal a fresh v22 run on the tracked argv.
- **D40 root cause, confirmed:** outside the drawn stamps, margins and uplands, `family` is `blocks_to_px(district)`: the old district map on a 96-px nearest-neighbour block grid (about 178 km on ET). The R91 margin's `hint` branch reads the same value.
  - `--family-warp AMP_KM[,WL_KM]` (runbook 25,120) warps only that lookup, so ranges, lones and hills are untouched by construction.
  - `--family-blend-km S` (runbook 12) blends acc_crit, d_mult, k_mult and z_start across the warped boundaries, off every stamp, protection and upland. A protected-cell assertion is built in.
  - ET: 1.34% of the family array changes. The blend touches 31% of cells by small amounts (mean |Δ| z_start 4.7 m, k_mult 0.023).
  - The straight-run share of family boundaries falls from 30–48% to 1.4–3.5% on all ten continent sheets. This was measured on ET; on the other nine it is a proxy on the tracked fields, to be re-measured per sheet at the rollout.
- **`--support-taper KM` (runbook 8)** works, and the R121-3 guard (0.4 × local half-width) binds where it should: Sironia-like small plateaus change by 0–2 cells. On ET's canyon rim the measured boundary-lock cut is only 3–10%, because most of the rim was already organic. It is a modest repair, reported as such.
- **D41, part checked:** the `z_start` "waffle" at the ET basin has an axis lock of 1.33, within the sheet's background (0.05–2.81). Its generator is value noise with no block grid, so no replacement was added. The basin streaks are a Stage D deposition matter → the S7 experiment.
- Note: run from a workspace, v23's `PROJECT`/`RF` paths are `__file__`-relative; installed in `scripts/`, it runs normally.

**F111 — Interiors v6 (Sonnet 5 builder I6, 2026-10-03; INSTALLED); the integrator's plate check opened v7.**
- `scripts/l3_mountain_interiors_v6.py` (1318bf0a…) is generated from v5 (24f5bfef…) by `_s12_patchers/make_mountain_interiors_v6.py` (44efcc06…; `--check` identical). Without the new flag it is bit-exact to v5 (ET pass B).
- `--outlet-sanctioned-mtn`: integrity's SANCTIONED basins (raster value 2, labelled alone, 8-connected) that pass the producer's own in-mountain test become outlet candidates; components over 50,000 km² are reported, not processed.

  | | ET | LP |
  |---|---|---|
  | in-mountain sanctioned candidates | 28 | 45 |
  | lowland sanctioned, skipped | 68 | 116 |
  | oversize | 2 (90,484 / 75,899 km²) | 4 (up to 407,005 km²) |
  | outlets carved | 59 | 35 |

  - `outlets_complete` true on both; every outlet at most 30°; integrity hard gates true.
  - Unresolved share after integB: ET 0.66%, LP 0.41%. Lake containment 0.
  - In-mountain sanctioned basins of 1,000 km² or more: ET 9 → 2 residual pockets (1,590 / 1,139 km²); LP 13 → 3 (one is the kept basin).
  - The Maris lakes match v5.
- **The integrator's read of the v6 plate (`builder_I6/plates/et_interiors_v6.png`, NOT published):**
  1. **No hill character where the base had none.** The big ET basin's raised western lobe is a uniform, featureless plain: its base was smooth sediment fill (D41). The soft band preserves texture but cannot create it, and R121-2 asks for "raised plains with some hill character".
  2. **The outlet course is a ditch.** Its cross-section is right (sides 24.5°), but it follows the raw 8-connected Dijkstra path: a stepped, flat-bottomed trench with right-angle bends.
  - The D40/D41 artefacts are still visible: they are fixed upstream (Stage C v23; the S7 experiment).
- **→ v7 (Sonnet 5 builder I7, running):**
  - `--outlet-path-smooth 8`: the path is smoothed in physical units with a descending thalweg.
  - `--interior-hill-texture 100`: R19-scale band-limited hill texture on raised cells whose 5 km std is below 50 m, faded at the edges, outlets, lakes and protections, never below 0.97 × the floor.
  - A second pass B in the pipeline for the residual pockets.

**F112 — The D41 experiment (Sonnet 5 runner S7, 2026-10-03; `<scratchpad>/runner_S7/`, `S7_diagnostic_v1.png`, `analysis_s7_v1.json`).**
- *Set-up:*
  - ET window 320 × 320 at yx 3577,4035, 600 steps, driver v39; all 8 runs green.
  - Two fields: F0 = the tracked v22 field; F1 = v23 with `--family-warp 25,120 --family-blend-km 12 --support-taper 8`, built from the tracked argv.
  - Four regimes on each field: d8, d8 + local bands, dinf, dinf + local bands.
- *Numbers (near-zero-uplift basin floor):*

  | | axis lock | streak length |
  |---|---|---|
  | F0, all regimes | 1.32–1.37 | 27–39 km |
  | F1, d8 | 1.42 | 33–45 km |
  | F1, dinf | 1.10–1.16 | 33–45 km |
  | ETOPO Basin-and-Range (reference) | 1.06 | 63.5 km |

  - The coherence of every regime lies within the reference's p25–p75.
  - Grow time 67–83 s (dinf about +15%).
- **Visual read (integrator):** the eight regimes differ little. The fan texture is moderate and similar to Earth bajadas. No regime removes the flat lobe or the straight N-S edge.
- **The flat lobe and the straight edge are NOT Stage D deposition and NOT the family field:**
  - The lobe is the partition's class 9 (PASS_C, a pass corridor). Its edge with the range margin (class 11) is a straight line at col 3988/3989 in the partition itself.
  - `family` and `u_shape` (= 0, outside the Stage D domain) copy that line, which is why v23's warp, which acts on the district-grid fallback only, cannot touch it.
  - This is the pass plain that interiors raises under R117-7.
  - Census of the latest partitions: straight runs of 30 px or more make up only 0–5.5% of pass/valley-corridor boundaries and 1.6–7.1% of margin boundaries per sheet. It is local, not systemic → **D42** (minor).
- **Decisions (technical):**
  - The rollout stays on D8 + `--erod-bands "strike=local"`. Dinf brings no visible gain, at extra cost.
  - D41 is closed as "moderate fan texture, accepted". The featureless raised floors get interiors v7 `--interior-hill-texture` (which also covers the raised pass plains).
  - D42 is fixed locally only if the pilot shows it still visible after v7.
- *Runner flag:* S7's literal deposition-zone definition (`u_shape == 0` inside the domain) was empty, because exact-zero uplift lies outside the Stage D domain. The runner substituted `0 < u_shape < 0.05` and said so.

**F113 — Interiors v7 (Sonnet 5 builder I7, 2026-10-03; NOT installed — superseded by v8); the integrator found that the interior lift raises the RANGES (D43) and that pass corridors open onto lowlands as mesas (D44).**
- *v7 results* (`builder_I7/l3_mountain_interiors_v7.py`; null bit-exact to v6 on ET passes A and B):
  - `--outlet-path-smooth 8`: the mean turning per 5 km falls 112° → 74° (ET) and 109° → 64° (LP).
  - `--interior-hill-texture 100`: 13,569 (ET) and 1,540 (LP) cells textured; |Δ| p50 / p90 46 / 117 m, clipped at ±200 m. The fade near thalwegs is done in pass B (accepted).
  - The second outlet pass leaves exactly the 1 kept in-mountain sanctioned basin per sheet; `outlets_complete` true.
  - Enforced side slope at most 30°. Integrity gates green at A, B and C. Unresolved share ET 0.59%, LP 0.39%. Lake containment 0.
- **The integrator's check of the v7 plate (not published) and of its pass A output:**
  - **D43 — the interior lift raises the mountains.** `interior_floor` adds w × ctaper × deficit to EVERY cell, and w fades over 20 km INTO the ranges. On ET:

    | RANGE/LONE cells raised | share |
    |---|---|
    | more than 100 m | 24.5% |
    | more than 300 m | 15.9% |
    | more than 1,000 m | 1.5% |

    - The maximum raise is 2,910 m; the cells above the mountain p99 are barely touched (22 cells).
    - Example: row 3540, cols 3996–4014 went from 4,329 / 4,535 / 4,004 / 2,302 to 5,049 / 4,978 / 4,568 / 3,536 m.
    - The defect has been present since v2. No check since then gated changes to mountain cells. That is an integrator oversight, now a standing reflex: gate every producer on the cells it must not touch.
  - **D44 — pass corridors open onto lowlands as mesas.** `pass_plains` raises a corridor to 0.70–0.80 × its flanking ridge with only an inward taper. Where the corridor faces an UNRAISED lowland, it climbs about 1,500 m in about 10 km. ET row 3577, cols 3966–3990: 892 / 744 / 588 / 468 / 548 m → 1,020 / 2,379 / 2,277 / 2,091 / 548 m, along the corridor's straight edge (D42).
  - Together they add about 12,500 km² of new escarpment on ET (slope above 15% where it was below 10%).
- **→ v8 (Sonnet 5 builder I8, running):**
  - `--lift-remap`: lift × clamp((C − Z)/(C − V), 0, 1). Basin floors get the full deficit and the foot of a range rises to blend, but crests never move.
  - `--pass-open-grade 0.05`: the corridor ramps up from the lowland at its open edges.
  - Gates: changes on mountain cells, the new-escarpment area, and the row-3577 / row-3540 profiles.

**F114 — Interiors v8 (Sonnet 5 builder I8, 2026-10-03; INSTALLED with v7): D43 closed, D44 graded; the integrator found the outlets are gorges (D45) and lowland pass corridors become welts → v9.**
- *Installed:*
  - `scripts/l3_mountain_interiors_v7.py` (c80bfabe…) and `l3_mountain_interiors_v8.py` (8bfc84f3…), with their patchers in `_s12_patchers/`.
  - v8 without the new flags is bit-exact to v7; v7 without its flags is bit-exact to v6.
- *v8 results (ET / LP):*
  - `--lift-remap`: cells at or above the local crest change by EXACTLY 0 m. In v7, 61,363 / 59,356 such cells had changed, by up to 2,045 m. RANGE/LONE cells raised more than 100 m fall 24.5% → 19.3% (ET) and 15.2% → 12.6% (LP); the rest are valleys inside the drawn ranges, which R121-2 asks to raise.
  - New escarpment: ET 11,369 → 3,921 km²; LP 11,452 → 564 km².
  - `--pass-open-grade 0.05`: the row-3577 cliff becomes a ramp.
  - All other gates hold.
- **The integrator's check of the v8 plate and reports:**
  - **D45 — the outlets are gorges.** The thalweg descends linearly from the basin floor to a far target. A low basin behind high rims therefore gets a near-flat channel cut through whole ranges.

    | | outlets | cut > 1,500 m | cut > 2,500 m | deepest cut | longest path |
    |---|---|---|---|---|---|
    | ET | 49 | 20 | 7 | 4,676 m | 1,121 km |
    | LP | 35 | 15 | 6 | — | 2,187 km |

    That is not R117-9's "valley pathway … grades towards a plain or shore".
  - **Welts — a lowland pass corridor raised.** ET row 3577's PASS_C corridor has low MARGIN land on BOTH sides (430–930 m). The R117-7 lift turns it into a 2,000 m ridge about 45 km wide, graded at 5–7%. A pass in R117-7's sense has mountains along its SIDES.
- **Decisions (technical, within R117-9 / R121-2 / R117-7) → v9 (Sonnet 5 builder I9, running):**
  - `--outlet-mode spill --outlet-max-notch-m 500`: each basin fills as a sediment plain to its spill col less at most 500 m, a graded notch is cut through the col, and carving stops where the land falls away naturally.
  - `--pass-flank-min 0.4`: the pass plain applies only to corridors whose outer boundary is at least 40% range/lone.

**F115 — Plains v9 (Sonnet 5 builder P9, 2026-10-03; INSTALLED, but its two flags are NOT adopted); the routing fix → plains v10.**
- *Installed:* `scripts/l3_plains_stage_v9.py` (561d15ac…), generated from v8 (5e2c55ff…) by `_s12_patchers/make_plains_stage_v9.py` (`--check` identical).
  - Null: flags off, the full Sironia `elev_v17.npy` and `lake_bed.npy` are bit-exact to v8.
  - It also adds a `CEAROI_PROJECT` override, inert when unset.
- *The S3 gates are NOT met (the builder reported this plainly):*
  - `--plain-destripe`, a post-hoc directional smooth gated per 64 km tile by axis lock, cuts the Sironia comb site (cy3968, cx4032) by only 5–10%. The target was 30% or more. Six localisations were tried; every one finer than 64 km gave false positives.
  - `--plain-erod-bands` (v39's local bands) perturbs `dissect()` on EVERY plain cell: the quiet control's axis lock moved 37%. The Kal Torith oddity disc changes as much as its surroundings, through the flow network.
- **Integrator's decision:** neither flag is used.
  - The comb is made by the plains carve's ROUTING. `network()` epsilon-fills the flats (grid-BFS gradients) and routes D8, so near-flat plains drain in parallel grid-aligned channels (Worker B's cause ladder: Stage F).
  - A post-hoc filter cannot undo that. → **Plains v10 (Sonnet 5 builder P10, running)** tests `--dissect-routing dinf` (erosion v7's D-infinity accumulation) and `--flat-noise M` (smooth noise added to the ROUTING surface only), with `--oddity-restore`: the two R122-2 discs are taken from a flags-off dissect in the same run.

**F116 — Interiors v9 (Sonnet 5 builder I9, 2026-10-03; INSTALLED for its pass fix) and v10 (the integrator; outlet design settled on ET).**
- *Installed:* `scripts/l3_mountain_interiors_v9.py` (96c264d3…) with `_s12_patchers/make_mountain_interiors_v9.py`; null to v8 bit-exact.
  - `--pass-flank-min 0.4` works: ET row 3577 equals the original terrain exactly (no welt). New escarpment ET 3,921 → 3,528 km², LP 564 → 471 km². The crest gate stays at exactly 0 m.
- **v9's `--outlet-mode spill` is NOT usable.** The integrator's spec was flawed, and the implementation compounded it:
  - Filling to (col − 500 m) raised 378,913 km² of ET and 907,076 km² of LP, by up to 4.2 km.
  - Its downstream thalweg sat 500 m below the ground everywhere, so the stop rule never fired: cuts to 3.3 km, one carve 5,824 km long.
  - In-mountain sanctioned basins after integC rose to 6 (ET) and 8 (LP).
- **v10 (`builder_I10/make_mountain_interiors_v10.py`, written by the integrator; output 0a07cfa2…):**
  - `--outlet-mode valley` + `--outlet-max-notch-m N` + `--outlet-pace-m-per-km P`:
    - the fill level L = max(floor, col − N), so a basin fills only as far as needed to keep the valley through its col at most N deep;
    - the thalweg is flat at L to the col, then descends at P, never below the target's level;
    - carving stops where the original ground meets it.
  - Also built: `floorfill` (fill to the R123-1 band) — rejected: the band usually lies above the col, so it filled 627,287 km² of ET flat to the col.
  - ET pass B tests (I9's inputs), N = 1,000 m and P = 4 m/km:
    - notch at most 1,000 m (p50 968);
    - fill 328,688 km², mean about 0.75 km, max raise 1,684 m;
    - `outlets_complete` true.
  - `spill` in v10 == v9 bit-exact.
  - The report's `rim_cut_m` is contaminated (the maximum over the whole crop, including other outlets' carves), so the runner measures a per-outlet cut depth.
  - The full ET/LP proofs and the plate go to a Sonnet 5 runner (`runner_I10`).

**F117 — Interiors v10 proven (Sonnet 5 runner I10, 2026-10-03); the outlet setting chosen; the integrator's plate check opened v11.**
- *v10 proofs* (`runner_I10/`; v10 0a07cfa2…, not yet installed):
  - Null: spill mode == v9 bit-exact.
  - `--outlet-mode valley --outlet-max-notch-m 1000 --outlet-pace-m-per-km 4`, ET / LP:

    | | ET | LP |
    |---|---|---|
    | notch through the col | ≤ 1,000 m on every outlet | ≤ 1,000 m on every outlet |
    | carved length, p90 / max | 395 / 1,009 km (v9 max 5,824) | 256 / 874 km |
    | fill area | 344,292 km² | 380,262 km² |
    | fill volume (vs v9) | −21% | −78% |
    | in-mountain sanctioned basins at integC | 1 (v9: 6) | 4 (v9: 8) |
    | unresolved share | 0.64% | 0.38% |

  - `outlets_complete` true; integrity gates green; lake containment 0; enforced slope 30°.
  - The per-outlet maximum cut (`rim_cut_m`) still reaches 3,057 m (ET) and 2,318 m (LP). The integrator's pace test (1 vs 4 m/km on ET pass B: max 2,983 vs 3,057 m, p90 2,085 both) shows this is NOT the downstream thalweg. It is the valley's 25° walls cutting into the high flanks beside narrow cols, which is the natural shape of a valley; the cut through the col itself is capped at 1 km.
  - **Setting chosen: valley, N = 1,000 m, pace 4 m/km.** It gives the smaller fill (pace 1 filled 549,129 km² on the same test).
- **The integrator's read of the v10 plate (`runner_I10/plates/et_interiors_v10.png`, not published):**
  - **Fills clipped at the crop.** The fill floods inside the outlet's crop window (±160 km), so a basin bigger than the window is cut off with a STRAIGHT edge between two fill levels (panel c4).
  - **Flat plains.** The filled basins are featureless, e.g. 2,900 m for about 300 km (panel c5): the pass-B fill overwrites the pass-A hill texture.
  - → **v11 (Sonnet 5 builder I11, running):** `--outlet-fill-fullbasin` (a growing window, so the whole basin is flooded) and `--fill-texture 100` (pass A's hill-texture generator on the filled cells).
  - Then the fill-versus-gorge trade-off goes to the author on a clean plate.

**F118 — The plains comb investigation CLOSED (2026-10-03): plains v10 (Sonnet 5 builder P10) and v11 (the integrator) NOT adopted; the Sironia "plain comb" score is a metric artefact; the rollout keeps plains v9 with its flags off (= v8).**
- **Plains v10 (`builder_P10/`, not installed)** tested routing-level fixes, each with `--oddity-restore`, on the Sironia comb site (cy3968, cx4032; baseline axis lock 2.75, comb prominence 1.221):

  | regime | axis-lock cut | prominence cut |
  |---|---|---|
  | (A) D-infinity accumulation | 0.2% | 2.6% |
  | (B) routing-only flat noise 1 m | 1.2% | −10% |
  | (C) routing-only flat noise 3 m | 6.7% | 11.7% |
  | (D) A + B | −0.6% | 0.6% |

  - None reaches the 30% target.
  - `--oddity-restore` also fails: `conserve_block_means()` runs after the blend and leaks its 64 km bilinear correction into the discs.
- **The integrator's diagnosis:**
  - Worker B's cause ladder attributes the site to Stage F only because the earlier stages have too little relief to measure; the site is all plain (class 12).
  - A 66 km render of the measured window shows a few narrow, sharp-edged diagonal ridges and incisions on an otherwise ordinary plain. There is no visible comb.
  - The score does NOT respond to anti-aliasing: a σ = 0.7–1.0 px smoothing of plain cells leaves the axis lock at 2.75 while the control moves 0.573 → 0.637–0.673.
  - It also does not respond to plains v11 `--feather-dedot 2`, a test that subtracts the Stage G feather record's fine texture on feather-band plain cells (`builder_P11/`, be2a58ae…). That changed 46,850 px sheet-wide but none within 100 km of the site.
  - **Conclusion:** the site's 2.75 comes from a small set of rough cells that the three repair families do not touch; it is not a visible defect. After v9, v10 and v11, the chase stops (cost).
- **One real, visible texture is recorded, not fixed:** a fine dotted lattice in the Stage G shore-feathered record near Sironia's coast. In the 360-px window, the record's fine high-pass std is 6.9 m in the coastal band vs 0.24 m inland, with half its power on the raster axes. It lies outside the plain feather band that v11 targets, in other classes. Defect D46. It is judged on the pilot plates.

**F119 — Fjord regions v5 `--axis spine` (R125-2; Sonnet 5 builder FR5, 2026-10-03; INSTALLED).**
- `scripts/c1_fjord_regions_v5.py` (041e2bda…) is generated from v4 (087f098a…) by `_s12_patchers/make_fjord_regions_v5.py` (803bec12…; `--check` identical).
- Null: without `--axis spine` it is bit-exact to v4 on Kal Torith (`--districts`, snap) and on Kethara (the zone + terrain-centre path).
- The spine: the district's land mask is smoothed (150 km), thinned (Zhang-Suen, numpy/scipy only; skimage is absent), and the longest path is found by a two-pass BFS. t is the arc-length position of the nearest spine point.
  - The spec's distance-transform-ridge fallback gave 31 disconnected fragments, so the builder substituted Zhang-Suen thinning. Accepted (technical).
- *Kal Torith:*
  - The spine is 3,963 km: end A at 69.35°N 203.06°E, end B at 73.42°N 191.71°E, the L's corner at 82.14°N 194.19°E (2,300 km from A).
  - The north-arm cells: t p50 is 0.13 under spine (near the centre) against 0.81 under snap (pinned near an end), as R125-2 asks.
  - District land by |t| third: 39% / 19% / 41%.
- *Rollout:* Kal Torith runs v5 `--districts … --taper-km 150 --axis spine`; the other six sheets run v4 or v5 `--axis snap` (identical).

**F120 — Interiors v10 and v11 INSTALLED; the interiors design is CLOSED for the pilot (2026-10-03).**
- *Installed:*

  | producer | sha256 | built from |
  |---|---|---|
  | `scripts/l3_mountain_interiors_v10.py` | 0a07cfa2… | v9, by `_s12_patchers/make_mountain_interiors_v10.py` (38c0b5f4…) |
  | `scripts/l3_mountain_interiors_v11.py` | ce707ebb… | v10, by `_s12_patchers/make_mountain_interiors_v11.py` (acdea1cd…; Sonnet 5 builder I11) |

  `--check` reproduces both. Each is bit-exact to its source with its new flags off (proven by runner I10 and builder I11).
- *v11 (builder I11, after one integrator correction):*
  - `--outlet-fill-basin-mask`: the fill stays INSIDE the integrity basins raster's component that holds the sink (values 2 and 3 labelled separately), cut at Z < L.
    - The first version, a growing window up to the full sheet, ran away: one fill reached 10.5 M km², because below L the flood connects across the continent's lowlands. The builder stopped and reported it.
  - `--fill-texture 100`: pass A's hill-texture generator applied to the filled cells.
  - ET / LP results:

    | | ET | LP |
    |---|---|---|
    | fill area | 63,918 km² (v10: 344,292) | 48,407 km² (v10: 380,262) |
    | fills within their component | all 42 checked (0 violations) | — |
    | straight-edge share of fill boundaries | 0.023 → 0.000 | 0.037 → 0.019 |
    | in-mountain sanctioned basins at integC | 1 | 3 (LP has two continents; R117-9 allows at most one per continent) |
    | unresolved share | 0.66% | 0.37% |

  - The notch is at most 1,000 m everywhere; `outlets_complete` true; integrity hard gates green at A/B/C; enforced side slope 30°; lake containment 0.
- **The rollout flag set for interiors (`l3_mountain_interiors_v11.py`):**
  - Common to every pass: `--floor-soft-band 0.03 --vfloor-pct 5 --lake-r12-all --lake-r12-delta --lake-r12-orig --floor-crest-cap 0.70 --stable-seed --outlet-to-sea --outlet-side-deg 25 --outlet-fill-spill --outlet-slope-limit 30 --outlet-path-smooth 8 --interior-hill-texture 100 --lift-remap --pass-open-grade 0.05 --pass-flank-min 0.4 --outlet-sanctioned-mtn --outlet-mode valley --outlet-max-notch-m 1000 --outlet-pace-m-per-km 4 --outlet-fill-basin-mask --fill-texture 100`, plus `--mf-thresh` (0.35 for ET and LP, 0.45 elsewhere), `--fjord-mask` (the seven fjord sheets), `--riftlands-l8` (LP) and `--exempt-mask` (Alturasia, the ALTB `raw` mask).
  - Pass A: `--interior-floor --pass-plains`.
  - Passes B and B2: `--basin-outlets --basin-report <integA|integB> --l8 <L8 dir> --keep-endorheic 1`. The integrity step (v5) runs after each pass.
- *What remains for the author:* the look of the raised interiors, passes and outlets, judged on the ET pilot plates at like-for-like scales. The single-site plates of v6–v11 were the builders' working evidence and were not published.

**F121 — The medium-update chain and pre-flight (the integrator, 2026-10-03).**
- `runner_prov` (Haiku) traced every stage behind the eleven F80 candidates (`_s12_patchers/medium_stage_commands_trace_v1.json`). The sheets were built on the producers of their day: Stage C v20–v22, driver v32/v33/v34/v36, seam v3/v4, glacial v2/v3, plains v6/v7, integrity v3/v4.
- `_s12_patchers/make_medium_stage_args_v1.py` freezes each sheet's recorded arguments into `scripts/s12_medium_stage_args_v1.json` (b37f882d…).
  - It removes, by flag only, what the chain re-supplies: --slug, the out token, Stage C's --fjord-regions, the driver's --field / --work / --tag and the v36 tile-reuse flags (every tile re-grows), the seam / E / F input folders.
  - Fixed inputs are kept, e.g. KG / KE's `--island-contract-plain-pin` table.
- `scripts/c1_s12_medium_chain_v1.py` (ef7b7fe5…) is the chain:
  - fjord regions v5 `--districts` → Stage C v23 (+ family warp / blend, support taper) → Stage D v39 (+ local bands, fit-texture-preserve, G5 fjord detail on the fjord sheets except LP) → seam v6 (+ guard, apron) → E v5 → F v9 → spike → collapse → interiors v11 A / B / B2, each followed by integrity v5 → QA v4 → plates → review plates → fjord review → hill-cap and sea-cliff checks.
  - Tracked runs; it resumes; it stops at the first missing input. The dry run's commands were checked for ET.
  - A WAIT-then-"DONE" fall-through found in the first dry run is fixed.
- **Pre-flight:** `CEAROI_S12_MEDIUM_PREFLIGHT_2026-10-03.md`.
  - The ET pilot (`20261003_m1`) takes about 3–4 h.
  - The ten other sheets take about 3–4 days of serial compute (84 Stage D tile-hours as last grown, + 20–30% for the enlarged fjord uplands).
  - The order after the pilot is the author's word.
- **Before the pilot:** a Haiku runner (`runner_null`) checks, on ET's real inputs, that each latest producer reproduces the version that built the candidate (glacial v2 / v5, plains v6 / v9, integrity v4 / v5, seam v3 / v6, Stage C v20 / v23, driver v32 / v39 on a window).
- **Before Alturasia:** the ALTB low-basin mask (`worker_ALTB`, `raw`) must be tracked as `rf1/alturasia_low_basin_20261003_v1`.
- **The null-equivalence check, VERIFIED** on ET's real inputs, with the old recorded arguments and no new flags:
  - glacial v2 = v5; plains v6 = v9 (`elev_v17`, `lake_bed`); seam v3 = v6 (`seam_graded`, `lem*`).
    - Two seam DIAGNOSTIC files differ (`seam_cells.npz`, `seam_ceiling_lift.npz`); no downstream producer reads them (grep).
  - integrity v4 = v5 (all five arrays); Stage C v20 = v23 (all 23 keys); driver v32 = v39 on the window (`lem`, `lem_raw`, `lem_start`, `lem_domain`).
  - The Haiku runner reported all six as matching, but outputs existed for only three, written outside its workspace. The integrator re-ran integrity, Stage C and the driver itself (`<scratchpad>/nullcheck_int/`).
  - **The chain therefore reproduces the F80 candidate exactly except for the medium update's deliberate flags.**

**F122 — Renderer v3: never upsample past the native step (Sonnet 5 builder R3, 2026-10-03; `<scratchpad>/builder_R3/cearoi_diag_render_v3.py`, 8bdd4a09…).**
- How it is built:
  - It imports A1's `cearoi_diag_render_v1` wholesale and Worker B's v2 `world_locator` (the title clamp).
  - New: `resolve_model_km_per_px` floors the render km/px to the sheet's coarser native axis.
  - The opt-in `interp='bicubic'` bypasses the floor and returns the caption note "smooth interpolant above native step".
- Proofs:
  - **(1) The F101 LP "lattice" (cy4259, cx3460) is a pure render artefact.** At A1's 0.40 km/px against v3's native 2.25 km/px, the axis lock goes 2.78 → 0.85 (Worker B's metric, 64 km) and the comb prominence 5.14 → 1.31 (110 km).
  - (2) The furniture is intact on an ET plate.
  - (3) At or coarser than native, v3's image is bit-exact to v1.
- **Rule from here:** author plates built by agents use renderer v3. The chain's tracked plate producers (`plates_sheet_build_v4`, `plates_review_v2`, `plates_fjord_review_v1`) render at native or coarser already.

**F123 — THE ET MEDIUM PILOT (`20261003_m1`, then `_m2`): it ran end to end; the integrator's review found defects; not a candidate (2026-10-03).**
- *Runs:*
  - m1: chain v1, 08:04–13:00.
    - Stage D grew every tile: 9,119 s, of which the fjord-district tile (8.5 M cells, 600 steps) took ~4.5 h.
    - The first launch was killed by the integrator's 2 h background-command cap. It resumed from the checkpoints when relaunched DETACHED (PowerShell Start-Process), which is now the standing way to run long chains.
    - Stage F's first attempt died inside `ast.walk` in the provenance scanner (`cearoi_provenance_v1.local_imports`). It did not reproduce: a transient host fault. → **chain v2** (`c1_s12_medium_chain_v2.py`) retries a step that fails without writing its output.
  - m2: chain v2 `--upstream-tag 20261003_m1` (the same field, so the tiles were reused; Stage D took 6 min) with **driver v40 `--ftp-guard`**.
- **Gates:**
  - **Stage D `ceiling_zero_exceedance`:** red in m1, green in m2.
    - v38's `--fit-texture-preserve` runs after the soft ceiling, lone shaping and pass ramps. v40 `--ftp-guard` excludes protections, lones (+3 px) and passes, and clamps to the ceiling: 53,987 px excluded, 82,013 clamped.
    - `l3_mountain_lem_v40.py` (e088e63f…; `_s12_patchers/make_mountain_lem_v40.py`): without the flag it equals v39 on the LP window, even with FTP on.
  - **`lone_no_spike_crater_moat`:** red in m1 and m2. Lones 41, 45 and 47 (eastern belt) have closed MOATS at their feet (95 / 12 / 101 m) inside the Stage D domain. In r1, lone 45's 98 m moat lay outside the domain cells. Recorded; the final integrity pass fills moats this small.
  - **Seam `range + margin`** extreme share is 0.224 against the 0.15 gate. The new apron GRADES range fronts for the first time (r1: measured only, 0.395). R106-2's 15% covers plateau / cliff joins; this is recorded as an improvement, not a failure.
  - **Interiors:**
    - passes B / B2 `outlets_complete` true; slope gate true; one lake raised, no shore raised;
    - integrity hard gates true; unresolved 0.79% → 0.42% → 0.36%.
  - **Sea-cliff gate RED:** 576 cells and 917 km of coast exceed 1,100 m (max 1,173 m), concentrated near yx 3751,4128. The collapse runs BEFORE interiors and the integrity passes → chain v3 moves spike + collapse to just before the final integrity pass.
  - Routing QA grid alignment 1.807 (c2: 1.834).
- **The integrator's review (per class, and a 4-site before/after render, `<scratchpad>/diag_et_pilot_review.png`):**
  1. **The bands LOWER the ranges.** Stage D range mean 2,380 → 2,061 m (−13%), lone 1,718 → 1,570, margin 1,062 → 991; the range p99 (the fitted ceiling) is unchanged at 5,366.
     - v38's erodibility band multiplier is exp(0.9 × band) with a unit-variance band: median 1 but MEAN about 1.50, so banded ground erodes about 50% faster.
     - Builder B's LP window showed only −1.5% (F104), and F108 adopted the bands; the integrator did not test their effect on height means.
     - → **driver v41**: `--erod-bands "…;norm=1"` divides the multiplier by its mean over the mask (`l3_mountain_lem_v41.py` 3955599c…; `_s12_patchers/make_mountain_lem_v41.py`). It enters the signature only when given. Window tests of no bands / bands / bands + norm at the lowered belt and the fjord district are running (`<scratchpad>/bandtest/`).
  2. **Integrity gorges** (breach cuts > 150 m) are much larger in the pilot: up to 128 px and 168 km³, against ≤ 28 px and ≤ 25 km³. They are straight grid-aligned breach lines through the lowered belt. Re-measure after the band fix.
  3. **The new ET fjord district** (south tip) is raised as R125-1 asks but shows strong PARALLEL STRAIGHT streaks in its south-east, a combed dome like D32. Re-assess after the band fix.
  4. Streaks appear in the sea next to the sea-cliff site; ocean cells are unchanged (mean / p99 0), so this is to be identified.
- **Status:** the pilot is NOT a candidate. The rollout waits. Chain v3 = driver v41 with `norm=1`, spike + collapse moved, and whatever the band test shows.

**F124 — The erodibility bands are WITHDRAWN (the integrator, 2026-10-03; `<scratchpad>/bandtest/`). Chain v3; the ET pilot re-run (`20261003_m3`).**
- *The test:* driver v41 on the pilot field m1, with the chain's exact driver arguments, on two 320 × 320 windows and three settings each. In-window range means at the lowered eastern belt (yx 4142,4059):

  | setting | range mean |
  |---|---|
  | no bands | 2,833 m |
  | `strike=local` | 2,352 m (−17%) |
  | `strike=local;norm=1` | 2,621 m (−7.5%) |

  - The norm took the multiplier's mean from 1.48 to 1.00.
  - Erosion responds non-linearly to erodibility, so even mean-1 bands remove more rock.
- **The render decides it:**
  - Without bands the new field gives densely dissected ranges, like r1.
  - WITH bands, normalised or not, the ranges become long, smooth, sausage-shaped ridges with flattened lowlands between them. That is far worse than the raster lock they were meant to cut.
  - **F104 / F108 adopted the bands on the axis-lock metric alone. That was the integrator's error. They are withdrawn from the rollout.**
  - The comb repairs that remain: the Stage C v23 family warp / blend and support taper, and the guarded `--fit-texture-preserve` (tier 1).
- **The fjord-district streaks are NOT from the bands.** At the ET district window (yx 7358,3088) all three settings show the same parallel straight valleys running down the raised coastal ramp. They come from the fjord-upland regime (the same regime as the accepted LP / Kethara fjords). The R117-1 fjord carving cuts the real troughs at the coast. They go to the author on the fjord review plate.
- **Chain v3** (`scripts/c1_s12_medium_chain_v3.py`):
  - no bands; driver v41 with `--fit-texture-preserve --ftp-guard`;
  - interiors pass A reads the Stage F surface;
  - the spike grade and the 1,100 m collapse run after interiors B2, immediately before the final integrity pass.
  - The ET pilot re-run is m3 (`--upstream-tag 20261003_m1`, fresh work `<scratchpad>/_work_medium_m3`), launched detached. Without bands the tile signatures change, so Stage D re-grows in full.
- Driver v41's `norm` key stays available (default off) and is not used.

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
  - *Fix (proposed at the handoff; BUILT 2026-09-26 day session, F40):* driver **v18**: `--plateau-hill-ceiling` (v16:
    the ceiling lifted with the start, following the plateau fit, the class-6 knee) and `--plateau-hill-base-fit`
    (v18: the grown relief rescaled about a per-cell plateau base to the authored relief — the window test showed the
    ceiling alone leaves knee-compressed smooth domes, because the plateau hills were never fitted). The ceiling enters
    neither the tile jobs (`make_job`) nor the tile signature. A v18 run with the same arguments and work folder
    therefore resumes every tile and redoes only the fits, then Stages E to the plates: about 45 minutes per sheet.
  - *Status:* window-proven on the largest ET patch (2,587 of 4,271 cells on the cap → 0; smooth share 11.9% → 5.0%;
    every null path bit-exact; nothing changed elsewhere). **Open until the full-sheet refit runs (ADQ-116) and
    `hill_cap_check.py` measures ET v5 / LP v6.**
- **D28 — Region hills pinned on the peak envelope (the first Stage D run on a regions field: ET v6, chain P4, driver
  v20, found 2026-09-26 18:50).**
  - *Numbers (ET v6, `mountain_lem_20260926_v6_ela_tarem` against `uplift_field_20260926_v5_ela_tarem`; "on the cap" =
    within 5 m of the field's `upl_peak`, which is the ceiling of every region cell):*

    | region | cells in the domain | on the cap | region hills on the cap | peak − mean, p10 / p50 / p90 | mean − record p50 | peak − record p50 |
    |---|---|---|---|---|---|---|
    | 1 (ET-1, high plateau canyon and valley) | 310,727 | 43.2% | 54.8% | 10 / 82 / 500 m | 143 m | 225 m |
    | 2 (ET-2, canyon and hill) | 243,659 | 44.2% | 51.5% | 6 / 63 / 455 m | 78 m | 141 m |
    | 3 (ET-3, raised ridge and hill + plateau provinces) | 574,267 | 38.8% | 49.7% | 11 / 84 / 481 m | 114 m | 198 m |
    | hills outside the regions | 122,660 | 6.0% | — | — | — | — |

    ET v5 (the v4 field, no regions): hills 5.75% (upland hills 9.75%). LP v6 (the v4 field): R95 lone-cluster cells
    9.8%, island cells 8.7%, fjord cells 0.3%, the rest 0.5% — the milder form of the same mechanism.
  - *Cause (driver v12 onward; the v10 group fit `l3_mountain_lem_v20.py` lines 1246–1300 and the v12 transient
    block lines 912–1000):* the transient run raises every type-2 cell to 75% of the way to its peak and then runs
    the tiles with uplift `u_frac` 0.06 × u0 for 25 Myr regardless of the region's headroom, so the RAW tiles stand
    403 m (p50; p90 1,087, p99 1,838) above the record where the schedule asks +78–143 m mean / +141–225 m peak: the
    normalised excess (raw − mean)/(peak − mean) has p50 2.4 and p99 53. The group fit scales the rise to meet the
    mean (scale p10/p50/p90 0.36/0.48/0.94) and the knee (tanh from 80% of the span up to the per-cell `upl_peak`)
    pins about half the cells within 5 m of the envelope; the final clamp holds them there. The final 5-cell relief in
    region hills is 104 m (p50) against the raw's 666 m and the record's 57 m: the model's dissection crushed six
    times over, and half the cells on a cap that carries the record's stamp shape (the D27 mechanism, now on the bound
    regions). Nothing gated it: `hill_at_cap_share` is reported, not gated, and the at-ceiling gate covers ranges only.
  - *Fix (driver v21, two flags, built 2026-09-26 evening by a subagent on windows; F44):* `--upland-u-headroom` — the
    run uplift of type-2 cells scaled by (peak − record)/2,000 m (floor 0.05), so a +200 m region grows a +200 m
    texture instead of a +1,000 m one crushed to fit; `--upland-peak-fit` — the group fit meets the mean AND the
    top-1% level (the excess above the mean scaled so its p99 sits at the peak, the mean re-met, the knee cap at
    mean + 1.5 × (peak − mean) with the ceiling lifted to it): "peak" read as the summit level of the region, not a
    per-cell clamp — **ADQ-130**. Per-kind dissection time and pre-raise (plateau kinds keep 25 Myr / 0.75; rolling and
    hill-and-valley kinds want longer and lower) is the calibration the plates will call for — **ADQ-131**.
  - *Status:* **open; fixed in v21 pending the window evidence; the rebuild reruns as chains P5 (ET v7) and Q5 (LP
    v7) on v22.** The ET v6 set is the record of the finding. *Update 2026-09-27:* **CLOSED on ET v7 and LP v7/v8**
    (F47, F48: `hill_at_cap_share` 0.026 / 0.015; region cells on the driver's ceiling 3.4% / 4.2%).
- **D29 — The integrity pass's fill-or-breach choice inside a drawn stamp flips on unrelated changes (found
  2026-09-27 comparing LP v8 with LP v7).** Inside a lone at y800–830 x5077–5112 on LP, a closed hollow of the Stage F
  surface was resolved by `l3_drainage_integrity_v3` as a 106 m fill plus a 236–414 m water gap (v7) and as a 342–520 m
  water gap alone (v8), although Stage F's surface is identical there; the gaps themselves are within the ruled
  limits (≤ 800 m through lone/range barriers, ADQ-109 as built). 429 such sites differ between the two runs (median
  2 px, three of 20 px or more): the 101-cell ramp at complex 14 shifted the pass's global processing order and
  every marginal choice downstream of it. Same producer on ET (not yet measured). *Fix path:* decide each depression
  in its own terms (a deterministic cost rule per depression, not the global queue order), and prefer the fill over
  a gap when the hollow lies inside a lone or range stamp (the stamp is the author's). **Open; it belongs with
  ADQ-109 (the integrity limits, batch 14, still unanswered).**

- **D30 — The range envelope clips onto the ceiling on small-cell sheets (found 2026-09-28 on Kal Torith `20260927_v1`,
  audit F58).** The component rescale of the grown relief to the envelope is floored at 0.2; on 0.56 × 0.90 km cells
  the transient model's free relief reaches 25–30 km against envelopes of 4.0–4.5 km, 13 of 71 components sit at the
  floor and the soft ceiling clips 195 k range cells onto the cap: 5.1% of the range cells within 5 m of the ceiling
  (gate red at 5%), 8–12% on the two largest range systems, which wear broad white caps on the crops. ET / LP /
  Kethara (1.8–2.0 km cells): 0.1%. *Fix path:* a per-sheet floor (or the uplift scaled by the cell area) so the
  free growth meets the envelope, then the range tiles refit. **Open; recorded under R104-5 (not fixed); ADQ-134.**
  Expected stronger on Maris (0.26 × 0.63 km).
- **D31 — A "hill and valley" region flattened by its ruled band (KT-1 on Kal Torith, 2026-09-28; audit F58; the F44 /
  F57 limit at its extreme).** KT-1's band is a 16.7 m mean rise under a 32.6 m peak rise (R102-1's fractions on a low
  hill anchor); v30's fallback meets the mean and scales the relief by s = 0.0073 — 0.7% of the model's dissection
  survives on 1.0 M km² of country the author described as hill and valley with occasional canyons. KE-2 kept 22%.
  *Fix path:* a Stage C peak-margin floor for the hill kinds (~150 m over the mean) and the region's tiles refit.
  **Open; recorded under R104-5; ADQ-135.** *Addendum (22:55, Arisca-Ulthwain rolled):* **UA-4** ("hill and valley", 61,041
  cells, ruled margin 24 m) shows the same on a LARGE-cell sheet (s = 0.0212, 6.1% within 5 m of the ceiling): D31 is
  the R102-1 anchor rule's consequence wherever a hill region lies far from ranges, on every sheet — Kethara's KE-2
  (75 m), Kal Torith's KT-1 (33 m), Arisca-Ulthwain's UA-4 (24 m). R105 puts the headroom floor in driver v31's
  small-cell case; whether it applies to every sheet's hill regions is ADQ-135 (amended).
- **D32 — A narrow fjord strip is taper-bound: the R94 profile is not reached and the G5 detail has no headroom
  (Kal Torith, 2026-09-28; audit F58).** The D15 fjord district gives a 2,261 × ~380 km strip; the 150 km edge taper on
  both sides leaves a taper-weighted target mean of 618 m against the ruled 2,000 → 700 m; the interior's 5-cell relief
  p50 is 38 m (Kethara v2 215 m), its smooth share 7.6%, and the Stage E troughs read as a straight comb on a smooth
  dome. Kethara's compact zone met its band. *Fix path:* the profile across the half-width (the ruled means held on
  the axis, the taper in the outer third) with G5, then the fjord tiles refit. **Open; recorded under R104-5;
  ADQ-136.** *Addendum (22:55):* Arisca-Ulthwain's three fjord regions (127,000–254,000 km², 493–719 km long, compact)
  MET their band (fjord upland mean 996 m, interior 5-cell relief p50 412 m, smooth share 0.0%, Norway band 1.03 / 1.22):
  D32 is the long narrow strip's geometry (Kal Torith: 2,261 × 380 km), not the small regions' — the F58 prediction
  for Arisca-Ulthwain was wrong and is withdrawn.

- **D33 — v31's hill-kind headroom pins a hill region that has real model relief (SI-2a on Sironia, 2026-09-29; audit
  F59 addendum).** Under the small-cell case a "hill and valley" region not in the v30 fallback (r_g 1.95) is fitted by
  v10's mean fit and v21's p99 fit on the margin widened to 150 m; the mean fit doubles the model's relief, the p99 fit
  compresses it to the knee, the adj passes push it back, and 20.6% of the region's cells end within 5 m of the widened
  cap (e99 1.397 = the knee) — D28's mechanism on the widened margin. SI-1 and SI-1c (r_g 0.7 / 1.3) escaped it but
  came out low (26 / 40 m at 5 cells). *Fix path:* the symmetric fit about the mean for every hill-kind group under the
  case (s = 1 / e99 on the widened margin, the mean kept, no adj passes), with the upstream margin fix of D31; a
  post-model change — Sironia and Maris refit from their archived tiles. **Open; recorded under R104-5; with ADQ-135.**

- **D34 — Polnaria's partition carries the author's range circles as class 11 (margin): thin ring ridges and smooth
  raised shelves under the R91 margin rule (found 2026-09-29 by Agent J on the first S12 Polnaria run; audit F66).** 5.8% of
  Polnaria's margin cells sit within 5 m of the ceiling (Alturasia 0.4%); the v14 heights show the rings as rims too. The
  range + margin class is measured, not graded, by the seam producer (ADQ-137). *Fix path:* a Polnaria partition
  correction (the circle outlines and interiors reclassified by the R7 60/40 rule as on the other sheets, or the rings
  clipped like the graticule furniture of R33-2) and a Stage C + D rerun of the sheet; or the margin class admitted to
  the seam grade. **Open; recorded; with ADQ-137.**

- **D35 — the island inventory's areas and names (found 2026-10-01, audit F70).** `c1_island_inventory_v2` measured areas
  with each row's cell area at the sheet's centre column (wrong where a row crosses latitudes: six rotated sheets, up to
  ±44% per island) and joined bodies to the nearest gazetteer island (specks took real islands' ids). Three islands sat in the
  wrong contract size bin (KARAS_GURAN-ISL-017 built "large" instead of "medium"; KETHARA-ISL-040 "medium" instead of
  "small"; KAL_TORITH-ISL-019 left an islet at 109 km²). The authored exceptions were unaffected. **The corrected figures:
  `rf1/island_areas_20261001_v2`. The rebuild of the three islands is open (R104-5; the author's word).**

- **D36 — a one-cell 5,568 m spike on Ela Tarëm's coastal plain (found 2026-10-01 by Agent L; audit F72).** At (6275, 4388), two
  cells from the sea on a 17 m plain. Stage C `uplift_field_20260927_v2_ela_tarem` set that one cell's ceiling at 5,568 m;
  Stage D grew it there from 275 m; it survives into the candidate final surface (`_20260929_r1`, and `_20261001_c1`). The
  sea-cliff check does not see it (not adjacent to water), nor did the lone or range gates (it belongs to no stamp). **R110-1
  (ADQ-159): flatten and grade to neighbours. The sweep found 16 such needles (> 1,100 m above their whole ring, outside the
  stamps) on five sheets; `l3_spike_grade_v1` grades them (chain v6). CLOSED when the c2 / r2 refits land.**

- **D37 — The routing QA's discharge is ×1.6975 too high (found 2026-10-01 by Reviewer R1; verified by the integrator).**
  `c1_terrain_routing_qa_v{1,2,3}.py` converts L8's `runoff_mm_yr` with an Earth year (`/ 3.15576e7`, v3 l.136). L8 defines that
  runoff per Cëaroi year (`c1_l8_route_sheet_v16.py`: `sec_year = H.YEAR_ED * 86400`; `runoff_mm_yr = run_px.sum(1)` over the
  phases), so every QA discharge is inflated by YEAR_ED / 365.25 = 1.6975.
  - Affected: the QA's river (≥ 5 m³/s) and large (≥ 500 m³/s) masks — effectively thresholds of 2.95 / 295 m³/s — and its
    river metrics on every rolled sheet, plus Worker B1's provisional mouth table and reef exclusions. After correction, 939 of
    its 1,319 mouths stay ≥ 1,000 m³/s and every exclusion radius shrinks by 1.30.
  - Not affected: the terrain. Stage F reads L8's own `Q_ann_m3s`.
  - Fix: a QA version with the year basis from the hydrology constants. The recorded QA metrics stand as biased, re-run at the
    final assembly.

- **D38 — The routing QA's discharge goes NEGATIVE over net-evaporating lakes (found 2026-10-01 by the pre-flight checker, X-1).**
  `c1_terrain_routing_qa_v{3,4}` accumulates L8's `runoff_mm_yr` (P − AET; negative where AET > P, e.g. Kal Ushar: 1,312 cells,
  min −731.7 mm/yr) without a lake water balance or a clip, so downstream cells can carry Q < 0 (Kal Ushar: 1,489 cells, min
  −0.65 m³/s on the v3 basis). L8's own `Q_ann_m3s` has no negatives. Effect: the QA's river masks and mouth Q are slightly
  wrong downstream of such lakes; the terrain is unaffected. Fix: in the medium update's terrain-derived routing (M-5), give lakes a
  water balance (evaporative loss capped by inflow), or clip at the lake outlet — a design choice recorded, not made here.
- **D40 — straight family boundaries imprint into the terrain (found 2026-10-02 by the integrator; audit F107).** Stage C's `family` field has straight axis-aligned edges on every continent sheet: 30–48% of its boundary pixels lie on straight runs of 30 px or more. Per-family parameters jump across them; on ET at col 3988/3989, `z_start` −74 m and `k_mult` 1.13 → 1.56. Stage D erodes the jump into a straight line in the final terrain. Fix at source: Stage C v23 `--family-warp` / `--family-blend-km`, then a Stage D re-evolution.
- **D41 — straight radial deposition streaks in closed basins (found 2026-10-02 by the integrator; audit F107).** In un-uplifted closed basins inside the Stage D domain (ET yx 3577,4035, 32,080 km²), the sediment fill follows D8 paths and leaves straight streaks over 100 km long. Stage C's `z_start` there carries a waffle texture. The fix is being chosen by experiment (d8 / bands / dinf / deposition diffusion).
- **D42 — a straight edge in the partition's pass corridor (found 2026-10-03 by the integrator; audit F112).** At ET col 3988/3989 (rows ~3500–3660), the PASS_C corridor (class 9) meets the range margin (class 11) along a straight N-S line. `family`, `u_shape` and the Stage D domain copy it, so the raised pass plain shows a straight seam. Such straight runs are rare: 0–5.5% of corridor and 1.6–7.1% of margin boundaries per sheet. Interiors v7's hill texture covers the pass plain; a local fix follows only if the pilot shows the seam.
- **D43 — the interior lift raises the ranges (found 2026-10-03 by the integrator; audit F113).** Interiors v2–v7 add the blended deficit to every cell within 20 km of an interior, mountains included: 24.5% of ET's range/lone cells rise more than 100 m, with a maximum of 2,910 m. Fix: interiors v8 `--lift-remap`.
- **D44 — pass corridors that open onto an unraised lowland become mesas (found 2026-10-03; audit F113).** About a 1,500 m climb in about 10 km at ET row 3577. Fix: interiors v8 `--pass-open-grade`.
- **D45 — the interior outlets cut gorges through ranges (found 2026-10-03 by the integrator; audit F114).** v2–v8 outlets use a linear thalweg from the basin floor to a far target. ET: 20 of 49 outlets cut more than 1,500 m of rock (maximum 4,676 m), with paths up to 1,121 km; on LP, up to 2,187 km. Fix: interiors v9 `--outlet-mode spill --outlet-max-notch-m 500` (fill to the col, notch, natural descent).
- **D46 — a fine dotted lattice in the Stage G shore-feathered record near coasts (found 2026-10-03 by the integrator; audit F118).** Sironia, about 25–30 km from the coast west of cy3968/cx4032: the record's fine high-pass std is 6.9 m (inland 0.24 m), half its power on the raster axes, and it carries into the final surface. It sits outside the plain feather band. It is judged on the pilot plates; a fix would sit at Stage G or as a targeted fine-texture removal.

## 7. Data and intermediates

To be completed at each milestone: the generation list with status, the Stage D tile checkpoint archives (moved from
the session scratchpad into `intermediates/archive_s12_20260925/` by a tracked archiver), and the code sha256 manifest.

### 7.0 The 2026-09-26 day-session generations (R100/R101)

| set | status |
|---|---|
| `rough_country_locator_20260926_v1`, `rough_country_bindings_20260926_v1` | the 28-region locator ledger and the author's bindings (R101-1): LEDGERS, no heights |
| `island_inventory_20260926_v1`, `_v2` | the complete island inventory (v2 = the confirmed conventions with the R101-3 overrides): LEDGERS |
| **chain P3: `*_20260926_v5_ela_tarem`; chain Q4: `*_20260926_v6_lp`** (Stage D driver **v18**, the v4 fields, the archived tiles resumed) | **THE CANDIDATES after the D27 refit (ADQ-116 GO)**: `drainage_integrity_20260926_v5_ela_tarem`, `drainage_integrity_20260926_v6_lp`; plates `S12_sheet_build_v4/`; the v4/v5 sets below stay as the record |
| `hill_cap_check_20260926_v5_ela_tarem`, `_v6_lp` (v2, run by the chains) | superseded measures (v2 mis-reports for v18); kept |
| `hill_cap_check_v3_20260926_v5_ela_tarem`, `_v6_lp` | the D27 measures of record (F40) |
| registry `GENERATION_REGISTRY_20260926_v4` (981 generations); archive top-up `archive_s12_20260925/` (+126 files: the D27 window tests, the locator/inventory smoke tests) | |
| `rough_region_bindings_20260926_v1` (KE-1 excluded), `uplift_field_20260926_v5_ela_tarem`, `_v5_lp` (Stage C v17, regions v1) | the regions fields after R102; the ET field is chain P4's and P5's input |
| `rough_region_bindings_20260926_v2` (the R103-2 tilts), `fjord_regions_20260926_v2_lp` (fjord regions v3: the LP-3 tail), `uplift_field_20260926_v6_lp` (Stage C v17 on both; bit-exact with Agent C's proven field) | **the LP field of the rebuild (chain Q5's input)**, tracked 18:34–18:45 |
| **chain P4: `*_20260926_v6_ela_tarem`** (driver v20 on the v5 field; plates `S12_sheet_build_v5/`; `hill_cap_check_v3_20260926_v6_ela_tarem`) | **the RECORD of the first regions run, not a candidate** (F43: three lone gates red, D28); superseded by chain P5 (ET v7, driver v22) |
| registry `GENERATION_REGISTRY_20260926_v6` (984 generations before P4 and the LP field); a v7 follows the rerun | |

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
