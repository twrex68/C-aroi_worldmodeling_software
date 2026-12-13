# Full LP 50 m footprint and storage

The current LP building mask contains **91,569,281 km² of dry land**, including islands. That corresponds to **36.628 billion 50 × 50 m samples** before boundary clipping, local refinement and tile overlaps. The measurement used the native 7,572 × 8,192 partition, the production definition of dry ground and the registered Cëaroi sphere with a 10,512.07 km radius. A second reader reconstructed the area directly from the source classes and the exact latitude-to-area conversion. The sheet extends from 81.65° N to 11.05° S across 100.83° of longitude. It spans 17,008 km north to south. Its east-west width varies from 2,688 km at the northern sample row to 18,156 km at the southern row. The sheets use local metric construction frames. These are area-equivalent counts rather than the dimensions of one rectangular fine raster. [Footprint and all measurement inputs](measure_r1/out/CAPACITY.json)

## Land, sea and disk

| Quantity | Measurement |
|---|---:|
| Native dry land cells | 26,525,457 |
| Native class-0 marine water | 133,348,995 km² |
| Other native water classes and lake exclusions | 4,759,333 km² |
| One uncompressed float32 dry-land height layer | 146.511 GB |
| One uncompressed float64 dry-land height layer | 293.022 GB |
| Float32 heights and one byte per dry-land receiver | 183.139 GB |
| Previous 100 bytes per cell planning scenario on dry land | 3.663 TB |
| Current allowance at the preceding hc27 close | 1.130 GB |

The marine extent above covers the registered sheet’s complete class-0 area. The shelf footprint and deep province extent still require their own assignments. A single float32 water-bed field would use 0.533 GB if that whole marine extent were deep at 1 km or 8.534 GB if it were all shelf at 250 m. Neither endpoint supplies a shoreline or a bathymetric model.

The deployed disk reserve of 64 GiB left 364.30 GB on C, 2.932 TB on D, 35.66 GB on E and 11.086 TB on F at measurement. F can accommodate the previous 100 bytes per cell planning case on dry ground. The production destination, retention budget, checkpoint copies, local refinements, hydrology, working halos and marine deliverables determine actual use. Two measured analytical 50 m plain checkpoints compressed to 14.26 and 14.77 bytes per cell for the entire saved payload. Other LP terrain classes can compress differently. The 50 GB storage-audit cadence remains in effect. Float32 and float64 figures are capacity scenarios, not a precision change. [Existing resource scenario](../../LP_BUILD_PLAN_UPDATE_2026-11-24.md) · [Project accounting baseline](../hc27/checkpoint/CHECKPOINT.json)

## Dispatch coverage

The inventory lists **3,849 native windows containing dry land**, including all 105 instanced districts and 723 windows lacking a block-level district assignment. The latter contain 841,434 dry cells and 3.059 million km². The earlier 3,907-block geographic inventory also lists instanced or legacy windows without current dry land. The old `land_final` mask counts 96.225 million km². The new dry count follows active native classes and named lake exclusions, using exact spherical row areas. R44-4's mainland definition differs from this continental sheet including its islands. [Dry work windows and their individual metric areas](measure_r1/out/WORK_WINDOWS.json) · [Earlier geographic inventory](../xp27/REPORT.md)

A dispatch request can be extracted with `python -m world_model.lp_sheet_capacity WORK_WINDOWS.json 24/74` and passed to the normal district builder under its obligations declaration. Three requests reached its normal entry and resumed identically. Block 7/54 preserved 352 dry samples in a window without a district-level owner. Block 24/74 supplied the signed river/plain interface. Block 69/34 preserved all 9,216 dry samples in LP-E066. Saved land masks matched independent native source slices exactly. [Dispatch readback](dispatch_r1/out/DISPATCH.json)

These windows index geographic and class binding requests; trunk-rooted tiles determine exclusive 50 m ownership, river seams and shared heights. The generic full-window height operation still requires physical operators, regional elevation inputs and connected receiving grades. P12 and P14 already demonstrate this ownership on bounded native reaches. The D-115 plain bindings and new 24/74 channel-stage construction supply inputs at their covered locations. This preflight wrote no final elevation cells. [Trunk tile verification](../tt27/REPORT.md) · [Current plain binding](../pb27/REPORT.md)
