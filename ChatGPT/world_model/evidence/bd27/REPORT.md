# The LP map on native terrain blocks

The D-107 map now feeds the district production adapter. The 96-pixel block inventory covers 3,907 blocks, including all 3,184 blocks in the 105 named districts and 723 blocks of additional native land. The latter carry their map and geographic controls with an empty district owner. The inventory reconciles the original 28,020,279 land cells and 93.11 million km² of instanced area. The earlier roughly 6% difference from canon remains visible.

The dry-land binding denominator is 26,525,457 cells after removing water. Of these, 1,552,540 carry uplifted bed alone, 239,017 carry both uplifted bed and fjord, 1,131,782 carry surrounding high plains, 416,608 carry rift bed, and 4,262,896 carry fjord alone. The other 18,922,614 have no accepted D-107 bit. They can still carry another geographic rule. Forty-three blocks contain both yellow and orange ground on different cells.

The fine R78 rift boundary and R122 fjord district disagree with the drawing on 118,903 and 1,084,447 dry cells respectively. The published fields retain the original drawing, the agreed assignment and the feature awaiting reconciliation separately. Other coincident assignments survive. Open water receives no land relief. Twenty nested native requests through the district entry point recovered identical shared cells at ten locations, including two northern overlap witnesses. [Production request readback](dispatch_r1/out/DISPATCH.json)

The inventory joins 264 physical islands, 21 source basins and 16 receiving legs. Fifteen basins still require physical routes. The five historic high-plains candidates with some unassigned ground contain 4,004 such cells in total. Coordinates below use zero-based native block row and column.

| District | Blocks | Unassigned cells |
|---|---|---:|
| LP-E025 | (19,64), (20,62), (20,63) | 698, 196, 79 |
| LP-E024 | (36,48) | 2,989 |
| LP-E019 | (44,22) | 42 |

The 1,441 other historic D09 entries include 496 rolling, 650 lowland, 34 wet coastal, four mountain plain, 225 level interior and 32 steeper than the measured rolling bank. These entries are proposals where more specific geography leaves room. The historical table and readbacks below bind D-108 as of their source receipt. D-109 updates the lake and high-plain controls after this snapshot.

Use a gated `district-carver-lp-bindings-v1` request with `operation="bind"` and half-open `native_bbox=[y0,x0,y1,x1]` through `world_model.district_carver.execute`. The durable journal holds the exact per-cell fields and source identities. Operational terrain still requires class-specific relief, fitted fine contacts and routed receiving water. [Block table](blocks_r1/out/BLOCK_BINDINGS.json) · [Independent whole-sheet check](check_r2/out/CHECK_BLOCKS.json)

The first independent check compared the unrounded sheet sum with a total formed from 105 independently rounded districts. The corrected check reconciles each district to its published precision and reproduces the published sum. Both owner receipts and the first check's failure are retained.
