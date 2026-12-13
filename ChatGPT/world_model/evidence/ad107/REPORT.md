# Alpine flank detail objective | ad107

29 November 2026. The compact manufactured sharp-alpine case in cp101 measures 12 km across its control domain. The two relief pairs and four sections show the same 8 km core at native 50 m spacing. The chart is analytical and has no latitude, longitude or world region.

The author rejected the detail targets: "these detail targets are still garbage". Both are retained as failed diagnostics. Candidate propagation and follow-on construction are stopped.

## Saved diagnostics

The second saved objective uses the exact 241 × 241 float64 cp101 baseline. Its 1,519 fixed floor samples and 406 ridge samples compare exactly after save and reload. Raw D8 records no floor leaks. The r2 target changes height by −223.94 to +42.28 m, with 33.94 m RMS variation across the domain. Its 8 km core at 150 m smoothing sigma has 15.25 m high-pass RMS, compared with 10.98 m on the baseline. The 400 m equivalent changes from 43.78 to 52.59 m. These describe the objective's relief. There are no thresholds attached to them.

| Saved case | Raw termini including outlet | Raw cells reaching declared outlet | Original relationship excesses over 0.00001 m | Worst excess |
|---|---:|---:|---:|---:|
| cp101 baseline | 1 | 58,081 | 0 | 4.46 × 10⁻¹⁰ m |
| ad107 r1 | 18 | 29,154 | 2,409 | 52.39 m |
| ad107 r2 | 20 | 29,261 | 2,405 | 52.51 m |

Viewed both actual r2 images. Hollow width, asymmetry and slope breaks vary visibly between tributaries. The north-south flank sections show unequal hollows separated by higher remnants. The inherited clean Y floor edges, huge smooth interfluves and some slot-like cuts dominate both lights. Bedrock packets still leave several abrupt marks. The modeled talus lobes are localized and the target provides no independent talus form qualification. Revision r2 made some lower connections read more continuously and increased the raw pit count by two. The author rejected these appearance targets. The diagnostic heights do not propagate.

## Method

Within the imposed trough and crest scaffold, finite curving axes locate irregular flank recesses, bowl heads and feeder hollows. A native point sees the true distance and signed side from the adjacent segments of a smooth trace. A longitudinal envelope sets the potential incision in metres. An asymmetric transverse kernel broadens the head recess and draws it into the lower throat. The r2 lower reach connects towards its nearest existing trough cell. Its permitted cut depth reduces upstream from the toe as a function of the height drop along the baseline centreline. The diagnostic does not modify saved baseline stages.

The strongest response in each class is carried into a quadratic combination of the hollow, bowl and feeder cuts. Finite bent rock packets add localized positive and negative edge relief, with weaker exposure at deep recesses and toe lobes. Residual spurs and side lobes contribute positive relief with separate supports. The aggregate change is multiplied by native fixed-floor, ridge and boundary mobility fields. Their respective taper distances are 240, 290 and 800 m. A local baseline above-floor rise scale of 135 m attenuates cuts in the lowest part of the major valley. These are synthetic shape choices read against the fixture, with no physical-rate calibration or source-fitted tolerance.

The cut, ledge, shoulder and talus fields are appearance guides with role/material indices. There is no simulation of ice flow, rockfall or sediment mass balance. The original fixed ridges and floor take the exact pre-existing heights because their change multiplier is zero. The array stores the additive rock, talus, remnant and combined incision fields plus individual incision responses. Individual responses combine in quadrature, so their simple sum does not equal the final incision.

The r1 visual check showed short artificial marks near some spans and outlets that appeared tied off. The single revision corrected understated transverse distance at some curve segment ends, constrained the desired grade along the newly joined lower centreline, moved talus to the side of the throat, and replaced two cross-trough plots with profiles that cross multiple flank hollows. Marks remain visible and the constrained target fit still needs to handle the raw routing defects.

## Evidence and source scope

The two fixed Swiss bedrock sections were viewed solely for the variety and relative order of hollow, interfluve and uneven flank. The F3 image was viewed for overall continuity and fine-relief variety. The F3 code was reviewed for lighting and process context. No Earth ground, width, scarp height, feature spacing or slope data was consumed. The control gate declares a manufactured fixture with zero world cells.

The preserved NPZ marks the objective with target_height_m and retains fixed, floor, crest, role and declared_outlet with the baseline. The same native chart stores the cut, bedrock, talus and shoulder contributions, material indices and mobility. The code beside this record is the r2 worker. Both exact source snapshots and owner records are retained in the round. TARGET.json pins the fixture, images, process sources, outputs and runtime. The first copy remains available for diagnosis.

- [Native target and component arrays](F:/LP-terrain/ChatGPT/world_model/evidence/ad107/build_r2/out/ALPINE-DETAIL-TARGET.npz)
- [Matched plan pair under each light](F:/LP-terrain/ChatGPT/world_model/evidence/ad107/build_r2/out/PLAN-COMPARISON.png)
- [Matched cross-trough and flank profiles](F:/LP-terrain/ChatGPT/world_model/evidence/ad107/build_r2/out/PROFILE-COMPARISON.png)
- [Target source and runtime identities](F:/LP-terrain/ChatGPT/world_model/evidence/ad107/build_r2/out/TARGET.json)
- [Closed ownership and retention record](F:/LP-terrain/ChatGPT/world_model/evidence/ad107/checkpoint/CHECKPOINT.json)

Two native jobs exited successfully and their owners report zero active processes. The first launcher invocation stopped before the gate ran because the sandbox could not execute the Python installation. The same gate and owner succeeded using the supplied runtime with sandbox escalation. No additional source acquisition, installation, world attempt or author layout.
