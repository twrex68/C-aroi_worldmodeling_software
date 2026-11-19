# Network-first plains constructor, 15 November 2026

Session record by Claude, primary code writer from 15 November until the author hands back (decision D-5 in [AUTHOR_DECISION_LOG_2026-11-15.md](AUTHOR_DECISION_LOG_2026-11-15.md)). Serves S1: repair the frozen failure fixture. Earlier records of this session: [er14 bound-source diagnosis](../../consulting%20-%20claude/2026-11-15_er14_bound_source_diagnosis.md), [rd15 request-datum test](../../consulting%20-%20claude/2026-11-15_rd15_request_datum_test.md), [audit](../terrain_progress_audit_20261114_b/REPORT.md).

## Result

**The frozen fixture passes every gate for the first time**, with a new constructor that builds the drainage network first and the relief upward from it.

| Final field on the 177,317-cell fixture | Median slope (1.085 to 3.507) | Slope p90 (3.066 to 9.332) | 1 km relief (18.785 to 54) | Hurst (0.421 to 0.730) | Drains | Fails |
|---|---:|---:|---:|---:|---|---|
| Existing v147 (noise, stamp, projection) | 0.190 | 4.560 | 14.71 | 0.350 | yes | three ranges |
| hg14 headroom guidance | 1.451 | 3.173 | 18.52 | 0.462 | yes | relief |
| **nf15 network-first, `probe_r4`** | **1.552** | **3.147** | **21.95** | **0.539** | yes | none |

All 34,273 fixed controls are exact. Every cell reaches a port by strict raw descent. Heights stay inside the registered limits (maximum raise 29.71 m of 30.13 m; nothing below the baseline beyond float rounding). No projector is called and no error against a noise surface exists. Raw straight-run p99 is 0.84 km, maximum 2.56 km. An independent readback that imports none of the new code confirms controls, drainage, limits and metrics.

Status: implemented and unit tested as an experimental component; tested on one analytical fixture; **not** scientifically validated, **not** author-accepted terrain, **not** integrated into the producer, **not** run on the real frame. Slope p90 is 0.08 degrees above its range minimum, so that margin is thin.

Plate (diagnostic, three panels, same light and colour scale): `evidence/nf15/probe_r4/out/PLATE.png`.

## What was wrong (findings)

### Architecture

1. **Wrong construction order.** The plains carver made heights from value noise about the coarse baseline, stamped channels on them, then projected the result onto drainable fields inside fixed limits. Noise is not a drainage landscape: 26.4 percent of the initial request is closed basins with no boundary involved. The projection can only fill and flatten. That is the 0.19 degree median slope, the bands and the 7 km straight runs. Every round from v145 to rd15 worked on the projection, not the order.
2. **The baseline is flat and every exit is pinned at it.** The fixture baseline falls about 1.4 m over 25 km and the collar is fixed at it. The request was centred on the baseline with a symmetric limit of plus or minus 30.13 m, so half of it lies below any exit. The barrier is the 1 km taper zone inside the collar, not the collar itself (rd15, section 6).
3. **A 0.5 percent minimum grade on a plain.** The projector's drop law asks 0.005 m/m along every drainage edge, or half the baseline fall where the baseline descends. Over 25 km that is 125 m, impossible inside 30 m, so the "half the baseline fall" fallback governed 96.7 percent of near-binding edges and imposed the baseline's south-east direction. Real lowland channels run at 0.01 to 0.1 percent. The law is a numerical device, not physics and not authored.
4. **The adjustment limit equals the relief target.** `max_initial_adjustment_m` was set to the 30.13 m relief target. With only the upper half of the band drainable, a target of 30 m of local relief had to fit in 30 m of total range.
5. **The coarse height is used as a floor, not a mean.** Fixing every exit at the coarse height forces all relief upward. Mean height above baseline is +12.3 m in nf15, +11.8 m in hg14, and was +19.4 m on real attempt 19. nf15 does not fix this; see "Not solved".

### Process

6. **A self-imposed gate was treated as a requirement.** "Error against the original request" measures closeness to a seeded noise field. sf14, jt14, er14, bs14 and rd15 all searched under it. The author removed it as a gate on 15 November (D-2).
7. **Variants continued after the cause was on record.** sl14 recorded that routing cannot keep heights below the drainage floor. Three more rounds searched tree space anyway. bs14 (mine) spent 557 s doing the same.
8. **Scalar ranges stood in for looking.** The layout allowance was exhausted, so no one looked at a fixture result for many rounds. rd15's failed variant passed relief with a Hurst of 0.015. The first nf15 plate showed its defect in seconds.
9. **Ceremony outweighs output.** About 25 recorded rounds since 12 November, each with ledgers to seven decimals, and no accepted terrain.

### My own mistakes in this session

10. **bs14 time estimate.** Expected 240 s, ran 557.57 s against the 600 s ceiling.
11. **rd15 design error.** I changed the ceiling witness together with the error box, so the run did not test what I said it tested.
12. **Wrong claim.** I wrote that the Hurst failure was independent of drainage. hg14 contradicts it.
13. **Recommended option B before measuring it.** The measurement showed the simple form does nothing.
14. **Proposed "clean option A"** after that, which was one more step in the same hole. Withdrawn in D-4.

15a. **A fixture pass was reported from one seed.** The first closing message led with "passes every gate". True for that seed; a second seed should have been run before saying it, since the p90 margin was visibly thin.
15b. **Diagnostic job `probe_r6` failed** on an empty class (no capped cells inside the measured mask); fixed and rerun as `probe_r7`. 2.55 s charged.

15c. **`probe_r10` reported the wrong receiving depth** for three cases whose depth search ran out of steps: the report carried the next iterate (up to 36.2 m, outside the band) and the field was built at 29.63 m. Heights, gates and metrics were right. The independent verifier caught it (`verify_r3`, 3.86 s, retained). Corrected in `centred.py`; erratum beside the job.
15d. **I predicted the anchor table before running and ran anyway without saying so in the test description.** The author was told the anchor "stays exact" and not what that would do. The plate and the no-anchor diagnostic now state it.

15e. **Mis-stated gate in `probe_r12`.** I gated "nothing below the coarse height". Channels grade to their collar root and sit up to 3.4 cm under the sloping plane, which the registered lower limit allows. The independent verifier refused it (`verify_r5`, retained). Gate corrected to the registered lower limit and the run repeated as `probe_r13` with identical heights. The earlier sentence "nothing below the baseline beyond float rounding" was true for seed 20261112 only.

### Code defects found

15. None in production code this session. In my own new module during development: tree path length was used to calibrate the channel threshold, which overstated the hillslope half-width (`probe_r2`); fixed by using straight distance to the nearest channel. Float32 ties on the roll-over tail needed a strictness pass for hillslope cells (126 cells adjusted in `probe_r4`).

## The solution

`world_model/network_first.py`, function `construct`. Inputs: float32 base, authored and context fixed masks, ports, metric geometry, the existing seeded noise, control distance, the four scalar targets, the raise and lowering limits and the taper length.

1. **Trunks.** Each authored interior fixed cell is routed by least cost to a lower fixed cell. Heights along the trunk are interpolated strictly between the two fixed heights. The fixture's one anchor gets a 9.6 km trunk falling 0.123 m.
2. **Forest.** A least-cost forest grows from all fixed cells and trunks over the editable cells. The noise is the routing cost (erodibility), never a height.
3. **Channels.** Drainage area is accumulated. Cells above an area threshold are channels. They rise from their root with slope proportional to area to the power minus 0.45, scaled so the largest channel rise is a quarter of the raise limit (7.53 m).
4. **Hillslopes.** Each hillslope cell takes the least slope-weighted distance to a channel. Its gradient is the target median slope times a lognormal factor of the noise whose spread comes from the p90 to p50 target ratio. Every cell has a lower parent, so there are no pits.
5. **Roll-over.** Above 60 percent of the hillslope budget the rise bends smoothly toward the budget, in place of a hard cap. The registered upper limit still bounds everything.
6. **Threshold.** The channel threshold is chosen so the 90th percentile of straight distance to a channel matches the hillslope length implied by the targets (budget over slope, 560 m).

Declared heuristics, not calibrated physics: channel relief share 0.25, concavity 0.45, cost contrast 1.0, distance quantile 0.9, roll-over start 0.6. None was searched. The four runs changed the hillslope form, each for a stated structural reason:

| Run | Hillslope form | Slope p50 | p90 | Relief | Hurst | Why replaced |
|---|---|---:|---:|---:|---:|---|
| `probe_r1` | slope summed along forest paths | 3.199 | 9.249 | 27.41 | 0.198 | neighbouring paths disagree: hair-like streaks |
| `probe_r2` | Poisson solve, threshold from path length | 0.823 | 2.911 | 14.14 | 0.523 | channels far too dense; path length is not half-width |
| `probe_r3` | Poisson solve, threshold from straight distance | 0.787 | 4.164 | 26.46 | 0.551 | 35.8 percent of cells flat on the hard cap |
| `probe_r4` | slope-weighted distance with roll-over | 1.552 | 3.147 | 21.95 | 0.539 | kept |

This was four designs in a row. I stopped at the first that passed and did not tune it further.

## Transfer cases (after D-6, "Yes, continue plan")

The unchanged constructor was run on seven cases of the same fixture: the original, three mirror images (north-south, east-west, both), and the three seeds after the fixture seed. The seeds were not selected; all are reported. Mirror cases flip every input, construct, and are scored turned back, so each is the same physical problem in another array order.

| Case (`probe_r5`) | Slope p50 | p90 (min 3.066) | Relief | Hurst | Gates |
|---|---:|---:|---:|---:|---|
| seed 20261112, original | 1.552 | 3.147 | 21.95 | 0.539 | all pass |
| seed 20261112, mirror north-south | 1.553 | 3.147 | 21.95 | 0.539 | all pass |
| seed 20261112, mirror east-west | 1.552 | 3.147 | 21.95 | 0.539 | all pass |
| seed 20261112, rotated 180 | 1.552 | 3.147 | 21.95 | 0.539 | all pass |
| seed 20261113 | 1.593 | 3.262 | 22.44 | 0.517 | all pass |
| seed 20261114 | 1.486 | **2.966** | 20.97 | 0.540 | **fails slope p90 by 0.100** |
| seed 20261115 | 1.497 | 3.216 | 21.73 | 0.517 | all pass |

Findings:

- **No orientation dependence.** The mirror cases match the original on at least 99.5 percent of cells; the rest differ through heap tie order (largest difference 1.85 m at isolated cells, RMS under 0.04 m). Metrics agree to the third decimal.
- **The pass is not robust to the seed.** Three of four seeds pass. One misses the slope p90 minimum by 0.10 degrees. The thin p90 margin recorded above is a real weakness, not a formality.
- **Controls, drainage and limits hold on every case.** Only the morphology referee separates them.
- Mean height above baseline stays between +12.3 and +12.7 m.

### Why slopes fall short (`probe_r7`, measured on `probe_r4`)

