# Cëaroi — handoff to session S8, written 2026-09-20 (end of S7)

For whoever picks this up next. Read this first. It supersedes
`CEAROI_S7_HANDOFF_2026-09-19.md` (whose step order R25-1 superseded the same day it
was written — a useful humility lesson) and is the current session handoff.
`CEAROI_CURRENT_STATE_MANIFEST.md` remains the only current-build pointer; trust it
over any prose, including this file's.

## 0. The one-paragraph version

S7 took the project from "v12.4 with eleven hidden implementation defects" to:
**the S7 audit adopted and every P1 repaired (R25); heights v13 on partition v3 —
all eleven sheets, all eleven invariants green, with stable seeds, exact geometry,
realized meandering channels (R25-4), the full-basin rift (ADQ-9) and ET-61's
authored drainage as data; the first erosion pilot RUN and DECLINED (R28: it
smoothed where the goal is dendritic creation); a 23-land + 11-marine reference
style contract and the approved terrain-detail plan rev 2 (R29) with its adopted
marine annex (R30, incl. the northern current-steering intent); erosion engine v3
with the review's routing/deposition/geometry/stability defects repaired and R30's
marine modes in-kernel; and a district system built through FOUR author correction
rounds (R31, districts v5: 16 classes incl. basin-and-range, the KG rift district,
the AU collision-front + high-plain-hinterland Y system, and LP's full
northern-coast fjordland).** S8 starts at the structural direction fields and the
six-case A/B/C terrain candidates.

## 1. Read in this order

1. `AGENTS.md` → `CEAROI_CURRENT_STATE_MANIFEST.md` (the pointer: heights v13
   `heights_v13_20260920_v3` on `partition_20260920_v3`; districts
   `districts_20260920_v6`; engine `cearoi_erosion_v3.py`).
2. `CEAROI_TERRAIN_DETAIL_PROPOSAL_2026-09-20.md` rev 2 (**the active plan**,
   approved R29) — style contract S1–S8/B1–B7, goals G1–G9, operator pipeline,
   §6 marine annex pointer.
3. `ChatGPT/CEAROI_FEATURE_AND_DISTRICT_REFERENCE_CATALOGUE_2026-09-20.md` (+ its
   machine-readable v1 JSON) — the 63-feature / 36-district vocabulary and the
   district-instance contract. `ChatGPT/CEAROI_BATHYMETRIC_DETAIL_PROPOSAL_2026-09-20.md`
   — the adopted marine annex (state/material/passage contracts, 25 families,
   gates, P1–P3 proof scope).
4. Ruling chain R25–R31 (all root, 2026-09-19/20): R25 (audit adopted; channel
   naturalness + amplitude addendum), R26 (v13 diff plates confirmed), R27 (pilot
   GO), R28 (pilot DECLINED — dendritic creation, 1:1 plates, bathymetry-reuse
   directive), R29 (rev-2 approved with the four answers), R30 (marine annex;
   northern current-steering), R31 + addenda 1–3 (district rounds; AU Y-system
   canon; basin-and-range locations; LP northern fjordland).
