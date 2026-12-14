# C-050 · Restoring valley relief on LP-E031

**Pass for progress, awaiting author review.** [Compare the same 40 km window](COMPARE.html) or see [the full 64 km panel](verify_r3/out/context.png). The images use the reference northwest light at 50 m per pixel. Both blind reviewers saw a modest improvement in the southeast. Low rises now break up the smooth areas. Fine stippling remains, and the smaller valley sides can be hard to follow towards the river.

## Matched results

| Measurement | C-049 | C-050 |
|---|---:|---:|
| Southeast median 1 km relief | 23.73 m | 35.28 m |
| Southeast below 5 m of local relief | 19.46% | 0.006% |
| Northwest median 1 km relief | 47.39 m | 47.64 m |
| Entire review window median 1 km relief | 43.29 m | 44.57 m |
| Southeast median slope | 0.59° | 2.21° |
| Southeast 99th percentile slope | 8.42° | 9.86° |
| Mapped links on full panel | 46,617 | 46,617 |
| Mapped links entering / leaving view | 31 / 33 | 31 / 33 |
| Straight runs ≥1 km | 0 | 0 |

Local relief is the elevation range in a 21 × 21 neighbourhood centred on each dry sample. Centres within ten samples of the view edge are excluded. The southeast is the lower-right quadrant excluding centre lines. The threshold describes local relief only. It does not establish that a valley is readable. The southeast remains lower in relief than the northwest.

[Independent readback](verify_r3/out/VERIFY.json) recalculated steepest descent across all 1,640,961 samples before cropping. Every dry receiver is identical, including minor branches. The independent graph accumulation reproduces every saved donor, receiver and contributing count. All mapped channel beds, stages, river cells, centreline, outer elevations and destinations are unchanged. The prior normal-light image matches the C-049 PNG exactly. All 25 checks passed. [Replay](repeat_r1/out/REPLAY.json) matched all 14 arrays.

## Method and limits

The opt-in function in production_research/drained_relief.py identifies a deficit of local relief using a physical neighbourhood across the entire panel. Smoothed distance to two sizes of contributing channel and correlated hillslope variability define a proposed positive uplift. The generator has no LP-E031 coordinates, quadrants or manual feature selections. Fixed cells and mapped beds cannot rise. For each dry cell it compares the original downhill direction with all competing neighbours and limits the new elevation differences so the original receiver remains steepest. A work queue revisits terrain adjacent to a correction. Local limits on added gradient and curvature restrain pointed peaks. The southeast is used only for assessment.

The method expects an already draining rectangular panel with fixed perimeter. Its height scales target rolling plains. Six analytical tests at 25, 50 and 100 m spacing with transposed layouts retained receivers, counts and controls. Protected and steep-ground exclusions also passed. Cross-district visual transfer remains untested. This is a candidate and does not modify stored production terrain.

## Retained attempts

The initial full-grid iteration reached its convergence limit. The first queue implementation preserved drainage but created grainy peaks. Its southeast 99th percentile slope reached 30.29° despite a favourable median relief value. The final solver limits shoulder gradient and curvature while sharing the available elevation change between adjacent cells. This reduced the southeast 99th percentile slope to 9.86°. The earlier outputs are retained for diagnosis only.

Nine owned jobs used 76.31 seconds. See jobs.csv, identities.csv, test_r2/out/TESTS.json and the controller. Both fresh reviewer control sets passed. Unlocated obligations and unresolved corridor extents remain as listed in the gate reports.
