# Corprey outer wet edge

**22 November 2026, D-83.** Both saved fixtures give 0.205 m RMSE and 1.136 m maximum absolute error over all 28,255 sonar-covered interior bins. The 6 and 12 km fixtures reproduce the same shelf bed on their common footprint. [Tile manifests](build_r1/out/JOINS.json) · [Independent readback](check_r1/out/VERIFY.json)

## Diagnosis

At 150.31 m along and +174.98 m across the outlet, the saved bed was -18.284 m in the pilot datum. H14187 measured -20.538 m. The earlier 151 m section requested a control on the +175 m wet boundary. Its sonar pixel center actually lay at +175.016 m, outside the native wet cell. The earlier construction correctly rejected it, and extended the departure from its last valid control at +149.996 m to the edge. The measurements at station 151 m show why this mattered. The model was about 0.01 m too shallow at +150 m, 0.96 m at +160 m and 2.06 m at +174 m. [Control coordinates, mask classification and transects](diagnose_r1/out/DIAGNOSIS.json)

## Bounded correction

The test reused the two-sounding rule from the previous wet strip. Offsetting both control requests one metre inside the native boundary gave valid soundings at (151.35, +174.02) m and (175.37, +173.95) m. The added cross-slope holds the +150 m lateral control fixed and tapers to zero at 200 m along the outlet. It changed 1,250 sonar-covered wet bins. The disabled setting reproduced the original saved inputs exactly. [Construction](fit_edge.py)

| H14187 comparison on each fixture | Bins | Prior RMSE | Revised RMSE | Prior max absolute error | Revised max absolute error |
|---|---:|---:|---:|---:|---:|
| Full sonar-covered interior | 28,255 | 0.311 m | 0.205 m | 2.254 m | 1.136 m |
| Full interior excluding control pixels | 28,233 | 0.310 m | 0.205 m | 2.254 m | 1.136 m |
| Edited strip | 1,250 | 1.161 m | 0.339 m | 2.254 m | 0.648 m |
| Edited strip excluding control pixels | 1,248 | 1.160 m | 0.339 m | 2.254 m | 0.648 m |

The original worst bin was outside the fit. Its revised bed is 0.106 m too shallow. The largest remaining full-interior discrepancy lies outside the edited strip, at 139.65 m along and +37.46 m across. There the model is 1.136 m deeper than sonar. The full-interior statistics use the H14187-covered portion of the 37,300 wet bins supported by all surveys. [Residuals and measurements](check_r1/out/VERIFY.json)

## Preserved controls

The verifier compared every bed sample outside the edited strip and the complete corrected face bit for bit. The 249 supported face samples retain 0.168 m RMSE and 0.420 m maximum error. All 199 unsupported wet bins have their original coordinates. Native readback traced the six-step, 17.255882 km outlet into Kunis and checked the fixed positive-zero stage on all 4,412 and 22,168 marine cells of the respective fixtures. Three owned short-test jobs completed in 5.970 seconds. Attempt 27 and final sea polygons remain held. [Verification](check_r1/out/VERIFY.json) · [Round accounting](checkpoint/CHECKPOINT.json)
