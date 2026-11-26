# Level-plain referee binding and first form calibration, 19 November 2026

Authority: D-49 ("Do it here"), the scoped task under D-34's exception. Round lb19, standing short-test authority only. No production code changed; no terrain attempt, review layout, acquisition, source admission, range registration or acceptance. Evidence: `evidence/lb19`; accounting: `evidence/lb19/checkpoint/CHECKPOINT.json`.

## 1. What was bound

The four bare-earth windows of the confirmed level-plain bank (D-43, masks D-45) were projected to house frames (local azimuthal equidistant per window, 10 m spacing, mask-aware bilinear: ineligible source cells NaN before warping, so every eligible frame cell has only eligible contributors) and measured through the EXISTING reference code path: a validated `reference-use-v1` contract per example, then `district_descriptors.reference_measures`, `describe(FLOORS_V2)` and `conditioning_ranges`: the same functions, floors, moving windows, Hurst lags and stability rule that measured the five rolling-plain references behind the registered ranges.

| Example | Area km2 | slope p50 deg | slope p90 deg | relief 1 km mw m | Hurst |
| --- | ---: | ---: | ---: | ---: | ---: |
| Red River Valley | 1,650.2 | 0.0761 | 0.2557 | 1.051 | 0.257 |
| Mississippi Delta | 1,924.3 | 0.1195 | 0.5104 | 1.690 | 0.271 |
| Florida flatwoods | 1,993.5 | 0.0911 | 0.3240 | 1.061 | 0.460 |
| Manitoba Lake Agassiz | 1,655.5 | 0.1048 | 0.3333 | 1.290 | 0.288 |

**Measured class envelope** (observed ranges over full frames and halves, per the same construction as the rolling-plain ranges), the four referee keys:

- slope_p50_deg: **0.0673 to 0.1314** (registered rolling class: 1.085 to 3.507)
- slope_p90_deg: **0.2094 to 0.5465** (3.066 to 9.332)
- relief_1km_mw_m: **0.8165 to 2.0023** (18.785 to 54.000)
- structure_hurst: **0.1919 to 0.5777** (0.421 to 0.730)

Recorded limitations, not hidden: the three GLO-30 DSM windows (Alfold, Pampas, Riverine) cannot be referee-bound: the reference-use contract requires ground-model lineage; their lt18 descriptive values stay context. The 4 km conditioning keys have support only in Manitoba: 2021 land-cover exclusions (section-line roads, farmsteads) are denser than a 4 km stencil in every US window, a measured property of works-dense level plains. `district_carver.condition_targets` requires 7 to 15 qualified cores; this bank has 4 referee-grade examples, so target mixing stays unavailable until at least 3 more bare-earth examples qualify (candidates: further distinct 3DEP and HRDEM level-plain regions, which would raise the flagged USGS concentration).

Independent verification (verify_r1, fresh process): every frame and report hash, one example re-measured end to end with exact equality, the envelope arithmetic over all stored ranges, and one calibration seed re-run with exact referee equality. 17 of 17 checks pass.

## 2. First calibration of the unchanged form

The UNCHANGED producer form `plains_feathered_graded_follow_level_v1` (v151) ran with level-class targets in place of rolling-plain targets, raise factor 2, lower limit 1.55 times the relief target: the frozen bf14 fixture (25 by 17 km, four fixed seeds) and a manufactured analytical level plane with the real inland fall (0.06 m per km) at the largest interior distance the registered 262,144-cell component guard allows (509 by 509 cells, 12.7 km from fixed support against the fixture's 8.6). Two target settings, the stop limit: envelope midpoints (probe_r3), then one re-aim inside the envelope (p90 target 0.50, Hurst target 0.28; probe_r6). Every run: controls exact, complete drainage, limits held, mean rise 0.79 to 0.92 m, maximum 2.4 m, cuts at most 0.07 m.

Referee against the measured class envelope, stable across both sizes and both settings:

- slope_p50_deg 0.065 to 0.074: **inside** on every run.
- relief_1km_mw_m 1.19 to 1.33: **inside** on every run.
- slope_p90_deg 0.165 to 0.209: **below the 0.2094 floor** on every run; the re-aim moved it from about 0.18 to 0.19-0.21, within 0.01 degrees of the floor, and the response saturates (the form's internal tail shape pins the p90/p50 ratio near 2.9 against the class's 3.8).
- structure_hurst 0.542 to 0.610: **above the 0.5777 ceiling** on seven of ten runs, within 0.002 to 0.03.

Reading: the existing machinery lands two of four referee keys inside the class envelope and the other two within about 2 percent, twenty times below its design regime, with drainage and custody exact. Closing the last margins needs a form-level lever (tail shape and roughness coherence), which is a new named form and producer version: an author decision after range registration, per the form-development law.

## 3. Retained failures

measure_r1 (envelope assembly asserted on 4 km support before per-key handling); probe_r1 and probe_r2 (the analytical frame first used Earth degree constants, then an Earth-recalibrated step: the planet is Cearoi's; fixed by deriving steps from the fixture's own frame); probe_r4 (ran against a half-edited worker after a failed source edit); probe_r5 (report assembly referenced moved variables). All receipts retained and charged.

## 4. Open for the author (decision 28)

1. Register the measured class envelope as the level-plain referee ranges (or set adjusted bounds).
2. The two 2-percent margins: accept a dedicated level-form variant as the next scoped code task (tail and coherence levers, bit-exact null path, tested, two sizes), or widen nothing and revisit after the C-supplement rivers are drawn.
3. Release an execution scope for a 50 to 100 km analytical plane (above the 262,144-cell guard) before any producer integration or real attempt.
4. Three more bare-earth examples to reach `condition_targets`' seven-core minimum.
5. The C-supplement rivers (27 c) remain with the author.
