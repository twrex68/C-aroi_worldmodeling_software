# C-049 · LP-E031 drainage across the original window

**Pass for drainage progress. Visual acceptance remains open.** Inspect [the comparison](COMPARE.html), [normal light](verify_r3/out/wide.png), [the overlay](verify_r3/out/wide_network.png) or [the full panel](verify_r3/out/context.png). The diagnostic is confined to LP-E031. No production terrain was replaced.

## What changed

The 40 km C-048 review window is centred at native row 5844, column 5316. It occupies rows and columns 240 through 1040 inclusive of a 1281-square grid with 50 m samples. The full physical span is 64 km. All receivers, contributing areas and straight-run lengths were calculated before extracting the centre. The outer perimeter and the original water surface remain the only terminals. The river is a fixed receiving reach. Its continuation outside that reach and downstream geography beyond the 64 km panel were not tested.

The same C2 native grid and projection, original axis, channel mask, stations and water levels were used. Each random landscape and divide layer preserves its original central samples, with a smooth transition to independent context outside the view. Drainage and subsequent landform evolution are free to change the interior. These surfaces are available locally by hash in identities.csv.

| Test | Runs ≥1 km in view | Runs ≥1 km on full domain | Longest on full domain |
|---|---:|---:|---:|
| C-048 final diagnostic, 40 km | 38 | 38 | 6.60 km |
| C-049 wider input, before tributary carving | 32 | 117 | 11.40 km |
| Wider domain, existing carver | 25 | 72 | 5.16 km |
| Variable grade | 0 | 1 | 1.061 km |
| Variable grade and pre-incision bends | 0 | 0 | 0.990 km |

The comparison with C-048 includes changes to the carver. The first wider run uses the checked carver at 43d0a961d, whereas C-048's displayed diagnostic was its last rejected correction. Widening by itself did not solve straightness. All three C-049 builds use the same wider input. The second and third reuse the exact post-divide proposal from build_r1. repeat_r1 regenerates everything from the wider native source and exactly matches all 14 arrays.

The carver varies minimum downhill fall using spatially correlated fields. It previews where incision would concentrate drainage along a straight line. The resulting mask moves shallow beds and both shoulders together before re-extracting the flow graph and cutting the channels. Existing fixed-control, destination and straightness checks remain in place. No site coordinates enter that method. Layouts outside the tested panel still need transfer and seam testing.

## Saved-surface verification

All 14 checks passed. Independent steepest descent and indegree accumulation traced all 1,640,961 cells to the fixed river or outer perimeter and reproduced the stored 46,617 channel links. The review window includes 18,613 mapped donors. There are 31 incoming and 33 outgoing mapped links at the former boundary. The fixed river receives 55 distinct mapped mouth cells. Thresholds are 1 km² of upstream area and uninterrupted identical eight-neighbour steps for 1 km. The longest run spans 14 diagonal steps, just below the limit. This metric does not rule out near-straight reaches, small angular bends or short parallel cuts.

The window's contributing area to the river changed from 559.37 km² in C-048 to 966.72 km². Most of this difference was present on the wider input (965.43 km²). Across the full panel 831 samples switched between the river and perimeter during grading. The test permits local drainage reorganization. It does not prove unchanged watershed boundaries. See [readback](verify_r3/out/VERIFY.json). The earlier verify_r2 longest_visible_m field considered only over-limit runs and returned zero when none were visible. The final verifier measures all lengths.

## Full-scale review

The old eastern right angle and parallel edge channels have given way to branching paths. The terrain alone does not communicate those paths clearly. Southeast of the river, broad low-contrast areas conceal the smaller valleys. The ordinary northwest-light images use the same paint function at one pixel per sample with no contrast adjustment. Both independent reviewers passed their shuffled controls and preferred the new network. Neither considered the southeast visually resolved.

A separate [local relief check](relief_r1/out/RELIEF.json) measures the high-to-low range of each 21 × 21 neighbourhood centred on dry land, omitting incomplete windows. The southeastern quadrant median fell from 50.55 m to 23.73 m. The share below 5 m rose from zero to 19.46 percent. The whole-window median fell from 49.26 m to 43.29 m even as the broader 5th–95th percentile range increased. Preserve the connected drainage and recover visible tributary shoulders on smooth ground in the next iteration.

Eleven owned jobs used 100.36 seconds. Both failed builds and their diagnostics were retained. Ten targeted tests passed. See jobs.csv, verify_r3/out/VERIFY.json, test_r1/out, repeat_r1/out and the controller record. The 25 unlocated obligations and unresolved route extents in the gate warnings remain limitations.
