# SHOALS bed bridge at the Corprey outlet

**22 November 2026, D-78.** The SHOALS survey supplies return-supported bed elevations at all 20 previously missing outlet stations. Together the three surveys cover the entire outlet line from 116 to 250 m. The first shelf cell still has 199 unsupported wet bins and a measurable vertical difference between surveys after datum conversion. The check produced reference evidence for the coincident 6 and 12 km fixture footprints. Attempt 27 and final sea polygons remain held. [Earlier lidar and multibeam check](../hs22/REPORT.md)

## Centerline

The tile index identifies one July 5, 2017 file intersecting the padded gap. Its 247,836 returns include 26,594 nonwithheld class 40 bathymetric returns. The 20 station checks used the existing 2 m maximum between the station's 1 m bin center and an occupied bed-bin center. The largest such distance was 1.414 m. The largest independent distance from a station to an actual return was 1.735 m. Two station bins (119 and 131 m) contain a direct return. All 20 also have a valid SHOALS native 2 m DEM elevation. Stations 117 and 136 m measure -4.784 and -5.867 m NAVD88. Their one-metre spacing means neighboring stations can share a DEM cell or nearby return. [Per-station positions and distances](stations_r2/out/STATIONS.json) · [Native elevations and face samples](gaps_r1/out/GAPS.json)

Horizontal positions use the delivered NAD83(2011) zone 19N grid. The GEOID18 point distribution supplied bed classifications and positions. All SHOALS heights used for comparison come from DEM 8528 in NAVD88 (Geoid12B). NOAA built that 2 m DEM from ground and seabed returns with a 10 m triangle edge limit. This check also required nearby classified seabed returns on the native 1 m comparison lattice. [NOAA classified points](https://www.fisheries.noaa.gov/inport/item/52596) · [NOAA DEM lineage](https://www.fisheries.noaa.gov/inport/item/52604)

## Remaining wet gaps

SHOALS supplies 1,573 of the 1,772 previously missing wet bins. The combined footprint covers 37,300 of 37,499 (99.47%). Nine of 15 wet subcells have complete support. One of 250 far-face samples still lacks support, at a cross-profile offset of +139.50 m. Among the 199 missing bins, 61 have a SHOALS raster elevation without a nearby classified bed return and 138 lack both. The table lists every subcell with a residual gap. [Exact locations and nearest bed-bin distances](missing_r2/out/MISSING.json)

| Distance along outlet | Cross-profile offset | Previously missing | Still missing |
|---|---:|---:|---:|
| 0 to 50 m | 0 m | 92 | 92 |
| 50 to 100 m | +50 m | 245 | 4 |
| 100 to 150 m | 0 m | 1,144 | 2 |
| 150 to 200 m | 0 m | 10 | 1 |
| 150 to 200 m | +150 m | 50 | 50 |
| 200 to 250 m | +150 m | 50 | 50 |

## Vertical tie

Each comparison uses one native 2 m SHOALS elevation and the mean of four supported 1 m comparison bins in the same footprint. For H14187 the comparison used the BAG elevation band and NOAA VDatum in height mode. Riegl and SHOALS already share NAVD88 Geoid12B. The seven spatially selected sonar overlap controls gave MLLW-to-NAVD88 offsets of -1.76985 to -1.76893 m. VDatum reported 0.117 m transformation uncertainty at each. At the first sonar handoff (137 m), the reverse conversion reproduced the original sonar elevation to within 0.00055 m. [NOAA VDatum method](https://vdatum.noaa.gov/docs/services.html) · [Exact offsets and residuals](verify_r1/out/TIE.json)

| SHOALS minus comparison survey | Matched footprints | Median difference | 5th to 95th percentile |
|---|---:|---:|---:|
| Riegl, both in NAVD88 | 1,223 | -0.239 m | -0.396 to -0.058 m |
| H14187 after conversion, individual VDatum requests | 7 | -0.426 m | -0.500 to -0.264 m |
| H14187 after conversion, estimated using the median local offset | 869 | -0.383 m | -0.556 to -0.207 m |

At the 116 m handoff Riegl is -4.608 m and SHOALS is -4.706 m NAVD88, a -0.098 m difference. At 137 m H14187 converts from -4.038 m MLLW to -5.808 m NAVD88 and SHOALS is -5.981 m, a -0.173 m difference. The official conversion can be reproduced. The remaining survey differences have no author-approved acceptance tolerance. The lidar surveys were flown in 2017 and the multibeam survey in 2025. The evidence does not isolate the cause of the residual. A continuous shelf build needs a treatment for the 199 gaps and for the measured differences at the two interfaces. [Saved handoff readback](readback_r1/out/CHECK.json)

## Execution

One sequential worker at a time, seven owner receipts, 24.049142 seconds, 19,850,873 downloaded bytes. For this release Codex used ceilings of 180 owned seconds, 32,000,000 transfer bytes and 8,000,000 retained bytes. The 18,646,281-byte DEM was hashed in memory and its native footprint retained locally. Two unsuccessful runs are recorded. The first reader assumed PDAL's short CRS field was compound and reused the downloaded tile on retry. The first gap inventory reproduced the missing count but failed to serialize a NumPy integer. Its rerun retained all 199 positions. No terrain or layout was generated. [Accounting](checkpoint/CHECKPOINT.json)
