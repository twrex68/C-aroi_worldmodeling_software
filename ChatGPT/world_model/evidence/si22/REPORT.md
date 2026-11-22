# Corprey shelf interior

**22 November 2026, D-81.** Two interior sonar cross-sections reduced the original 2,499-bin error from 1.797 to 0.138 m RMSE and from 4.431 to 0.351 m maximum absolute error. The 6 and 12 km fixtures reproduced identical shelf fields on the same physical footprint. [Saved tile manifests](build_r1/out/JOINS.json) · [Verified measurements](check_r1/out/VERIFY.json)

## Diagnosis

The largest error in the previous two outer strips lies 200.03 m along the outlet and 208.94 m across it. The model gives -17.670 m against -22.102 m from H14187, both relative to the pilot shore. The right strip had 2.525 m RMSE and the left had 0.285 m. At roughly 200 m along the outlet, adjacent surveyed offsets from +180 to +224 m showed the bed about 4.4 m deeper than modeled. This was a broad error in how the shelf deepened away from the outlet axis. The former surface interpolated from a single shelf-center control to the terminal face. The earlier face correction starts near 200 m and has almost zero weight at this location. Across all sonar-covered interior bins the original maximum was 7.145 m, near (150.31, 174.98) m. [Location and transects](diagnose_r1/out/DIAGNOSIS.json)

## Bounded experiment

I added six supported H14187 controls near 151 m and ten near 201 m along the outlet. The proposed lateral sample interval was half a native pitch, about 25 m, with samples near each wet edge. Each cross-section interpolates measured bed departures between available controls, holds the end departure outside its outer control, and fixes the departure at zero on the outlet axis. The correction tapers to zero at the 125 m shelf-center station and the corrected 250 m face. It changed 25,497 supported wet bins on each fixture. The disabled setting reproduced both saved input fixtures exactly. [Construction](fit.py)

| Interior comparison, each fixture | Bins | Baseline RMSE | Corrected RMSE | Baseline max absolute error | Corrected max absolute error |
|---|---:|---:|---:|---:|---:|
| Original two outer strips | 2,499 | 1.797 m | 0.138 m | 4.431 m | 0.351 m |
| Original strips excluding control pixels | 2,497 | 1.795 m | 0.138 m | 4.431 m | 0.351 m |
| All wet interior bins covered by H14187 | 28,255 | 1.898 m | 0.400 m | 7.145 m | 2.555 m |
| Same sonar footprint excluding control pixels | 28,237 | 1.898 m | 0.400 m | 7.145 m | 2.555 m |

The control-pixel exclusion covers both the new sections and earlier H14187 controls wherever their pixels occur in the comparison. The remaining overall maximum lies 100.22 m along and 124.99 m across the outlet, shoreward of this correction. The bed there is -9.036 m against -11.590 m from sonar. The model and reference still differ locally even though the two fixture sizes reproduce each other. [Readback](check_r1/out/VERIFY.json)

## Preserved controls

The saved 250 m face reproduced bit for bit, including the single masked face sample. All 249 supported face samples retain 0.168 m RMSE and 0.420 m maximum absolute error. The reader checked the exact coordinates of all 199 unsupported wet bins, the 37,300 supported bins, and all per-subcell counts and means. It independently traced the six-step, 17.255882 km route into Kunis on the native heights. Every marine stage is bit-exact positive zero across 4,412 and 22,168 cells on the respective fixtures. [Native and shelf checks](check_r1/out/VERIFY.json)

Three owned short-test jobs completed in 5.564 seconds. Attempt 27 and final sea polygons remain held. Production morphology and wider shelf integration remain open. [Round accounting](checkpoint/CHECKPOINT.json)
