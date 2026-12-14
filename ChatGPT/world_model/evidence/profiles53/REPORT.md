# C-053 · Continuous tributary profiles on LP-E031

[Compare the four stages at native scale](COMPARE.html) · [Normal light](verify_r2/out/restored.png) · [C-051 alongside C-053](verify_r2/out/COMPARISON.png)

**Revise.** Both reviewers saw a tie in both orders. The measurable recovery of valley shoulders has little effect on how far the smaller valleys can be followed in normal light. Keep C-051 as the visual baseline and C-050 as the drainage reference.

## Where the definition goes

| Southeast | C-050 | C-051 | Before enforcement | C-053 |
| --- | ---: | ---: | ---: | ---: |
| Median 1 km relief, m | 35.28 | 36.07 | 37.67 | 35.11 |
| Median absolute 50 m Gaussian residual, m | 0.645 | 0.454 | 0.400 | 0.457 |
| Median rise beside tributaries, m | 4.05 | 4.46 | 8.07 | 5.49 |
| Grade eases on both flanks | 24.4% | 17.1% | 67.0% | 35.8% |
| Sustained paired breaks | 82 | 39 | 1,417 | 221 |
| Sustained light contrast | 594 | 958 | 1,287 | 1,011 |
| Dry receiver changes on full grid | 0 | 0 | 662,715 | 0 |

[Matched sections](profile_r1/out/PROFILE.json) use the same 6,045 southeast stations draining 0.16 to under 1 km². Both mean flank heights at 150, 200 and 250 m must exceed the bed, and both 150–250 m grades must be gentler than the corresponding 50–150 m grades. Across all 20,528 window stations the share increased from 16.1% in C-051 to 39.6%.

The sustained test also requires positive inner grades at six consecutive stations across 3,620 overlapping stretches of at least 250 m. The separate contrast test requires both sides above the bed and a difference of at least two gray levels between flanks at all six stations. Aspect affects the result. Counts are descriptive, not independent observations. The proposal is diagnostic only. Its grade breaks frequently disappear when the original routing is restored.

## Method and scope

The optional valley_profiles module takes the C-050 flow graph and C-051 heights. It traces the dominant upstream branch and downstream path to estimate direction at 83,343 stations, tapering into feeders. Contributing area sets width and depth, local cross-slope tilt varies bank widths, and weighted sections overlap through junctions. A single proposal covers the 64 km panel before any new routing constraints. Protected heights remain fixed. The solver enforces the original steepest downhill choices, reduces short-wavelength deviations from the proposal, then rechecks those same inequalities. The 40 km window is extracted afterward. No review-window coordinates enter the constructor. Real-world transfer to another district remains untested.

The first solve increased the southeast texture residual to 0.493 m. The second reduced it to 0.457 m. Diagnostic tolerances were ±5% for median relief against C-050 and C-051, and at most 2% higher residual than C-051. [All 35 checks](verify_r2/out/VERIFY.json) passed, including the full graph, stages, mapped beds and 31 incoming and 33 outgoing crossings. The obligations gate reported 25 rows without locators that it could not test.

The first synthetic exclusion check caught a change to a plane with only subthreshold feeders. A guard now requires an eligible mobile channel before using feeders. C-052 received the approved one-time administrative closure. Its goal control remains no verdict and the review harness is unchanged.

All six synthetic cases passed after the guard, including transposes at 25, 50 and 100 m spacing. Replay reproduced all 14 fields exactly. Nine workers consumed 92.82 seconds. Both blind control batches passed. The next proposed test fits paired banks along entire reaches while enforcing the original receivers during fitting.
