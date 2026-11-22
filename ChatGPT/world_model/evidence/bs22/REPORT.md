# Corprey shallow sonar returns near 140 m

**22 November 2026, D-84.** Applying the immediately adjacent sonar bin's correction across a two-bin footprint reduced the target error from 1.136 to 0.181 m too deep. Both the 6 and 12 km fixtures give full-interior RMSE of 0.20465 m and a maximum absolute error of 1.07233 m. The RMSE change across the shelf is 0.00019 m. [Saved comparison](check_r2/out/VERIFY.json)

## Diagnosis

At 139.65 m along and +37.46 m across the outlet, the bed is -7.721 m in the pilot datum and H14187 gives -6.585 m. Immediately west, at 138.65 m along and +37.42 m across, the modeled bed is also too deep by 0.955 m. The eight adjacent bins have a median discrepancy of about -0.009 m. In the 1.5 to 3 m ring, 20 bins have discrepancies between -0.05 and +0.06 m. The smooth interpolated bed misses a shallow feature concentrated in a few H14187 bins. [Neighborhood and survey uncertainty](diagnose_r1/out/DIAGNOSIS.json)

H14187 reports 0.025 m vertical uncertainty for the target. The 2017 SHOALS raster records -7.745 m NAVD88 on its coarser 2 m footprint. The nearest independently qualified complete SHOALS and sonar comparison footprint is 2 m away. Those records leave the physical identity and persistence of this small 2025 feature unresolved. [Survey overlap and local readback](check_r2/out/VERIFY.json)

## Two settings on the same saved input

| Test on each fixture | Full-interior RMSE | Full-interior maximum | Error at named bin, model minus sonar |
|---|---:|---:|---:|
| Previous saved shelf | 0.20484 m | 1.13570 m | -1.13570 m |
| Bind the target bin only | 0.20473 m | 1.07233 m | 0 m, fitted |
| Use the western bin's departure across the pair | 0.20465 m | 1.07233 m | -0.18100 m, outside the fit |

Both settings use all 28,255 H14187-covered interior bins for the full score. The direct binding changes one bin and leaves every sample outside the fit exact. The paired test raises both original bed elevations by 0.95470 m, using only the western bin to set the height change. Its footprint was chosen after inspecting the residuals, so this is a local diagnostic. Across the 28,232 bins outside the height fit, RMSE falls from 0.20484 to 0.20474 m. The largest remaining discrepancy is at 140.01 m along and +2.45 m across the outlet, where the model is 1.07233 m too deep. [Direct binding](check_r1/out/VERIFY.json) · [Paired test](check_r2/out/VERIFY.json)

## Controls and scope

Both saved fixture sizes reproduce the same shelf fields under each setting. Bed values outside the edited footprint and the entire 250 m face match bit for bit. The 249 supported face samples retain 0.168 m RMSE and 0.420 m maximum error. Both readbacks checked all 199 original missing-bin coordinates, 37,300 supported wet bins, the six-step 17.255882 km native outlet into Kunis, and the exact positive-zero stage on 4,412 and 22,168 marine cells respectively. Five owned short-test jobs completed in 9.204 seconds. The paired setting is a fixture result. Production qualification remains open. Attempt 27 and final sea polygons stay held. [Round accounting](checkpoint/CHECKPOINT.json)
