# Corprey shelf bed beside the outlet centerline

**25 November S0 annotation.** The 24 November audit closed Corprey bin fitting at TA-044. These stations describe one surveyed cell. Shelf production needs a qualified shore-normal profile class and a marine province assignment. [Production route](../../LP_BUILD_PLAN_UPDATE_2026-11-24.md)

**22 November 2026, D-85.** The 6 and 12 km fixtures produced identical corrected shelf beds. Both give **0.20450 m RMSE and 0.83633 m maximum absolute error** across all 28,255 H14187-covered interior bins. The previous values were 0.20465 and 1.07233 m. [Saved tile identities](build_r1/out/JOINS.json) · [Independent readback](check_r1/out/VERIFY.json)

## Diagnosis

At 140.01 m along the outlet and +2.45 m across it, the previous bed is -6.41648 m in the pilot datum. H14187 measures -5.34415 m, with reported vertical uncertainty of 0.021 m. The immediately southwest bin, at (139.05, +1.41) m, also shows shallower bed than the model, by 0.84814 m. The other seven adjacent bins differ by 0.100 to 0.288 m. Across the 19 available bins 1.5 to 3 m from the target, the median difference is about 0.09 m. The smooth bed misses a localized pair of shallow sonar returns beside the outlet. [Native sample neighborhood and transects](diagnose_r1/out/DIAGNOSIS.json)

The target is within a complete, return-supported 2 m SHOALS comparison footprint. The 2017 lidar gives -5.674 m NAVD88. The mean of its four 2025 H14187 bins is -3.85442 m MLLW, or -5.62378 m NAVD88 using the retained local offset of -1.76936 m. SHOALS is 0.05022 m deeper on that footprint. This corroborates the footprint mean. The individual 1 m relief relies on sonar. [Matched survey footprint](check_r1/out/VERIFY.json) · [Datum tie](../sl22/REPORT.md)

## Bounded test

I used the southwest return alone to set the height adjustment. Raising both diagonal 1 m bins by 0.84814 m reduced the named bin's error to 0.22419 m too deep. The target was excluded from the height fit. The footprint was selected after inspecting residuals and tests this location only. Both bins lie wholly on the positive side of the outlet axis. All bed samples outside those two bins reproduced the saved inputs bit for bit. The disabled correction reproduced each input exactly. [Construction](bind_pair.py)

| H14187 comparison on each fixture | Bins | Previous RMSE | Corrected RMSE | Previous maximum | Corrected maximum |
|---|---:|---:|---:|---:|---:|
| Full sonar-covered interior | 28,255 | 0.20465 m | 0.20450 m | 1.07233 m | 0.83633 m |
| Interior excluding all height-control pixels | 28,231 | 0.20468 m | 0.20458 m | 1.07233 m | 0.83633 m |

The remaining maximum lies at 169.25 m along and +22.60 m across the outlet, where the modeled bed is 0.83633 m too deep. The two-bin edit improves full-interior RMSE by 0.00016 m. [Residuals and coordinates](check_r1/out/VERIFY.json)

## Preserved controls

Saved-tile verification reproduced the entire face bit for bit, including its gap. The 249 supported face samples retain 0.16765 m RMSE and 0.42039 m maximum error. The reader verified all 199 unsupported wet bins at their original coordinates, 37,300 supported wet bins, the six-step 17.255882 km outlet into Kunis, and the exact 0 m stage at all 4,412 and 22,168 marine cells of the respective fixtures. Three owned short-test jobs completed in 5.665 seconds. Attempt 27 and final sea polygons remain held. [Round accounting](checkpoint/CHECKPOINT.json)
