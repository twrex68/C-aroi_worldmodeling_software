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
| Current height generation | **v12.4: `.../rf1/heights_v12_20260919_v4/` — ALL ELEVEN SHEETS, zero invariant failures**, on partition v2 (`.../partition_20260919_v2/`), which fills sub-2,000-px land-mask pinholes (the author-spotted "blue specks" — crevice shading between dense stamps misread as water; near-ink ocean specks 2,561 → 52 on KU, survivors being genuine coastal inlets; the Palan Sea and other large enclosed water untouched). Supersedes v12.3 (below), preserved. |
| Prior: v12.3 | `.../rf1/heights_v12_20260919_v3/` — ALL ELEVEN SHEETS, every invariant green.** Adds R23: ±3% deterministic jitter on every authored magnitude (no fake-exact values anywhere), elevated interior plains (patches 800–1,500 m; 0–11.6% of land per sheet), coastal cliffs (3.2–4.9% of each coastline, 100–300 m drops, drawn-water excluded). Supersedes v12.2 (below), preserved. |
| Prior: v12.2 | `.../rf1/heights_v12_20260919_v2/` — ALL ELEVEN SHEETS, candidate, every invariant green.** Implements R22: four lone tiers (60/25/10/5 → caps 3,185/3,800/4,300/5,000; percentile thresholds 0.93/1.49/1.73 stamps over 760 singles), the authored classification of all 65 multi-stamp components (10 uncircled ranges with segment-varying envelopes — ADQ-14 numbers; lone groups split into stated peaks; PO-1 purged), Kethara still the only ceiling sheet. LP base pipeline signed off R21; v12.0 and v11 superseded, preserved |
| Session handoff | `CEAROI_S7_HANDOFF_2026-09-19.md` (end of S6; lessons + next steps); backup: `backups/S6_2026-09-19/S6_docs_scripts_snapshot.zip` (192 files; data generations preserved in place) |
| Erosion status | **AUTHORIZED (R24: moderate; numba 0.67.0 installed, fixtures green under JIT) — NOT YET RUN.** S7 sequence: tile benchmark → LP pilot → visual sign-off → world. Previously: Kernels repaired + fixture-proven (`cearoi_erosion_v1.py`, 6 fixtures green vs the audit's synthetic basins: flats route via epsilon priority-flood, deposition cannot write protected cells with explicit blocked-mass budget, droplet velocity energy-consistent). Numba absent on this host (legacy kernel required it) — install ask in ADQ-5; pure-NumPy fallback works for fixtures/tiles |
| Polnaria world handoff | **REBUILT (heals F09/4.9):** `.../rf1/polnaria_world_20260919_v2/` from v12.4 elev + partition-v2 land + the R10-4 fitted projection via the metric library; off-grid 29.41% native-px (audit: 29.26%); v1 handoff superseded, preserved |
| LP-45 | authored: two normal lones (closes the R22 plate set; matched the interim default — no rerun needed) |
| Governing plan | `CEAROI_S6_PLAN_2026-09-19.md` (approved, R14-6) |
| Ruling chain | R2 → R3 → R4 (`ChatGPT/`) → R5 → R6 → R7 → R8 → R9 → R10 → R11 → R12 → R13 → R14 → R15 → R16 (root). No gaps: R9 written 2026-09-19 (retroactive record of 2026-09-18 ruling). |
| Source art | **FLAT hill-extent sheets (R16-1)**, all verified pixel-identical to mask frames; old textured art superseded and being removed |
| Review plates | LP: `.../rf1/plates_20260919_v2/`; world + anchor: `.../plates_20260919_v3/` (anchor FINAL per R18-1); ten sheet plates + LP pass plate: `.../plates_sheets_20260919_v1/` — published copies in `Review/overlays and ai output/` |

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
| `CEAROI_S6_HANDOFF_2026-09-19.md` | current handoff; its §3 corrections **applied 2026-09-19** (see below) |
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
