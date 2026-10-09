# Cëaroi current-state manifest — v0

**Created 2026-09-19 (S6, Phase 0.5).** This file is the **only current-build pointer**
(R14-5: integrator-maintained). Statuses: `approved` (author), `validated` (measured, no author
sign-off), `candidate` (produced, unvalidated), `candidate-defective` (produced, known P1
defects), `superseded`. Input hashes are v1 work (Phase A.5 tooling); v0 records paths and
statuses only. Nothing listed here may be deleted or overwritten — new work goes in new
generation directories.

## Current build pointer

| what | value |
|---|---|
| Current height generation | **v13: `.../rf1/heights_v13_20260920_v3/` — ALL ELEVEN SHEETS on partition v3, all eleven invariants green** (S7 repairs: stable seeds, exact latitude, realized meandered channels, rough continuum, skirt feather, ADQ-9 full-basin rift, ET-61 drainage; R26 confirmed the LP appearance on diff plates). PRE-EROSION; the erosion/detail stage is in redesign under `CEAROI_TERRAIN_DETAIL_PROPOSAL_2026-09-20.md` rev 2 after R28 declined the first pilot. v12.4 (`.../rf1/heights_v12_20260919_v4/`, partition v2) superseded, preserved. |
| Prior: v12.3 | `.../rf1/heights_v12_20260919_v3/` — ALL ELEVEN SHEETS, every invariant green.** Adds R23: ±3% deterministic jitter on every authored magnitude (no fake-exact values anywhere), elevated interior plains (patches 800–1,500 m; 0–11.6% of land per sheet), coastal cliffs (3.2–4.9% of each coastline, 100–300 m drops, drawn-water excluded). Supersedes v12.2 (below), preserved. |
| Prior: v12.2 | `.../rf1/heights_v12_20260919_v2/` — ALL ELEVEN SHEETS, candidate, every invariant green.** Implements R22: four lone tiers (60/25/10/5 → caps 3,185/3,800/4,300/5,000; percentile thresholds 0.93/1.49/1.73 stamps over 760 singles), the authored classification of all 65 multi-stamp components (10 uncircled ranges with segment-varying envelopes — ADQ-14 numbers; lone groups split into stated peaks; PO-1 purged), Kethara still the only ceiling sheet. LP base pipeline signed off R21; v12.0 and v11 superseded, preserved |
| Session handoff | `CEAROI_S7_HANDOFF_2026-09-19.md` (end of S6; lessons + next steps); backup: `backups/S6_2026-09-19/S6_docs_scripts_snapshot.zip` (192 files; data generations preserved in place) |
| Erosion status | **AUTHORIZED (R24) — first pilot RUN and DECLINED (R28: smoothed instead of creating dendritic texture).** Engine v2 exists, compiled and benchmarked, with two verified routing/deposition defects to repair (detail-review F1/F2, integrator-reproduced). Current plan: `CEAROI_TERRAIN_DETAIL_PROPOSAL_2026-09-20.md` rev 2 — engine repairs → district/structure inputs → bounded A/B/C comparison on six land cases → author review at 1:1 → LP re-pilot → sheets. Detail-stage rows below carry the specifics. Previously: Kernels repaired + fixture-proven (`cearoi_erosion_v1.py`, 6 fixtures green vs the audit's synthetic basins: flats route via epsilon priority-flood, deposition cannot write protected cells with explicit blocked-mass budget, droplet velocity energy-consistent). Numba absent on this host (legacy kernel required it) — install ask in ADQ-5; pure-NumPy fallback works for fixtures/tiles |
| Polnaria world handoff | **v3 (heals S7-07):** `.../rf1/polnaria_world_20260919_v3/` — corrects v2's off-grid area Jacobian to sin(c)/c; off-grid 29.4103% native-px / **29.4906% area** / 3,308,689 km² (matches the audit's corrected quadrature exactly); adds input sha256 hashes + omitted-cap areas for climate. Self-test: quadrature vs analytic caps ≤6e-5. v2 (14.40% — defective Jacobian) and v1 superseded, preserved |
| LP-45 | authored: two normal lones (closes the R22 plate set; matched the interim default — no rerun needed) |
| Governing plan | `CEAROI_S6_PLAN_2026-09-19.md` (approved, R14-6) |
| Ruling chain | R2 → R3 → R4 (`ChatGPT/`) → R5 … → R24 → R25 → R26 → R27 → R28 → R29 → **R30** (root). No gaps: R9 written 2026-09-19 (retroactive record of 2026-09-18 ruling). |
| **S7 readiness audit** | `ChatGPT/CEAROI_S7_READINESS_AUDIT_2026-09-20.md` + evidence in `ChatGPT/physical_model/outputs/s7_readiness_audit_20260920_01/` (immutable). **ADOPTED (R25-1):** repair phase S7-01…S7-07 precedes the erosion benchmark. Three findings independently verified by the integrator against source before adoption. v12.4/partition v2 stay the frozen approved-appearance baseline; repairs write NEW generations; regenerated heights take R25-2 diff plates + author check before the pilot. Channel geometry ruling: R25-4 (natural meanders; drawn paths are direction only). |
| Source art | **FLAT hill-extent sheets (R16-1)**, all verified pixel-identical to mask frames; old textured art superseded and being removed |
| Review plates | LP: `.../rf1/plates_20260919_v2/`; world + anchor: `.../plates_20260919_v3/` (anchor FINAL per R18-1); ten sheet plates + LP pass plate: `.../plates_sheets_20260919_v1/` — published copies in `Review/overlays and ai output/` |

