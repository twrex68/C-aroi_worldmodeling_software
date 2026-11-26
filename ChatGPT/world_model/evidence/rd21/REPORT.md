# Catchment-preserving D02 bank at station 5064

**25 November S0 annotation.** D-97 identifies the station 5064 face as eastern hinterland. The frontal-thrust fit stops at this pilot. The reference and fitted dimensions below cannot qualify a hinterland operator. Parent elevations and coarse sink labels describe the historical fixture. [Decisions D-91 and D-97](../../AUTHOR_DECISION_LOG_2026-11-15.md)

**21 November 2026, D-69.** Independent readback on both bounded fixtures gives **182.68 m width and 65.30 m incision at both 2 and 4 km**. The steepest eight-neighbor edge is **29.9999938824°**, a 40.5547 m elevation change over 70.2428 m. The fixed heights, required routes, contributing cells and terminal assignments pass on the saved fields. Attempt 27 remains held.

| Saved 5064 section | 2 km width | 2 km incision | 4 km width | 4 km incision |
|---|---:|---:|---:|---:|
| D-68, 50 m ramp | 256.43 m | 80.97 m | 258.01 m | 81.91 m |
| D-69, verified fit | 182.684818 m | 65.300000 m | 182.684818 m | 65.300000 m |

## Which constraint limited width

D-68 required the *original* downstream neighbor of each ordinary divide cell to beat all neighbors in other catchments. The new diagnostic reproduced the original constraint matrix and its width bound on both fixture sizes. Each row was identified as a slope cap, named-path descent or choice, ordinary original descent, or ordinary divide choice. Removing the ordinary descent rows in the bound calculation still gave 229.78 m minimum width at 65.2 m incision. Omitting the ordinary divide-choice rows gave a lower bound of 112.06 m. That relaxed bound alone establishes no feasible terrain. [Constraint comparisons and certificate rows](check_r1/out/DIAGNOSIS.json)

The constrained bank test lets an ordinary divide cell use any strictly descending neighbor belonging to the correct catchment and terminal, provided it beats every competing neighbor across the divide. Named paths retain their original downstream choices. Alternative receiver choices are confined to a 13 by 13 cell patch centered on the station. Shoulder adjustments use the existing bank footprint. In total 1,859 heights change from D-68 on each fixture. The 50 m bank ramp, C2 lower bound, 110 m room above C2, fixed center and 30° slope cap are retained. For example, cell (2543,374) now drains east to (2543,375). Its original receiver was (2542,375). Its final destination and both contributing sets are preserved. [Bounded selection and saved terrain identities](fixture_r3/out/TRIAL.json) · [Independent receiver readback](check_r3/out/CHECK.json)

## Fit and limits

The first setting kept D-68's 80.97 m and 81.91 m incisions. The local solver found its crossing constraints infeasible on both crops. The tested crossing positions, spacing and patch restrict that result. [First setting](fixture_r1/out/TRIAL.json)

For the second setting I chose **65.30 m**, 0.10 m above the requested 2 km minimum. The weaker shoulder medians on both spans were fitted to that elevation difference from the fixed floor. The solver then selected admissible divide receivers and half-depth crossings within the requested width interval. This explains the nearly equal measurements at the two spans. The final banks are at -95.185 and +87.500 m from the centered floor. The crossing offsets and widths in the table were interpolated from the reopened heights, independently of the fitting code. The bound from D-68 still applies to its original-receiver formulation. This experiment establishes feasibility at one station with fitted shoulders. Untuned stations and class-wide morphology remain unverified. [Shoulder construction](shoulders.py) · [Final fixture measurements](check_r3/out/CHECK.json)

The first saved result for this setting measured 182.00 m wide, but its steepest edge measured 30.00000000000051°. It is retained as a failed slope check. Repeating the same setting with the existing 0.00001 m numerical reserve on permitted edge rises selected a different admissible crossing and put the saved maximum strictly below 30°. The older candidate was rejected at full precision. [Rejected readback](check_r2/out/CHECK.json) · [Final readback](check_r3/out/CHECK.json)

## Saved-height and route checks

The 4,446- and 9,660-cell fixtures match byte for byte on their overlap. The larger fixture also reproduces the entire original outer annulus. Disabling the change reproduces the saved D-68 field on each crop, including its file hash. All primary fixed heights and crop rims match, including 309 protected samples on the small crop and 441 on the large one. The centered floor remains 473.971774 m. All 11,184 nodes on the required paths retain their original receivers. Those checks cover all 60 current seam donors, 62 historical donors, both perimeter exceptions, both witnesses and the station trajectory.

The exact same 65 cells feed the floor (0.160342 km²) and 264 feed the seam (0.651246 km²). The independent test also considered starts outside D02. All 3,422,250 chart origins reach their original terminal among the same 43 sanctioned sinks. [Saved-field and catchment verification](check_r3/out/CHECK.json)

Six owned workers used 64.969 seconds. The infeasible first setting and the numerical repeat are inventoried and charged. The work used standing short-test authority. No production binding, layout, acquisition or real attempt was released. Attempts remain 26/26. [Resource close](checkpoint/CHECKPOINT.json)
