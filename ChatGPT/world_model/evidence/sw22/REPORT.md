# Corprey shoreward shelf error

**22 November 2026, D-82.** Both the 6 and 12 km fixtures give **0.311 m full-interior RMSE and 2.254 m maximum absolute error** against H14187, down from 0.400 and 2.555 m. The shelf bed reproduced bit for bit over the shared footprint. [Saved tile manifests](build_r1/out/JOINS.json) · [Independent readback](check_r1/out/VERIFY.json)

## Diagnosis

At 100.22 m along the outlet and +124.99 m across it, the saved bed was -9.036 m in the pilot datum. The sonar measured -11.590 m. Here the original interpolation runs out of lateral controls at +100 m, and the previous interior correction begins at 125 m along the outlet. At 101 m along, the bed is 0.38 m too shallow at +100 m, 1.23 m at +110 m and 2.46 m at +124 m. A similar offshore slope persists at 105 and 110 m along the outlet. [Residual transects](diagnose_r1/out/DIAGNOSIS.json)

## Bounded correction and results

Two H14187 soundings near the outer edge define the added cross-slope, one at (101.25, +124.03) m and one at (125.27, +123.97) m in along-outlet and cross-outlet coordinates. The correction is zero at the +100 m lateral control and returns to zero at 150 m along the outlet. It changes exactly 1,250 wet bins in the 50 by 25 m strip. Every edited bin has sonar coverage. The disabled setting reproduced the saved inputs exactly. [Construction](fit_edge.py)

| H14187 comparison on each fixture | Bins | Original RMSE | Revised RMSE | Original max absolute error | Revised max absolute error |
|---|---:|---:|---:|---:|---:|
| Full sonar-covered interior | 28,255 | 0.400 m | 0.311 m | 2.555 m | 2.254 m |
| Full sonar-covered interior excluding control pixels | 28,235 | 0.399 m | 0.311 m | 2.555 m | 2.254 m |
| Edited strip | 1,250 | 1.205 m | 0.150 m | 2.555 m | 0.395 m |
| Edited strip excluding control pixels | 1,248 | 1.202 m | 0.151 m | 2.555 m | 0.395 m |

At the original worst bin, which was outside the fit, the revised bed is 0.0027 m deeper than sonar. The largest remaining discrepancy was already present outside the strip at 150.31 m along and +174.98 m across the outlet. The modeled bed there is -18.284 m against -20.538 m from sonar. Full-interior metrics use the 28,255 H14187-covered bins within the 37,300 wet bins supported by all surveys. [Saved-tile measurements and coordinates](check_r1/out/VERIFY.json)

## Preserved controls

All bed samples outside the strip and the corrected face reproduced bit for bit. The 249 supported face samples retain 0.168 m RMSE and 0.420 m maximum error. The verifier checked the original coordinates of all 199 masked wet bins, all native subcell counts and means, and all six outlet steps into Kunis over 17.255882 km. Every marine stage is positive zero across 4,412 and 22,168 cells on the respective fixtures. [Readback](check_r1/out/VERIFY.json)

Three owned short-test jobs completed in 5.770 seconds. Attempt 27 and final sea polygons remain held. Production qualification and wider shelf integration remain open. [Round accounting](checkpoint/CHECKPOINT.json)
