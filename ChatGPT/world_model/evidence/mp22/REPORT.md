# LP island outlets, Minith passage and the next land contact

**25 November S0 annotation.** R117-3 requires fresh shelf geometry from authored sills, stages and marine provinces. The model wet-depth floor, v7 bed and incidental coarse destinations below are diagnostic references. [Updated marine route](../../LP_BUILD_PLAN_UPDATE_2026-11-24.md)

22 November 2026. The two island outlets connect across both named seas to Minith on the authored map and the native water partitions. The archived Cëaroi bed also supports a continuous passage at least 20 m deep between the two offshore approaches through the sill. The shallow ends and the LP production-resolution seabed still need construction. The earlier Corprey fixture retains its 199 masked bins and its 0.20450 m sonar-covered interior RMSE. [Corprey fixture](../ax22/REPORT.md)

## What connects

| Island and sea | Wet map steps from outlet to Minith marker | First point on that route connected to the archived sill at 20 m, world x/y | Offshore steps to sill | Shallowest bed on offshore route |
|---|---:|---|---:|---:|
| Sana Ger via Libera | 853 | (1139, 2088), after 533 steps | 316 | 21.20 m |
| Corprey via Kunis | 947 | (1448, 2088), after 780 steps | 159 | 37.80 m |

The wet routes start at the previously verified 0 m outlets at (1035, 1659) and (2048, 1908). Each crosses its painted entrance, traverses a shared wet interval between the LP and Arisca-Ulthwain sheets and reaches (1370, 2177). Independent readback checked 27,297 Libera samples and 30,305 Kunis samples, including 256 overlap samples on each route. Removing either painted cut blocks the respective route. [Saved routes](map_r5/out/NATIVE_EDGES.json) · [Independent readback](check_r3/out/READBACK.json) · [Cut removal and fixture checks](check_r2/out/VERIFY.json)

The archived R42 modeled bed puts the map marker at -1 m and the modeled sill at -500 m at (1372, 2171). Their different positions matter when testing navigation. The saved deep routes cross 15 original Libera cut pixels and nine Kunis cut pixels. Every traversed native edge passes. The archive reports 66 km of passable width at 15.9 km quantization. The authored production target remains 60 km. The table's depths apply to archived bed cells on the offshore paths. The water-only paths reach farther toward each island. [Archive intersection](check_r4/out/BED.json) · [Depth-qualified routes](check_r5/out/PASSAGE.json)

## Failures that changed the result

The flat labeled map put yellow ink at the Minith marker. Rechecking the registered unlettered base recovered water there. The Kunis named fill touches the thresholded yellow mark only diagonally. A four-neighbor crossing exists through an unnamed wet cell adjacent to both. Keeping the approach cell unnamed preserves the registered sea boundaries. The first Libera route crossed 100 source centers where a native partition classified land or another non-ocean surface. Searching the native ocean mask recovered the connection. One edge between wet centers still crossed a non-ocean cell. Checking complete native cell intervals found an equally short route around it. [Initial rejection](map_r1/out/ROUTES.json) · [Original cut adjacency](check_r1/out/GAPS.json) · [Native center screen](map_r4/out/BASE.json)

## Shelf and basin grids

On 250 m and 1 km manufactured grids the 100 km throat fixture reproduced 60 km of passable width and 30,000,000 m² effective section at the 500 m sill. A 19 m deep barrier kept the water mask connected but closed the 20 m passage on both grids. The fixtures test how the shelf and basin code reads the contract. The archived bed supplies coarser physical structure. A joined production-resolution bed is still outstanding. [Fixture readback](fixture_r1/out/FIXTURES.json)

## Land contact

The sole LP-E001/D01 and LP-E041/D15 shared face has 96 paired native samples. The D15 side is plain at all 96. The D01 side has 93 plain and three ocean samples. The boundary contract declares zero channel, ridge, authored pass or lake crossings. Of twelve raw C2 descents from D01 into D15, all twelve end at land sinks. In the reverse direction, two descend in one step to existing 0 m ocean cells and 24 end at land sinks. The D15 district contains 57,413 mapped fjord cells elsewhere. Use this face for a landward grading and coastline-preservation test. A fjord carver needs a fixture on an actual mapped fjord. [Contact, coordinates and terminal paths](map_r6/out/CONTACT.json)

## Production sequence

1. Use the two depth-qualified offshore approaches and the archived sill as controls for a bounded 250 m shelf to 1 km basin handoff. Measure clearance, sill, face area and mask continuity after writing and reopening both grids. Keep the 50 m island outlet stages exact. Mark unsupported shore-to-offshore depths explicitly.
2. On land, use the two native D15-to-ocean exits for a protected coastal-boundary fixture. Grade the land side within the existing 2 to 8 km band. Select an actual D15 fjord for the separate fjord form. The D01/D15 contact supplies no evidence for excavating a through-inlet.
3. Return the physical join and the remaining D02 generalization gaps together before requesting another real attempt. Attempt 27, the full LP plate and final sea polygons stay held.

The working-tree suite passed 499 tests with zero skips. Thirteen serial owned jobs consumed 183.128 seconds under standing short-test authority. The round used existing inputs and retained the rejected routes. No production attempt, layout, source acquisition or publication attestation took place. [Suite](tests_r1/out/TESTS.json) · [Accounting](checkpoint/CHECKPOINT.json)
