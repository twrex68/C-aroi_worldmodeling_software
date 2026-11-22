# Corprey shoreline evidence at the Kunis outlet

**The finest geographically verified source found is the 8,192 by 7,572 authored LP V2 sheet. It supports the dry-to-wet transition on the native grid. It cannot locate the crossing to 50 m on either fixture.** The original hill-extent image matches the SHA-256 recorded by the native LP refit. Its row and column pitches at the outlet are 2,246.17 and 2,258.03 m. The flat no-grid sheet, the November Ruthar and new-islands PNG and four other LP sheets give the same water classification throughout the 35 by 34 source-pixel neighborhood. These are corroborating views at the same sampling scale. [Source inventory, traces and hashes](survey_r2/out/SOURCES.json) · [Registered artwork](<../../../../Review/Cearoi reference images/Lishan and Palantine V2 flat hill extent.png>)

## What the drawings resolve

On the registered source, donor pixel (6614, 5912) has RGB (109, 170, 86). Receiver (6615, 5911) has RGB (103, 170, 122). The project's blue-minus-red threshold of 15 classifies the first as land and the second as water. Their centers are 3,184.96 m apart along the diagonal outlet, about 64 intervals of 50 m. Under nearest-pixel sampling the class switches at the shared corner. That corner is a reproducible grid convention. The colors at the two centers supply no calibrated subpixel shoreline position. [Native extraction rule](../../../physical_model/scripts/continent_extract_v3.py) · [Direct source trace](survey_r2/out/SOURCES.json)

The active map library also holds a 16,384 by 10,928 expanded LP drawing. A north-up, scale-normalized outline search among 120 components gave best and runner-up intersection-over-union scores of 0.774 and 0.751. Neither supplied a verified Corprey tie. Two Illustrator detail maps have Land Outlines layers but no geographic viewport, extracted place text or established registration here. Among 543 and 525 screened layer subpaths, the best normalized overlap was 0.814 in each. These are bounded shape screens, insensitive to physical scale and limited to the tested orientation. They cannot establish or rule out a redesigned or rotated counterpart. The named Corprey relief plates are model comparisons. The Kunis fill is coarser at 8,062 m per map pixel. The earlier procedural shoreline and the fixture sea-name control supply derived geometry and ownership. Neither adds an authored observation at the mouth. [Expanded-map screen](survey_r3/out/EXPANDED.json) · [Detail-map metadata](survey_r4/out/DETAIL.json) · [Outline screen](survey_r7/out/VECTORS.json) · [Shoreline feather derivation](../../../../v3_new_world/modeling/derivations/47_shoreline_feather.md)

## Fixture readback

| Fixture | Original LP pixels sampled | Fixture cells | Water cells | Art versus C2 disagreements |
|---|---:|---:|---:|---:|
| 6 km | 12 | 14,400 | 4,412 | 0 |
| 12 km | 40 | 57,600 | 22,168 | 0 |

The inverse registration projects the original PNG into each saved chart. Reopening the resulting mask reproduces the original classes, and the shared 6 km area matches exactly. As a resolution test, two hypothetical crossings were placed 50 m inland and 50 m seaward of the corner. Both classify every sampled original center on the ten-pixel trace identically. They give opposite wet/dry answers at the two adjacent fixture centers. This comparison measures what the source can distinguish. The hypotheses were never applied to the terrain. [Fixture results and competing positions](verify_r1/out/VERIFY.json)

The independent C2 descent still follows six steps over 17.256 km to the same Kunis receiver. All marine stages remain bit-exact at 0 m, all sampled parent heights and route heights reproduce, and the bounded 116 m bed retains its local Kunis ownership. A 50 m geographic binding still needs a located shore control at this outlet. Attempt 27 and the final sea polygons remain held.

Eight owned workers used 18.525570 seconds. Three unsuccessful workers are retained. The first inventory hit a large-image header guard. The first vector worker exited before saving diagnostics. The next vector read encountered a 116.6 MB background stream, and restricting the read to the outline layer completed the check. [Accounting and retained failures](checkpoint/CHECKPOINT.json)
