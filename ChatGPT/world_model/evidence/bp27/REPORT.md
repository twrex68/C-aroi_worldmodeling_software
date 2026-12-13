# LP terrain bindings for review

![Authored geology, native district outlines, measured plain proposals and labeled unresolved blocks across Lishan and Palantine](annotate_r1/out/LP_TERRAIN_BINDINGS.png)

Correct any block or instance by ID. Use the native block row and column on the right panel or an LP-E number from the district index. The left panel gives the corresponding planetary coordinates and a scale of 1,000 km at 10° N.

The left panel follows the author's geology to the native shores. Near Wuran and Osul the red fjord hatch crosses the yellow uplifted sea bed. The eastward rift has its own yellow hatch. Gray boundaries locate the 105 district instances. Stipple marks a difference between the drawing and a finer fjord or rift outline. The four shoreline levels and the Saral high-plains target use the author's 27 November ruling. Lake levels are in feet and the nearby regional upland is about 4,800 metres. The powered passage is a design requirement. [Author's words and targets](../hv27/RULING.md)

The right panel shows the six measured D09 outcomes over their original plain cells. The five purple boxes contain a total of **4,004 dry cells** still awaiting a local surface assignment. The 32 pink boxes are places where the measured slope exceeds the rolling-plain reference. Each box carries its native block row and column, counted from zero at the northwest corner. [Checked block table](../bd27/blocks_r1/out/BLOCK_BINDINGS.json)

| District | Block row / column | Unassigned dry cells |
|---|---|---:|
| LP-E025 | 19 / 64 | 698 |
| LP-E025 | 20 / 62 | 196 |
| LP-E025 | 20 / 63 | 79 |
| LP-E024 | 36 / 48 | 2,989 |
| LP-E019 | 44 / 22 | 42 |

The independent whole-sheet readback identified the exact source table. The map preflight reconciled the 3,184 owned blocks across the 105 districts, checked all 50 historical high-plain candidates, and fitted every coordinate label. The initial plate omitted the geographic locator, scale, latitude and longitude, and correction prompt. A third owned worker added these annotations and a lookup covering all 105 districts. The scale reproduces 1,000 km on the 10° N parallel using the signed LP registration and the 10,512.07 km planetary radius. Readback confirms the original proposal panel is pixel-identical. The final plate was inspected at 3,100 by 2,490 pixels. The three workers used 4.963323 seconds and one layout. [Independent inventory check](../bd27/check_r2/out/CHECK_BLOCKS.json) · [Geographic annotation and scale](annotate_r1/out/ANNOTATION.json) · [Original receipt](LAYOUT_BASE.json) · [Final layout receipt](LAYOUT_USE.json)
