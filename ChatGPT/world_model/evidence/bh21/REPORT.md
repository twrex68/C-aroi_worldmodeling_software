# Blue Hill Bay shore reference for Corprey and Kunis

**21 November 2026, D-71.** One observed shore-normal transect qualifies as a local shape reference for the Corprey outlet pilot. At 44.303662° N, 68.558755° W, the classified ground and shallow seabed meet in the 2017 Blue Hill Bay lidar. The measured line extends 116 m inland and 116 m seaward of its reference station. Both adjacent samples at 117 m encounter a hole in the 1 m survey raster. The supported bed reaches elevation -4.608 m NAVD88. Water depth at a particular tide requires a water-surface observation. [Profile at 1 m intervals](measure_r2/out/PROFILE.json) · [Independent raw-point and raster readback](verify_r2/out/VERIFY.json)

## Where the survey supports the join

Distance increases seaward along grid azimuth 92.23° in NAD83 UTM zone 19N. The station origin is a surveyed ground cell adjacent to bed returns. The mixed contact occupies the +2 to +4 m stations. At +5 m the cell has 17 bed returns. Elevations below are on the NOAA raster datum, NAVD88 (Geoid12B).

| From origin | Survey evidence | Elevation |
|---:|---|---:|
| -116 m | Landward limit, 44.303708° N, 68.560208° W | +5.849 m |
| 0 m | 21 ground returns in the cell | +0.346 m |
| +2 to +4 m | Ground and bottom returns in each cell | +0.076 to -0.057 m |
| +50 m | 5 bottom returns in the cell | -1.719 m |
| +100 m | 5 bottom returns in the cell | -3.819 m |
| +116 m | Seaward limit, 44.303616° N, 68.557302° W | -4.608 m |

NOAA rasterized triangles from classified ground and seafloor returns, limiting triangle edges to 10 m. For this screen every included 1 m station required a valid raster height and a role-appropriate occupied 1 m bin within two bin-center metres of its sampled bin. A separate decode of the point tile checked the class counts at all 235 stations, including both stops. It found an actual ground return within 1.205 m of every landward sample and a seafloor return within 2.273 m of every seaward sample, measured from the transect coordinates. These distances quantify sampling support. The survey contact spans several cells and its elevation depends on the tide during acquisition. [Raster lineage](https://www.fisheries.noaa.gov/inport/item/52605) · [Point classifications](https://www.fisheries.noaa.gov/inport/item/52597) · [Checked positions and counts](verify_r2/out/VERIFY.json)

## Agreement with the existing land DEM

The retained USGS 3DEP land window has 25 m cells and a catalogued NAVD88 vertical datum. Six cells intersect the landward line. One cell, row 1247 and column 850 at stations -95 to -71 m, has 625 valid NOAA pixel centers, ground support throughout and zero occupied bed bins. Its NOAA mean is 5.4963 m and its retained USGS value is 5.5679 m, a difference of **-0.0716 m**. Four cells have gaps in survey coverage or ground support and the shore-adjacent cell has 49 occupied bed bins. The check retained each exclusion. [On-line footprints](measure_r2/out/LAND_CELLS.json) · [USGS land DEM provenance](../LP_R04_20261025/district_us_cog_20261110/out/blue_hill_bay.READBACK.json)

Across all 19 fully covered, ground-supported dry footprints in the same point tile, NOAA minus USGS has a median of **-0.039 m** and a range of **-0.359 to +0.476 m**. The median absolute difference is 0.089 m. Each comparison uses the raw 25 m value and an area-matched 1 m mean. The retained 25 m USGS window used the source's factor-two overview, with an upper sampling step of 20.62 m. The result measures local agreement between the two retained products. Their survey independence and a finer vertical co-registration remain unestablished. [All 19 paired heights](verify_r2/out/TILE_LAND.json) · [Transformations and statistics](verify_r2/out/VERIFY.json)

## Pilot use

Use the nearshore fall and the width of the observed transition to check a bounded 50 m coast fixture at Corprey's last dry cell (6614, 5912) and first Kunis water cell (6615, 5911). Preserve the native water mask and the fixed 0 m LP water stage. The Maine measurements provide two full 50 m seaward intervals. They end before the first 250 m shelf pitch. Extending bed geometry across a whole shelf cell, estimating shelf-break depth or drawing the tidal shoreline requires other evidence. The classified contact is a survey-time observation. Corprey's horizontal frame and vertical controls come from Cëaroi. Attempt 27 and the final sea polygons remain held. [Native LP flow crossing](../sh21/check_r3/out/ROUTES.json) · [Shelf interface and limits](../sh21/REPORT.md)

## Provenance and scope

Under the 180 owned-second and 100,000,000-byte release, the round retained the 62,244,431-byte NOAA 8527 raster, its metadata, and one 14,481,581-byte July 5 point tile from the paired 8525 survey. Among affordable overlapping tiles with usable catalogue bounds, selection maximized the smaller of the sampled areas above +2 m and below -2 m. Elevation sign only nominated the tile. Within it, the local class boundary supplied the seaward normal. The transect maximized the shorter of the two continuously supported sides, with total length as the first tie-breaker. Selection used no USGS height differences. Raw point heights were unused. Horizontal transforms and all source hashes are retained. [Tile selection](support_r2/out/SELECTION.json) · [Raster receipt](acquire_r2/out/RECEIPTS.json) · [Point tile receipt](support_r2/out/RECEIPTS.json)

Eight owners used 43.108293 seconds. Four unsuccessful runs are retained. The first downloader exited before saving diagnostics. The first point search encountered a catalogue coordinate wrapped in NumPy text. The first dual-output PDAL run produced only the ground grid. The first verifier completed the numerical comparisons and failed while describing a no-op transform. The final verification decoded the original observations again. The production code and terrain are unchanged. [Shared ledger close and inventory](checkpoint/CHECKPOINT.json)
