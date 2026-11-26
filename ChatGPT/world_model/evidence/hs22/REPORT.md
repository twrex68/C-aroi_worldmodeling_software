# Union River multibeam coverage at the first Kunis shelf cell

**22 November 2026, D-77.** The 2025 NOAA H14187 multibeam grid supplies the outer part of the Corprey shelf reference. The 2017 Riegl line ends at 116 m and H14187 first supplies an outlet-axis elevation at 137 m. The 20 integer stations from 117 through 136 m have no elevation from either source. The shelf join stopped at qualification. [2017 survey check](../sc21/REPORT.md) · [H14187 survey and grid](https://www.ngdc.noaa.gov/nos/H14001-H16000/H14187.html)

## Measured coverage

The 6 and 12 km fixtures share this footprint. The prior fixture readback verified the six-step outlet and 0 m marine stage. This round inspected Earth reference data only. Seven of 15 wet subcells still have a gap in their one-metre coverage. Fourteen subcell centers have an elevation from at least one source. The missing center is 125 m down the outlet axis. The geometric shelf center lies 100 m to its side and has a sonar elevation. [Fixture geometry](../ac21/verify_r1/out/VERIFY.json) · [Node and subcell readback](verify_r2/out/READBACK.json)

| Position | Riegl bed support | H14187 bed evidence |
|---|---|---|
| Outlet at 116 m | -4.608 m NAVD88, 4.954 m below the shore | Closest occupied sonar bin is 17.80 m away |
| Outlet at 117 to 136 m | No raster elevation | No occupied 1 m bin on the axis |
| Outlet at 137 to 250 m | No raster elevation | All 114 stations populated, from -4.038 to -12.340 m relative to MLLW |
| Shelf center, 125 m along and 100 m across | No raster elevation | -9.411 m relative to MLLW, reported node uncertainty 0.031 m |
| Far face, all five wet strips | 0/250 samples | 249/250 samples, with one gap in the +150 m strip |

The table below counts bins with neither qualified Riegl support nor a sonar node, among all 37,499 wet pixel centers. Each entry is the missing-bin count in that wet subcell. Blank entries are dry. The combined coverage is 35,727/37,499 (95.27%). The 7,472 qualifying lidar bins and 28,255 sonar bins have **zero common bins** inside this footprint.

| Along outlet | 0 m offset | +50 m | +100 m | +150 m | +200 m |
|---|---:|---:|---:|---:|---:|
| 0 to 50 m | 92 | | | | |
| 50 to 100 m | 0 | 245 | | | |
| 100 to 150 m | 1,144 | 181 | 0 | | |
| 150 to 200 m | 10 | 0 | 0 | 50 | |
| 200 to 250 m | 0 | 0 | 0 | 50 | 0 |

## Source and datum checks

A byte-limited range reader queried the 1,023,051,571-byte BAG. GDAL binned the variable-resolution elevation nodes into a 290 by 285 m window at 1 m, retaining the highest native node and its uncertainty where multiple nodes fell in a bin. Empty bins remained missing. These numbers describe gridded survey elevations. They do not establish independent sounding counts. The delivered lidar point CRS and sonar CRS both use NAD83(2011), UTM 19N. The Riegl DEM's header names generic NAD83. Its aligned native grid and classified point counts reproduced the D-76 denominators and qualified counts in every wet subcell. [Window and options](acquire_r5/out/WINDOW.json) · [NOAA lidar processing lineage](https://www.fisheries.noaa.gov/inport/item/52597) · [GDAL node population](https://gdal.org/en/stable/drivers/raster/bag.html)

The sonar elevations use MLLW and the lidar elevations use NAVD88 (Geoid12B). The figures above retain their original vertical datums. There is no local overlap to test an observed vertical offset inside the wet cell. A validated transformation and a physical bridge across the gap are still required before assigning a continuous shelf bed. The 2017 and 2025 surveys were acquired eight years apart.

## Next bounded decision

Check the concurrently flown NOAA SHOALS-1000T DEM 8528 and its classified points 8526 on this same footprint. Start with the 20 missing outlet stations. If they have bed returns, check the 1,772 missing bins, the +150 m far-face strip and supported overlap with each existing survey. Test the MLLW-to-NAVD88 conversion at the overlaps before any fixture build. This is a catalogued candidate with coverage still to measure. A separate acquisition release or explicit authored bed controls would allow the work to proceed. [SHOALS DEM](https://www.fisheries.noaa.gov/inport/item/52604) · [SHOALS points](https://www.fisheries.noaa.gov/inport/item/52596)

## Execution

The author released 180 owned seconds, 32,000,000 transfer bytes and 8,000,000 retained bytes. Seven owners used 133.416270 seconds and transferred 3,804,774 survey bytes. Five failed jobs remain in the record. Two stopped at reader startup, one could not open the Python virtual file, and the in-process range adapter hit its 125-second limit. A separate decode process completed the window. The first readback could not resolve a generic datum transformation. The final readback used the original lidar survey's documented realization. The release is closed, attempt 27 and final sea polygons stay held. [Ledger and retention](checkpoint/CHECKPOINT.json)