## S7 readiness-repair progress (2026-09-19, R25-1; integrator per R25-5)

| repair | deliverable | status |
|---|---|---|
| S7-06 (partial): overwrite guards | `l3_heights_v12_v1.py`, `l3_partition_v1.py`, `c1_polnaria_to_world_v2/v3.py` refuse existing outputs; `--out` required for reruns | **done, verified live** on all three canonical dirs (remaining S7-06: staged/atomic writes, downstream loader refusal, manifest v1 hashes) |
| S7-04: stable seeds | `cearoi_seeds_v1.py` + `test_cearoi_seeds_v1.py` (6 fixtures + frozen golden) | **validated** — identical seeds/jitter across processes under PYTHONHASHSEED 1/2/random; consumer wiring lands in heights v13 |
| S7-07: polar Jacobian | `c1_polnaria_to_world_v3.py` → `.../rf1/polnaria_world_20260919_v3/` | **validated** — sin(c)/c; matches audit quadrature exactly (29.4906%, 3,308,689 km²); selftest vs analytic caps ≤6e-5 |
| S7-03: native geometry | `cearoi_native_geom_v1.py` + `test_cearoi_native_geom_v1.py` (9 fixtures) | **validated (library)** — exact affine per-pixel latitude (audit KT samples reproduced at 0 error), Jacobian step lengths vs great-circle ≤2e-5, Polnaria azeq metric, occupancy-preserving coarse EDT (audit counterexample healed: 0.00 vs 15.62 px). Consumers rebuilt in heights v13 |
| S7-02 + R25-4: channels | `cearoi_channels_v1.py` + `test_cearoi_channels_v1.py` (12 fixtures green incl. the Saral→Carrand acceptance shape and no-flat-run contract). Meander amplitude raised per the R25-4 addendum (author, after dev preview); wavelength floored at 1.5× corridor; corridor capped by course length. 24 drawn stroke fragments CHAIN into 9 watercourses; 8 route to water, 1 terminates at a recorded inland pit. Channel provenance: the author's drainage annotation overlay — **file missing from the project (ADQ-15)**; partition classes are the surviving record | **validated, integrated in v13** |
| **Heights v13 (LP pilot)** | `l3_heights_v13_v1.py` → `.../rf1/heights_v13_20260919_v2/` (on partition v2) — all ten invariants green; **R25-2 diff plates CONFIRMED by the author (R26)**; v1 dir preserved (no courses). Superseded by the eleven-sheet build below, preserved | **approved-appearance reference (R26)** |
| **Rift full basin (ADQ-9, R25-3)** | `c1_rift_fullbasin_v1.py` → `.../rf1/lp_rift_fullbasin_20260920_v1.npz` — greenness-suppression contour at 10% of core amplitude: **540,404 px vs the old 162,636 core** (equiv radius 415 vs 228 px); confirm plate published (`lp_rift_fullbasin_confirm_plate.png`, old red / new orange). Consumed via `partition_overrides_v1.json` (explicit declaration — the S7-06/B.6 filename-existence discovery is removed from the partition) | **awaiting plate glance; wired into partition v3** |
| **Partition v3** | `l3_partition_v1.py` (v3) → `.../rf1/partition_20260920_v3/` — ALL ELEVEN sheets, zero invariant failures; LP rift = full basin (539,834 px in class); overrides recorded in each report. v2 superseded, preserved | **validated** |
| **Heights v13, ELEVEN SHEETS** | → `.../rf1/heights_v13_20260920_v3/` on partition v3 — **ALL ELEVEN SHEETS, ALL ELEVEN INVARIANTS GREEN** (verified across reports: zero failures). Includes ET-61 authored drainage realized from `authored_drainage_v1.json` (R22-2 as data: lake 1 → corridor-5 throat → sea; V11 requires sea reachability — ADQ-16 shows the route on the next ET plate). Two mid-run invariant catches, both fixed & rebuilt: LP V4 (fractal rift edge swallows hill cells → rift treatment, recorded in `treat`) and ET V11 (col-stalled walk → course completes to the sea; graded profile incises the pass). Derivation 19. Supersedes `heights_v13_20260919_v2` (LP-only, R26-confirmed appearance), preserved | **candidate — current build** |
| **Erosion engine v2 (S7-01)** | `cearoi_erosion_v2.py` + `test_cearoi_erosion_v2.py` — one explicit `erode()` entry point; @njit priority-flood fill+D8 routing on a float64 surface (int32 indices, ~1 GB saved/sheet); per-cell-area accumulation; implicit stream-power (K×0.75 illiriac); sediment routing with deposition denied on protected cells AND gated to gentle slopes (S<0.15); donors-below-receivers never incised (filled pits inert); nonlinear diffusion S_c=1.0 + closed-form masked-Gaussian denudation option. 8 fixture groups green; benchmark: tile warm step 1.0 s, peak WS 1,012 MB. Derivation 20 (incl. full calibration record) | **historical: validated-as-built, then detail-review F1–F4 defects verified — under repair (R29 step 2)** |
| **Erosion engine v3 (R29 step 2)** | `cearoi_erosion_v3.py` + `test_cearoi_erosion_v3.py` — **ALL F1–F4 REPAIRS DONE, 15 fixture groups green**: true steepest-descent receivers on the conditioned surface (review 3×3 + orientation fixtures; restart determinism 0.61 m → 1.2e-4 m), min-donor deposition cap (the [30,29,0] chain stays monotone), per-row local geometry with volume-conserving diffusion (dV ≈ 7e-15 on unequal areas), derived diffusion substeps (the 250 m explosion case now bounded). **R30 marine modes in-kernel:** `fill_mode="preserve"` (basins real, inflow trapped, rims never spilled) + `wrap_x`. Tile benchmark: 1.05 s/warm step (cost unchanged vs v2), protected bit-exact, balance 0.0. Derivation 21. v2 preserved as declined-pilot evidence | **validated — next: detail inputs (district map, structure fields, drainage graph, water ports)** |
| **Feature/district catalogue** | `ChatGPT/CEAROI_FEATURE_AND_DISTRICT_REFERENCE_CATALOGUE_2026-09-20.md` + machine-readable `.../reference_classification_20260920_01/feature_district_catalogue_v1.json` — 41 references classified into 63 feature types (L01–L38 + B01–B25), 36 district templates (D01–D36), 12 regional combinations, 18 checks (T01–T09 map onto the approved cases), a district-instance contract schema, and coverage rules. **Adopted as the district-derivation vocabulary** (author-directed) | **reference library — in use** |
| **Districts v6 (rounds 1–5, CURRENT)** | `.../rf1/districts_20260920_v6/` — round 4: **LP's entire northern coast is FJORDLAND** (300–500 mi flanks, ~900 mi center at the northern Carrand lakes; E032 folded in; lake districts keep class inside). Round 5: the long LP interior range restored as **THREE mountain segments of varying candidate types** (D01/D02/D04?, correct-by-ID) and the **basin-and-range pocket relocated** west of it / east of the western range / south of the piedmont (52 blk). All corrections in `district_author_corrections_v1.json` (append-only by round, superseded entries flagged). v1–v5 preserved. Eleven v6 plates published (`*_districts_v6_plate.png`) | **current district candidates (R31-5: silence = approval)** |
| **Districts v4 (rounds 1–3 applied)** | `.../rf1/districts_20260920_v4/` — round 3 (R31 addendum 2): **AU = collision front (E001, D02) + HIGH PLAIN HINTERLAND (the marked triangle, D08)**; **Karas Guran E020 = rift-highlands district (D07, 267 blk — "riftlands" in the author's words; distinct from LP's canonical Riftlands corruption basin, R16-2, which is untouched)**; **basin-and-range D06** at LP (238 blk, the old E057), NW Kal Ushar (116 blk: E002 + northern E011), SW Kethara (65 blk, E017); **~50% of cold-latitude lake area carries the glacial note** (stable-seeded, author designations first). v1/v2/v3 preserved (v3 = the marked-triangle round; its geometry note — the Y-shaped system with triangular rift inside — remains canon for the AU STRUCTURE even though the district class is now hinterland). Eleven v4 plates published | **current district candidates** |
| **Districts v1 → v2 (R29-1/R31)** | v1 (213 instances) corrected by the author (R31, recorded in `rf1/district_author_corrections_v1.json`); `l3_districts_v2.py` → `.../rf1/districts_20260920_v2/` — ALL ELEVEN SHEETS, **349 instances** with: all six instance corrections + three region directives applied (Kethara fjord fringe 215 blk with L2 arc-cordillera belts noted; KT mainland light fjord band; AU rift-lake corridor D07 133 blk — extent flagged CONFIRM); mountain variety per L2 (D02 collision fronts dominant, D03 marginal/arc cordilleras, D01 alpine, D04? trellis pending OP-STRUCT); transitional D11 piedmont / D12 intermontane / D17 river-mouth-lake-margin districts; large instances split ~250-block geographic pieces with v1 parentage. v1 preserved. Eleven v2 plates published (`*_districts_v2_plate.png`) | **round-2 author review; silence = approval (R31-5)** |
| **Terrain-detail plan** | `CEAROI_TERRAIN_DETAIL_PROPOSAL_2026-09-20.md` rev 2 — **APPROVED (R29)**: 23-reference style contract (S1–S8 land + B1–B7 marine), ChatGPT review F1–F9 adopted (F1/F2 integrator-verified), goals G1–G9 (G8 districts, G9 post-climate feedback pass), operator pipeline + OP-STRUCT, full A/B/C comparison on six land cases, districts derive-and-correct, latitude/altitude climate proxies, marine proofs in-phase. **§6 marine annex ADOPTED (R30)**: `ChatGPT/CEAROI_BATHYMETRIC_DETAIL_PROPOSAL_2026-09-20.md` (state/material/passage contracts, 25 families, gates 1–10, P1–P3 proof scope, R30-2 northern current-steering intent) | **active plan — next: engine repairs F1–F4** |
| **LP EROSION PILOT attempt (R24/R27)** | `.../rf1/erosion_lp_pilot_20260920_v1/` — ran clean on its own gates (crest median 9.37% in band, protected bit-exact; 714.7 s, 35.4 s/warm step, 7,106 MB peak) but **DECLINED at the author's visual review (R28): it smooths instead of creating dendritic texture** (measured: high-pass RMS 0.66-0.84× of pre across classes). Preserved as evidence with both attempts' records. Erosion pipeline being redesigned incision-dominant against the `Review/3rd party Reference images/` target; v13 base confirmed excellent and unchanged | **superseded-pending-rework (R28)** |
| **Erosion calibration (R27 §1-2)** | `erosion_calibrate_v1.py` → `erosion_calibration_v1..v7.json` (all sweep points preserved). Crest diagnostic defined & hardened (symmetric before/after windows — v1-v3's asymmetric read was an artifact); two engine defects caught & fixed in the chase; measured: stream power attacks flanks not peaks; explicit diffusion stable to D×300, explodes ≥×1000 (recorded); the 8-12% crest target is unreachable by simulation without dissolving stamp identity (σ≈14 px) or ~380 steps. **Pilot architecture: physical pass + authored crest denudation** — that architecture was run and DECLINED (R28); the calibration record and its lessons feed the rev-2 redesign | **historical record (architecture declined R28)** |

## Phase A/B progress (S6, 2026-09-19)

| deliverable | location | status |
|---|---|---|
| Shared metric library (A.3) | `v3_new_world/modeling/scripts/cearoi_metric_v1.py` | **validated** — 8 fixtures green in `test_cearoi_metric_v1.py`, incl. exact reproduction of the audit's polar-fill spherical mean (151.5433 m, F08 anchor); all scales derived from R=10,509.0 km (the constants doc's 66,030 km is a rounding of 2πR=66,029.98) |
| Canonical partition, ALL ELEVEN sheets (B.1/B.2 + B.7) | `.../rf1/partition_20260919_v1/<slug>_partition.{npz,json}` (+ LP render) | **validated** — zero invariant failures on all sheets; heals F01 world-wide (380,008 clipped px now range-class; LP's 69,340 exactly matches the audit; global total within 205 px / 0.05% of the audit's 380,213, land-mask edge differences), F02 (in-circle hills stay hills; margins protected), 4.3 (84 valleys + 110 corridors persisted with tables). Polnaria's 81,591 "off-land" px were diagnosed (author-prompted) as the disc-rim ring + land-mask speckle holes, NOT coastal stamps; fixed in the partition's Polnaria adapter and rerun clean (evidence_off_land 0, healed 31,336). ADQ-12 resolved |
| Polar adapter + fixtures (A.3/B.7) | `cearoi_metric_v1.azeq_south_px` + fixture t09 | **validated** — reproduces the R10-4 fit's overlay counts exactly (11,105 / 2,231 / 1,440) |
| World-only island inventory (B.7/4.12) | `.../c1/refit_drymatched_20260918/world_only_inventory.json` | regenerated with the fixed script; 4 standalone R5-4 components (332 cells), largest = Titha at 5.3°S 13.2°E |
| Calibration (B.3) | `CEAROI_CALIBRATION_PROPOSAL_2026-09-19.md` rev 2 | **APPROVED (R20 / ADQ-11)** |
| **Heights v12 pilot, LP** | `.../rf1/heights_v12_20260919_v1/lp_elev_v12.{npy,json}` + aux + renders | **candidate, all 7 field invariants green — awaiting ADQ-3 visual sign-off.** Max 7,089.9 m is a RANGE crest (r5 envelope), lone max 3,167 (cap 6,740); 43 micro-clusters; margins byte-protected; lakes level with the 4.4 shore constraint (Carrand shore-bounded to 74.7 m); channels graded by along-channel (graph) distance to the falls; R9 fractal rift with R19 badlands floor; R8 taper by true latitude; metric-true distances. LONE_P0 tuned 1900→1550 after run 1 (E anchor 2,800→2,399 vs ~2,250 target). Consumes lp_partition.npz; never re-derives gaps |

