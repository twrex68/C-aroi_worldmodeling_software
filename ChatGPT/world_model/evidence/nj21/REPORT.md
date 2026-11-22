# Corprey to Kunis nearshore fixture join

**21 November 2026, D-72.** Both the 6 km and 12 km fixtures reproduce the native ocean mask, the six-step Corprey outlet and the fixed 0 m stage. They give identical nearshore bed falls. A geographic conflict holds the real join. The shoreline implied by the diagonal C2 crossing places both comparison stations in its ocean cell, while the registered Kunis fill first includes this line 1,188.75 m seaward of the fixture origin. [Saved-fixture readback](verify_r1/out/VERIFY.json) · [Registration intervals](verify_r2/out/REGISTRATION.json)

## Bed comparison

The fixture uses one straight grade from the supported Blue Hill Bay endpoints. The raster falls 4.954 m from the origin to 116 m, giving a grade of 0.0427069 m/m. The 50 m and 100 m observations were withheld from that calculation. All values below are falls from the local shore reference. The fixture anchors its bed at the Cëaroi stage of 0 m. Blue Hill Bay's origin is +0.346 m NAVD88. [Qualified survey profile](../bh21/measure_r2/out/PROFILE.json) · [Fixture inputs and saved tiles](join_r1/out/JOINS.json)

| Seaward distance | Blue Hill Bay fall | 6 km fixture fall | 12 km fixture fall | Excess fixture fall |
|---:|---:|---:|---:|---:|
| 50 m | 2.065 m | 2.135 m | 2.135 m | +0.070 m |
| 100 m | 4.165 m | 4.271 m | 4.271 m | +0.106 m |

Across 116 offshore stations the root-mean-square difference is 0.194 m. The largest absolute difference is 0.420 m at 10 m. This is a check within one measured transect. No acceptance tolerance has been registered. The saved bed covers one fixture column. Each wet cell carries its supported length and its shoreward and seaward bed elevations. Two cells have full support and the third has 16.0002 m. Interpolation between the saved faces gives the falls at exactly 50 m and 100 m. The section ends at 116 m, short of one 250 m shelf interval. [Bed faces, coverage and residuals](verify_r1/out/VERIFY.json)

## Native mask, stage and outlet

The original open and blocked 6 km and 12 km tiles passed through the same join and atomic tile writer. The readback recovered every original field byte for byte, including island ownership, freshwater height, water classes, shelf fractions and both coarse bed grids. Four- and eight-neighbor traces still distinguished the open strait from its blocked control. [Original fixtures](../sh21/REPORT.md) · [Six saved readbacks](verify_r1/out/VERIFY.json)

For the named outlet, two additional control windows use those same dimensions and sampling pitch around the retained C2 donor and receiver. Their seaward axes follow the final C2 drainage step. The manufactured origin is the midpoint of that diagonal step, at the corner of the two source pixels. Each chart samples the existing partition and parent elevation by nearest source cell. Reprojecting the sample centers through the independent inverse registration reproduced all 14,400 and 57,600 native roles, lake IDs and parent heights. Every marine stage is exactly positive zero, across 4,412 and 22,168 wet cells respectively. The entire 6 km overlap matches the 12 km chart byte for byte. Subdividing a coarse C2 cell supplies a replay of its controls. Finer shoreline geometry remains unresolved. [Native controls and counts](verify_r1/out/VERIFY.json)

Independently following steepest descent on the original parent reproduced the full six-step, 17.256 km route from 215.018 m on Corprey. The last dry donor is (6614, 5912) at 20.178 m and the first wet receiver is (6615, 5911) at 0 m. Both fixture sections enter that same receiver. Its center falls inside the registered Kunis pixel (2048, 1908). The complete route was checked on the source grid, so neither fixture shortens the upstream reach to fit its extent. [Recomputed route](verify_r1/out/VERIFY.json) · [Prior native witness](../sh21/check_r3/out/ROUTES.json)

## What still blocks the real join

From the C2 corner, the 50 m and 100 m stations map to world pixel (2049, 1908), outside the Kunis fill. The line crosses into the adjacent registered wet pixel at 1,188.75 m and reaches the native receiver center at 1,592.48 m. The registration boundary lies **1,072.75 m beyond the supported bed profile**. This distance describes two existing map representations at the chosen crossing. A geographically bound join needs a shoreline control reconciling them. Extending the measured slope to that pixel boundary would exceed the survey support. Attempt 27 and the final sea polygons remain held. [Pixel intervals along the outlet](verify_r2/out/REGISTRATION.json)

Three owned short tests completed in 6.777657 seconds. The work used retained inputs and changed fixture code only. The production suite was not rerun. The initial administrative close referenced the prior round's verifier directory and stopped before writing either ledger. The corrected close reads the saved verification under verify_r1. [Accounting close](checkpoint/CHECKPOINT.json)
