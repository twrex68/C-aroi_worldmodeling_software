# Derivation 42: L8 hydrology, stage A and the Ela Tarëm pilot (2026-09-23)

**Authority:** R74-1…4 (ADQ-41…44), R73-1 tracking. **Dossier:** `CEAROI_L8_DOSSIER_2026-09-23.md`.
**Status:** the pilot awaits the author's plate check. Nothing has been rolled out.

## Code (every run went through `c1_tracked_run_v1`; PROVENANCE.json in each generation)

| file | role |
|---|---|
| `cearoi_hydro_v1.py` → **`v2`** | toa_phase_mean (orbit code of air2d v4), Priestley–Taylor PET (FAO-56 radiation terms), snow + soil + groundwater + glacier bucket (numba), correct Fu. v2 adds the glacier steady state |
| `c1_l8_water_balance_v1.py` → **`v2`** | stage A on the 656×1312 climate grid, Earth anchor, Fu check |
| `cearoi_route_v1.py` → **`v2`** | priority flood (deterministic), steepest-descent receivers (acyclic by construction), Kahn order, 16-phase accumulation with periodic reservoir buffering, Strahler. v2 adds one-way lake gates |
| `c1_l8_route_sheet_v1…v5.py` | stage B driver; each version fixed a defect the previous pilot exposed (below) |
| `c1_l8_plate_v1.py` | review plate (house relief + rivers by class, endorheic, terminal and ruled lakes) |

## Stage A (`l8_water_balance_20260923_v2_a2`)

| | Cëaroi land | Earth observed |
|---|---:|---:|
| P (mm per 620-Ed year) | 1,335 (775 per 360 Ed) | |
| PET | 1,629 | |
| AET | 796 | |
| Q | 538 | |
| runoff ratio Q/P | **0.403** | ~0.41 |
| ET ratio | **0.597** | ~0.59 |
| effective Fu ω | 2.29 | ~2.6 |

- Q/P falls monotonically to 0 in the dry limit. This is the legacy defect (F12) reversed.
- Budget closure improved from 251 mm (a1) to 9 mm (a2, glacier steady state).

**Earth anchor, run through the same kernel:**
- It reproduces Fu ω (2.84 vs ~2.6).
- Its runoff ratio is **0.246 against 0.35–0.41 observed**, with a crude zonal Earth table.
- Candidate causes:
  - Priestley–Taylor's α = 1.26 overstates wet-tropics ET (at 5°: Q/P 0.29 vs ~0.45 real);
  - the zonal Earth table is too coarse.
- **This is not tuned; it is open as a calibration question** (ADQ-45).

## Pilot: Ela Tarëm (p1 → p5), defects found and fixed

| run | defect found | fix (new version) |
|---|---|---|
| p1 | lake seal made a **two-way** wall, cutting the lake off from its own catchment (bowl filled to 4.8 km) | route v2: one-way gates, entered only from the lake side |
| p1 | 699,579 depressions, median **1 px** (R19 roughness); 64% "endorheic" | driver v2: significance floor A_SIG = 100 km² |
| p2 | ruled lake merged with adjacent depressions; exit in the wrong place (inflow 0.02 km³/yr) | driver v3: each ruled lake its own reservoir |
| p3 | course rasterizer left **2-px gaps**, breaking the burned ET-61 channel | driver v4: 8-connected rasterizer with an assertion |
| p4 | lake-edge pixels bypassed the exit, so no lake evaporation (ET-61 carried 55,907 m³/s) | driver v5: reservoirs as nodes |

## p5 result (`l8_routing_20260923_v5_p5`, plate `ela_tarem_l8_plate.png`, copied to `Review/overlays and ai output/`)

- **Land:** 16.56 M px (≈51 M km²). P 1,799 mm/yr, runoff ratio 0.358.
- **Mass balance** (km³/yr): runoff 35,561 = sea 33,039 + terminal 425 + reservoir evaporation
  2,097. The network is acyclic.
- **Lake 1:** inflow 3,004 km³/yr, open-water evaporation 1,162, **outflow 34,388 m³/s via
  ET-61**. The mouth (−57.6°, 351.2°) carries **36,798 m³/s**, with phases ranging 8,713–73,541.
  The next largest rivers are 21,919 / 14,618 / 11,251 m³/s (equatorial NW).
- **Endorheic by water balance:** **17.9% of land** (Earth ~20–25%). The endorheic areas are the
  drier eastern basin-and-range and the dry subtropical interior.
- **Reservoirs:** 2,068; 1,037 spill and 1,031 are endorheic.
- **FLAG (R74-3): ruled lake 2** (77 px) receives 0.17 km³/yr against 0.65 km³/yr evaporation. It
  cannot sustain an outflow.
- **Visual finding:**
  - The smooth L3 coastal plains (height set by distance to coast) produce straight, parallel
    "comb" rivers.
  - The rivers are faithful to the approved terrain but not natural (R25-4).
  - A fix would touch only the conditioned routing copy, never the approved heights (ADQ-46).

## Addendum: R75 decisions and pilot p6 (`l8_routing_20260923_v6_p6`)

### R75-2 / R75-2a: calibration refused, standard kept

The one-lever calibration of the Earth anchor was run (`c1_l8_water_balance_v3.py`). It **refused**,
because the 0.35 target is unreachable in the published range:

| lever | Earth-anchor runoff ratio |
|---|---:|
| baseline | 0.246 |
| alpha 1.00 | 0.304 |
| soil capacity 50 mm (scratch sweep) | 0.288 |
| AET curve 1.0 | 0.262 |

At alpha 1.00, Cëaroi's own runoff ratio would have been 0.459 (against 0.403).

The author kept **alpha 1.26**. Stage A of record is `v2_a2`. The refused run's log is kept.

### R75-1: meander noise (`c1_l8_route_sheet_v6.py`)

**How it works:**
- Reservoirs are identified on the un-noised copy.
- Seeded smooth noise is added to a second routing copy:
  - seed 20260918, keys (slug, "l8_meander", octave);
  - octaves 6 / 15 / 40 km;
  - amplitude 0.5·g·15 km, capped at 25 m.
- Excluded from the noise: reservoirs (+3 px), lakes, rings, ports and courses.
- On Ela Tarëm, 14.9 M px were noised (p50 1.9 m, p99 25 m).

**Result:**
- Main-stem reach sinuosity (100 km reaches, 10 largest rivers): **p50 1.234** (p25 1.14, p75 1.33),
  against the R26 target of ~1.15–1.24.
- Max Strahler order rose from 6 to 7, as trunks merge.
- Endorheic share (17.9%), lake balances and mass balance are unchanged, so the noise created no
  basins.

### R75-3: ET lake 2

Lake 2 reports a 0.479 km³/yr author-sustained inflow (spring/aquifer). It is no longer flagged.

### Plate

`ela_tarem_l8_plate.png` (p6), with a copy in `Review/overlays and ai output/`. The pilot awaits
the author's sign-off before rollout.
