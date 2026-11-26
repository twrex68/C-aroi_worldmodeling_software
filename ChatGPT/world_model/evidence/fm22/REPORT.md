# R13 fjord mouths on the LP land and shelf fixtures

**25 November S0 annotation.** R117-3 requires fresh shelf geometry from authored sills, stages and marine provinces. The model wet-depth floor, v7 bed and incidental coarse destinations below are diagnostic references. [Updated marine route](../../LP_BUILD_PLAN_UPDATE_2026-11-24.md)

Both mapped mouths carry a continuous bed at -170 m between the original fjord and ocean, with water fixed at 0 m. Independent readback passed on 16 and 24 km fixtures at both 50 and 250 m. The unresolved part of the land-to-basin join starts seaward of the sills. The nearest two coarse shelf controls both sit at the model's minimum wet depth.

## Land, stage and bed

| Measurement | First mouth | Second mouth |
| --- | ---: | ---: |
| Median outer-fjord width from 11 mapped sections | 11.30 km | 12.10 km |
| Highest original land in the opening | 84.00 m | 817.34 m |
| Formerly dry native cells opened on the 96 by 96 crop | 63 | 23 |
| Surviving dry cells lowered | 0 | 73 |
| Largest lowering of surviving dry land | 0 m | 461.1 m |
| Median adjacent bank after grading | 81.03 m | 400.64 m |
| Water stage / connected sill bed | 0 / -170 m | 0 / -170 m |
| Water route to nearest reachable coarse shelf cell center | 57.28 km | 111.43 km |
| Bed at that center | -8 m | -8 m |

The preceding mask test used a historical 4 km width. R117 directs the mouth to follow its own outer fjord width. The median of the 11 archived sections on each plate reproduces the two widths above. R117 also supplies the wall ramp, reaching full depth 100 m from a dry bank, and the 170 m sill for these two mouths. The R119 implementation record sets their channel floor at that depth. These are local controls. [Author ruling R117](../../../../AUTHOR_RULINGS_2026-10-02_R117.md) · [R119 implementation record](../../../../AUTHOR_RULINGS_2026-10-02_R119.md)

The grader used native R94 fjord-coast land within a fixed 150 km sampling halo for each mouth. The measured grade reached inland 17.25 and 12.75 km respectively. At the second mouth the highest adjacent bank fell from 901.94 to 525.23 m. The 48 and 96 cell crops agree bit for bit on their common footprint. The smaller crop includes 50 of the first mouth's 63 opened cells and all 23 at the second. The disabled grade reproduces C2. Neither opening touches protected samples. Neither grade changes a protected dry height, introduces an interior dry pit or sends affected dry land to a new sink. This check covers the bounded crops. [First grade](build_r1/out/GRADE.json) · [Second grade](build_r5/out/grade/GRADE.json) · [Affected drainage and protected samples](check_r8/out/DRAINAGE.json)

For the submerged wall, each distance is measured to a boundary with dry land. The boundary between old and newly opened water stays permeable. A separate nearest-segment measurement recovered the saved bed to within 0.00000001 m. The smaller extents and coincident 50 and 250 m nodes agree exactly. Georeferenced diagnostic tiles written through the existing world stitch library reopen with zero shared-face residual and a 0 m stage on every wet face sample checked. [First saved fields](check_r2/out/VERIFY.json) · [Second saved fields](check_r8/out/saved/VERIFY.json) · [First tile readback](check_r5/out/TILE_CHECK.json) · [Second tile readback](check_r8/out/tile_check/TILE_CHECK.json)

## What supports the offshore profile

The four-neighbor ocean route uses native Cëaroi distances to a wet Stage B v7 cell center on native ocean. At the two mouths a coarse cell spans about 64.37 by 13.54 km and 64.37 by 22.63 km respectively. Both endpoint beds equal the v7 minimum wet depth of 8 m. The smooth diagnostic profiles demonstrate that the two endpoints can be joined numerically. Between them, 1,145 and 2,228 stations at 50 m have no local depth control, or 229 and 445 at 250 m. Those stations remain identified as unsupported. [First receiving route](build_r2/out/SHELF.json) · [Second receiving route](build_r5/out/receiver/SHELF.json) · [Stage B v7 depth floor](../../../../v3_new_world/modeling/scripts/c1_bathymetry_stageb_v7.py)

A separate reading of the retained 30 arcsecond ETOPO grid across Sognefjord found a limiting depth of 167.62 m on the deepest connected route between the Brekke and Sognesjøen stations. Its 89 grid nodes stay inside the search window. This supplies an independent scale comparison for the authored sill. At common 2.5 km support, 198 overlapping Norwegian sections also provide regional bank-height context. Neither check supplies an LP offshore depth. [Named sill measurement](check_r6/out/SOGNEFJORD.json) · [Regional sections](check_r4/out/BANKS.json) · [Brekke station study](https://doi.org/10.1007/s10533-022-00993-x) · [Sognesjøen station study](https://bora.uib.no/bora-xmlui/bitstream/handle/11250/2766141/Darelius20ECS.pdf?isAllowed=y&sequence=2)

## Production consequence

The next bounded test should build the receiving 250 m shelf using the retained regional shelf generator and the two corrected native mouth masks. Start by locating the first offshore controls deeper than the 8 m floor and checking their spatial support against each route. Carry the two sill depths, fixed stage, native water and land protections into saved-tile readback. A continuous interpolation alone cannot qualify the intervening bed. The full LP join, attempt 27 and final sea polygons remain held.

Thirteen owned short tests used 25.407275 seconds. Three unsuccessful checks are retained. One assumed the smaller crop contained the whole first opening, one required an unavailable projection library for the Earth comparison, and one loaded the wrong verifier module. The corrected workers passed. This round changed fixture code only and did not run a publication suite or acquire additional data. [Receipts and storage charge](checkpoint/CHECKPOINT.json)
