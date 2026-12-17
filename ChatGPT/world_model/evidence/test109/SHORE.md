# Current lake masks and signed depths

The LP pure geography drawing defines wet extent. Named pool assignments reuse the net82 partition. The four D-109 surfaces and overlapping relative depths were read from hash-checked inputs. The numerical test extended depths only through connected cells of the same lake, tapering incoming depths toward shore. All four assigned masks had complete donor support. The drawing crop still contains 361 blue pixels outside the body classification. No bed was supplied to those pixels. The 21 disputed crossing cells from north108 are dry in this diagnostic.

| Lake | Stage m | Retained samples | Removed | Added | Mean m | Target m | Added area share | Mean needed in added area m |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Carrand | 914.4 | 972090 | 19568 | 50701 | 678.74 | 700 | 4.69% | 489.50 |
| Wuran | 874.776 | 137429 | 3599 | 18033 | 451.84 | 500 | 11.85% | 426.69 |
| Osul | 853.44 | 106963 | 3566 | 50229 | 340.03 | 500 | 34.18% | 473.75 |
| Saral | 1280.16 | 50595 | 2318 | 1647 | 302.35 | 300 | 3.16% | −67.97 |

Holding the overlapping depth integral fixed, subtract it from the target volume and divide by new area. Saral's retained contribution alone gives 302.15 m over the entire new lake. Exact recovery of 300 m requires adjusting some retained depths. The profile flags rounded targets. This discrepancy concerns exact numerical fit only. The other three pass the arithmetic bounds, which say nothing about realistic bed shape. Osul extends 331 propagation rings and the new area averages just 5.79 m under this rule. Reject shallow propagation as a general reconstruction method. Check pool boundaries and reconstruct the full depth field with retained shapes as guides, maintaining stages, maximum depths and navigation requirements. No signed bed was replaced.

See shore_r1/out/shore.csv and control.json. The independent bounds calculation completed before an unrelated variable collision in erosion_r2. Its bounds.csv is retained. The re-runnable bounds.in uses distinct names for the overlap mask and lower bound.
