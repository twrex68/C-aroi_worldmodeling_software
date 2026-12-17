# C-052 · LP-E031 slope breaks

[Compare all three surfaces](COMPARE.html) · [Full native window](verify_r3/out/restored.png) · [Side by side](verify_r3/out/COMPARISON.png)

Keep C-051 pending author review. The geometry recovered part of the shoulder definition lost after C-050. The gain does not translate to more continuous light contrast.

| Southeast | C-050 | C-051 | C-052 |
| --- | ---: | ---: | ---: |
| Median relief over 1 km | 35.28 m | 36.07 m | 34.60 m |
| Median absolute 50 m Gaussian residual | 0.645 m | 0.454 m | 0.407 m |
| Median flank rise | 4.05 m | 4.46 m | 4.48 m |
| Both sides above bed with easing grade | 24.4% | 17.1% | 19.8% |
| Sustained bilateral grade breaks | 82 | 39 | 44 |
| Sustained luminance contrast | 594 | 958 | 935 |

[Matched profiles](profile_r1/out/PROFILE.json) cover 6,045 sections draining 0.16 to under 1 km². At each flank compare the 50–150 m grade with the 150–250 m grade. Count a pair if both outer grades decrease and both mean flank heights at 150, 200 and 250 m exceed the bed. The median grade decrease still falls below zero at −0.10 percentage points. Across all 20,528 sections paired breaks rose from 16.1% to 17.8%, below C-050's 28.6%.

The stricter run test also requires positive inner grades at six consecutive stations. The lighting test requires both flanks above the bed and at least two gray levels of difference at each station. These are different tests on 3,620 overlapping stretches of at least 250 m. Aspect affects lighting. Neither proxy establishes natural appearance.

## Construction and checks

The optional valley_breaks module integrates minor drainage at two physical widths. A narrow floor takes height from its immediate surroundings, with a compensating shoulder and a terrain-dependent limit on incision. Smoothing reduces projection artifacts across the panel. The combined displacement is constrained against C-051's original downhill choices. No district coordinates or named reaches enter the method. This test covers a single real panel.

The first build increased the texture proxy by 13%. The second lost strict descent after successive projections and stopped before saving terrain. The third used the original fall for the combined displacement. A guard skips panels without eligible mobile tributaries. Replay checks the saved result after that guard.

The 64 km panel at 50 m spacing yields the same 801-square window. All 34 [saved checks](verify_r3/out/VERIFY.json) passed, including exact C-050 dry receivers and mapped channel beds, C-051 controls, 31 incoming and 33 outgoing crossings. The diagnostic tolerance for regional median relief was ±5% and the southeast fine residual could rise at most 2% from C-051. The obligations gate reported 25 rows without locators. The worker did not test those rows. Six synthetic cases covered transposition, locked samples and 25, 50 and 100 m pitch.

## Review outcome

The first visual reviewer missed an identical control and was discarded. The replacement passed and rated both orders the same. Just west of the central bend the shoulders still look rounded. The goal reviewer passed the controls but gave different calls in reverse order (cannot tell and same). The controller records no verdict and precludes a goal disposition. No promotion. All 14 fields replayed exactly. Eleven jobs consumed 120.06 owner seconds, including the failed second build.
