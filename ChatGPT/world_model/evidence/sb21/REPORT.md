# Smoother D02 banks at LP station 5064

**25 November S0 annotation.** D-97 identifies the station 5064 face as eastern hinterland. The frontal-thrust fit stops at this pilot. The reference and fitted dimensions below cannot qualify a hinterland operator. Parent elevations and coarse sink labels describe the historical fixture. [Decisions D-91 and D-97](../../AUTHOR_DECISION_LOG_2026-11-15.md)

**21 November 2026, D-67.** Both tested bank strengths preserve the exact floor and seam catchments, fixed heights, required routes and terminal sinks. Both bring the steepest adjacent slope down to 30.00° from D-66's 66.23°. At full strength the 2 km section is 257.63 m wide and 80.97 m deep. The 4 km section is 259.28 m wide and 81.91 m deep. Attempt 27 is held.

## Measurements on the saved fixtures

| Bank setting | 2 km width | 2 km incision | 4 km width | 4 km incision | Steepest adjacent slope |
|---|---:|---:|---:|---:|---:|
| Saved attempt 26 | 167.19 m | 4.78 m | 874.36 m | 8.53 m | 11.67° small, 27.21° large |
| D-66 full strength | 255.42 m | 112.88 m | 257.00 m | 115.64 m | 66.23° |
| Smooth, half strength | 231.33 m | 58.83 m | 237.26 m | 62.09 m | 30.00° |
| Smooth, full strength | 257.63 m | 80.97 m | 259.28 m | 81.91 m | 30.00° |

The small fixture has 4,446 cells and the large fixture has 9,660. Each size independently produces the same two section measurements. The disabled path reproduces the saved terrain byte for byte. At either strength the two crops agree byte for byte on their entire overlap, and the larger crop retains the original outer annulus. Width is the distance between the first half-depth bank crossings. Incision uses the lower of the two outer shoulder medians. [Independent saved-field measurements](check_r1/out/CHECK.json) · [Earlier bank comparator](../cw21/REPORT.md)

The steepest step at half strength rises 28.82 m over 49.91 m. At full strength it spans 40.55 m vertically over 70.24 m between chart cells (2544,368) and (2545,369). Both are measured over all eight neighbor directions including the crop rim and its one-cell halo. At the exact location of the prior 112.20 m step, the new differences over 49.42 m are 18.86 m at half strength and 28.53 m at full strength. The saved terrain has a steeper edge in the larger crop's unedited surroundings, accounting for the two baseline maxima.

## Editable banks and drainage

The trial retains D-66's smooth bank footprint, 200 m bank ramp, float64 C2 parent and 110 m rise allowance. Its only varied setting is the requested fraction of that relief, 0.5 or 1.0. I chose a 30° maximum slope between neighbors as the engineering test for smoothing. It has no standing as a class threshold. The bounded solve minimizes squared departure from the requested height increments while keeping adjacent slopes within this ceiling. Fixed heights, the central floor and the crop rim hold. Across each catchment boundary, the original downhill neighbor must still beat a competitor across the divide. On required paths the original neighbor must beat every competitor. The remaining cells retain a strict descent. [Fixture implementation](fixture.py) · [Solver results and height identities](fixture_r1/out/FIXTURES.json)

At -100 m and +100 m from the saved LP axis, full-strength increases are 31.43 m and 9.16 m. D-66 could lift these same samples by only 8.82 m and zero. All 1,859 editable variables participated at each strength. The full-strength hypothesis exceeds the old 8 km toe envelope in 1,759 cells. This is a bounded test of a different front shape.

Independent readback reopened each of the six fields, recomputed physical steepest descent in the original attempt 26 surroundings and compared exact source-cell memberships. The floor retains all 65 original contributors (0.160342 km²) and the seam retains all 264 (0.651246 km²). A second check started from all 3,422,250 chart cells, including origins outside D02, and found exactly the same two memberships. All fixed heights and crop rims match the original bits. Every required path edge over 11,184 distinct nodes is identical, including the station trajectory and those for 60 current donors, 62 historical donors, both witnesses and both perimeter exceptions. All chart origins retain their original terminal among the 43 sanctioned sinks. Local receivers changed in 886 cells at half strength and 915 at full strength. [Route and catchment readback](check_r1/out/CHECK.json)

## Morphology and disposition

The half setting is narrower at both spans. The full setting supplies more incision and exceeds the Bauges 2 km conservative lower bound of 65.20 m. Both settings widen the 2 km section relative to the saved join, and both remain wider than the visible Bauges widths of 180.62 and 182.98 m. Its intermittent stream leaves the floor elevation unresolved, and the 4 km shoulder exclusions permit no finite minimum incision. The trial supports smoother banks with preserved drainage. Neither setting establishes a qualified D02 production shape. [Reference qualification](../cw21/REPORT.md)

Two owned workers completed generation and independent readback in 25.188 seconds under the standing short-test authority. No acquisition, layout, real generation or production-code change occurred. Attempts remain 26/26. [Resource close](checkpoint/CHECKPOINT.json)
