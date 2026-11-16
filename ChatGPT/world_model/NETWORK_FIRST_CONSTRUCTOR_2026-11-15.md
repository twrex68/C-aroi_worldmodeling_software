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

## Not solved, and limits of the claim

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

Evidence: `evidence/nf15/` (`probe.py`, `verify.py`, `run_tests.py`, `run_job.ps1`; `probe_r1` to `probe_r4`, `verify_r1`, `tests_r1`, `tests_r2`; each probe has `REPORT.json`, `FIELDS.npz`, `PLATE.png`). Nothing is committed or pushed.