The constructor asks for a median hillslope gradient of 2.31 degrees and the referee measures 1.55. Split by constructor class on the measured cells:

| Class | Share | Median slope |
|---|---:|---:|
| Channels and roots | 8.1 percent | 0.36 |
| Hillslope below the roll-over knee | 61.6 percent | 1.83 |
| Hillslope above the knee (rolled) | 30.3 percent | 1.19 |

Below the knee the surface delivers what was asked (realised over asked, median 1.04). The loss is the roll-over: steep cells use their height budget quickly, pass the knee and are flattened, so the steep tail the p90 measure looks at is the part removed. One tenth of hillslope cells would need more than 146 percent of the budget. The channel threshold was calibrated on straight distance at the median slope, not on the height the slopes actually consume.

### One correction tried and rejected (`probe_r8`)

Opt-in argument `hillslope_measure='travel'`: calibrate the channel threshold on the slope-weighted rise, same quantile rule, no new number. Default behaviour is unchanged (null regression below).

| Seed | Slope p50 | p90 | Relief | Hurst (min 0.421) | Gates |
|---|---:|---:|---:|---:|---|
| 20261112 (and its three mirrors) | 1.737 | 3.667 | 20.57 | 0.435 | all pass |
| 20261113 | 1.813 | 3.811 | 21.02 | 0.409 | fails Hurst |
| 20261114 | 1.659 | 3.619 | 18.91 | 0.413 | fails Hurst |
| 20261115 | 1.729 | 3.922 | 19.97 | 0.388 | fails Hurst |

It does what it was built to do (rolled share 30 to 20 percent, both slope measures up, p90 clear on every seed) and it costs more than it gives: channel spacing nearly halves (distance to a channel at the 90th percentile 504 m to about 300 m), relief drops, and Hurst falls below range on three of four seeds. **Not adopted.** The argument stays in the module, off by default and marked as rejected, so the test is reproducible. I ran one correction and stopped.

What this shows: inside a 30 m upward-only band, slope, relief and Hurst trade against one another. More channels buy slope and spend relief and long-range structure. The default form sits near the best balance and still fails one seed in four. The lever that would relax the trade is height room (relief both above and below the coarse height, or a raise limit larger than the relief target), which is findings 4 and 5 and open decision 2, not a constructor setting.

Independent readback (`verify_r2`, imports none of the constructor): all 21 saved heights across `probe_r5`, `probe_r8` and `probe_r9` have exact controls, complete drainage and the raise limit, and its metrics and verdicts equal the reports. Null regression: after the module gained the argument, `probe_r9` reproduces every `probe_r5` height bit for bit, and the original case equals `probe_r4`.

Plates (diagnostic, seven panels each): `evidence/nf15/probe_r5/out/PLATE.png` (default) and `evidence/nf15/probe_r8/out/PLATE.png` (rejected travel form).

## Centred relief (after D-7, "Yes, test it")

Test-only control set on the same fixture: the 21-cell collar is constructed ground (32,560 cells released), the outermost ring (1,712 cells) is the receiving level a depth d below the coarse height, the authored anchor is exact, and every height stays within plus or minus 30.13 m of the coarse height. d is solved per case so the mean over the original measured area equals the coarse height. Same seeds, targets, ranges, referee and measured area.

The constructor gained one opt-in argument, `design_relief_m`: the relief the network is laid out for, separate from the room it may use. Default None reproduces `probe_r4`.

| Seed | Form | Slope p50 | p90 | Relief | Hurst | Depth d | Mean vs coarse | Gates |
|---|---|---:|---:|---:|---:|---:|---:|---|
| 20261112 | upward only (`probe_r5`) | 1.552 | 3.147 | 21.95 | 0.539 | 0 | +12.28 | pass |
| 20261112 | centred, relief designed | 1.963 | 4.119 | 26.84 | 0.569 | 22.02 | +0.03 | pass |
| 20261113 | upward only | 1.593 | 3.262 | 22.44 | 0.517 | 0 | +12.71 | pass |
| 20261113 | centred, relief designed | 2.041 | 4.145 | 28.28 | 0.567 | 20.11 | +0.02 | pass |
| 20261114 | upward only | 1.486 | 2.966 | 20.97 | 0.540 | 0 | +12.47 | **fails p90** |
| 20261114 | centred, relief designed | 1.853 | 4.016 | 26.42 | 0.570 | 23.58 | +0.05 | pass |
| 20261115 | upward only | 1.497 | 3.216 | 21.73 | 0.517 | 0 | +12.41 | pass |
| 20261115 | centred, relief designed | 1.921 | 4.176 | 27.60 | 0.539 | 16.24 | +0.03 | pass |

Findings (`probe_r10`):

- **Height room does relax the trade.** With the layout held to the 30.13 m relief target and the extra room given to the roll-over, all four seeds pass every range. The slope p90 margin goes from 0.08 to at least 0.95 degrees; rolled share from 30 to about 15 percent; channel spacing and Hurst stay where they were (distance to a channel at the 90th percentile about 500 m).
- **The upward bias is gone by construction** (mean within 0.05 m of the coarse height).
- **Valleys cross the old tile edge.** On the first row of cells inside the old collar, 66 to 83 percent lie below the coarse height, from about 20 m below to about 20 m above.
- **Room alone is not enough.** The other variant (`room_scaled`, layout scaled to the whole room) doubles the hillslope length, cannot centre the mean inside the band on three of four seeds (depth search runs to its limit, mean +3 to +7 m), and fails p90 on seed 20261114. It is reported and not used.

### Defect seen in the plate: the anchor stands on a table

The authored anchor is fixed at 308.086 m, which is the coarse height at that cell. With relief centred, every other valley floor is 16 to 24 m lower. The anchor's trunk therefore falls about 20 m to the ring over 8 to 12 km, everything that drains to it rides up with it, and the catchment stands as a raised table with a sharp edge against its neighbours. It is plain in row 3 of the plate. The scalar ranges pass anyway, which is finding 8 again. **This result is not acceptable terrain as it stands.**

Diagnostic `probe_r11` releases the anchor (labelled; a no-anchor field can never be a candidate because the anchor is authored). All four seeds still pass every range (slope p50 1.78 to 1.99, p90 3.60 to 4.05, relief 24.5 to 28.9, Hurst 0.54 to 0.57, depth d about 14 m) and the plate shows no table. So the gain comes from the height room and the table comes only from the anchor.

The conflict is real and not a coding matter: the coarse surface has no valleys, so the authored river level and the district mean height are the same number at the anchor. Fine relief has to put about 14 to 20 m between them. Either the river level holds and the district mean rises above the coarse height (upward-only, as now, with more room above), or the mean holds and the river level drops. That is open decision 5.

Independent readback (`verify_r4`): all twelve saved fields have the ring exactly at the depth used, the anchor exact where kept, complete drainage, every height within 30.1313 m of the coarse height, and metrics and verdicts equal to the reports. The first verifier run (`verify_r3`) failed and exposed a defect in my probe; see mistake 15c and `evidence/nf15/probe_r10_ERRATUM.md`.

Plates (diagnostic): `evidence/nf15/probe_r10/out/PLATE.png` (three rows: upward only, room scaled, relief designed) and `evidence/nf15/probe_r11/out/PLATE.png` (no-anchor diagnostic).

## Raise room (after D-8, "River level holds")

The author ruled that an authored water level holds and the district mean may sit above the coarse height. So the centred form is set aside for ground that drains to authored water, and the upward-only form was tested with more room above. Original fixture controls throughout: all 34,273 exact, including the anchor. The layout is held to the 30.13 m relief target (`design_relief_m`); only the raise limit changes. Sixteen cases, all reported.

| Raise limit | Seeds passing | Slope p50 | Slope p90 | Relief | Hurst | Lowest p90 margin | Mean above coarse | Highest point |
|---|---:|---|---|---|---|---:|---|---:|
| 30.1 m (x1, registered) | 3 of 4 | 1.49 to 1.59 | 2.97 to 3.26 | 21.0 to 22.4 | 0.52 to 0.54 | -0.10 | +12.3 to +12.7 | +30.1 |
| 37.7 m (x1.25) | 4 of 4 | 1.68 to 1.85 | 3.34 to 3.65 | 24.1 to 26.6 | 0.54 to 0.57 | 0.27 | +13.3 to +13.7 | +37.7 |
| 45.2 m (x1.5) | 4 of 4 | 1.80 to 2.02 | 3.65 to 3.98 | 25.7 to 29.1 | 0.56 to 0.59 | 0.59 | +14.0 to +14.4 | +45.2 |
| 60.3 m (x2) | 4 of 4 | 1.94 to 2.20 | 4.17 to 4.51 | 26.1 to 30.2 | 0.57 to 0.61 | 1.10 | +14.8 to +15.2 | +60.3 |

Targets for reference: slope p50 2.31, p90 5.36, relief 30.13, Hurst 0.555.

Findings (`probe_r13`):

- **Any room above the registered limit makes all four seeds pass**, and the margins grow steadily with room. Nothing else changes: the channel network is cell for cell the same at every factor (same threshold, same channel count), and controls, drainage and limits hold everywhere.
- **The cause is the one measured in `probe_r7`.** Rolled share falls from 32 percent to 24, 18 and 11 percent. The steep ground keeps climbing instead of being flattened.
- **Cost:** the mean rises by 1 to 3 m (to about +15 m at x2) and the highest ridges reach the limit. The plate shows the same valleys with taller, more peaked upland cores; the flat upland tops of the x1 form mostly go.
- **x2 comes closest to the four targets** and equals a number already registered on this fixture (the 60.26 m cut limit). x1.5 passes with a clear margin and keeps the highest ground 15 m lower.
- Channels sit up to 3.4 cm below the sloping coarse plane, because each grades to its root on the collar. Inside the registered lower limit; noted because I first wrote the gate as "nothing below the coarse height" (mistake 15e).

No anchor table: the anchor is at the valley-floor level again, with a 9.6 km trunk falling 0.12 m.

Independent readback (`verify_r6`): all sixteen fields have every original control exact, complete drainage, largest raise within the case's limit, and metrics and verdicts equal to the report; the x1 cases equal the `probe_r5` heights bit for bit.

Plate (diagnostic, 16 panels, one tint scale): `evidence/nf15/probe_r13/out/PLATE.png`.

Status: the registered raise limit is unchanged everywhere. Which limit a plains component should carry is open decision 6.

## Producer integration (after D-9, "60 m (2x)")

The author set the raise limit at twice the 1 km relief target. The constructor is now an opt-in route of the producer and the component adapter. Nothing existing calls it and every earlier route is unchanged.