5. `rf1/district_author_corrections_v1.json` — every author district correction as
   data, append-only by round; **the LP corrections specifically**: E035 glacial
   (round 1, `instance_overrides`), E032 fjordland + the full northern-coast
   fjordland band with its per-column depth formula (round 4,
   `v4_instance_overrides` / `v4_region_directives` — the band connects E049 to
   E053 across E020's northern fringe), and the round-5 three-ranges split +
   basin-and-range pocket relocation (`v5_region_directives`, with the round-3
   D06 override left in place flagged `superseded`). Verbatim authorial intent
   for each: R31 addenda 1–4. Realized rasters: `districts_20260920_v6`. `rf1/authored_drainage_v1.json`,
   `rf1/partition_overrides_v1.json` — the other declared-input files.
6. Derivations 19 (v13 channels/roughness), 20 (engine v2 + calibration record —
   historical, declined), 21 (engine v3 repairs). The ChatGPT reviews:
   `CEAROI_S7_READINESS_AUDIT_2026-09-20.md`, `CEAROI_TERRAIN_DETAIL_COMPARISON_2026-09-20.md`.

## 2. What S7 built (compressed chronology)

1. **Audit adoption + P1 repairs (R25):** S7-06 overwrite guards on all
   generators; S7-04 stable seeds (`cearoi_seeds_v1`, cross-process fixture);
   S7-07 polar Jacobian (handoff v3, matches audit exactly); S7-03 native
   geometry (`cearoi_native_geom_v1`: exact affine per-pixel latitude, Jacobian
   step lengths, occupancy-safe EDT); S7-02+R25-4 channels
   (`cearoi_channels_v1`: network extraction, seeded meanders at the author's
   raised amplitude, graded-incision profiles ending EXACTLY at receiving
   surfaces, fragment chaining, downhill extension).
2. **Heights v13** (`l3_heights_v13_v1.py`): eleven sheets on partition v3
   (ADQ-9 full-basin rift via the explicit overrides file), ET-61 drainage from
   `authored_drainage_v1.json`, rough continuum + skirt feather (R25-3 debt),
   S7-05 persistence (treat/protect/chan/cliff/plateau/rift fields + reach
   tables), eleven invariants incl. channel contracts. R26 confirmed the LP diff
   plates.
3. **Erosion:** engine v2 built, benchmarked (tile 1.0 s/step), pilot run
   in-band on its own gates (crest median 9.4%) and **declined at the author's
   eye (R28)** — measured texture loss 0.66–0.84×. Full calibration record
   preserved (7 sweeps incl. two diagnostic artifacts and one instability).
4. **The reference era:** 41 land/marine references analyzed across three
   documents; style contracts; rev-2 plan approved (R29: districts
   derive-and-correct, full A/B/C on six cases, latitude/altitude climate
   proxies only, marine proofs in-phase); marine annex adopted (R30) with the
   Norway/North-Atlantic current-steering intent (R30-2).
5. **Engine v3** (`cearoi_erosion_v3.py`, 15 fixture groups): true steepest
   receivers (restart determinism 0.61 m → 1.2e-4 m), min-donor deposition cap,
   per-row local geometry + volume-conserving diffusion, derived stability
   substeps, `fill_mode="preserve"` (marine basins trap, never spill) and
   `wrap_x`. Tile cost unchanged (1.05 s/step).
6. **Districts v1→v6** (`l3_districts_v1/v2.py`, five author rounds, R31):
   16 classes; per-instance contract records with v1 parentage; L2-driven
   mountain typing (D02 collision fronts, D03 cordilleras incl. the Kethara
   arc belts, D04? trellis pending structure); transitional D11/D12/D17;
   author-corrected: Kethara fjord fringe + KT light fjord band, KG D14
   highland lakes (drains to D17) and KG E020 rift district, LP E057 + NW Kal
   Ushar + SW Kethara basin-and-range, AU **Y-shaped mountain system with the
   triangular high-plain hinterland** (collision front geometry; the marked
   triangle is encoded as exact data), ~50% cold-latitude glacial default,
   **LP's entire northern coast as fjordland** (300–500 mi flanks, ~900 mi at
   the northern Carrand lakes), and — round 5 — the long LP interior range as
   **THREE mountain segments of varying types** with the basin-and-range
   pocket relocated to its west (east of the western range, south of the
   piedmont). Round-5 lesson: a forced class on a big instance can swallow a
   whole range — always re-read the author's spatial phrase ("between X and
   Y") against the plate before forcing.

## 3. Lessons learned (add these to your reflexes)

1. **Measure before and after IDENTICALLY.** Three calibration sweeps chased a
   phantom "crest rise" caused by an asymmetric diagnostic (site pixel vs
   window max). A no-op run must score exactly zero before any sweep runs.
2. **A balanced budget proves nothing about topology.** v2's deposition
   inverted a channel ([30,29,0]→[30.4,40.6,0]) with balance error 0.0. Bed
   connectivity is its own gate. Likewise: compiled ≠ geomorphically correct
   (v2's "steepest" routing was a flood-parent tree), and validated-as-built ≠
   defect-free (label engine rows accordingly).
3. **Physics does not hit authored numbers, and smoothing is not erosion.**
   The R24 crest band could only be reached by dissolving stamp identity; and
   the author's goal is texture CREATION — high-pass energy became a gate
   (must increase, per province, multi-metric per review F5), and "no global
   smoothing" is the standing prohibition.
4. **1:1 plates or the author cannot judge** (R28 addendum). Every
   detail-stage review includes native-resolution and upscaled fixed-light
   hillshade crops. Also: the author's annotated plate (the marked riftlands
   triangle) is the highest-bandwidth channel — encode marks as exact data
   (`triangle_rc`), never re-derive them.
