# R117-9 Endorheic-Slot Decision Summary

Built by the scoped S13 builder (candidate plates + CSV only; the integrator
reviews, the author decides). Plan `CEAROI_S13_FINAL_TERRAIN_PLAN_2026-10-03.md`
r2 §2.1 H3; rulings R117-9 (the rule) and R126 (the continent splits used here).

## The rule (R117-9, RULING)

Every closed mountain basin over 1,000 km² gets a designed outlet valley, EXCEPT
at most ONE large basin per CONTINENT may stay endorheic with balanced
inflow/evaporation. The author picks the kept basin (or none) per continent --
nothing below is a ruling; every recommendation is [PROPOSED] only.

## Reading guide

- One decision plate per sheet (11 PNGs; `farhold_group` has zero mountain-enclosed
  basins ≥ 1,000 km² and is skipped, per the brief).
- Each basin is labelled Cn = its volume rank within ITS continent (largest = C1).
  On the two split sheets (LP, Ulthwain/Arisca-Ulthwain) the plate prefixes the
  label with the continent's initial (L/P, U/A) so two basins don't both read "C1";
  the CSV keeps the plain Cn form the brief specifies.
- Exempt basins (hatched, slate-blue) are NOT open candidates for this decision:
  Alturasia's ALTB (R124-2 low basin) and LP's 5 Riftlands sub-basins (Palantine
  side only -- `integrity_basins==1` over the full footprint in every case found).
- `proposed_recommendation` in the CSV: `KEEP` (this is the one basin the mechanical
  rule below would keep), `open outlet` (give it a designed outlet valley), or
  `n/a (exempt)` (already settled, not part of this decision).
- **Recommendation rule [PROPOSED]:** per continent, recommend the largest-volume
  NON-EXEMPT basin as the natural keep-candidate; recommend NONE where that basin's
  AREA is under 2,000 km² (small enough to open cheaply). Alturasia is reported, not
  recommended: its one slot is already settled by R124-2 (ALTB/basin 2610, which is
  also incidentally that continent's largest basin by volume).
- **Water balance column: SKIPPED for all 14 continents.** See § below.

## The 14 continents

| Continent | Sheet | Basins ≥ 1,000 km² | Exempt | [PROPOSED] recommendation |
|---|---|---:|---:|---|
| Ela Tarëm | ela_tarem | 22 | 0 | KEEP C1 (id 1985, 32,373 km²) |
| Alturëasia | alturasia | 54 | 1 | NONE (slot already filled by R124-2 / ALTB) |
| Kal Torith | kal_torith | 22 | 0 | KEEP C1 (id 23, 4,941 km²) |
| Kal Ushar | kal_ushar | 19 | 0 | KEEP C1 (id 204, 89,144 km²) |
| Karas Guran | karas_guran | 27 | 0 | KEEP C1 (id 6694, 54,542 km²) |
| Kethara | kethara | 14 | 0 | KEEP C1 (id 5282, 21,427 km²) |
| Maris | maris | 8 | 0 | KEEP C1 (id 2, 11,146 km²) |
| Polnaria | polnaria | 23 | 0 | KEEP C1 (id 2598, 42,491 km²) |
| Sironia | sironia | 3 | 0 | KEEP C1 (id 35, 2,073 km²) |
| Lishan | lp | 7 | 0 | KEEP C1 (id 918, 10,162 km²) |
| Palantine | lp | 14 | 5 | KEEP C1 (id 7515, 9,696 km²) |
| Ulthwain | arisca_ulthwain | 14 | 0 | KEEP C1 (id 2963, 21,046 km²) |
| Arisca | arisca_ulthwain | 12 | 0 | KEEP C1 (id 1755, 440,146 km²) |

Farhold (sheet `farhold_group`): 0 basins ≥ 1,000 km² -- no plate, no row needed.

## Water balance: why it was skipped

SKIPPED for all 14 continents. l8 routing (rf1/l8_routing_20260924_v16_p2d_*) exists for ONLY ela_tarem among the 11 sheets -- zero coverage for the other 10 sheets (and so for Lishan/Palantine's and Ulthwain/Arisca's non-ela_tarem halves). The one generation that does exist was run on heights_v14_20260921_v2 (pre-S12 terrain, superseded many rebuilds ago) with air2d/precip inputs the report itself labels 'EXPERIMENT ... never for production' (R66-6). The npz keys (P_mm_yr, aet_mm_yr, Q_ann_m3s, reservoir, ...) ARE self-describing, but applying that stale, pre-production routing to the CURRENT (20261001_c2) basin geometry would read numbers from a different, long-superseded surface onto today's candidates -- exactly the kind of semantic guess the brief says not to make. No water-balance column is reported.

## Exempt-basin detail

- **Alturasia / ALTB:** basin id 2610 overlaps the R124-2 low-basin mask
  over 128,367 of its 193,625 footprint pixels
  (~66%); it is also Alturasia's largest basin by volume, so the mechanical rule
  would have picked it anyway -- R124-2 just means that pick is already settled, not
  open for this decision.
- **LP / Riftlands sub-basins (Palantine only):** 5 basins are wholly (100% of
  footprint) inside `integrity_basins==1` (the drainage-integrity producer's own code
  for "Riftlands sub-basin", confirmed by reading `l3_drainage_integrity_v4.py`, not
  guessed): ids 332, 1313, 1398, 2075, 2400.
  No separate Sil-crater mask exists in `rf1/`; the project's own code treats Sil
  craters as windows INTO the Riftlands aquifer system (R80-2), so this Riftlands flag
  is read as covering the crater exemption too -- flagged here as an assumption, not
  verified against an independent crater layer.

## Files in this delivery

- `endorheic_candidates.csv` -- one row per basin (239 rows, 14 continents).
- `candidates_by_continent.json` -- the same data grouped by continent (feeds the plates).
- `<slug>_endorheic_decision_plate.png` -- 11 plates (one per sheet).
- This file.