- **Producer `l3_plains_stage_v148`** (patcher `_s12_patchers/make_plains_stage_v148.py`): v147 byte for byte, plus one appended function, `carve_reference_district_network_first`. Same call shape as the feasible route. It takes the registered noise, control distance, metric geometry and execution limits from the producer, calls `network_first.construct` with the layout designed for the relief target and the raise limit at `raise_relief_factor` times it, then runs the producer's own raw steepest-descent check on the result. No projector is called.
- **Adapter `district_carver.py`**: connectivity method `network_first` with exactly two numbers, `raise_relief_factor` and `max_lower_m`. Manufactured-component schema v3 only; both real-unit schemas refuse it. Its own code-binding list (`NETWORK_FIRST_CODE_PATHS`, which includes `network_first.py` and leaves out `drainage_contracts.py`) and its own retained field schema (18 fields, exact names and types checked before publication). No connectivity repair runs after it. Only the final surface is measured, since there is no initial or carved stage.
- **Tests** (`tests/test_network_first_producer.py`, four): every v147 function is unchanged in v148 and v148 starts with v147's bytes; the route drains, keeps controls, uses the room above the relief target and stays under the limit; refusals; and the adapter end to end (checkpoint, resume equality, report, retained schema, code-mutation refusal for both new files, real-unit and wrong-schema holds).
- **Fixture check** (`probe_r14`): the producer route at factor 2 on the frozen fixture reproduces the independently verified `probe_r13` heights **bit for bit on all four seeds**, with the producer's raw-descent check passing (no interior terminals) and all four morphology ranges met. Retained stages are 9,220,484 raw bytes on the fixture (52 bytes per cell, against 100 for the projector route).

### Limit found while integrating: the base must be near level

The constructor gives every channel the level of the fixed root it drains to, plus a small rise. That is right on a plain whose coarse surface is nearly level, which is what the fixture is (1.4 m of fall over 25 km). It is wrong where the coarse surface has real fall across the component: the existing valley test fixture, which falls 60 m across its sides, is refused by the registered limits, and the new tests assert that refusal. The route says so in its docstring.

This matters for the real frame. Before any real attempt I have to measure how much the coarse heights fall across the inland frame and between fixed supports. If that fall is more than a few metres, channel levels must follow the coarse surface downstream instead of inheriting a root level. That is a design change to the constructor, not a setting. Added to the plan as the first part of step 4.

## Floors follow the coarse surface (after D-17)

Consuming step: README shortest path step 3. Measured need: 14 percent of the real inland frame is more than 30 m from its nearest fixed support (`probe_r16`), which the merged form refuses.

New opt-in mode `floor_mode='surface'`; default `'root'` is untouched and bit-exact. Rule: no valley floor is set below the coarse surface; a floor may stand above it by at most the channel relief (the existing share of the design relief) and never more than the registered upper limit allows; each cell stands above its receiver by the designed step; where the upper limit leaves a cell with no lower neighbour, its receivers are lowered until the route descends. No new constant.

| Case (`probe_r19`, raise factor 2) | Slope p50 | p90 | Relief | Hurst | Gates |
|---|---:|---:|---:|---:|---|
| Level fixture, four seeds | 1.94 to 2.20 | 4.17 to 4.51 | 26.1 to 30.2 | 0.57 to 0.61 | all pass, all four ranges; within 6 cm of the root-mode heights |
| Tilted 9.5 m per km (291 m of coarse fall) | 2.26 | 4.91 | 35.8 | 0.52 | controls, drainage, limits, floors at the coarse surface (median 0.0 m) |
| Tilted 29.4 m per km, anchor released | 2.68 | 6.84 | 56.0 | 0.41 | controls, drainage, limits, floors at the coarse surface |
| Tilted 29.4 m per km, anchor kept | | | | | **refused**: the trunk from an authored point on ground this steep leaves the limits |

Two forms were tried, which is the stop limit.

- **Form 1 (`probe_r17`) failed on the look, not the numbers.** It forbade every routing step against the coarse slope. That leaves three grid directions on a tilted plane, and the plate showed dead-straight diagonal and east-west channels while every number gate passed. Finding 8 once more.
- **Form 2 (`probe_r18`, `probe_r19`)** bounds how far a floor may stand above the coarse surface in place of forbidding steps. Networks on tilted ground are dendritic again (raw straight-run p99 841 m, as on level ground).

Limits of form 2, seen in the plate `evidence/nf15/probe_r19/out/PLATE.png`: on tilted ground the ridges are one-sided with sharp crest lines, and at 29.4 m per km one corner shows fine parallel striping. Relief and Hurst at that tilt fall outside the plains ranges, which is expected since the tilt is in the measurement and that ground is probably not the plains district. An authored point on steep ground is refused, not handled; the real frame's one anchor is on the level plain. Not yet in the producer: v148 calls the default mode.

Mistakes in this step: I gated "floors within a metre of the coarse surface" on level cases, where floors rise by the designed channel relief (third mis-stated gate of the session); and the first unit test assumed root mode would refuse a slope it in fact clips silently when the lower limit is loose. Both corrected; the retained failures are `probe_r17` as evidence and `tests_r6`, `tests_r8`.

## Generated ground beside real plains (the seed question, D-16 and D-17)

The seeded fixture test was not run. I ran the smallest test that could decide it first: the generated fixture beside three qualified plains examples at the same cell size, tint and shading (`evidence/nf15/probe_r21/out/PLATE.png`; `probe_r20` is the same with one example and a clipped caption). Use is relative comparison under each source's own contract; no Earth array was written.

| Plain like-for-like numbers (not the referee) | Generated | Nebraska loess | Kansas west | Iowa till |
|---|---:|---:|---:|---:|
| Share of ground within 2 m of the valley-floor surface | 12 percent | 1 percent | 1 percent | 1 percent |
| Median height above the valley-floor surface | 8.4 m | 18.2 m | 18.8 m | 20.1 m |
| Distance to valley floor, 90th percentile | 1.0 km | 4.0 km | 6.9 km | 3.3 km |
| Slope p50 / p90 (degrees) | 2.0 / 4.2 | 1.7 / 3.2 | 1.2 / 4.1 | 2.4 / 4.5 |
| 1 km relief, median | 28 m | 19 m | 20 m | 25 m |

**Finding: the generated ground has the wrong shape, and the four gate numbers do not see it.** Real plains here are mostly broad upland with narrow incised valleys and fine feathery side valleys. The generated ground is the reverse: mostly low valley ground, wide valley floors and narrow ridges, evenly spaced. Slope, relief and Hurst overlap while the height distribution and valley spacing do not. A real seed set into this ground would read as an island at once, so the seed test would fail its own pass condition (no visible seam). Building the seeding machinery to confirm that is not justified yet.

What it points to, not started: the generator sets its valley spacing from "height budget over slope", which fills the ground with valleys. The examples say spacing is several times wider and uplands flatten. Two measured descriptors are missing from the targets: valley spacing and the height distribution above valley floors. Both can be measured on the qualified examples under the existing relative-comparison use.

Correction to what I told the author under D-16: I said seeded and generated ground would meet with "no separate stitching step". Worked through, that holds only where a seed is bounded by valley floors. A seed bounded by its natural edge, a divide, meets generated ground at different ridge heights and needs a transition zone. Seeding stays valid in principle; it is more work than I said.

Limits: three examples, all North American, one window each; held cells (up to 3 percent) were filled for display. The fixture is at raise factor 2.

## Shape calibration (after D-18)

Consuming step: README shortest path step 1, which asks for whole-feature organization and not only scalars. Three shape measures were taken on every qualified plains example with a usable window, by one plain routine used on both sides. Five of eight examples had a window (Nebraska, Kansas, Georgia, Iowa, Cordoba; four North American, one European). Uruguay, Guadalete and Southland had none with 95 percent eligible support.

| Measure | Earth range (five examples) | Generated before | Form 1: scaled, share 0.5 | Form 2: saturating, share 0.5 |
|---|---|---|---|---|
| Ground at valley-floor level | 0.5% to 7.9% | 10.6% to 11.6% | 7.3% to 8.2% | 3.2% to 3.4% |
| Median height above valley floors | 14.7 to 31.9 m | 8.4 to 8.9 m | 8.5 to 9.4 m | 11.9 to 12.6 m |
| Distance to a valley floor, 90th percentile | 3.1 to 6.9 km | 0.9 to 1.0 km | 1.5 to 1.6 km | 3.1 km to 3.5 km |

Two forms, the stop limit:

- **Form 1 (`probe_r22`): give channels a larger share of the relief.** One existing setting at 0.25, 0.5, 0.75. Upland height did not move, and at 0.75 Hurst fell out of range on every seed. Cause: the constructor shrinks every channel's climb by one factor so the longest fits, so small valleys never rise to the upland whatever the share.
- **Form 2 (`probe_r23`): let channels climb at their own grade and level off.** New opt-in `channel_profile='saturating'`; default `'scaled'` unchanged and bit-exact (`probe_r24` reproduces the verified heights on all four seeds). At share 0.5, on all four seeds: every gate and all four registered ranges pass (slope p50 1.96 to 2.21, p90 4.44 to 4.77, relief 21.9 to 26.4, Hurst 0.46 to 0.49); valley-floor share and valley spacing fall inside the Earth range; **upland height is still below it** (about 12 m against at least 14.7 m). At share 0.75 Hurst fails again.

Verdict: form 2 is a clear improvement and not a full pass against the condition I set (all three measures inside the Earth range). The plate (`evidence/nf15/probe_r23/out/PLATE.png`) shows large valleys with feathered side valleys and uplands at middle height, much nearer the Earth panels than before. Still visibly off: uplands are more cut up and lower than the real ones, and the main valley runs as a straight diagonal. Hurst margin at share 0.5 is thin (0.04 to 0.07 above the minimum). I stopped at two forms and did not try a third.

Open cause of the remaining gap, not yet diagnosed: where the upland height is lost (the channel ceiling, the hillslope part, or the fine network cutting into the upland).

The three measures are comparators from a plain routine. They are not registered gates of the referee; making them so is the author's decision. Nothing here is in the producer: v148 still calls the default forms.

## Diagnosis and repair of the shape (after D-19, "not close enough, diagnose and repair")

**Diagnosis (`probe_r25`).** One routine on both sides: median height above the valley-floor surface in bands of distance from valley-floor ground.

| Distance from valley floor | 0-100 m | 100-250 | 250-500 | 500-1000 | 1-2 km | 2-4 km |
|---|---:|---:|---:|---:|---:|---:|
| Real examples (five), height m | 2.7 to 3.8 | 5.3 to 9.2 | 10.8 to 18.8 | 14.7 to 28.0 | 17.3 to 37.0 | 18.4 to 32.4 |
| Generated, form of D-18 | 3.5 | 8.2 | 11.7 | 13.8 | 13.9 | 12.5 |
| Generated, repaired | 3.7 | 8.6 | 13.8 | 17.8 | 19.9 | 19.6 |

The D-18 form climbed like real ground for the first 500 m and then stopped at about 14 m, where real plains keep rising to roughly two thirds of their top height. A few ridges overshot. Two causes, both in how numbers were tied together, not in the method:

1. The height at which headwater valleys level off was tied to the setting that also fixes valley density. Raising one changed the other and broke Hurst.
2. Total height was set equal to the 1 km relief target. On the real examples the top height (95th percentile above valley floors) is about one and a half times the 1 km relief (1.39 to 1.71, median 1.52), because a 1 km window rarely holds both a valley floor and an upland top.

