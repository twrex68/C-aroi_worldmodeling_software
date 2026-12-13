# LP-F3 fork and tributary shores at 50 m

The revised right-hand panel follows orange arm o1605 into main fjord 531 at 74.3993° N, 73.1864° E. Both panels use the same 26 by 22 km frame, 50 m cells, lighting, elevation colours and bed transect. The prior panel is pixel-identical to the author’s preceding view. The new elevation and stage raster covers all 228,800 cells. The new bay depth and the finer rock and tributary shapes are inferred from the adjoining terrain. This is a local review candidate. [Paired map](map_r7/out/F3-fork-v3-v4-comparison.png) · [Two-band terrain](F:/LP-terrain/terrain/fjord-review/LP-F3-531-v4-cb9b698c1d/candidate.tif)

The north bank has short inlets between rock noses. The southern side valleys open at different widths as they approach a shared submerged basin. Convergent land drainage shapes small recesses on the banks. The replacement reaches beyond the former straight edges of the data. It adds 102,530 heights across 256.325 km². Of the ground and bed already present in both panels, 42,444 dry cells and 69,206 submerged cells change by more than 0.1 m. [Physical construction](build_r8/out/BUILD.json) · [Method and sources](METHOD.md)

| Comparable line | Sharp sites before | Sharp sites after | 95th-percentile turn before | 95th-percentile turn after |
| --- | ---: | ---: | ---: | ---: |
| Shore | 19 | 8 | 49.8° | 32.2° |
| 25 m depth | 28 | 3 | 79.6° | 29.5° |
| 50 m depth | 32 | 1 | 71.7° | 22.2° |
| 75 m depth | 23 | 1 | 47.1° | 16.0° |

The measure counts turns greater than 45° across two 250 m chords and separates sites by at least 600 m. The preceding panel had 87.5 km of measurable shoreline on common ground. An intermediate smoothing pass reduced that to 70.8 km and two sharp sites. Restoring detail to the tributaries brought the delivered shoreline to 80.9 km and eight sites. The shared strip excludes previously missing cells. At the former two-cell seabed step on the transect, the adjacent elevation change fell from 51.92 m to 0.56 m. [Independent elevations, sections, water and curvature checks](check_r7/out/CHECK.json)

All six drawn features retain the coordinates of their source vertices within 1 cm. The three measured approaches have 3,195 connected in-frame stations. The bed at the drawn fork is −109.3192 m and the water level is 0 m. All 2,566 earlier protected water samples retain their stage. Numerical ownership identified 2,565 previously frozen rough bed samples as products of this same family. Their depths were regraded. The inherited depth at the drawn control and the fork depth remain exact. Every marine component in the crop reaches its boundary.

The shape of the east bay and the small recesses between the marked features remain interpretive. The local candidate has its own separate terrain, restart and GIS products. [Iteration and error readback](READBACK.md) · [Author ruling and bulk export](../br31/REPORT.md)

All 647 project contract tests passed with zero skips. The chart fixtures check the curved join, fixed stages and geometry on overlapping charts. The real-data readback also checks the dry flank of the southern spur, where a previous rendering treated the edge of an inland hollow as a shoreline. The lowest affected sample there is now 31.21 m above sea level. [Contract tests](suite_r1/out/TESTS.json) · [Chart fixtures](fixtures_r10/out/FIXTURES.json) · [ArcGIS map verification](viewmap_r2/out/MAP.json) · [Terrain and restart retention](export_r2/out/PUBLISHED.json)