5. **Plate-and-reply-by-ID scales to districts.** Four correction rounds in
   one day; corrections live append-only in one JSON keyed to PRESERVED
   generation rasters (v1/v3/v4 footprints), so every round is reproducible.
   The newest author statement wins (the AU triangle went riftlands →
   high-plain hinterland within hours; that is normal, not churn).
6. **The ChatGPT/Codex reviews are load-bearing.** Verify their counterexamples
   against the live code (all reproduced exactly, twice), then adopt. The
   catalogue/annex division of labor — Claude executes, Codex audits and
   catalogs — worked well this session.
7. **"Riftlands" is overloaded**: LP's canonical Riftlands corruption basin
   (R16-2, protected) vs rift-district CLASS (D07, now KG E020 + LP E009).
   Keep the distinction explicit in every record.
8. **This host:** numba compiles fine (verify signatures, never trust import);
   background tasks have outlived nominal timeouts (observed) and python
   stdout is buffered until exit — poll output files, not stdout; PowerShell
   has no heredoc (use `python -c @"..."@`); `Set-Content` re-encoding mangles
   em-dashes in script comments (cosmetic; avoid round-tripping files through
   PowerShell string replace when it matters).
9. **Fjord/coastal district bands are thin**: block-scale coast fractions max
   ~6% (band width / block area) — thresholds are "any coastline present",
   and evidence-anchored bands must be RE-APPLIED after majority smoothing or
   they vanish.

## 4. Next steps, in order (S8 starts here)

1. **OP-STRUCT structural direction fields** — fold/trellis orientations for
   the D04? candidates, fault-block trends for the three D06 districts, the
   KG rift-district and AU-hinterland fabric, Kethara arc trend; later reused
   for ocean ridge/transform provinces. Plus OP-NOISE with proper
   interpolation (kills the kron checkerboard everywhere it is consumed).
2. **Drainage-graph extraction from v13 + water ports** through the 3-px lake
   seals (catalogue F8/annex contract) — inspectable graph intermediates
   for OP-CARVE.
3. **Six frozen land patches + A/B/C candidates** (R29-2): alpine (D01/D02),
   folded trellis (D04), plateau edge (D08 — the AU hinterland is a natural
   case), quiet plain (D09), volcanic cone, lake/coastal margin (D13/D15/D16;
   include a D06 basin-and-range variant given round-3 canon). Judge at 1:1
   against the references with the F5-corrected metric suite; author review.
4. **Marine proofs P1–P3 in parallel** (R30/annex): Minith profile on real
   controls; margin (shelf→canyon→fan) and ridge/transform/abyssal on honest
   synthetic grids — through the SAME v3 kernels (preserve mode, wrap).
   Stage-A marine prerequisite: reconcile the L2 province registry (the
   tectonic documents disagree on arc/hotspot inventories).
5. **LP re-pilot** through the full new gate suite → author sign-off → ten
   sheets → Sil craters (R8-3) → post-erosion drainage/partition rechecks.
6. **Then the stitch**: eleven sheets + island ledger (S7-08 still open) +
   polar handoff v3 → world grid; carry lake/marine topology as connectivity;
   bathymetry stage after, under the annex.
7. **Districts:** v5 stands under R31-5 (silence = approval); apply further
   author rounds to the corrections JSON as they arrive. The post-climate
   fine-detail district pass (G9) stays reserved — all intermediates
   (graphs, fields, seeds, recipes, district records) persist for it.

## 5. Open author items

- District rounds continue at the author's pace (R31-5); D04? trellis
  confirmations arrive with the OP-STRUCT plates.
- ADQ-15 (lost LP drainage overlay — restore if the export still exists),
  ADQ-16 (ET-61 route glance at the next ET plate), ADQ-6/7/8 (gazetteer,
  hotspot layout, fertile-plains check), hotspot placements (L2 open item).
- Marine stage-A registry choices (arc/hotspot reconciliation) when the
  bathymetry proofs need real geography.

## 6. Backups

`backups/S7_2026-09-20/S7_docs_scripts_snapshot.zip` — root docs, rulings,
prompts, scripts, derivations. Data generations preserved in place, immutable,
under `v3_new_world/modeling/intermediates/rf1/` (partitions v1–v3, heights
v1–v13, districts v1–v5, pilot + calibration evidence, previews) — do not
overwrite any of them; the S7-06 guards will refuse anyway. Write new
generations.
