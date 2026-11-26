# First deeper shelf controls at the two R13 mouths

**25 November S0 annotation.** R117-3 requires fresh shelf geometry from authored sills, stages and marine provinces. The model wet-depth floor, v7 bed and incidental coarse destinations below are diagnostic references. [Updated marine route](../../LP_BUILD_PLAN_UPDATE_2026-11-24.md)

Both 250 m approaches reach a retained Stage B v7 cell center deeper than 8 m through native LP ocean. Both preserve the authored -170 m sill and exact 0 m water stage. The first mouth has regional depth support over much of its outer approach when the existing -8 m control is retained. The second has only a short supported reach near its far end.

| Measurement | R13 first mouth | R13 second mouth |
| --- | ---: | ---: |
| First deeper regional center, zero-based row and column | 17, 271 | 34, 302 |
| Latitude and longitude, degrees north and east | 78.235447, 95.449219 | 72.271310, 106.347656 |
| Bed relative to Cëaroi sea level | -53.9272 m | -9.1606 m |
| Shortest native ocean route from mouth face | 123.085 km | 970.568 km |
| Distance via the previous -8 m control | 123.743 km | 971.589 km |
| Distance to previous -8 m control on that route | 57.282 km | 111.431 km |
| Regional centers deeper than 8 m within 150 km straight-line distance | 15 | 0 |

The route follows adjacent ocean cells sharing a face on the native LP sheet. The search includes the fractional links at the registered mouth face and the exact offshore center. It considered every finite wet v7 center below -8 m mapping to native LP ocean. The minimum cost to leave the direct-route search window was 292.25 km for the first mouth and 1,536.01 km for the second, greater than each winning route. A separate directed-graph search reproduced both first centers and route distances. Routing through the preceding -8 m control independently selects the same next center at each mouth. [Search and coordinates](build_r1/out/APPROACH.json) · [Independent route and face checks](check_r1/out/READBACK.json)

## Where the bed has support

Distances below run along each named route from its mouth face. Each regional estimate uses four wet v7 donors. For each donor the entire straight segment to the sample also passes through native ocean. The table reports inclusive first and last supported 250 m station positions. In the first mouth's route via the previous control, the exact -8 m center at 57.282 km falls between the supported regular stations at 57.25 and 57.50 km.

| Mouth and route | Stations with regional bed support, km | Stations with all four donors deeper than 8 m, km | Fixed / regional / empty stations |
| --- | --- | --- | ---: |
| First, shortest | 118.50 to 123.00 | 118.50 to 123.00 | 2 / 19 / 473 |
| First, via previous control | 57.00 to 123.50, including the fixed point | 121.75 to 123.50 | 3 / 267 / 227 |
| Second, shortest | 941.00 to 970.50 | 960.75 to 968.75 | 2 / 119 / 3,763 |
| Second, via previous control | 942.00 to 971.50 | 961.75 to 969.75 | 3 / 119 / 3,767 |

The far endpoint on every route has its exact archived depth. The sill is also fixed. On the routes preserving the previous controls, the first mouth lacks regional interpolation from the sill through the 56.75 km station. At the second mouth that gap extends through 941.75 km, apart from the single fixed -8 m point at 111.431 km. Even on the supported reaches, the spacing of saved samples is finer than the regional depth source. No reach has independent continuous 250 m bed measurements. [Water-only interpolation tests](check_r3/out/SUPPORT.json) · [Masked shelf tiles and source counts](build_r2/out/APPROACH_TILES.json)

## Saved join and scope

The stitch writer retained four georeferenced approach profiles, one direct and one through the previous control per mouth. The final profiles identify the fixed controls, regional estimates and unknown depths separately. They retain a zero stage throughout and leave every unsupported bed sample empty. The independent verifier reopened the original 16 and 24 km mouth tiles for both approaches, recovered the adjoining -170 m bed and checked all four surrounding water-stage nodes at each mouth. [Original mouths](../fm22/REPORT.md) · [Readback](check_r1/out/READBACK.json)

These checks establish regional offshore anchors for both mouths. The largest unresolved bed is the inner second approach. A monotone fill from the sill to the distant -9.16 m endpoint would give that gap an unsupported shape. Attempt 27, the full LP join and final sea polygons stay held.

Five owned workers used 15.475 seconds. One support-check launch selected an older verifier with the same module name. The corrected import passed and the failed receipt is retained. No production code changed and the full suite was not rerun. [Accounting](checkpoint/CHECKPOINT.json)