**Repair.** Two measured ratios from the examples replace the two ties:

- `upland_ratio` (new opt-in, saturating profile only): headwater valleys level off at this share of the total height. Measured: ground more than 1 km from a valley floor sits at 0.50 to 0.71 of the top, median 0.65.
- Total height is 1.5 times the 1 km relief target, passed as the design relief. Valley density is held at the D-18 value.

Two forms were run. The first (`probe_r26`, upland ratio alone) got the proportions right at too small a size: relief 13.7 to 14.1 m and slope p90 2.91 to 3.04 fell below their registered ranges. That measurement exposed cause 2. The second (`probe_r28`, repeated as `probe_r30` with identical numbers) adds the total height ratio:

| Four seeds | Slope p50 | Slope p90 | Relief | Hurst | Valley-floor share | Median height | Spacing p90 |
|---|---|---|---|---|---|---|---|
| Registered range or Earth range | 1.09 to 3.51 | 3.07 to 9.33 | 18.8 to 54 | 0.421 to 0.730 | 0.5% to 7.9% | 14.7 to 31.9 m | 3.1 to 6.9 km |
| Repaired form | 1.78 to 1.80 | 3.62 to 3.75 | 20.8 to 21.6 | 0.46 to 0.49 | 3.2% to 3.5% | 17.1 to 17.7 m | 3.5 to 3.9 km |

Every gate passes on all four seeds: controls exact, complete drainage, registered limits, all four registered ranges, and all three shape measures inside the real range. Top height 32 m (real 27 to 35 for four of five examples); median over top 0.54 (real 0.43 to 0.63). Plate: `evidence/nf15/probe_r30/out/PLATE.png`.

What still differs, from the plate and the numbers:

- The main valley still runs as a straight diagonal.
- Uplands are smoother than the real ones, with a few sharp crest lines; real uplands carry more fine texture.
- A blocky notch near the bottom edge of the generated panel, inside the collar taper zone, is unexplained.
- **The district mean now sits about 26 m above the coarse height**, up from about 15 m. Under D-8 the mean may sit above the coarse height; the amount has grown and the author should know.
- Margins are thin on two registered ranges: Hurst is 0.04 to 0.07 above its minimum, relief 2.0 to 2.8 m above its minimum.
- The two ratios come from five examples, four of them North American, one window each.

Status: opt-in arguments in the constructor; defaults unchanged and bit-exact against the verified fixture heights (`probe_r31`). Not in the producer. Fixture only. Not accepted terrain; the author judges the plate.

## Three visible defects (after D-20, "diagnose and fix these first")

Diagnosis job `probe_r32`, on the D-19 form, seed 20261112.

**1. Notch near the bottom edge, and the sharp crest lines: one cause.** Height jumped by up to 18 m between neighbouring cells along straight lines. Nothing else jumped there (limits, control distance and noise are smooth); only the drainage area did. Cause: a cell took its height from the floor of the nearest valley plus its own climb, so wherever a low valley's ground met ground belonging to a high side valley the surface stepped. The earlier scaled form hid this because all floors were within a few metres. I explained it in two stages:

- Form 1 (`probe_r33`, `probe_r34`): build hillsides as one continuous surface rising from every valley floor (`hillslope_form='envelope'`). Every registered margin improved, but the jump was still 17.7 m. My explanation was incomplete.
- Form 2 (`probe_r37` on): the jumps left were between neighbouring valley-floor cells of different valleys. Valley floors now join the same continuous surface: a high floor beside lower ground comes down to meet it. A unit test asserts no step between neighbouring editable cells exceeds one cell at the steepest local gradient.

What remains above 5 m between neighbours (about 1.3 percent of pairs, at most 12 m) is not a step but steep ground: the lognormal tail of the slope factor (`probe_r45`). Recorded, not changed.

**2. Uplands.** Measured against the five examples in bands of distance from valley floors. Fine roughness already matched (generated 2.1 to 2.9 m, real 1.7 to 3.3 m for four examples). What differed was sharpness: crest curvature two to three times that of the four North American examples, though inside the range once Cordoba is counted. The continuous surface brings it in: crest curvature (1st percentile) -1.7 to -3.5 per km against -1.7 to -3.3; curvature RMS 0.5 to 1.2 against 0.8 to 1.3. A separate creep step (`diffusion_m`, Gaussian smoothing with drainage restored) was tested at 15, 30 and 75 m and is **not adopted**: 30 m and more over-smooth (RMS 0.2 to 0.65), 15 m does nothing measurable. It stays as a tested option. While testing it, a 7 m trench appeared near the west collar; cause, pits a few centimetres deep left by smoothing were being fixed by lowering the route below them; now such pits are lifted to just above their lowest neighbour.

**3. Straight main valley.** It is the trunk from the authored anchor, a single least-cost line: path length over straight distance 1.09, and the largest channels held one grid direction for up to 2.1 km. The routing cost contrast is a declared setting that had never been examined (1.0). At 2.0 (`probe_r39` to `probe_r42`): trunk 1.21, longest straight run of the largest channels 0.7 km, and the plate shows a winding main valley. There is no measured Earth target for this one; it is judged by eye and by those two numbers.

**Candidate form** (`probe_r41`, four seeds): saturating channels, share 0.667, upland ratio 0.65, total height 1.5 times the relief target, continuous surface, routing contrast 2, no creep.

| Four seeds | Allowed or real range | D-19 form | Candidate |
|---|---|---|---|
| Slope p50 | 1.09 to 3.51 | 1.78 to 1.80 | 1.88 to 2.15 |
| Slope p90 | 3.07 to 9.33 | 3.62 to 3.75 | 4.50 to 4.82 |
| 1 km relief | 18.8 to 54 m | 20.8 to 21.6 | 27.4 to 31.3 |
| Hurst | 0.421 to 0.730 | 0.46 to 0.49 | 0.51 to 0.55 |
| Ground at valley-floor level | 0.5% to 7.9% | 3.2% to 3.5% | 3.6% to 5.4% |
| Median height above valley floors | 14.7 to 31.9 m | 17.1 to 17.7 | 16.7 to 17.8 |
| Distance to a valley floor (p90) | 3.1 to 6.9 km | 3.5 to 3.9 | **2.9 to 3.9** |

Every gate and all four registered ranges pass on all four seeds, with wider margins than before (Hurst 0.09 to 0.13 above its minimum, relief 8.6 to 12.5 m above). Controls exact, complete drainage, limits kept.

**What the fix cost, seen in the plate** (`evidence/nf15/probe_r41/out/PLATE.png`, against the D-19 form in `probe_r30/out/PLATE.png`):

- Valley sides are now long smooth ramps and there are fewer fine side valleys. Part of the feathered look of the D-19 form came from the very steps that were the defect: small valleys perched above their neighbours.
- Valley spacing on two of four seeds falls just below the real minimum (2.89 and 3.05 km against 3.07).
- Top height is 43 to 46 m, above four of the five examples (27 to 35 m), and about 8 to 9 percent of ground sits on the 60 m raise limit as flat brown patches.
- A line is still visible along the west edge, inside the collar taper zone.
- The district mean is 25 to 28 m above the coarse height.

Limits: `hillslope_form='envelope'` is refused together with `floor_mode='surface'`; joining the two is needed before the real frame and is not done. Not in the producer. Fixture only. Not accepted terrain.

## After D-21: the feathered form is preferred; Cordoba is not reached

Author on the D-20 candidate: "the initial plates were closer, the current plate isnt bad as a variation but still misses cordoba". Read as: the D-19 form (feathered side valleys, `probe_r30`) is the main plains form; the D-20 continuous-surface form is kept as a variant; neither looks like the Cordoba example.

**Why Cordoba is missed (measured, `probe_r47`).** Cordoba is the tall end of the bank. The fixture targets are bank-wide values; Cordoba's own numbers are far above them, and its top height is above the 60 m raise limit the fixture allows.

| | Fixture target or D-19 result | Cordoba |
|---|---|---|
| 1 km relief (referee) | target 30.1 m | 50 m |
| Slope p50 / p90 (referee) | targets 2.31 / 5.36 | 3.07 / 7.71 |
| Height above valley floors, 95th percentile | 32 m generated | 74.5 m |
| Distance to a valley floor (p90) | 3.5 to 3.9 km generated | 6.1 km |
| 4 km relief | not targeted | 114 m |

**One bounded test: the D-19 form given Cordoba's own numbers as targets**, raise limit twice its relief target (100 m, the D-9 rule), four seeds, registered ranges and controls unchanged. Every gate and all four registered ranges pass on all four seeds in both settings.

| Four seeds | D-19, fixture targets | D-19, Cordoba targets | Same, upland ratio 0.45 | Cordoba |
|---|---|---|---|---|
| Slope p50 (plain routine) | 1.84 to 1.86 | 2.55 to 2.58 | 2.73 to 2.86 | 2.94 |
| Slope p90 | 3.77 to 3.88 | 5.39 to 5.68 | 5.67 to 6.08 | 7.05 |
| 1 km relief, median | 21.0 to 22.1 | 32.9 to 34.5 | 34.5 to 39.4 | 48 |
| Height above floors, p95 | 32 to 33 | 52 | 55 to 57 | 74.5 |
| Distance to a valley floor, p90 | 3.5 to 3.9 km | 3.8 to 4.2 km | 3.8 to 4.2 km | 6.1 km |
| Mean above coarse height | 26 m | 41 to 42 m | 37 to 38 m | n/a |

