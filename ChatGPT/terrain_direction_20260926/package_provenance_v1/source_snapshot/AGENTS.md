# Cëaroi project instructions

**START HERE, in order:**
S12-9. **`CEAROI_S12_HANDOFF_2026-09-26.md` — THE CURRENT HANDOFF (end of the 2026-09-26 night session).**
   - It holds the reading order, the exact state (the candidates ET v4 and LP v5, the producers, chains and superseded
     sets), the candidates' numbers, the findings and the open defects, with a proposed fix and cost for each.
   - It gives the order of work: the author's review and batch 14, then **D27**, then the ADQ-dependent fixes, then the
     nine-sheet rollout, then H and I.
   - It covers how to rerun, including resuming Stage D from the ARCHIVED tiles (never point `--work` at the archive),
     and the preservation inventory with its known gaps.
   - The handoff checks:
     - **New defect D27:** plateau hills held on the R19 cap as smooth, uncarved ground (ET 8.3%, LP 6.7% of hill
       cells). The ceiling lift misses them. The fix is driver v16; the tiles resume.
     - **Audit F30 corrected:** R07 tests C and D were measured (0.515, 0.407).
     - **ADQ-104:** the LP v5 fjord band against Norway.
     - **Archive catalogue v2:** all 162 folders described.
     - **Erratum E004:** four chain-log sidecars were misattributed.
     - **Registry refreshed to `GENERATION_REGISTRY_20260926_v2`.**
