# Author rulings R75 (2026-09-23): the L8 pilot decisions

These rulings follow the Ela Tarëm pilot p5 (derivation 42; plate `ela_tarem_l8_plate.png`).

**R75-1 (ADQ-46): seeded meander noise on the routing COPY.**
- The problem: the smooth L3 coastal plains, whose height is set by distance to the coast, route
  rivers in straight parallel "comb" lines.
- The fix: add small, seeded, reproducible noise to the conditioned routing copy only, so plains
  rivers branch and meander naturally (R25-4; sinuosity target about 1.15–1.24 per R26).
- The noise comes from `cearoi_seeds_v1`. **Approved heights are never modified.** Lakes, ports,
  burned courses and reservoir interiors are excluded.

**R75-2 (ADQ-45): calibrate evaporation to the Earth anchor, with one lever.**
- The Priestley–Taylor coefficient is lowered from 1.26 until the same kernel, run on the Earth
  anchor, gives a land runoff ratio of about 0.35 (observed 0.35–0.41).
- The chosen value must stay within the published range for vegetated land (about 1.0–1.26).
- Stage A is re-run at the calibrated value, and the change is reported.

**R75-3 (ADQ-47): Ela Tarëm ruled lake 2 stays FRESHWATER.**
- Its climate supply (0.17 km³/yr) is below its open-water evaporation (0.65 km³/yr).
- L8 records the difference (~0.5 km³/yr) as an **author-sustained inflow** (spring or aquifer
  fed), declared in the report. It is not raised as an error flag.

**R75-4: the depression significance floor stays at 100 km².** Smaller depressions are terrain
roughness (the R19 variance), filled and passed through. Larger ones are judged by water balance
(R74-3).

**R75-2a (2026-09-23, amends R75-2): KEEP alpha = 1.26.** The calibration could not be met as written: sweeping one lever at a time on the Earth anchor, no physical value reached 0.35 (alpha 1.00 -> 0.304; soil capacity 50 mm -> 0.288; AET curve 1.0 -> 0.262). The author chose to keep the standard coefficient; Cearoi's land partition (runoff 0.403 / ET 0.597) already matches Earth's observed one, and the anchor gap is treated as a limit of the crude Earth table. Stage A of record: `l8_water_balance_20260923_v2_a2`. The refused v3 attempt (`l8_water_balance_20260923_v3_a3`, run.log only) is kept as the record of the refusal.

**R75-5 (the author, on the p6 plate): mountain valleys are BREACHED, not filled.** Verbatim: *"dont
fill mountain valleys with water, they should have some rivers, streams, and lakes, almost all of which
should have drainage paths through passes and down slopes. You've filled every mountain valley because
the scale of terrain is incorrectly reading them as closed since pixel resolution is still multiple
kilometers."*

Implementation (`c1_l8_route_sheet_v7` → **`v8`**):

- **Which depressions are breached.** A significant depression is breached when any of these holds:
  - its 2-px rim is at least 50% mountain classes (range, lone, hill, passes, valley; NOT rift);
  - its floor is at least 50% mountain classes;
  - its surroundings within 10 km are at least 25% mountain classes (v8).
- **What breaching means.**
  - The valley drains through its lowest pass: a forced through-flow, never endorheic.
  - Only a small valley lake (the floor plus 20 m) holds water.
- **What is unchanged.**
  - Lowland basins with plains floors and plains surroundings are still judged by water balance
    (R74-3).
  - Ruled lakes and the Riftlands (R15-6) keep their rules.
- **Ela Tarëm p8 results.**
  - 1,047 valleys breached; 26,855 valley-lake px.
  - Endorheic share 17.9% → 13.4%.
  - Terminal-lake px 201,884 → 75,618.