The height stage (v12, Phase B.3+) must consume `lp_partition.npz`, never re-derive gaps.

## Artifacts

| artifact | location | status |
|---|---|---|
| Extraction, ten sheets | `ChatGPT/physical_model/outputs/hill_art_v3_20260918_01/` (per-sheet `inner_foothills_v4_20260918_01` masks) | **approved** (R5-1, R4 classes) |
| Polnaria extraction | `v3_new_world/modeling/intermediates/rf1/polnaria_20260918_v5/` | candidate |
| Polnaria projection fit | `.../polnaria_20260918_v4/fit2/polnaria_fit.json` | **validated** (0.34 % vs drawn parallels; supersedes the 25° rim) |
| Registration refit, ten sheets | `.../rf1/c1/refit_drymatched_20260918/` | candidate (audit: sound) |
| Range partition, eleven sheets | `.../rf1/ranges_20260918_v3/` | candidate |
| Authored islands inventory | `.../refit_drymatched_20260918/authored_islands/` | candidate |
| Heights v1–v11 | `.../rf1/heights_r7_20260918{,_v2..._v11}/` | v11 candidate-defective; v1–v10 superseded, preserved as defect record |
| LP fjord override | `.../rf1/lp_fjord_override.npz` | **approved** (R13), but persistence defective (handoff 4.6) |
| Polnaria world handoff | `.../polnaria_20260918_v4/world_fitted/` | **superseded input** — consumes pre-R7 elevation (handoff 4.9); regenerate |
| S5 audit + evidence | `ChatGPT/CEAROI_S5_AUDIT_2026-09-19.md`, `ChatGPT/physical_model/outputs/s5_audit_20260919_01/` | validated (5 of 5 re-measured claims reproduced) |

