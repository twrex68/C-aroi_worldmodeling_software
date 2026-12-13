# Tributaries of the four marked lake outlets

Water running downhill from the trial terrain joins both outlet rivers of the northeastern Lishan–Palantine lake and both outlet rivers of the western Arisca–Ulthwain lake. The two valleys at each lake descend from the same water level to the two coasts marked by the author. The intervening dry land supplies drainage to both valleys. Every tributary above the three tested catchment sizes joins its river upstream of the sea. [Terrain and outlet profiles](../mr27/REPORT.md) · [Independent readback](check_r2/out/READBACK.json)

## Where the tributaries join

The table counts separate tributaries where they first reach an authored river. Each drains at least 1,000 km² of dry land inside the modeled area. Outlet order follows the registered drawing and is the same at both lake levels. On LP the first outlet is the 1,417 km river and the second is the 905 km river. On Arisca–Ulthwain the first is 1,563 km and the second is 1,245 km. The two lake heights and the area cutoff are engineering settings. [Marked courses and ports](../ms27/REPORT.md) · [All three area cutoffs and individual mouths](feeders_r1/out/FEEDERS.json)

| Lake | Trial lake elevation | Tributaries joining first river | Tributaries joining second river | Dry area contributing to both rivers combined |
|---|---:|---:|---:|---:|
| Northeastern LP | 35 m | 24 | 14 | 650,977 km² |
| Northeastern LP | 105 m | 17 | 16 | 650,977 km² |
| Western Arisca–Ulthwain | 35 m | 25 | 22 | 604,598 km² |
| Western Arisca–Ulthwain | 105 m | 25 | 28 | 604,598 km² |

Raising the common lake level changes the grades on the valley floors. Some hillside drainage follows a different path as a result, even though the mapped courses, their mouths and the modeled footprint stay fixed. The 35 m LP trial includes 16 feeders draining at least 5,000 km², eight on each outlet. At the 1,000 km² cutoff, smaller streams merge at 27 confluences within the LP tributaries before reaching the two main rivers. The retained paths identify every inlet and its downstream receiver by native map coordinates. [Trial measurements](feeders_r1/out/FEEDERS.json)

## Terrain readback

The independent check recomputed the steepest downward path from every finite elevation, traced each to its first main-river cell and then to its destination at sea. A second calculation started at headwaters and added contributing land area downstream. Both calculations assigned the entire modeled dry area to the same receiving channels. They recovered all stream cells, paths, internal confluences and river joins at 250, 1,000 and 5,000 km². All four scenarios kept their distinct coasts and had zero unintended sinks. The first readback worker completed its calculations and stopped when it attempted to write into a missing output directory. The corrected worker created that directory and saved the complete result. [Readback](check_r2/out/READBACK.json) · [First worker receipt](check_r1_owner.result.json)

The district builder accepts the contributing-area thresholds in the `tributary_thresholds_km2` field of a lake-divergence request. At the 35 m LP trial level, the full valley and an 11 × 11 terrain window returned identical networks at all three thresholds. A resumed request reproduced the saved result. A comparison with a terrain-only request recovered all seven original terrain fields, including the mouth profiles. [District entry-point readback](entry_r1/out/ENTRY.json)

The four networks are native-scale candidate courses. Final relief depends on the surrounding plains and protected terrain. Rainfall, losses and lake inflow will determine seasonal discharge and how much water reaches each coast. The separate Wuran–Osul–Carrand–Saral cargo passage retains its signed shore levels and two-way passage requirement. The whole-sheet terrain attempt and final sea polygons remain subject to their existing release. [Navigation checks](../wy27/REPORT.md) · [Current terrain plan](../../LP_BUILD_PLAN_UPDATE_2026-11-24.md)
