# LP-E031 · C-055 reach solver

**Keep C-053 for valley definition.** Adaptive geometry did not improve the smaller valleys in this test. At 50 m per pixel under normal northwest light, the smaller hollows east of the central bend fade into the slopes about as quickly as in C-053. The southeastern relief still reads as short disconnected folds. The full-scale rendering and measurements do not support promotion. This was a direct inspection. The failed slope-break check precluded blind plate review.

[Toggle all six views](COMPARE.html) · [C-053 beside C-055](verify_r3/out/COMPARISON.png) · [Full-scale C-055](verify_r3/out/restored.png) · [Method](METHOD.md) · [Verification](verify_r3/out/VERIFY.json) · [Reach counts](profile_r1/out/PROFILE.json)

## Results

| Measure | C-053 | Fixed geometry | C-055 |
| --- | ---: | ---: | ---: |
| Southeast median relief over 1 km | 35.11 m | 35.40 m | 35.47 m |
| Southeast fine texture | 0.457 m | 0.449 m | 0.452 m |
| Southeast median flank rise | 5.49 m | 5.48 m | 5.51 m |
| Southeast median grade decrease | 0.482 pp | 0.471 pp | 0.412 pp |
| Paired breaks at 6,045 southeast sections | 35.8% | 35.3% | 34.2% |
| Sustained southeast breaks over six stations | 221 | 211 | 193 |
| Sustained southeast light contrast over six stations | 1,011 | 989 | 1,012 |
| Full window over three stations | 3,448 | 3,311 | 3,127 |
| Full window over six stations | 1,101 | 1,037 | 960 |
| Full window over nine stations | 347 | 314 | 287 |
| Full window over twelve stations | 104 | 86 | 82 |

Grade change is in percentage points. All section and stretch comparisons use fixed locations. The 193 southeast stretches comprise 180 retained and 13 new. Losing 41 existing stretches outweighed the gains. Neither arm recovered a complete six-station break at any of the 32 previously probed starts. These starts were selected for past difficulty. Their outcomes do not measure district prevalence.

The C-050 drainage graph, bed heights, 31 incoming and 33 outgoing crossings, stages and watershed passed. Median 1 km relief was 46.06 m across the window versus 44.57 m in C-050, and 35.47 m versus 35.28 m in the southeast. The southeast residual of 0.4518 m was slightly below C-051's 0.4540 m. The only failure among 39 checks was the median grade decrease relative to C-053.

## Interpretation

The trial projection selected the default shape for 1,669 reaches, narrower sections for 2,004, wider ones for 2,896 and rotated sections for 2,747. Selection and fitting used 51,499 stations on the 64 km connected panel. The fixed-geometry arm retained more consecutive breaks at every length. A different fitting angle changes which elevations are optimized. The independent evaluation at unchanged stations shows that a local choice of width and orientation does not guarantee continuity after enforcement.

The first attempt lost strict downhill flow at stored precision. The second restored 873 samples to the original heights, achieved 41.8% paired southeast breaks and exceeded the fine-texture ceiling with a 0.478 m residual. The final correction preserved texture and required zero rollbacks but lost that definition. No result justifies relaxing the hydrology checks.

The solver uses a trial projection and soft targets. It does not enforce a positive minimum break at every station. A future test should start with the bounded, feasible cases from C-054 and explicitly require consecutive breaks while minimizing terrain displacement and preserving already successful stretches. Test those local solutions before any new panel build.

The final synthetic tests passed at 25, 50 and 100 m pitch and on their transposes. Replay reproduced all 14 saved fields exactly. The 11 worker jobs used 257.14 seconds. The obligations gate reported 25 rows without locators that it could not test.