## Documents

| document | status |
|---|---|
| `CEAROI_S7_HANDOFF_2026-09-19.md` | current handoff — **its §4 step order is superseded by R25-1** (readiness repairs precede the benchmark); its "every P1 healed or gated" claim is corrected by the S7 audit row above |
| `CEAROI_S6_HANDOFF_2026-09-19.md` | historical; its §3 corrections **applied 2026-09-19** (see below) |
| `CEAROI_S6_PLAN_2026-09-19.md` | approved plan (R14-6) |
| `CEAROI_S5_SESSION_RECORD_2026-09-18.md` | corrected in place 2026-09-19 (ceiling claim, 0.06 %, 35 %) |
| `v3_new_world/modeling/derivations/18_heights_r7.md` | corrected (ceiling claim; formula-authority note; describes v7, not v11) |
| `v3_new_world/modeling/derivations/17_polnaria.md` | corrected (NON-WARM method marked rejected; 0.34 %; 29.26 %) |
| `AUTHOR_RULINGS_2026-09-18_R6.md` | measurement-correction note appended to R6-2 (29.26 % fitted) |
| `AUTHOR_DECISION_QUEUE.md` | live queue; integrator-maintained |
| `AUTHOR_GAZETTEER_TABLES.md` | fill-in tables awaiting plates + author labels |

