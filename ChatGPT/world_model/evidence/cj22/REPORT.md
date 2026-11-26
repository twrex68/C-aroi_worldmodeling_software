# Corprey to Kunis masked shelf join

**22 November 2026, D-79.** The 6 and 12 km fixtures produced bit-identical shelf beds, masks, native subcell summaries and terminal face samples. The existing nearshore profile reaches 116 m byte-exact. The new section continues from that face to the first 250 m shelf boundary. The 199 unsupported one-metre wet bins retain missing bed values at their recorded coordinates. [Saved tile identities](build_r1/out/JOINS.json) · [Independent readback](check_r3/out/VERIFY.json)

| Fixture | Shelf row, column | Supported / wet bins | Marine cells at exact 0 m | Supported mean bed | Bed at shelf center |
|---|---|---:|---:|---:|---:|
| 6 km | (12, 12) | 37,300 / 37,499 | 4,412 | -11.384 m | -11.526 m |
| 12 km | (24, 24) | 37,300 / 37,499 | 22,168 | -11.384 m | -11.526 m |

Shelf bed values use the pilot's shore-relative vertical datum. The supported mean weights each valid 1 m bin equally. The reader also reproduced it from the means and counts of all 15 wet native subcells. The terminal face has 249 elevations and one masked sample at +139.50 m across the outlet. No dry sample contributes to the shelf mean. [Source coverage and exclusions](../sl22/REPORT.md)

## Handoff residuals

The signed residual below is SHOALS minus the survey selected at that control. The constructed bed reaches each selected control with zero residual at the reported precision. Relative heights subtract the 0.346 m NAVD88 reference shore elevation.

| Along outlet | Selected survey, NAVD88 | SHOALS, NAVD88 | SHOALS minus selected | Joined bed, pilot datum |
|---|---:|---:|---:|---:|
| 116 m | Riegl -4.608 m | -4.706 m | -0.098 m | -4.954 m |
| 137 m | Converted H14187 -5.808 m | -5.981 m | -0.173 m | -6.154 m |

I used a piecewise-linear centerline through the preserved faces, the 125 m SHOALS station and the converted sonar controls at 137 m and the terminal face. For the lateral shape I used the off-axis shelf center and the five terminal strip centers. The strip through 116 m retains its original profile. The partial third 50 m cell contributes exactly one pitch when its two covered segments are added. The 137 m control uses the station-specific VDatum result. The outer controls use the measured median local offset of -1.76936 m.

Across the 20 bridge stations the modeled bed minus SHOALS has RMSE 0.075 m and maximum absolute difference 0.152 m. Across the 249 supported far-face samples the modeled bed minus converted sonar has RMSE 0.477 m and maximum absolute difference 2.412 m. These comparisons include the fit controls where sampled. The bounded construction and mask checks pass. Morphological acceptance remains open. [Survey tie](../sl22/verify_r1/out/TIE.json) · [Fit and saved comparisons](check_r3/out/VERIFY.json)

## Route, stage and accounting

Independent readback recomputed steepest descent on the native C2 parent. Both fixtures reproduce all six steps over 17.255882 km, all seven route elevations and the crossing at (6614.5, 5911.5). The last dry donor is at 20.178419 m. Its receiver is inside registered Kunis at 0 m. All 14 original tile fields match their bound inputs byte for byte. The verifier checked exact positive zero in every marine stage cell and missing stage outside the native water mask. [Authored crossing](../ac21/CROSSING.json)

Four owned workers used 9.097932 seconds. Two unsuccessful readbacks are retained. The first incorrectly required a submerged bed at the exact shoreline. The second omitted the survey window's west origin in an independent index calculation. The final reader verified the original saved construction. No acquisition, terrain attempt or layout was used. Attempt 27 and final sea polygons remain held. [Ledger close](checkpoint/CHECKPOINT.json)
