# Two D15 land outlets join the D01 coastal water grid

**25 November S0 annotation.** R117-3 requires fresh shelf geometry from authored sills, stages and marine provinces. The model wet-depth floor, v7 bed and incidental coarse destinations below are diagnostic references. [Updated marine route](../../LP_BUILD_PLAN_UPDATE_2026-11-24.md)

23 November 2026. On saved 8 and 16 km fixtures, both LP-E041/D15 outlets descend through 23 steps of the 50 m terrain to their mapped LP-E001/D01 ocean cells at exactly 0 m. The two receiving 250 m cells each contain 25 wet subcells. The guarded 2 km landward grade reproduces the expected outlet for all comparable native source posts feeding those two cells. The bank shape and the other local drainage destinations still need qualification.

| Guarded 2 km grade | 8 km fixture | 16 km fixture |
| --- | ---: | ---: |
| Native land posts draining to the two assigned outlets, matched / comparable | 12 / 12 | 23 / 23 |
| All native land posts with matching terminal / comparable | 16 / 20 | 42 / 70 |
| 250 m mixed land/water cells | 32 | 64 |
| New interior dry pits compared with the ungraded 50 m fixture | 0 | 0 |
| Starts losing ocean drainage | 0 | 0 |
| Largest absolute height change | 182.34 m | 182.34 m |
| Steepest edge touching a materially edited sample | 71.24° | 71.24° |

## What was built

The shared face has two native ocean exits and no mapped fjord, channel, ridge, lake or pass crossing. The windows center on those two exits. The 50 m land and the 250 m shelf share a Cëaroi metric frame and the same water footprint. The coarse water field records wet subcell count and stage. Seabed depth stays unknown. Grading is restricted to editable plain on the two named districts. Original C2 heights, native water classes, other land classes and other districts supply the fixed controls. [Contact and native paths](../mp22/map_r6/out/CONTACT.json) · [Source identities and tiles](build_r1/out/TILES.json)

The ungraded fixture interpolates C2 land heights, keeps protected footprints at their parent height and holds ocean at 0 m. The two band settings put the dry/ocean boundary at sea level between original native posts. All 192 native posts on the 16 km footprint reproduce the original control values exactly. Both settings reproduce the smaller grid on the larger footprint and reproduce saved heights when dispatched in halves in reverse order. The last dry samples on the two direct outlet paths fall from 21.73 and 21.45 m on the ungraded grid to 1.21 and 1.21 m on the guarded 2 km grade. [Saved geometry and controls](check_r1/out/READBACK.json) · [Dispatch and grade comparison](check_r2/out/QUALIFICATION.json)

## Failure and correction

The 2 and 8 km bands both preserved the two outlet starts. Tracing all comparable native posts feeding those outlets exposed the same loss on the larger grid. Native start (672, 2700) should end at ocean cell (672, 2690), but both graded fields sent it to (673, 2691). The change occurred despite zero newly created dry pits. Across the whole larger grid 3,310 and 3,913 fine starts respectively changed native terminal cell relative to ungraded interpolation. [Native catchment checks](check_r3/out/CATCHMENTS.json)

The repair uses the 2 km band, the smaller of the two tested bands. Where grading loses a previously correct assigned outlet, it restores the ungraded descent path and the eight neighboring comparisons that determine steepest descent. The larger grid required 412 protected fine cells, of which 57 changed by more than 0.00000001 m. The other 2,884 material grading edits survive. The same guard on the smaller crop gives exact overlap on every field. A separate implementation walked the saved results and confirmed every assigned outlet on both sizes. [Guarded tiles and paths](build_r2/out/GUARD.json) · [Independent readback](check_r4/out/FINAL.json)

A source post enters the terminal comparison only when both its native path and the fine terminal can be evaluated inside the fixture. On the 16 km tile 36 of 106 dry native starts were excluded by this edge check. Of the 70 comparable starts, 28 still differ from C2. The measured 71.24° edge and the 182.34 m adjustment require reference support or a narrower editable footprint before this grade can serve as a district carver. The two outlet crossings and 50-to-250 m wet-area handoff can already serve as integration fixtures.

## Which R13 depths can enter production

R117-3 requires fresh bathymetry built from the new coasts, province registry and authored controls. It preserves specified climate and habitability functions. It discards the old v7 shelf geometry. The previous restart instruction to use the masked rs22 tiles for integration gave v7 offshore heights too much authority. D-89 remains a reproducible diagnostic comparison. Its -8 m centers, first deeper centers and interpolated depths cannot constrain the fresh shelf. Minith's authored passage function is retained under the ruling. [R117-3](../../../../AUTHOR_RULINGS_2026-10-02_R117.md) · [D-89 diagnostic](../rs22/REPORT.md)

Two new R13 control extracts retain the native diagnostic route coordinates, exact 0 m stage and the single -170 m sill sample at each mouth. Their offshore bed is unknown throughout. Readback verified the sill against both saved mouth extents, excluded 269 and 121 legacy depths respectively, and reopened the new tiles with 496 and 3,888 unconstrained offshore samples. Those counts refer to the routes through the earlier -8 m points. The routes themselves are comparison transects. [Control extracts and source counts](check_r2/out/QUALIFICATION.json)

For the next marine fixture, register the applicable fresh shelf province and protected controls against the two native mouth masks before generating a 250 m bed. For land integration, keep the two outlets as regressions and score the remaining terminal discrepancies against C2 before reusing the grade elsewhere.

Six owned short tests used 14.159128 seconds. No production code changed. The full suite was not rerun. Attempt 27 and final sea polygons remain held. [Accounting](checkpoint/CHECKPOINT.json)