## Code corrections applied 2026-09-19 (S6, Phase 0)

- `l3_heights_r7_v1.py` — "apron grassfire" removed from `not_applied` metadata (F14): the code
  applies it. Existing v1–v11 JSONs retain the wrong entry as historical evidence.
- `l3_polnaria_extract_v1.py` — stale `method` string and section comment claiming NON-WARM ink
  classification corrected to describe the actual (R7-1 whole-stamp) behavior.
- `c1_world_only_land_v1.py`, `c1_placement_review_v1.py` — no longer enumerate auxiliary
  subdirectories (`authored_islands/`) as continents; continents are dirs containing
  `candidate_transform.json`.

## Review folder reorganization (2026-09-19, author)

Source sheets and author annotations now live in `Review/Cearoi reference images/`;
external references in `Review/3rd party Reference images/`; AI review imagery in
`Review/overlays and ai output/` (R16-6). **The plate scripts' `Review/<name>` art paths
predate the move** — add a `Cearoi reference images/` fallback before their next run.

## Environment (this Windows host)

Python 3.13 only; numpy 2.5.3 / scipy 1.18.1 / pillow 12.3.0 (`--user`). **OpenCV banned
(R10).** Memory hazards and batch-verification rules per handoff §6. Compute/install policy
per **R15-11**: inform before lock/crash-risk runs; installs by named request + approval,
every time.
