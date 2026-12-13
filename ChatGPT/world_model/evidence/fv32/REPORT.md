# LP-F3 dry-wall relief after the 85% review

The review covers the same 26 by 22 km around the junction of fjord 531 and arm o1605. The base is the exact v4 raster assessed by the author. The revised ArcGIS map opens on the contour-free shaded relief. Both versions also have optional elevations with the 100 m land and 25 m bed contours. The overviews preserve the earlier cartography. The enlargements show the same 6.5 by 3.25 km of the southwest wall under identical light without contour ink. [Comparison](map_r3/out/F3-fork-v4-v5-comparison.png) · [Native shaded relief](map_r3/out/F3-fork-v5-shaded-relief.png) · [Terrain and stage raster](F:/LP-terrain/terrain/fjord-review/LP-F3-531-v5-14a4da0f00/candidate.tif)

Two physical causes were measurable on the southwest wall. The rough cut concentrated runoff along one of eight directions. It also extended the angle set by a narrow rock band across several kilometres of hillside. The second effect accounted for more of the repeated marks in the source-term test. The revised relief uses a broader shoulder to set that grade, allows runoff to spread across open rock faces and concentrates incision in convergent hollows. The independent chart check covers two sizes. [Term measurements](probe_r2/out/TRACE.json) · [Construction method](METHOD.md) · [Chart verification](fixtures_r3/out/FIXTURES.json)

| Readback | v4 | v5 |
| --- | ---: | ---: |
| Directional response at the strongest v4 sites on the southwest wall | 1.976 | 1.417 |
| 90th-percentile directional response over that wall | 1.277 | 0.987 |
| Fine-scale relief in the same measurement band, RMS | 8.15 m | 6.43 m |
| Standard deviation of kilometre-scale dry interior relief | 259.89 m | 259.84 m |
| Dry depressions exceeding 5 cm at the bottom cell | 33 | 15 |

The readback compares the same 24,486 interior land cells on the southwest wall. At the previously strongest sites the directional response falls 28.3%. This measure can also respond to naturally aligned rock. Some fine relief softens alongside the artificial striations. Across the wider panel, kilometre-scale relief changes by 0.78 m RMS. The median dry-cell height change is 4.34 m and the 99th percentile is 20.91 m. All 15 remaining dry depressions were already present at this threshold. The old shoreline, all 129,565 submerged bed and stage samples, the six marked features and the fork bed at −109.3192 m agree. [Independent readback](check_r3/out/CHECK.json)

All versions were checked against the same v4 ground. The first trial altered runoff and subcell coast distance and made only a small improvement on the southwest wall. The second added convergence-sensitive incision and a drainage repair. The third includes the independently identified grade correction and protects the depth of shallow inherited depressions. The first component probe disagreed with the old carver in the outer halo because it used different boundary conditions for the Gaussian filters. The second reproduced the original heights. The first native-PNG export reused a local image variable. The corrected exporter reopens the image and its GIS layers before release.

The author's 85% assessment describes v4. R94-1 and R125 bind the regional upland, R25-4 and D-118 bind the marked geometry, and D-122 and D-124 record the earlier reviews. D-125 records the current direction. This candidate remains local to the fork. [Registry readback and export](../br32/REPORT.md) · [ArcGIS readback](viewmap_r1/out/MAP.json) · [Immutable terrain and restart export](export_r1/out/PUBLISHED.json)

All 647 project contract tests passed with zero skips. [Full suite](suite_r1/out/TESTS.json)