S12-8. **The candidates after the critical review (2026-09-26): ET v4 (chain P2), LP v5 (chain Q3) — THE CURRENT CANDIDATES.**
   The author asked for a critical comparison with the references before showing the build; the review of chain N4
   (ET v2) found six problems, all fixed at source, and the review of ET v3 one more: audit §4 **F30–F39**, §6 **D18–D26**; dossier
   (`CEAROI_S12_STAGES_G_A_B_DOSSIER_2026-09-24.md`) **§13**. Producers:
   - Stage C `l3_uplift_field_v13` (canyon courses/outline/caprock, islands with highland centres, `--lc-sigma-km`,
     `--lc-k`), **v14** (the 2,000 m cap on islands without drawn mountains; bit-identical to v13 on ET) and **v15**
     (`--canyon-apron`: the canyon plateaus rise from a regional apron; `--hole-max-margin-km2`, left at its default);
   - driver `l3_mountain_lem_v13` (soft ceiling, the canyons' inner gorge, `--family-rough-v 2`) and **v14** (the one-summit
     rule for plateau lones; LP only, re-fitted from chain Q2's tiles; a v15 was generated and window-tested but is NOT used);
   - Stage F `l3_plains_stage_v6` (the antecedent spread bounded; the land floor after the super rivers).
   Chains `c1_s12_chain_p2_v1.sh` (ET → `*_20260926_v4_ela_tarem`) and `c1_s12_chain_q3_v1.sh` (LP →
   `*_20260926_v5_lp`, on chain Q2's field `uplift_field_20260926_v4_lp` and tiles); plates
   `Review/overlays and ai output/S12_sheet_build_v3/`. **The heights v17 candidates are
   `drainage_integrity_20260926_v4_ela_tarem/…_elev_integrity.npy` and `drainage_integrity_20260926_v5_lp/…`.**
   Superseded: every `*_20260926_v1_*` and `*_v2_*` generation, ET `*_20260926_v3_ela_tarem` (chain P, the set the
   second review measured), LP `*_20260926_v4_lp` beyond its field (chain Q2: two twin-topped plateau lones, F39) and
   `uplift_field_20260926_v3_lp` (chain Q, stopped).
   New measure: the texture-coherence probe (`_s12_patchers/scratch_2026-09-26/texture_coherence_probe.py`).
   Registry `GENERATION_REGISTRY_20260926_v1`; the session scratchpad (tests + all tile checkpoints) is archived in
   `intermediates/archive_s12_20260925/` (MANIFEST.json, CATALOGUE.json).
   Batch 14 now runs ADQ-102…113 (ADQ-106 updated; ADQ-110 lone-cluster uplands, ADQ-111 island heights, ADQ-112
   passes as saddles, ADQ-113 a lone lower than its upland — LP lone 148, the one red Stage D gate — added).
S12-7. **The R93–R99 candidates (chain N, 2026-09-26) and the author's decision batch 14 (ADQ-102…109).**
   *(Superseded by S12-8: the chain N generations are the record of the first build.)*
   Read `CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md` first: §4 fix log F15–F25, §6 named defects D1–D15.

   Pipeline (all tracked, `c1_s12_chain_n_v1.sh`; the review set is `c1_s12_chain_n2_v1.sh`):
   1. `c1_fjord_regions_v1` (LP).
   2. Stage C `l3_uplift_field_v11`: uplands, pass cols, authored islands kept, R99 canyon plateaus.
   3. Driver `l3_mountain_lem_v12`: the TRANSIENT "raise, then carve" uplands; fjord T 35 Myr calibrated against
      Norway ETOPO; plateau stamps; parallel fine tiles.
   4. Stage E `l3_glacial_v2`, with the fjord trough set on LP.
   5. Stage F `l3_plains_stage_v4`: warped variety, the antecedent carve, the super river traced on the surface,
      cliffs by physical length.
   6. `l3_drainage_integrity_v2`: the hybrid breach-fill; Riftlands and endorheic basins sanctioned.
   7. `c1_terrain_routing_qa_v2`.
   8. `plates_sheet_build_v3` (final surface).

   Generations `*_20260926_v1_{lp,ela_tarem}`:
   - **The heights v17 candidate is `drainage_integrity_20260926_v1_<slug>/<slug>_elev_integrity.npy`.** The Stage F
     output in `heights_v17_20260926_v1_<slug>` comes before the integrity pass. *(Correction 2026-09-26: only the ET v1
     was made. Chain N's LP Stage D was killed in the double launch, so LP v1 has its field and fjord regions only.)*
   - The Earth baselines are frozen in `c1_alignment_baseline_v1` (grid alignment, drainage density) and in the
     audit's D1 (the fjord band).
   - The scratch prototypes are archived to `intermediates/archive_s12_20260925/` (MANIFEST.json, CATALOGUE.json).
   - Batch 14 (`AUTHOR_DECISION_QUEUE.md`): pass cols (ADQ-102); R94 before or after the carve (103); fjord dissection
     time (104); Riftlands sub-basins (105); canyon sites (106); super rivers (107); authored islands (108); integrity
     limits (109).
S12-6. **R93–R99 and the author's 14-point FIDELITY SPECIFICATION (2026-09-25).** The spec is recorded verbatim in
   `CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md` §0; it sets what "complete" means.

   Rulings:
   - `AUTHOR_RULINGS_2026-09-25_R93.md`:
     - ADQ-99: fix round (channel spacing ≥ 10 km², fjord calibration, pre-relief floor in mountain districts, rounded
       gap fill);
     - ADQ-100: trough basins stay infilled until climate pass 3 and glaciation;
     - ADQ-101: confirmed;
     - maximum detail, keeping the heights and the illiriac sharp relief (no diffusion increase);
     - preserve everything, with an audit trail.
   - `AUTHOR_RULINGS_2026-09-25_R94.md`: fjord coasts become a raised upland (mean 2,000 / heights 2,500 m at the
     centre, 1,500 / 2,000 m a third of the way out, 700 / 1,000 m at the ends), carved to the Scandinavia references.
   - `AUTHOR_RULINGS_2026-09-25_R95_R97.md` (it carries **R95–R99**):
     - R94 extended to every fjord coast: Kethara, parts of Sironia, Kal Torith, Maris, the south of Arisca-Ulthwain.
       Sironia's and any extra Maris extents await confirmation on a regions plate.
     - R95: lone-cluster uplands.
     - R96: cliff shares — islands 20%, Karas Guran and Kethara 10%, Kal Ushar 15%, others R23-3.
     - R97: super rivers — Ela Tarëm ≥ 1, Karas Guran ≥ 2, LP ≥ 1.
     - R98: variety on islands and plains.
     - R99: two seeded canyon systems in Ela Tarëm's northern plains.

   Build state:
   - **The code in development:** Stage C v9 (uplands), driver v10 (upland fit, chunked checkpoints), Stage E v2
     (fjord trough set), Stage F v3 (variety, canyons, super rivers, cliffs), `c1_fjord_regions_v1`,
     `plates_review_v1`.
   - **The candidates in S12-5 (`heights_v17_20260925_v2_lp`, `_v3_ela_tarem`) are SUPERSEDED BY THE FIX ROUND.**
     No R93+ candidate exists yet; the current state is in the audit document.
S12-5. **R88–R92** (`AUTHOR_RULINGS_2026-09-24_R88.md`, `_R89.md`, `AUTHOR_RULINGS_2026-09-25_R90.md`, `_R91.md`, `_R92.md`):
   - the mountain types re-ruled per range (`range_types_ruled_20260925_v4`; atlas `CEAROI_S12_RANGE_ATLAS_2026-09-24.md`);
   - ranges promoted on ET, PO and KU (partition v17e, ranges v4);
   - carving varies by type (Stage C v5; the ADQ-96 calibration passes all three windows);
   - R91: the circle margins are foothills/hinterland (Stage C v6);
   - **R92: the FULL-SHEET build.** The pipeline: Stage C v7 → driver v8 (group tiles, plains held, isotropic tiles) →
     E v1 glacial → F v1 (plains, fans, floors, meanders, deltas, lake beds; cliffs held).
   - **Candidates:** `heights_v17_20260925_v2_lp` and `heights_v17_20260925_v3_ela_tarem`. All gates are green; the
     three calibrated windows pass. Plates `plates_v17_*`, `Review/overlays and ai output/S12_sheet_build/`.
   - **Chains:** `c1_s12_chain_l2_v1.sh` and `_l3_`. Chain L's LP v1 set is superseded.
   - **ADQ-99/100/101 (batch 13) await the author;** the dossier §12 lists the known artifacts.
   - Registry `GENERATION_REGISTRY_20260925_v1`.
S12-4. **R87** (`AUTHOR_RULINGS_2026-09-24_R87.md`): ADQ-86 = 8% lake lobe pass on every lake sheet -> **partition v17c**
   (`partition_20260924_v17c_<slug>`; Polnaria/Sironia = v17b); ADQ-87 = GO, the Stage D sweep (D x acc_crit, 36 window runs).
   ADQ-88 (himalayan front side) still open.
S12-3. **R86** (`AUTHOR_RULINGS_2026-09-24_R86.md`: ADQ-84 2× feather; ADQ-85 lakes-only lobe pass with plates).
   **Partition v17 = `partition_20260924_v17b_<slug>` on ALL ELEVEN SHEETS, all green** (producer v4 with the
   perched-lake hold; the v3 set is the superseded record). Lobe candidates `lake_lobe_20260924_lp_f{04,08,12}` +
   plate `S12_lake_lobe/DECISION_lp_lake_lobe_v1.png`. Stage C (`l3_uplift_field_v1`, derivation 46) and the Stage D
   driver (`l3_mountain_lem_v1`) are built and scratch-validated. **ADQ-86/87/88 await the author** (dossier §6–7).
   Registry `GENERATION_REGISTRY_20260924_v5`.
S12-2. **`CEAROI_S12_STAGES_G_A_B_DOSSIER_2026-09-24.md`** — S12 work: Stage G LP pilot (feather v3 candidates
   `shore_feather_20260924_lp_v3_a{050,100,200,400}`, all green; decision plate
   `Review/overlays and ai output/S12_shore_feather/DECISION_lp_shore_feather_amplitude_v3.png`), Stage A anchors
   (`rf1/dem_anchors_20260924_v1`, ETOPO windows `etopo2022_windows_20260924_v1`; LP ranges measured 3.5-9x short
   of Earth dissection), Stage B engine v5 (fixtures + full-LP null bit-exact). **ADQ-84/85 await the author**
   (batch 6). Derivation 47. Registry `GENERATION_REGISTRY_20260924_v4`.
S12-1. **`AUTHOR_RULINGS_2026-09-24_R85.md`** — S12 start: batch 5 (ADQ-75/77/78/80/81/82/83) and batch 4's plains
   items (ADQ-55 plains B = 3, ADQ-70…73) ALL resolved as recommended; proceed with Stage G pilot (LP) then the
   architecture's order. ETOPO via OPeNDAP window subsets (no install). Chain: … R84 → R85.
S12-0. **`CEAROI_S12_HANDOFF_OPUS_2026-09-24.md`** — THE CURRENT HANDOFF (end of S11, for continuation at the Opus
   level): the reading order (master prompt → AGENTS → R84/R83/R82 → the architecture → the plan → the ADQ queue →
   the dossiers → the S11 handoff → the S10 records → the manifest → the audit → the style guide → the source list →
   memory), the exact state carried, the S12 order of work (Stage G shoreline pilot → A → B → C → D pilot → E → F →
   rollout → H → I → then pass 3, preserve, L9, maps, globe), the gates, the reflexes, the debt.
S11-0e. **`AUTHOR_RULINGS_2026-09-24_R84.md`** + **`CEAROI_S11_TERRAIN_DETAIL_ARCHITECTURE_2026-09-24.md`** — the fix
   ARCHITECTED at the Opus level (stages A–I: DEM anchors, engine v5 with uplift, the uplift-field builder by family,
   the mountain LEM driver, the glacial pass, the plains stage, **shoreline feathering of lakes AND coasts** with the
   drawn lake islands kept, the world-island sheets, assembly); gates; order of work; the balance-regime K finding.
S11-0d. **`CEAROI_S11_MOUNTAIN_FIDELITY_PLAN_2026-09-24.md`** — the author's 2026-09-24 direction: mountains are
   "blobs"; bring reference-grade fine detail at continent scale to EVERY sheet and world island before the topo is
   locked. Diagnosis measured (dome mechanism, 5–10× texture gap, lakes = soft-brush lobes, world islands undrawn),
   the method fork (uplift-to-envelope landscape evolution, hybrid recommended) with a proof plate, the per-sheet
   plan and cost, references requested, **ADQ-75…83 awaiting the author** (batch 5; supersedes batch 4's mountain items).
S11-0c. **`CEAROI_S11_CARVE_PILOT_DOSSIER_2026-09-24.md`** — the carve PILOT (six windows, three amplitude candidates,
   the plains lever, the Riftlands floor), gates, the per-district target table (`district_targets_20260924_v2`), and
   **ADQ-55 + ADQ-70…74 awaiting the author** (`AUTHOR_DECISION_QUEUE.md`, batch 4). Sheet rollout follows the pick.
S11-0b. **`AUTHOR_RULINGS_2026-09-24_R83.md`** — order amended: the wind repair is DONE (winds v10 candidate,
   `CEAROI_S11_WIND_REPAIR_DOSSIER_2026-09-24.md`); **the detailed topography update (the carve) comes NEXT**, on the
   pass-2 state; ADQ-67…69 and the pass-3 chain (with the L8 repairs) are deferred until the carve is signed off.
S11-0a. **`AUTHOR_RULINGS_2026-09-24_R82.md`** — the S11 carve batch RULED (ADQ-60…66): the carve is PHYSICAL for
   L3 + L8 (climate not re-run for it); per-district detail targets; plains pre-relief; lake beds a separate render
   field; deltas + fans; **REPAIR THE WIND MODEL FIRST (audit G01–G04 + the author's interaction list), then carve**;
   style contract confirmed, globe base map switchable. Analysis: `CEAROI_S11_CARVE_DOSSIER_2026-09-24.md`
   (the 1:1 gap finding, §2; the four named surfaces, §3; the thematic style table, §6). The S11 order is now
   §0′ wind audit/repairs/pass 3 → §1 carve → §2 preserve → §3 L9 → §4 maps → §5 globe.
S11-0. **`CEAROI_S11_HANDOFF_2026-09-23.md`** — THE CURRENT HANDOFF (end of S10). The S11 order is:
   - §0: settle the carried state (**ADQ-53**; pass 2 of L4–L8 is complete, experiment status);
   - §1: the high-detail COSMETIC carve (ADQ-54/55);
   - §2: preserve everything (freeze v17 / release dossier / replay / cold archive);
   - §3: L9 storms, hazards and comfort (ADQ-56);
   - §4: the 32,768×15,360 world map + continent images (ADQ-57);
   - §5: the 3-D multilayer globe artifact with overlays and surface route measuring (ADQ-58/59).

   Standing reflexes are at its head: tracked runs one at a time; archive the scratchpad; backfill; audit; registry.
S11-00. **`CEAROI_S10_COMPLETE_RECORD_2026-09-23.md`** — S10 part 2:
   - M1, R73-1 provenance, L8 hydrology, the Riftlands and pass 2 (levers A–D);
   - how to run every layer, the mistakes (M-1…M-24), findings, lessons, data and code.

   Derivations 40–44; rulings R72–R81. Registry `v3_new_world/modeling/registry/GENERATION_REGISTRY_20260923_v8`,
   plus `SET_ASIDE_REGISTER.json`.
   (The S10-start entries below are historical.)
0. **`CEAROI_S10_HANDOFF_2026-09-22.md`** — the S10 start handoff (end of S9).
   **§1 is the project map** (prompts, canon, audits, code, data, artifacts,
   references — read it before building anything); **§2 is the repair queue and
   debt register** (F## audit findings, D## integrator debt, tiered); §3 the
   recommended S10 order; §4 the standing reflexes. Rulings R43–R51.
   **Nothing runs before the author releases the R47 hold on the ocean solve.**
00. **`CEAROI_S10_COMPLETE_RECORD_2026-09-22.md`** — READ FIRST for S10. §2 is the guide to the
   CURRENT production model: every layer's script, the command to run it, inputs and outputs, the
   pitfalls. Also: versions and supersessions, the data inventory, the notes index, the conversation
   narrative, mistakes (21), lessons, successes and why. Hash manifest:
   `v3_new_world/modeling/logs/S10_PRESERVATION_MANIFEST_2026-09-22.json`.
   **Current baseline: R71-2** (lag + subtropical highs, no upwelling; star 2.2194 L☉, greenhouse
   1.065, mean 14.40 °C; production freeze **v15**). Köppen A 8.8 / B 26.5 (BW 4.7, accepted) /
   C 21.9 / D 39.9 / E 3.0. **Step 9 (L6/L7) is DONE; next is step 10 (L8 hydrology).**
   **R73-1 (standing): run every producer through `c1_tracked_run_v1.py`** (writes PROVENANCE.json)
   and refresh `c1_generation_registry_v4.py` each session; the registry
   (`v3_new_world/modeling/registry/`) indexes every file, code version and generation (derivation 41).
   Master prompt §3d.
0a. **`CEAROI_S10_SESSION_RECORD_2026-09-22.md`** — the live S10 log: the author's decisions verbatim
   (entries 1–28), rulings R52–R71, the running log, preservation.
1. `CEAROI_S9_HANDOFF_2026-09-21.md` — current handoff (end of S8): the DT audit
   adopted and repaired (districts v7, engine v4, contracts 576/576, freeze/loader
   gates); recipe A carried (R36); **heights v14 approved on ALL ELEVEN SHEETS**
   (R40) + ET river corrected (R39) + Sil craters (v15) + **THE WORLD STITCHED**
   (`world_stitch_20260921_v1`); marine proofs P1–P3 green with the **authored
   Minith throat** (R42-1) and the **stage-A L2 registry anchored** (R42-2:
   Farhold hotspot, arcs Fain/Deep Channel/Anasura, CB-01 subduction).
   **S9 starts at stage-A completion → bathymetry production → L4+ climate.**
   (Historical: `CEAROI_S8_HANDOFF_2026-09-20.md`, `CEAROI_S8_PLAN_2026-09-20.md`.)
1a. `CEAROI_STAGE_A_RECONCILIATION_2026-09-21.md` — **the S9 stage-A dossier, DELIVERED
   2026-09-21, awaiting the author.** The "old tectonic docs disagree" blocker worked at
   source: CB-01 suture-vs-subduction, the arc set (the two old docs disagree with each
   other before either meets R42-2), the hotspot count, **land fraction measured at 31.53%
   vs canon's 28.5% (+10.7%, ocean −4.25%)**, two conflicting "v3" ocean-depth sets, the
   PASS-NORTH dimensions canon already carries, and the Farhold track direction the
   author's own R41 grouping implies (041.9°). Questions batched as **ADQ-20…ADQ-26**;
   evidence in `rf1/stage_a_measurements_20260921_v3.json` +
   `rf1/farhold_track_20260921_v3.json`. **Bathymetry stage B waits on these answers;
   L4+ climate does not.**
2. `CEAROI_CURRENT_STATE_MANIFEST.md` — the only current-build pointer (integrator-
   maintained, R14-5).
3. `CEAROI_TERRAIN_DETAIL_PROPOSAL_2026-09-20.md` rev 2 — the active plan (R29/R30),
   with the feature/district catalogue and marine annex in `ChatGPT/`.
   (`CEAROI_S7_HANDOFF_2026-09-19.md` and `CEAROI_S6_PLAN_2026-09-19.md` are
   historical.)

Live coordination files: `AUTHOR_DECISION_QUEUE.md` (batched author questions),
`AUTHOR_GAZETTEER_TABLES.md` (feature naming). Root ruling files, this file, and the manifest
are integrator-only (R14-5); the ChatGPT/Codex side audits and proposes in `ChatGPT/`.

Before working on the physical planetary model (L0–L9), read and follow
`prompts/CEAROI_MASTER_PROMPT_physical.md`. It is the standing master prompt for
that track. Read the current reference documents it names when their values or
procedures are needed; do not substitute remembered values.

Session state and resume point: `CEAROI_S5_STATE_2026-09-18.md`. Read it after this file.

Latest author rulings: **`AUTHOR_RULINGS_2026-09-21_R45.md`** (trench siting
delegated + assigned — deeps on B3/B5/B10, B7 Boreal deliberately spared because the
northern sill is a DESIGNED habitability feature; **Farhold track = Titha young, ageing
NE along 041.9°**; the world islands are real and Farhold's — **Mon Alar = W-ISL-05**;
round-2 CSV ingested, 71 newly named, **ARC-02 renamed Anasura → Sana Ger**; **Titha
AUTHORED** (500 m plateau, single broad shield, cliffed south tip, jungle plains N/W,
black sand, NW fringing reef) — needs a REGIONAL tier; stitch stands as-is, area quoted
from the area-preserving measure; **§2c negative-drift flag raised: the land mix moved
toward arid, decide at the L6/L7 gate**). Before it: **R44** (arc sets coexist — R42-2
named the arcs WITH ISLANDS, B3/B5/B7/B10 survive as island-less cordilleras; one
hotspot; Farhold→Fain transposition fixed, ARC-03 now 4 members / 022.1° / 0.956;
per-continent canon areas REPLACED; Polnaria = 4.33 M sq mi). Before it: **R43**
(CB-01 = an old ocean closing, suture + underthrusting, relict trench scar only; ocean
mean **3,834 m** and deepest trench **−12,000 m** confirmed and written into canon; the
+10.7% land gap diagnosed **89.3% coastline-dilation artifact**; PASS-NORTH deferred to
the sea/climate runs). Chain: R43 → R44 → R45. Historical: `AUTHOR_RULINGS_2026-09-20_R35.md` (rift HARD CANYON =
1/3 rule between core and full basin, product + plate out; ADQ-15 closed;
island gazetteer ordered AND delivered — 458 islands/399 chains + 4 world-only,
author's hotspot/volcanic IDs pending in `AUTHOR_GAZETTEER_TABLES.md`;
**LP-E008 = D02: "interior mountain range created by the Lishan continent
subducting west under Palantine" — districts v8, an L2 datum**; OP-STRUCT and
all Phase 4 plates approved; undrawn-lake drainage method confirmed). State:
**boundary contracts v4 = 576/576 RESOLVED**; freeze v4 (176 files); loader
7 fixtures green; exception ledger live. Derivations 22–23. Phase 5 round 1
DONE (derivation 24; plates `*_abc_plate_v1.png`); **R36: A CARRIES** with
per-case corrections; **round 2 DONE** (`detail_round2_20260920_v1`, plates
`*_round2_plate_v1.png`); **R37: round 2 accepted, LP RE-PILOT RUN — heights
v14 candidate**; **R38: ten-sheet rollout run — HEIGHTS v14 = ALL ELEVEN
SHEETS, ALL HARD GATES GREEN** (districts v9+v10 resolution; freeze v6;
tinted R38-2 plates `{slug}_v14_plate.png`; course gate finalized as
protected-bed carryover, derivation 25) — awaiting the author's sheet
sign-offs; then Sil craters (R8-3), post-erosion rechecks, the stitch.
**R39 (2026-09-21): the ET-61 river CORRECTED to the author's red line**
(authored_drainage_v2; ET rebuilt all-green; freeze v7). **R40: v14 APPROVED
on all eleven sheets → Sil craters CUT (heights v15, canon floors exact,
confirm plate out) → final rechecks ALL GREEN → THE WORLD IS STITCHED**
(`world_stitch_20260921_v1`: 159,547 land cells, 0 conflicts/holes, Titha
peak datum, connectivity ledger; plates `world_stitch_v1_*.png`). **R41: the
island gazetteer round 1 AUTHORED** (73 names, 52 groups; volcanic register
Deep Channel/Anasura/Fain/Titha; **Farhold = the hotspot group**; ingest
`island_gazetteer_authored_v1.json`; unnamed items open at the author's
pace). **MARINE PROOFS P1–P3 ALL GREEN** (derivation 27; plates
`marine_p*_plate.png`): synthetic margin + slow-spreading ridge proven;
Minith proven on the authored controls. **R42: ADQ-19 RESOLVED (the
authored throat: 100-km section, 2–10 m shoulders + rocks, 60 km passable,
−500 m floor — realized+gated in `p1_minith_v2`) and the volcanic
classification AUTHORED (hotspot = Titha + 3 = Farhold HS-01; arcs = Fain /
Deep Channel / Anasura)** → `l2_marine_registry_v1.json` holds the stage-A
anchors (with CB-01 Lishan-under-Palantine). Remaining stage-A: trench
sites, spreading axes/transforms, arc-trench pairing, northern sill dims,
Titha layout. Then bathymetry production; L4+ climate can start on the
stitched world. Derivations 24–27. Before: R34.
Before it: `AUTHOR_RULINGS_2026-09-20_R33.md` (ADQ-17 option c: LP
glacial as seeded sub-district chunks, realized share 0.5067 in
`glacial_overlay_20260920_v1`; ADQ-18: Polnaria graticule furniture clipped —
partition v4 + Polnaria heights rebuild, all invariants green, diff plate out).
Before it: `AUTHOR_RULINGS_2026-09-20_R32.md` (district-transition
readiness audit ADOPTED with source-level verification; S8 step order amended —
mapping repairs precede kernel repairs precede OP-STRUCT/six cases, rollout held
until the cases pass; exceptional-geography exception ledger + rejection gate;
districts v6 = author-reviewed candidate classes but NOT yet terrain masks).
Before it: `AUTHOR_RULINGS_2026-09-20_R31.md` + addenda 1–3 (district
correction rounds 1–4: mountain variety per L2, subdivision, transitionals,
basin-and-range locations, the AU Y-system with high-plain hinterland, KG rift
district, ~50% cold-latitude glacial default, LP's full northern-coast fjordland).
Before it: R30 (marine annex adopted; northern current-steering intent), R29
(terrain-detail rev 2 approved: districts derive-and-correct, full A/B/C on six
cases, latitude/altitude climate proxies, marine proofs in-phase), R28 (erosion
pilot DECLINED — dendritic creation not smoothing; 1:1 plate rule; bathymetry
reuse), R27 (pilot GO), R26 (v13 LP diff plates confirmed), R25 (S7 readiness
audit ADOPTED —
repair phase S7-01…S7-07 + all declared terrain debt + ADQ-9 rift re-extraction resolved
BEFORE the erosion pilot; regenerated heights take diff plates at the R21 anchor sites +
author check; **R25-4 channel naturalness:** drawn channel paths are general direction
only — actual paths meander in natural S-curves following geography, on ALL sheets;
integrator executes sequentially). Before it: `AUTHOR_RULINGS_2026-09-19_R24.md`
(erosion authorized: MODERATE magnitude; numba 0.67.0 approved + installed; illiriac
constants K×0.75 / S_c 45° as implementation, judged at the pilot sign-off). Before it: `AUTHOR_RULINGS_2026-09-19_R23.md` (rounded authored numbers carry
±3% variance — standing rule, propagated to the master prompt §5; elevated interior plains
800–1,500 m; coastal cliffs on 3–5% of coastline with 100–300 m drops; v12.2 accepted as a
good read of the drawn terrain, ADQ-14 envelopes standing). Before it:
`AUTHOR_RULINGS_2026-09-19_R22.md` (four lone-mountain tiers
60/25/10/5 with caps 3,185/3,800/4,300/5,000 — supersedes R20's lone values; the 65
multi-stamp components classified: ten uncircled RANGES incl. ET-61's canon lake-to-sea
pass, lone groups, tiered singles, PO-1 misdetection purged; micro-range band dissolved).
Before it: `AUTHOR_RULINGS_2026-09-19_R21.md` (LP v12 pilot visually signed off —
the first height sign-off on the project; full ten-sheet v12 authorized with per-sheet
tapers) and `AUTHOR_RULINGS_2026-09-19_R20.md` (calibration rev 2 approved). Before them:
`AUTHOR_RULINGS_2026-09-19_R19.md` (hills/rough/badlands are VARIANCE
on the local mean — ±100/±150/±200 m, random; the ≤1,680 m absolute band and the plain+800
apron clip are superseded; base means near major ranges may reach ~1,500 m per the author's
example). Before it: `AUTHOR_RULINGS_2026-09-19_R18.md` (anchor ladder FINAL — the Phase
B.3 calibration input; uncircled multi-stamp clusters take micro-range height treatment, R7
classification untouched). Before it: `AUTHOR_RULINGS_2026-09-19_R17.md` (anchor calibration set confirmed
with D corrected to the author-circled Ela Tarëm lone; LP cluster 252 is a MODEST RANGE —
ADQ-10 asks whether clustered uncircled stamps take micro-range height treatment; Titha,
Angrathan Peninsula, Fera Peninsula named). Before it: `AUTHOR_RULINGS_2026-09-19_R16.md` (FLAT sheets are the working source
art; world waters named from the author's annotated map; Minith narrowest point and the two
connecting peninsulas registered; Riftlands corruption = full basin + ~1 mile seep; LP lake
names; Review/ folder conventions incl. `overlays and ai output/` for AI imagery). Before it:
`AUTHOR_RULINGS_2026-09-19_R15.md` (map-authority tiers and the
great-lakes rule; LP's five bodies are lakes, the largest being three connected lakes incl. the
Carrand Sea; Minith Strait fixed open with dimensions; southern flattening 15% at 75S -> 0 at
60S; the 5S 13E island peak is a hotspot volcano; Riftlands physical anomalies and baseline;
mixed drainage annotation; illiriac terrain character and airship pass limits; export
provenance; compute/install policy) and `AUTHOR_RULINGS_2026-09-19_R14.md` (climate numbers are
design goals; regional requirements table; the width-calibration formula has no authority;
intent-guide conventions ratified; single-integrator arrangement; S6 plan approved). Before
them: `AUTHOR_RULINGS_2026-09-18_R13.md` (two LP fjords opened; lake rules unchanged). Before
it: `AUTHOR_RULINGS_2026-09-18_R12.md` (all reviewed bodies interior freshwater, sealed; lake
level = surrounding-land mean − 35 m; channels make the staircase). Before it:
`AUTHOR_RULINGS_2026-09-18_R11.md` (L3 carries lake SURFACES only, one
level per body; beds are L8's). Before it: `AUTHOR_RULINGS_2026-09-18_R10.md` (ambiguous 40-60% ink becomes lone
mountains connected to the nearest range; the 2,625 elevation-less polar cells take the
plains formula; Polnaria's detail map wins on its own coastline and collides with nothing;
the stale 25-degree polar rim is corrected; erosion is to be ported to scipy, NOT run on
OpenCV). Before it: `AUTHOR_RULINGS_2026-09-18_R8.md` (progressive polar flattening,
15% at 84.9N decaying to zero at 55N, replacing the R-B1-7 hard cap; Polnaria takes a
uniform 20% instead; Sil craters come AFTER erosion; the R7 height fields are deliberately
pre-erosion and are NOT comparable to v6). Before it:
`AUTHOR_RULINGS_2026-09-18_R7.md` (a mountain stamp is mountain in
full, lower-slope colour is artistic; ranges come from the author's red circles with a
60%-in / 40%-out rule; complete separations are passes, enclosed gaps are valleys; hills
inside ranges stay hills; roughness is one continuum, not climate classes). This corrects
an in-session error that split stamps by ink colour. Before it:
`AUTHOR_RULINGS_2026-09-18_R6.md` (Polnaria is the eleventh sheet:
real mountains then a 20% ice-cap reduction; the world map wins where Polnaria shows water
and the world shows land; poleward of +84.375 is ocean; Polnaria's off-grid polar third is
preserved natively). Before it: `AUTHOR_RULINGS_2026-09-18_R5.md` (project root; governs both
agent workspaces). It signs off the R3 hill-art extraction as the production source set,
rules the registration scale bias a derivation bug to be fixed at source, and sets
coastline precedence: detail sheets win on the shape of contested coast, world-only
islands on blank ocean survive. It does not supersede R4.

Prior ruling: `ChatGPT/AUTHOR_RULINGS_2026-09-18_R3.md`. All ten continents use hill-art
sheets; brown hill stamps govern rough-country extent and approach character. This
supersedes conflicting older source or automatic-foothill assumptions. Claude v6 terrain
is not approved.
`ChatGPT/AUTHOR_RULINGS_2026-09-18_R4.md` additionally resolves all marked
brown contacts as hills at the inner foothill/mountain transition.

Ruling chain, newest last: R2 -> R3 -> R4 (inner foothills, in `ChatGPT/`) -> R5 -> R6 -> R7 ->
R8 -> R9 -> R10 -> R11 -> R12 -> R13 -> R14 -> R15 -> R16 -> R17 -> R18 -> R19 -> R20 ->
R21 -> R22 -> R23 -> R24 -> R25 -> R26 -> R27 -> R28 -> R29 -> R30 -> R31 -> R32 -> R33 -> R34 -> R35
(root; R9 written retroactively 2026-09-19).
R4 and R5 were written concurrently by two agents and do not overlap: R4 governs
mountain/hill classification, R5 governs extraction sign-off, registration and coastline
precedence.

For setting and culture, TTRPG mechanics, or novel work, read the corresponding
sibling master prompt in `prompts/` instead, respecting the track boundaries.

The physical-model prompt includes Claude-specific model and tool names. In
Codex, use available equivalent capabilities; do not claim unavailable models,
tools, or method skills were used. Preserve its review, approval, provenance,
data-preservation, and visual-sign-off requirements.