Result: the numbers move about two thirds of the way to Cordoba, and the picture does not (`probe_r47/out/PLATE.png`). The generated panels are still one branching valley system with interfluves all at one height. Cordoba is separate hill masses of unequal height, 30 to 90 m, standing in broad low ground. Two things the constructor has no means to make: (1) upland height that varies from block to block (Cordoba's relief over 4 km is 114 m, more than twice its 1 km relief; the constructor gives every interfluve the same top), and (2) broad low ground between hill masses, where the constructor makes narrow valley floors at a fixed spacing. Conclusion: Cordoba is not a setting of this plains form. It needs its own district form. I stopped after this one test (two settings); no constructor change was made for it.

**Winding main valley on the preferred form (`probe_r48`).** The routing contrast change from D-20 does not depend on the continuous surface. On the D-19 form at contrast 2, four seeds: every gate and registered range passes (slope p50 1.76 to 1.92, p90 3.59 to 3.68, relief 20.6 to 22.6, Hurst 0.47 to 0.50); the main valley winds and the side valleys stay (`probe_r48/out/PLATE.png`). Valley spacing 2.9 to 3.9 km, just below the real minimum of 3.07 on two seeds (2.88 and 3.05), as with the D-20 candidate. The notch near the bottom edge and the step lines are still in this form: their cause is the stepped surface, and the only fix so far is the continuous surface, which also removes the feathering.

Owed if the feathered form is carried: remove the steps while keeping the small side valleys cut into the surface.

## After D-22: the steps are removed from the feathered form

Author: "Fix the steps". Consuming step: README shortest path step 1 (fixture repair).

**Cause (restated).** In the joined form a hillside cell stands at the floor of its nearest valley plus its own climb, and the climb levels off at the hillside budget (about 16 m here). The side of a large low valley therefore stops about 16 m above that valley, while the ground of the small high valleys beside it starts at upland level (about 29 m). Where the two meet there is a jump. On four seeds 2 percent of neighbouring cell pairs differ by more than 5 m, and the largest jump is 20 to 24 m.

**Fix: new opt-in `hillslope_form='graded'`.** It keeps the joined surface and removes only the jumps: the result is the highest surface that nowhere exceeds the joined one and nowhere climbs faster than the local hillside gradient (the same gradient field the hillsides already use; no new constant). Low ground is unchanged. The high side of each jump is cut back to a ramp, as a valley side cuts back into an upland. Roll-over, upland height and the channel network are untouched. Nothing is raised. Each lowered cell drains down its ramp; every other cell keeps its receiver. Refused with `floor_mode='surface'` (owed, as for the envelope). Defaults unchanged.

**Result (`probe_r49`, step statistics `probe_r50`; D-19 settings, routing contrast 2, four seeds).** Every gate and all four registered ranges pass on all four seeds.

| Four seeds | Feathered (joined) | Feathered, graded | Continuous (D-20 variant) |
|---|---|---|---|
| Referee slope p50 | 1.76 to 1.92 | 1.58 to 1.67 | 1.88 to 2.15 |
| Referee slope p90 (minimum 3.066) | 3.59 to 3.68 | 3.11 to 3.32 | 4.50 to 4.82 |
| Referee 1 km relief (minimum 18.78) | 20.6 to 22.6 | 20.0 to 21.8 | 27.4 to 31.3 |
| Referee Hurst (0.421 to 0.730) | 0.47 to 0.50 | 0.52 to 0.56 | 0.51 to 0.55 |
| Neighbour pairs differing by more than 5 m | 1.8 to 2.2 percent | 0.4 to 0.5 percent | 1.6 to 2.1 percent |
| Step at the 99.9th percentile | 12.3 to 14.2 m | 6.1 to 6.6 m | 7.2 to 8.4 m |
| Top height above valley floors (p95) | 32.6 to 33.9 m | 32.3 to 33.5 m | 43.1 to 45.6 m |
| Median height above valley floors | 17.7 to 18.6 m | 16.6 to 17.7 m | 16.6 to 17.8 m |
| Distance to a valley floor (p90) | 2.88 to 3.93 km | 2.89 to 3.94 km | same |
| Mean above coarse height | 24.4 to 27.1 m | 23.6 to 26.5 m | 25.1 to 28.4 m |
| Share of cells lowered | none | 31 to 33 percent | n/a |

On the plate (`probe_r49/out/PLATE.png`) the step lines are gone and the blocky notch near the bottom edge is gone; the side valleys remain and the upland keeps its height, unlike the D-20 variant. The remaining large differences between neighbours (to 17 m on one seed) are steep ground that the slope spread itself asks for, not joins between valleys.

**Costs and limits.**
- Slope falls, because the jumps were counted as steep ground. The 90th percentile slope margin is now thin: 3.11 against a minimum of 3.066 on seed 20261114 (0.05 degrees). Median slope and relief keep wider margins; the Hurst margin improves.
- Valley sides are a little softer than in the joined form, and the taper zone at the bottom edge now shows a broad smooth ramp where the notch was.
- Valley spacing is unchanged, so it is still just below the real minimum of 3.07 km on two seeds.
- About 1 percent of neighbouring pairs exceed my nominal per-cell gradient bound, by up to a factor of 2.4, in both the graded form and the D-20 variant. Not diagnosed. The unit fixture, which has square 50 m cells, meets the bound exactly, so the likely cause is my bound using 50 m where the fixture cell is longer; that is a guess.
- One fixture; not in the producer; not accepted terrain.

Unit test added: the graded form keeps fixed cells, drains, stays inside limits, raises nothing, leaves un-ramped cells at their joined heights, and has no step above the local gradient where the joined form has. 461 local tests pass, zero skips (not attested).

## After D-23: the plains form is in producer v149

Author: "Yes, integrate it". Consuming step: README shortest path step 2 (integrated proof).

- **Producer `l3_plains_stage_v149`** is v148 byte for byte plus one table and one appended function, `carve_reference_district_network_first_form`. Patcher: `_s12_patchers/make_plains_stage_v149.py`. The function is the v148 route with its constructor settings taken from a named form. Two names exist: `plains_feathered_graded_v1` (the form chosen in D-21 to D-23) and `plains_continuous_v1` (the kept D-20 variant). No free settings are accepted.
- **Adapter `district_carver.py`** gains connectivity method `network_first_form` with keys `raise_relief_factor`, `max_lower_m` and `form`, its own code bindings (`NETWORK_FORM_CODE_PATHS`) and the same 18-field retained schema. Manufactured-component schema v3 only; both real-unit schemas refuse it. The `network_first` method on v148 and every earlier route are unchanged.
- **Proof (`probe_r51`, script `evidence/nf15/integrate2.py`).** On the frozen fixture at raise factor 2, four seeds, both forms: the producer route equals a direct constructor call with the `probe_r49` settings bit for bit, fixed cells are exact, every cell drains, and all four registered ranges pass. Metrics equal `probe_r49` to the printed digit.
- **Mistake while integrating (15g).** The patcher reused the name `design` for the design relief, so the raise limit became twice the design relief in place of twice the relief target (D-9). The unit test that compares the route with a direct constructor call failed on its first run (`tests_r13`, retained). Fixed in the patcher; v149 regenerated; `tests_r14` passes.
- **Still held:** the named forms are refused with `floor_mode='surface'`, which the real frame needs; no real-unit binding; `district_carver.py` and `network_first.py` changed, so profiles binding their hashes need fresh identities.
- 464 local tests pass, zero skips (461 plus three new), not attested.

Lessons from the whole plains carver repair are in `PLAINS_CARVER_LESSONS_2026-11-15.md` (author D-24).

## After D-25: the plains form follows the coarse surface (producer v150)

Author, 16 November: "continue work towards viable terrain." Consuming step: README shortest path step 2 (integrated proof), toward step 3 (one real inland comparison). This closes open decision 16, first part.

**Why.** The real inland frame's coarse surface has real fall. In root mode 14 percent of its editable cells are refused (`probe_r16`). Floors-follow mode (`floor_mode='surface'`, D-17) was not joined to the graded form the author chose (D-22, D-23).

**The join.** The graded pass (`_grow_levels`) takes a floor: no cell is cut below the coarse surface. In floors-follow mode the raise limit is applied before the grading. Root mode is unchanged, and the envelope form is still refused with floors-follow.

**Two forms failed before the working one; I stopped and diagnosed (D-15).**

- Form 1 (floor only). Unit test `tests_r15` failed: a 3.0 m step. Cause (`probe_r52`): the trunk from the authored point crosses a rise and is cut 3 m into the coarse surface; cells beside it are held at the surface.
- Form 2 (ramp the bank down to the trunk at the local gradient). `tests_r16` failed. Cause (`probe_r54`): where the coarse surface is steeper than the local hillside gradient the ramp spreads uphill and cuts 152 cells below the surface, 47 of them to the lower limit. Rejected and removed.
- Diagnosis. Form 1 was right as defined. My test claimed more than the form does: a trunk cut into the coarse surface keeps a bank as high as its cut, as the joined form in floors-follow mode already did. A second, separate cause was then visible (`tests_r17`, `probe_r55`): the raise limit clipped cells in the taper zone beside the upslope collar after grading, leaving steps up to 0.6 m over the bound. Fixed by applying the limit before grading. `tests_r18` passes.

**Stated bound.** Between two cells that are not roots, a step is at most the larger of the local gradient step and the coarse step. Pairs that include a trunk cell are not claimed.

**Fixture proof (`probe_r56`, script `evidence/nf15/follow_form.py`, form settings read from the producer table).**

| Case | Seeds | All gates | Referee slope p50 | p90 | Relief 1 km | Hurst | Mean above coarse |
|---|---|---|---|---|---|---|---|
| Level fixture | 4 | 4 of 4, all four ranges | 1.58 to 1.67 | 3.11 to 3.32 | 20.03 to 21.82 | 0.52 to 0.56 | 23.52 to 26.48 m |
| Tilted 9.5 m per km | 4 | 4 of 4 | 1.70 to 1.87 | 3.47 to 3.72 | 24.93 to 26.98 | 0.60 to 0.62 | 19.32 to 24.54 m |

- Gates on every case: controls exact, every cell drains, raise and lower limits, no cell that is not a root below the coarse surface, every step between two non-root cells inside the bound. Level cases also carry the four registered ranges.
- Level cases differ from root mode of the same form by 0.22 to 0.30 m RMS. Slope p90 margin on seed 20261114 is still thin (3.106 against 3.066), as in root mode.
- Tilted 9.5 m per km (the 95th percentile on the real frame's high block): height above the coarse surface measured by the referee is inside all four ranges on four seeds (slope p50 1.60 to 1.82, p90 3.44 to 3.68, relief 23.38 to 25.83, Hurst 0.60 to 0.62). Tops reach the raise limit (60.3 m) and the valley floors are wider than on level ground. Trunks are cut up to 6.0 m into the coarse surface.
- Tilted 29.4 m per km (the steepest measured): with the authored point it is refused ("Registered limits leave no descending route to a fixed cell"), as in D-17. With the anchor released (never a candidate) every gate holds, but most of the ground stays on the coarse surface and relief above it is 17.8 m, below the range. The plains form is not the right module for ground that steep; that block is 15 percent of the frame and needs district dispatch.
- Plate: `evidence/nf15/probe_r56/out/PLATE.png` (root mode, floors-follow level, 9.5 and 29.4 m per km; tint is height above the coarse surface).

**Producer v150.** `l3_plains_stage_v150` is v149 byte for byte plus one table entry, `plains_feathered_graded_follow_v1` (the chosen form with `floor_mode='surface'`). No function changes; patcher `_s12_patchers/make_plains_stage_v150.py`. The adapter's `network_first_form` method now binds v150 (v149 is no longer bound by any method). Tests: v150 adds only the entry; the new form builds on a base falling 120 m that the level form refuses, and equals a direct constructor call bit for bit.

**Scale (`probe_r57`, script `evidence/nf15/scale.py`, analytical plane, no real control).** The largest size, 1,650,000 cells, took 7 s with a process peak of 0.75 GiB. A straight-line projection to the 11,864,181-cell inland frame is about 51 s and 4.3 GiB (371 bytes per cell) for the constructor alone; noise, descriptors, readback and publication are extra. This is a projection, not a measurement. It is above the 4 GiB limit of the short-test owner, so a whole-frame run needs either the 16 GiB job the author approved for earlier inland attempts or tiles.

**Mistakes (15h, 15i).** 15h: the first unit test claimed a step bound over every editable pair; the form cannot give that beside a trunk cut into the coarse surface. 15i: form 2 was written without checking the case I had already named as a risk (coarse slope steeper than the local gradient). Three unit jobs failed and are retained (`tests_r15`, `tests_r16`, `tests_r17`).

**Still held.** No real-unit binding: both real-unit schemas refuse the method. The fixed 1 km collar is still the frame's edge treatment (trunk-rooted tiles need the author). No district dispatch. `district_carver.py` and `network_first.py` changed again, so profiles binding their hashes need fresh identities. 467 local tests pass, zero skips, not attested.

## After D-26: real-unit binding, and the first real attempt refused before any terrain (round ri16)

Author, 16 November: "Yes, release it" (D-26: one attempt, one review layout, a 16 GiB job) and "Yes, release 0.7 GB (Recommended)" (D-27: storage for the saved fields). Consuming step: README shortest path step 3, one authorized real inland comparison.

**Binding.** `district_carver.py` gains schema `district-carver-real-unit-v3`. It carries only the method `network_first_form` with the form `plains_feathered_graded_follow_v1`, under the same one-attempt authority, identity checks and scope release as real-unit v2, with its own request schema (`network-form-full-run-proposal-v1`), its own release flag (`real_unit_v3_network_form_only`), its own code bindings (`REAL_NETWORK_FORM_CODE_PATHS`) and its own storage arithmetic (`network_stage_budget`: 18 fields, 52 bytes per cell, 616,937,412 bytes on the inland frame). No projector, repair or cut-only preflight runs on this route. Real-unit v1 and v2 and every component route are unchanged. One new test covers execution, resume, custody of every bound file, the stored 18-field schema, refusal of the level forms, of free settings, of a v2 release flag, of a wrong budget, of the full-size frame without release, and of a denied approval.

**Round `evidence/ri16`.** Its own launcher (`run_job.ps1`) counts one attempt and one layout in `CONTROL.json`, holds the candidate until storage is released and a preflight exists, and caps the candidate at 16 GiB and 900 s. `tests.py` runs the whole suite with a hash of all 10,965 tested input files before and after; the preflight and the candidate recheck that hash. Whole suite `tests_r1`: 468 tests, zero skips. Preflight on the registered controls (`preflight_r1`): passes; one authored cell (the anchor at row 1573, column 1156, 308.086 m); 292,992 context cells; 165,706 fixed cells lower than the anchor; coarse heights 141.3 to 597.7 m; largest coarse step between neighbours 1.31 m. The review layout was proven on manufactured fields with no image saved (`layoutcheck_r3`, after `r1` showed me a locator that would have covered the text column and `r2` caught a caption over a legend).

**Attempt 21 (`candidate_r1`): refused by the constructor after 24.9 s, peak 3.50 GiB. No heights, no checkpoint, no layout.** Message: "Authored fixed cell has no descending route to lower fixed support". The attempt is used. No retry was made.

**Diagnosis, read-only on the registered controls (no heights built).**

- `probe_r1` (`why_refused.py`): the ground round the anchor is a smooth plane (within 5 km it differs from the anchor by less than 0.5 m) and a climbing-only route from lower fixed support reaches every one of its eight neighbours. So the controls allow a route.
- `probe_r2` (`why_refused2.py`): the trunk search itself, same inputs. With the seed routing cost the anchor is not reached and exactly 8 editable cells stay unjoined, all within 100 m of the anchor. Cells 100 m to 1 km away were joined carrying a floor level about 0.97 m above the ground (their least-cost routes crossed a slight swell on the way). Within 100 m of the anchor the allowance is 0.43 to 1.69 m, because the raise limit closes to zero at every fixed cell. With uniform routing cost the same search reaches the anchor.
- **Cause.** `_grow_surface` keeps one route per cell, the cheapest, with the level that route carries. It does not find a lower-level route once a cell is settled. On an exact plane (every fixture so far) the cheapest route never carries extra level, so the defect was invisible. On real ground, which undulates by decimetres, it was decisive at the one place where the allowance is smallest. This is a defect in my search, not in the controls and not in the binding.

**Mistake 15j.** I tested floors-follow mode only on exact planes, level and tilted. A fixture with gentle undulation and an authored point would have shown this before the attempt. Lesson D8 (a unit fixture must exercise the limit being claimed) applies, and so does the path assessment's own finding that the real plain is not a plane.

**Repair (opt-in paths only; verified cases bit-exact).** A trunk is given its levels by descending from the authored cell and cutting through any rise, inside the registered lower limit. Its route therefore does not need the floor bound. The trunk step now tries, in order: (1) the verified search, unchanged; (2) in floors-follow mode, a search by cost alone, then the cut; (3) the same to fixed cells lower than the authored cell by a clear margin, for a trunk too level to keep descending in float32. A plan is accepted only if the trunk stays inside the limits and strictly descends. The report names the search when it is not the verified one, with the deepest cut. Finding (3) came from the small fixture (`probe_r59`: "Trunk is not strictly descending in float32"), before the real frame could meet it.

- Unit test: a 9 m ridge rings the anchor with one expensive gap on the downhill side. The verified search does not reach the anchor; the cost-only search does, and the trunk is cut 5 to 9 m through the ridge; controls, drainage and limits hold. An anchor that is the lowest fixed point is refused with a plain reason. Two earlier forms of this fixture (1 m and 6 m ridges) did not reproduce the failure because the unit fixture allows 4.2 to 7.8 m beside its anchor; the test said so (`tests_r32`, `tests_r33`, retained).
- `network_first.construct(network_only=True)` is a new feasibility switch: it stops after the trunk and forest searches and returns only a report. It builds no heights.
- **Read-only check on the real frame (`probe_r3`, `network_check.py`, 21 s, no heights built):** the repaired searches connect all 11,864,181 cells. One trunk, by plan (3): 2,839 cells, 171.7 km long, from the anchor to the east collar, falling 2.86 m, cut at most 0.70 m into the coarse surface. Its straight length is about 85 km, so it winds by a factor of two.
- What this check does not cover: the height stages after the searches (hillsides, grading, pit repair) have not run on real ground. A later refusal there is still possible.

**State.** 469 local tests pass, zero skips (`ri16/tests_r2`, input hash unchanged before and after), not attested. Attempts: 21 used of 21 released. The one released layout is unused. The 0.7 GB of storage is unused. A second attempt needs the author's release.

## After D-28: attempt 22 completed, drains, morphology held (round ri16)

Author, 16 November: "Yes, second attempt" (D-28). Same recipe, frame, seed and controls as attempt 21, on the repaired trunk search. Approval `evidence/ri16/APPROVAL_2.json`; preflight `preflight_r2` against the 469-test pass and its input hash.

**Attempt 22 (`candidate_r2`).** Completed in 115 s, peak 5.07 GiB of the 16 GiB allowed, 617,667,139 bytes saved (18 fields, uncompressed). Adapter status `COMPUTED_HELD_MORPHOLOGY`. No pit was breached or lifted; 3,276,055 cells were graded; 0.48 percent of ground is on the raise limit.

**Independent readback (`verify_r3`, saved fields only).** Passes: all 292,993 fixed cells and the anchor exact; baseline and masks equal the registered files; every one of 11,864,181 cells drains to a registered port by strict descent on the saved heights (0 cells without a lower neighbour, 0 not reaching a port); heights inside the saved limits and those inside the approved ones; the referee reproduces the numbers of the adapter exactly. `verify_r2` failed first and is retained: I had gated two things the constructor does not claim (strict descent along its construction forest, and forest ends only at ports). Reported instead: 11,358 of 11,571,189 forest edges (0.10 percent) do not descend, on raise-limit ties; drainage is proven on the raw surface, not the forest. Mistake 15k, the same kind as 15e.

**Referee, whole measured area.** Median slope 1.58 degrees, 90th percentile 3.31, Hurst 0.50: inside. 1 km relief 17.8 m against a minimum of 18.8 m: outside. So morphology is held.

**Where the height went.**

| Ground | Share | Mean above coarse | Left on coarse surface | On raise limit |
|---|---|---|---|---|
| Plain (coarse below 340 m) | 86% | 29.7 m | 0.1% | 0.03% |
| High block (340 m and above) | 14% | 18.2 m | 4.4% | 0.51% |

**Plain, like for like with real plains** (one fully measured 51 km square, the routine of `nf15/variant.py`): valley-floor share 5.0 percent (real 0.5 to 7.9, inside); median height above valley floors 10.2 m (real 14.7 to 31.9, below; fixture 17); distance to a valley floor at the 90th percentile 2.6 km (real 3.1 to 6.9, below; fixture 2.9 to 3.9); slope 1.51 and 3.07 degrees; 1 km relief 17.3 m. Neighbouring cells more than 5 m apart: 0.45 to 0.48 percent, as on the fixture.

**Finding at real scale (measured; cause not yet diagnosed).** The plain is lifted as a whole: mean 29.7 m above the coarse surface, with only 0.1 percent left on it, and channel floors stand a median 23.1 m above the coarse surface (95th percentile 31.8 m). The valleys are then cut only about 10 m into that lifted surface, where the fixture gave 17 m. Likely cause, to be tested before any change: the channel profile climbs toward its ceiling (0.65 of the 45 m design relief, 29 m) with distance from fixed support, and on a 141 by 209 km frame almost every channel is far from fixed support, so floors sit near the ceiling and little room is left for hillsides. The 25 km fixture cannot show this. It is the first thing a real-scale run has shown that the fixture could not.

**The one review layout (`render_r1/out/REVIEW.png`, 4700 by 3560 pixels).** Saved once and inspected; no replacement. Three whole-frame panels (coarse surface, generated heights, height added), locator, drainage, three native details (anchor, mid-plain, high-block edge) and a Nebraska panel by the same tint. What I see: the network is dendritic over the whole frame with no bands, straight runs or grid directions; the main valley from the anchor winds east; the high block is mostly left on the coarse surface with a sharp scarp-like edge in detail C, as expected for the wrong module; detail B reads flatter and more finely cut than Nebraska. Layout faults: the lower third of the page is empty, and the magenta frame on the locator is very small.

**Erratum, 17 November, TA-033:** the preceding visual claim about the high block is incorrect. `ri16/verify_r3/out/VERIFY.json`, region `high_block_340m_and_above`, reports 1,560,376 measured cells, mean rise 18.220831 m, median rise 15.597290 m and only 4.405861% with height minus coarse height below 0.5 m; no high-block cells lie below coarse height. Thus the high block was substantially raised by the plains module, not left mostly unchanged. The historical observation above is retained with this correction. No new terrain or review layout was needed to establish it.

**Resources.** ri16: 15 jobs, 562.33 test seconds, one refused attempt and one failed verifier retained. Attempts 22 used of 22 released; layouts 198 against allowance 158 (the historical 40 overrun unchanged); 617 MB of the 0.7 GB written. Shared ledger not yet charged.

## After D-29: why the real plain is lifted with shallow valleys (diagnosis, no attempt)

Author, 16 November: "Yes, diagnose it" (D-29). Read-only work on the saved fields of attempt 22, the five qualified plains examples, and an analytical plane at three sizes. No constructor change, no real attempt, no layout. Consuming step: README shortest path step 3.

**Cause, measured.** The form sums each channel's rise along its path from fixed ground or the trunk, then presses the sum under a ceiling of 29.4 m (0.65 of the 45.2 m design relief). On the real plain the sums are far larger than the ceiling: median 51 m, 95th percentile 98 m, largest 204 m. So 66 percent of channel cells sit within a quarter of the ceiling and the median channel is at 0.83 of it. Channels that are all near one level leave no height difference between a valley and the next larger valley; only the hillside share (15.8 m, with its roll-over) remains as local relief. That is the 10 m.

Saved fields of attempt 22, plain only (`probe_r7`; 1,132,766 channel cells):

| Distance from fixed ground or trunk, km | Share of plain | Channel floor above coarse, median m | All ground above coarse, median m |
|---|---|---|---|
| 0 to 0.5 | 1% | 2.6 | 3.5 |
| 0.5 to 1 | 1% | 7.8 | 11.5 |
| 1 to 2 | 3% | 13.7 | 20.6 |
| 2 to 5 | 10% | 18.1 | 25.2 |
| 5 to 10 | 15% | 21.0 | 27.1 |
| 10 to 20 | 27% | 23.3 | 29.0 |
| 20 to 40 | 38% | 26.1 | 31.9 |
| 40 and more | 6% | 27.3 | 33.6 |

Half the plain is more than 17.7 km from fixed ground or the trunk, and 86 percent is more than 5 km away. On the 25 km fixture the median distance is 3 km. That is why the fixture did not show it.

| Drainage area, km2 | Channel cells | Rise over ceiling, median | Within a tenth of ceiling | Designed gradient, m per km | Floor above coarse, median m |
|---|---|---|---|---|---|
| 0.08 to 1 | 861971 | 0.85 | 33% | 28.0 | 24.5 |
| 1 to 10 | 192617 | 0.77 | 17% | 9.2 | 22.3 |
| 10 to 100 | 51489 | 0.70 | 6% | 3.2 | 20.1 |
| 100 to 1000 | 24254 | 0.50 | 0% | 1.1 | 14.3 |
| 1000 and more | 2435 | 0.19 | 0% | 0.5 | 5.7 |

Only the few largest channels stay low. The pressing also falls hardest on the headwaters, which should be the steepest reaches and come out the flattest.

**Reproduced by size alone (`probe_r6`).** Analytical plane falling 0.07 m per km, 1 km collar, one authored point, same form and targets, three sizes; fixed cells exact and complete drainage on all three.

| Side | Distance from fixed, median km | Channel floor above plane, median m | Rise before ceiling, median m | Height above valley floors, median m | 1 km relief, median m | Distance to a valley floor, 90th percentile km |
|---|---|---|---|---|---|---|
| 25 km | 3.0 | 14.7 | 22.4 | 14.5 | 23.5 | 3.3 |
| 50 km | 5.6 | 16.5 | 26.0 | 12.7 | 22.6 | 2.8 |
| 100 km | 11.1 | 19.1 | 32.3 | 12.1 | 21.1 | 2.4 |
| Real plain (attempt 22) | 17.7 | 23.1 | 51.5 | 10.2 | 17.3 | 2.6 |

Every measure moves the way the real run moved, in step with size. The trend is reproduced; the size series does not reach the real magnitudes, and one difference is not explained: the area at which channels start is 82,132 m2 on the real frame and 26,000 to 31,000 m2 on the planes (the noise fields differ). Not diagnosed.

**What real plains do instead (`probe_r7`, one plain routine on both sides, windows of 15 by 23 km).** The five examples (Nebraska, Kansas, Georgia, Cordoba, Iowa) are tilted: regional fall 0.9 to 4.6 m per km, and valley-floor level varies by 20 to 77 m inside one window (5th to 95th percentile). The real coarse plain here falls a median 0.06 m per km, and the generated valley floors vary by 8 to 24 m (median 12) over six such windows. So the relief target comes from plains that have tens of metres of valley-floor fall across a district, and this plain has a level base and 60 m of room in all. The form has no rule for spending a fixed room on a level base; it squeezes.

**Mistake 15l.** I calibrated the saturating profile and its two ratios (D-18, D-19) on a 25 km fixture and never ran the form at a second size. A quantity summed along a path and then capped changes with frame size by its nature. probe_r57 (D-25) had already printed the sign of it (mean height above the plane 19.6, 21.5, 23.2 m at three sizes) and I read that job for time and memory only. Smaller: `probe_r5` failed on an edit of mine that commented out half a line; retained, rerun as `probe_r7`. `probe_r4` is the same script with only two of the five examples and is superseded by `probe_r7`.

**Ways forward (none started).** A: change the form so large channels run on the coarse surface and only small channels climb, which keeps low ground within a few km everywhere and uses the room as valley depth; a constructor change of mine, to be tested on the 100 km plane first; main valleys would be nearly level, which is true of a level plain. B: let the raise limit grow with distance from rivers, about 1 m per km as on the real examples; the interior of the plain would then stand 50 to 100 m above the coarse surface. C: more authored through-rivers on the plain. D: treat a plain this level as a different, lower-relief district class with its own bank. B, C and D are the author's geography; A is not.

**Resources.** ri16 now 19 jobs, 626.93 test seconds. No module change since the 469-test pass (not attested). Attempts 22/22, layouts 198/allowance 158. Shared ledger not yet charged.

## After D-30: option A tested on analytical planes and the frozen fixture (no real attempt)

Author, 16 November: "Yes, test A" (D-30), in answer to "Shall I test option A, large channels on the coarse surface, on the 100 km plane?". Consuming step: README shortest path step 3.

**The change (opt-in; defaults unchanged).** `network_first.construct` gains `level_channel_quantile` (saturating profile only). Channels whose drainage area is at or above a level area do not climb: in floors-follow mode they run on the coarse surface, rising only by a few float32 steps per cell so the reach still descends. The level area is not a setting. It is found by bisection as the largest area for which the chosen quantile of the summed rise of the climbing channel cells still fits under the level-off height (0.65 of the design relief). With room to spare nothing runs level and the heights are those of the form without the option (unit test). The network, the hillsides, the grading and every limit are untouched.

**Two settings were run, the stop limit of D-15: quantile 0.5 and 0.9.** Size series on the analytical plane of `probe_r6` (`probe_r9`, script `evidence/ri16/lift_level.py`; all nine cases keep fixed cells exact and drain completely):

| Side | Quantile | Level area | Channel floor above plane | Height above valley floors | 1 km relief | Valley-floor share | Distance to a valley floor, p90 |
|---|---|---|---|---|---|---|---|
| 25 km | none | none | 14.7 m | 14.5 m | 23.5 m | 3.7% | 3.3 km |
| 25 km | 0.5 | none | 14.7 m | 14.5 m | 23.5 m | 3.7% | 3.3 km |
| 25 km | 0.9 | 13 km2 | 11.6 m | 15.3 m | 25.1 m | 5.8% | 2.3 km |
| 50 km | none | none | 16.5 m | 12.7 m | 22.6 m | 3.0% | 2.8 km |
| 50 km | 0.5 | none | 16.5 m | 12.7 m | 22.6 m | 3.0% | 2.8 km |
| 50 km | 0.9 | 15 km2 | 10.9 m | 15.0 m | 25.5 m | 6.0% | 2.4 km |
| 100 km | none | none | 19.1 m | 12.1 m | 21.1 m | 3.7% | 2.4 km |
| 100 km | 0.5 | 272 km2 | 18.3 m | 12.6 m | 21.6 m | 3.5% | 2.6 km |
| 100 km | 0.9 | 13 km2 | 10.2 m | 15.9 m | 25.8 m | 6.3% | 2.2 km |

Quantile 0.5 does nothing at 25 and 50 km and little at 100 km: the median rise already fits. Quantile 0.9 removes the dependence on frame size: the level area lands at 13 to 15 km2 at every size, and floor height, valley depth and relief no longer drift.

**Frozen 177,317-cell fixture, four seeds, quantile 0.9 against the form as merged** (`probe_r10`, script `evidence/ri16/level_fixture.py`). All gates pass on all eight cases: fixed exact, complete raw drainage, raise and lower limits, nothing but roots below the coarse surface, all four registered ranges.

| Measure | Form as merged | Option A, quantile 0.9 |
|---|---|---|
| Slope p50, degrees | 1.58 to 1.67 | 1.69 to 1.80 |
| Slope p90, degrees | 3.11 to 3.32 | 3.27 to 3.49 |
| 1 km relief, m | 20.0 to 21.8 | 25.5 to 26.6 |
| Hurst | 0.52 to 0.56 | 0.60 to 0.62 |
| Channel floor above coarse, median m | 15.2 to 18.2 | 6.82 to 7.85 |
| Mean above coarse, m | 23.5 to 26.5 | 17.3 to 17.7 |
| Valley-floor share, percent (real 0.5 to 7.9) | 0.77 to 3.16 | 7.44 to 8.02 |
| Median height above valley floors, m (real 14.7 to 31.9) | 18.0 to 19.2 | 16.5 to 17.2 |
| Distance to a valley floor, p90, km (real 3.1 to 6.9) | 3.02 to 4.15 | 1.33 to 1.45 |
| Neighbouring cells more than 5 m apart, percent | 0.33 to 0.39 | 0.31 to 0.44 |

Level area on the fixture: 1.70 to 2.15 km2.

**What it costs.** Valleys are closer together: the distance to a valley floor falls to 1.3 to 1.5 km on the fixture and 2.2 to 2.4 km on the planes, below the real minimum of 3.1 km (the form as merged was at or just under it). Valley-floor share rises to the top edge of the real range. The main valleys are broad and level. The diagnostic plate (`evidence/ri16/probe_r10/out/PLATE.png`, first seed, both forms) still reads as a branching rolling plain, with more low ground along the main valleys.

**Limits of the claim.** Not run on the real frame. The planes did not reach the real magnitudes in `probe_r6` (channels start at about three times the drainage area on the real frame, undiagnosed), so the real effect is expected, not measured. The level area differs between the fixture (about 2 km2) and the planes (about 13 km2); I have not diagnosed why (different noise field and channel threshold are the likely reasons). The option is not in the producer: form table v150, `district_carver.py` and the real-unit binding are unchanged, so no real run can use it yet. The regional-fall mismatch of D-29 (the examples are tilted plains, this plain is level) is not addressed by option A; option D stays open.

**Mistake 15m.** The first form gave level channels exactly zero rise (`probe_r8`, failed, retained): a long reach at one height cannot be made to descend by lifting pits one float step at a time, and the constructor refused ("Registered limits leave no descending route to a fixed cell"). The trunk code already carried the answer (a few float steps per cell); I should have reused it at once.

**Tests and resources.** 470 local tests pass, zero skips (`tests_r3`, one new unit test), not attested. `network_first.py` and `tests/test_network_first.py` changed. ri16: 23 jobs, 948.91 test seconds, uncharged. No real attempt, layout, acquisition, commit or push. Attempts 22/22; layouts 198/allowance 158.

## After D-31: option A integrated as a named form (producer v151)

Author, 16 November: "Yes, integrate it" (D-31), then an instruction to write the handoff, update the prompts, README, architecture and planning documents, and commit and post everything (D-32).

Producer `l3_plains_stage_v151` is v150 byte for byte plus one table entry, `plains_feathered_graded_follow_level_v1` (the floors-follow form with `level_channel_quantile` 0.9); patcher `_s12_patchers/make_plains_stage_v151.py`. No function changed. The adapter method `network_first_form` now binds v151, and `REAL_NETWORK_FORMS` lists both floors-follow forms, so schema `district-carver-real-unit-v3` accepts either under the same one-attempt authority. Two new tests: v151 adds only that entry; the producer route for the new form equals a direct constructor call bit for bit, and the older follow form gives the same heights through v151 as through v150. **472 local tests pass, zero skips** (`tests_r4`). `district_carver.py` changed, so profiles binding its hash need fresh identities; the saved request and approval of attempts 21 and 22 are history and are not reused.

Not done: no real attempt, no request or approval files for a third attempt, no layout. The network searches (trunks and forest) are not changed by the option, so the feasibility result of `probe_r3` on the real controls stands.

## Not solved, and limits of the claim

Items below date from the first fixture result; several are since resolved (see the later sections and the 16 November handoff, which carries the current list of limits).

- **One fixture, four seeds, three of four pass.** Mirror images are covered; a true 90 degree rotation is covered only by the transposition unit test.
- **Visual quality is unjudged.** In the plate I see dendritic valleys and broad uplands. I also see straight diagonal reaches on the larger valleys (eight-direction routing), smooth and nearly featureless upland tops, and valleys of rather uniform width. Whether this reads as the intended plains is the author's call.
- **Upward bias remains** (+12.3 m mean). Removing it needs valleys that leave the tile below the coarse height, which is the tile-edge question (open decision 2).
- **Drainage leaves through all four sides of the fixture collar**, to the nearest edge. On the real frame the 5,318 incoming and 4,436 outgoing crossings and the coarse receiving pattern must drive the forest instead. Not built.
- **In the producer as an opt-in component route only** (v148, after D-9). `l3_plains_stage_v147` and every earlier route are unchanged. Real-unit schemas refuse it.
- **Near-level base only.** See "Limit found while integrating".
- **Scale.** The fixture run takes about 11 s in total. Every step is a heap pass or a distance transform, so the 11.86 M-cell frame should be feasible, but I have not measured it. The threshold search runs 40 distance transforms and the fixed-cell trunk loop is plain Python; both need attention before a full frame.
- **Hurst, slope and relief are referee scalars.** Passing them is necessary under the current gates and is not evidence of realistic terrain.
- **No calibrated erosion, no Earth patches, no novelty claim.**

## Plan

1. Done. Author looked at the plate: "Yes, continue plan" (D-6).
2. Done, see "Transfer cases". Mirrors pass; three of four seeds pass; one correction tried and rejected.
3. Done, see "Producer integration". Opt-in route in producer v148 and the adapter; 454 tests.
4. Toward the real frame, in this order: (a) measure the fall of the coarse heights across the inland frame and decide whether channel levels must follow the coarse surface; (b) replace the three per-cell Python loops and the 40-transform threshold search so 11.86 M cells are practical, and measure time and memory on an analytical frame of that size; (c) bind the route to the real-unit schema with the registered crossings as ports. No terrain on the real frame until the author releases an attempt.
5. Tile-edge crossings (decision 2), then one real inland comparison when the author releases it.

**Plan as it stands on 16 November (after D-31).** Steps 4 (a), (b) and (c) are done: the coarse fall was measured, the constructor runs the whole frame in about two minutes, and the real-unit route (schema v3) is bound. Step 5 has had two attempts. Next: (6) third real comparison with `plains_feathered_graded_follow_level_v1`, on the author's release; (7) the class decision for a level plain (decision 20 D); (8) a second district module for the high block, with dispatch; (9) trunk-rooted tiles and crossings (decision 7); (10) one bounded Earth-seed fixture test (D-16). Handoff: `CEAROI_TERRAIN_PRODUCTION_HANDOFF_2026-11-16.md`.

The old projector stays available as a safety net. The noise-then-project constructor and its error gates should not be used for new work.

## Tests and resources

Five new unit tests in `tests/test_network_first.py` pass (controls, drainage by an independent oracle, limits, trunk descent, determinism, transposition, refusals). The whole local suite passes: **448 tests, zero skips, 150.17 s** (the previous 443 plus these five), run by plain unittest discovery inside one owned worker, not through `tools/run_contract_tests_v5.py`. No existing source file was changed, so the earlier identities still hold for everything except the two added files. No attestation file was written.

Owner jobs in `evidence/nf15/` (4 CPUs, one numerical thread, 4 GiB, 600 s ceiling): seven jobs, all exited normally, 209.90 owned test seconds (four probes 45.12 s, verifier 3.67 s, unit tests 5.51 s, full suite 155.60 s) and 19,518,173 bytes. **Not yet in the shared ledger**, together with bs14 (573.38 s) and rd15 (39.40 s).

After D-6: six unit tests pass (one added for the opt-in argument); the whole suite passes again, **449 tests, zero skips, 154.09 s** (`tests_r20`), same plain discovery, no attestation. Eight more owner jobs, 265.13 owned test seconds (transfer runs 76.71 s, two diagnostics 5.20 s including the failed one, verifier 16.98 s, unit tests 6.01 s, full suite 160.22 s). **nf15 total: 15 jobs, 475.03 s, 37,363,386 bytes**, still not in the shared ledger.

After D-7: seven unit tests pass (one added for `design_relief_m`); the whole suite passes, **450 tests, zero skips, 152.47 s** (`tests_r21`), same plain discovery, no attestation. Six more owner jobs, 284.81 owned test seconds (centred runs 105.45 s, verifier 15.04 s including the retained failure, unit tests 5.90 s, full suite 158.42 s). **nf15 total: 21 jobs, two retained failures, 759.84 s, about 52.4 MB**, still not in the shared ledger.

After D-8: no module or test change, so the 450-test pass stands for the same files. Four more owner jobs, 94.54 owned test seconds (two raise-room runs 74.68 s, two verifier runs 19.86 s including the retained failure). **nf15 total: 25 jobs, three retained failures and one superseded run, 854.37 s**, still not in the shared ledger.

After D-9: eleven unit tests pass (seven constructor, four producer and adapter); the whole suite passes, **454 tests, zero skips, 144.51 s** (`tests_r22`), same plain discovery, no attestation. Changed or added source: `district_carver.py` (edited, so every profile that binds its hash needs fresh identities, as after each earlier adapter change), `l3_plains_stage_v148.py`, its patcher, `network_first.py`, two test files. Three more owner jobs, 169.22 owned test seconds. **nf15 total: 28 jobs, three retained failures and one superseded run, 1,023.59 s**, still not in the shared ledger.

## Closed resources (after D-13)

- **Attested test pass.** The complete suite ran through `tools/run_contract_tests_v5.py` in one owned worker at committed revision `90e58cd0a` (`tests_r23`): **454 tests, zero skips**, Clarabel imported, 154.81 s. All 10,961 source identities and the file set match before and after (10,956 earlier plus the five new files). Attestation: `attestations/20261115_nf15_local.json`. The four earlier plain-discovery runs are retained as evidence and are not the attestation.
- **Ledger.** Rounds bs14, rd15 and nf15 are closed together by `evidence/nf15/close_round.py`: 37 owners, three retained failures, **1,792.873201 test seconds** under the standing 600-second authority (bs14 573.38, rd15 39.40, nf15 1,180.09 including the attested suite). Longest single job 557.57 s. Ordinary non-test balance stays 0.83 s.
- **Not measured.** My non-owner tool time (file reads, patch scripts, report summaries) was not timed. It is disclosed and not charged.
- **Storage.** 107,813,836 retained bytes charged; 240,144,779 remain. No deletion or move.
- **Unchanged.** Attempts 20/20; layouts 197 against allowance 157 with the historical 40 overrun. The nine diagnostic plates of this session are not review layouts and are not counted as such.

Mistake 15f: the close script's one run wrote the shared ledger and the retention state with correct content in the wrong text form (LF and ASCII escapes in place of CRLF and plain characters), because the edit meant to install the right writer failed and I had not chained the run to it. I restored the form afterwards, after proving the pre-close copies round-trip exactly through it; the diff against the earlier ledger is now only the intended entries. The script carries an erratum and is not to be run again.

After D-15 to D-17: thirteen constructor and producer unit tests pass; the whole suite passes, **456 tests, zero skips, 148.93 s** (`tests_r24`), plain discovery, no attestation. `network_first.py` and `tests/test_network_first.py` changed after the attested revision, so the 454-test attestation no longer covers them. Twelve owner jobs since the round was closed, 262.68 owned test seconds, retained failures tests_r6, tests_r8; to be charged at the next close.

After D-18: fourteen constructor unit tests and four producer tests pass; the whole suite passes, **457 tests, zero skips, 146.58 s** (`tests_r25`), plain discovery, not attested. Seventeen owner jobs since the round was closed, 491.52 owned test seconds in all, to be charged at the next close.

After D-19: fifteen constructor unit tests and four producer tests pass; the whole suite passes, **458 tests, zero skips, 149.24 s** (`tests_r26`), plain discovery, not attested. 25 owner jobs since the round was closed, 726.24 owned test seconds in all (retained failures: tests_r6, tests_r8), to be charged at the next close.

After D-20: seventeen constructor unit tests and four producer tests pass; the whole suite passes, **460 tests, zero skips, 155.12 s** (`tests_r27`), plain discovery, not attested; defaults still reproduce the verified fixture heights bit for bit (`probe_r46`). 42 owner jobs since the round was closed, 1064.75 owned test seconds in all (retained failures: tests_r6, tests_r8), to be charged at the next close.

Evidence: `evidence/nf15/` (`probe.py`, `verify.py`, `run_tests.py`, `run_job.ps1`; `probe_r1` to `probe_r4`, `verify_r1`, `tests_r1`, `tests_r2`; each probe has `REPORT.json`, `FIELDS.npz`, `PLATE.png`). Nothing is committed or pushed.

## Closed resources (after D-32, 16 November)

Round ri16 and the 73 nf15 jobs run after the first close are charged to the shared ledger by `evidence/ri16/close_round.py`: 98 owners, 14 retained failures, 3,092.28 owned seconds (2,952.59 under the standing 600-second test authority, 139.69 under the two released attempts). Terrain attempts 22 of 22; review layouts 198 against allowance 158, the historical overrun of 40 preserved. The 0.7 GB storage release of D-27 is credited once; new payload charged 740,192,733 bytes; 199,952,046 bytes of output allowance remain. Local attestation `attestations/20261116_ri16_local.json`: 472 tests, zero skips, at committed revision b2f35ccee, all 10,967 source identities and the file set matching before and after. Non-owner tool time was not measured and is disclosed, not charged.
