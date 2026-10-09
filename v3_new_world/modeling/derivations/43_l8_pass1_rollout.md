# Derivation 43: L8 hydrology, pass 1, whole world (2026-09-23)

**Authority:** R74, R75, R76 (method and rollout), R77 (Carrand falls), R78 (Riftlands rim), R79 (climate flag),
R80 (Riftlands hydrology). Every run is tracked (R73-1); every generation carries a PROVENANCE.json.
**Summary:** `rf1/l8_pass1_summary_20260923_v1/SUMMARY.md`.

## Generations of record (pass 1)

| sheet | generation | driver |
|---|---|---|
| 8 stage-1 sheets | `l8_routing_20260923_v8_r1_<slug>` | v8 |
| Ela Tarëm | `l8_routing_20260923_v8_p8` (the approved pilot) | v8 |
| LP | `l8_routing_20260923_v15_r7_lp` | v15 (authored rim, falls, R80) |
| Polnaria | `l8_routing_20260923_v11_r3_polnaria` | v11 (azeq geometry) |
| world-only islands + Titha | `l8_world_islands_20260923_v1` | stitch-grid router |
| forcing | `l8_water_balance_20260923_v2_a2` (stage A, α 1.26) | kernel `cearoi_hydro_v2` |

Drivers v8→v15 differ only where a later sheet needed it:
- v9: geometry interface.
- v10: paths plus the aquifer rule.
- v11: self-crossing course rasterizer.
- v12: R80 divide and windows.
- v13: falls capture.
- v14: binding capture.
- v15: capture applied last, distinct rivers.

For the eight stage-1 sheets and Ela Tarëm the numerics equal v8, because none of them has a Riftlands. Each version is
kept.

## World results (11 sheets, 390.9 M km² of land)

| sheet | runoff ratio | endorheic % | largest river m³/s |
|---|---:|---:|---:|
| LP | 0.474 | 8.6 | **117,076** (Carrand falls) |
| Ela Tarëm | 0.358 | 13.4 | 37,782 (ET-61) |
| Kal Ushar | 0.389 | 3.9 | 18,141 |
| Kethara | 0.421 | 5.2 | 13,924 |
| Karas Guran | 0.393 | 18.9 | 12,322 |
| Kal Torith | 0.601 | 0.0 | 10,896 |
| Alturasia | 0.331 | 5.4 | 9,659 |
| Arisca-Ulthwain | 0.284 | 3.9 | 7,382 |
| Sironia | 0.661 | 0.0 | 7,030 |
| Maris | 0.590 | 0.0 | 3,435 |
| Polnaria | 0.186 | 24.3 | 189 |

- **Endorheic, area-weighted: 9.1%** (Earth ~20–25%).
- **Salt-basin watch (R76-1):** 2,316 terminal basins, of which 104 evaporate ≥ 1 km³/yr; total terminal inflow
  952 km³/yr.
- **Largest salt basins:**
  - Ela Tarëm eastern lowland: 172 km³/yr, a 148,000 km² terminal lake;
  - then Kal Ushar, Karas Guran and Arisca-Ulthwain at 51–56 km³/yr (about Aral scale).
- **Mass balance** closes on every sheet; every network is acyclic.
- **Islands:** Titha (~979,000 km², P 3,718 mm/yr) has a largest river of ~5,900 m³/s, but its network is schematic
  (64-km cells; the R45 regional tier is still owed).

## LP specifics

- **Carrand (R77-1):** inflow 11,717 km³/yr, open-water evaporation 5,426, outflow ~117,000 m³/s over the falls at
  62.57°N 73.46°E (8.7 km, 88 m sill).
  - *Declared limitation:* the per-phase lake buffering lets the falls fall to ~3 m³/s in one phase. A lake this size
    really smooths its outflow; lake storage routing is a pass-2 item.
- **Riftlands (R80):**
  - The rim is a divide: surrounding rivers route around it.
  - **Three captured falls** (R80-3; sites 1, 2 and 4 of `l8_rift_falls_candidates_20260923_v1`):
    - E: 2,598 m³/s, ~995 m crest-to-floor;
    - W: 394 m³/s, ~918 m;
    - WSW: 117 m³/s, ~734 m.
  - **Two aquifer systems:**
    - west (Noxa + Inferma): 191.9 km³/yr;
    - centre-east (Eterna + Arctinis): 295.3 km³/yr.
  - The printed per-site "drop" in the v15 log measures to the canyon-wall top; the crest-to-floor drops above come
    from the candidate survey.
  - Cosmetic: the floor's own channels run in straight lines (flat floor, no meander noise inside); a pass-2 item.

## Flags carried to the next L4–L8 pass (R79-2)

1. **The deficit great lakes (R79-1):**
   - Arisca-Ulthwain 5/5, Karas Guran 5/5, Alturasia 5/5, Kethara 1 and Maris 1;
   - plus **LP lake 4** (inflow 135 vs evaporation 587 km³/yr).
   - The feedback target is great-lake evaporation, recycling and the interior moisture budget.
2. **Lake storage routing**, so great lakes smooth their outflow.
3. Meander noise inside the Riftlands floor.
4. The Titha regional tier (R45).
5. The Earth-anchor gap (R75-2a: 0.246 vs 0.35–0.41), which may revisit the kernel.
6. The plains "fan" patterns that remain where the L3 plains are cones about convex coasts.

## Host

- Several native crashes in this block (0xC0000005, 0xC0000409, crashes inside numba's compiler) were retried; the
  failed attempts are kept.
- One self-inflicted failure: overlapping tracked runs failed Arisca's complete attempt. `c1_tracked_run_v2` now skips
  folders another run owns. Tracked runs are run strictly one at a time.
