# Bounded physical terrain pilot — final evidence and limitations

Audit date: 1 October 2026. Producer: `../code/terrain_pilot_v1.py`.
Production scripts and production data were read only. Nothing in this experiment is a replacement candidate or a canon change.

## Finding

**Reject a blanket late-stage erosion polish and reject simple 2× upsampling followed by the same erosion as a shortcut to reference realism.** The native continuation mostly preserves the existing organisation while redistributing hundreds of metres in the high-relief cases, and loses fine relief in the low KT sample. The refined continuations sharpen branching but also create pronounced stepped or regularly spaced channels. This does not demonstrate a more convincing hierarchy of natural ridges and valleys.

This finding concerns this particular inexpensive continuation, not every possible higher-resolution terrain model. It does not test a new routing scheme, spatial lithology architecture, sediment mass balance across complete catchments, glacial history, or a full driver rebuild.

The S12_rollout_v2 images are previews. No inference here treats absent detail in a downsampled overview as absent physical terrain. Baselines are extracted directly from final integrity arrays. The v1 side-by-side images shade each variant at its own sampling density; their sharper refined render therefore cannot alone establish better physical detail. The parent audit supplies comparisons resampled to the original native nodes to remove that display confound.

## Source and method

Sources are the final `drainage_integrity_20260929_r1` arrays for Kal Torith, LP, and Ela Tarëm, with their existing Stage C uplift-field protection/outlet and coefficient arrays. Exact paths, crop checksums, source sizes/timestamps, source-module hashes, metric cell dimensions and site labels are in `../experiments/terrain_pilot_v1/provenance.json`. Site centres come from the corresponding `plates_review_20260929_r1_<slug>/review.json`.

Each unchanged baseline is 128×128 cells. The held crop rim is 16 native cells; K and D then rise linearly to their source values over the next 16 cells. Source protection and outlet cells, a three-cell dilation of source water, and detected local summits (9×9 filter, >1 m local relief) are held. The non-held evaluation area is about 9,000 cells; it is not an entire catchment. Artificial crop edges are outlets. Source outlets identify water; sea is not inferred from elevation alone.

The continuation uses the **unchanged Python bodies of `cearoi_erosion_v6.py` and its v4 kernels**, the source full-metric sheet geometry adapter, and the original per-cell K multiplier, D multiplier and channel-initiation area. Base K is 0.00125, base D is 0.3 m²/year, timestep is 100,000 years, 12 steps give 1.2 Myr. Uplift is explicitly zero. Those K, D and timestep values are production driver defaults/rollout values; 12 steps is a deliberately short sensitivity experiment, not a calibrated optimum and not an empirical sweep. Inherited engine defaults include the illiriac K multiplier 0.75, area exponent 0.5, transport coefficient 0.0005, deposited fraction 0.6, deposition slope 0.15 and limiting hillslope slope 1.0. No material rule is changed.

The implicit stream-power update is `z_new = (z_old + a*z_receiver)/(1+a)`, where `a = 0.75*K(x)*A^0.5*dt/distance_m`; routing uses the full native metric, not a scalar pixel distance. Nonlinear conservative face diffusion and the source sediment-routing kernel follow. The priorities, finite-step transport and diffusion are the existing model mechanics, not cosmetic noise.

The higher-sampling experiment bilinearly interpolates the same baseline to 255×255 (every original native node is retained), halves metric step vectors and quarters cell area. Coefficients are bilinearly sampled, masks by nearest neighbour. It adds no independent source information and no random roughness. A corresponding full higher-resolution build from appropriate inputs would be a different experiment.

The installed ordinary Python313 lacks NumPy; the bundled Python with existing `ChatGPT/.python-packages` provides NumPy/SciPy but lacks Numba. An explicit decorator-only shim therefore imported the unchanged kernel bodies without JIT compilation, and the production `require_compiled` assertion was disabled **only in this audit process**. Reports rename `compiled` to `interpreted_kernels` and state `NOT_COMPILED`. This is not a certified bit-exact production/JIT replay. No dependencies were installed.

## Seven completed experiments

Values below are measured on each run's non-held cells. High-pass is the standard deviation after removing a 3 km Gaussian low-pass. It is a detail diagnostic, not a realism score. Refined statistics compare against the **interpolated refined starting field**, so they are not directly interchangeable with the native statistics.

| Site and sampling | Wall seconds | Height change min / max, m | 3 km high-pass before → after, m | Change in sampled local minima |
|---|---:|---:|---:|---:|
| KT fjord-region low interior, native | 189.29 | −33.44 / +44.62 | 13.47 → 8.85 | +27 |
| LP volcanic, native | 16.33 | −519.68 / +304.45 | 212.16 → 210.00 | +32 |
| LP volcanic, refined2x | 183.82 | −597.51 / +183.88 | 181.13 → 179.53 | −645 |
| LP Himalayan, native | 37.69 | −443.30 / +319.05 | 248.51 → 235.14 | −3 |
| LP Himalayan, refined2x | 461.90 | −375.60 / +287.52 | 224.83 → 207.30 | −393 |
| ET canyon, native | 19.83 | −542.60 / +325.27 | 230.54 → 226.69 | +63 |
| ET canyon, refined2x | 221.11 | −592.69 / +278.70 | 201.39 → 201.17 | −340 |

Completed numerical runs total about 18.83 minutes in the interpreted environment, excluding preparation, rendering, the incomplete KT refinement and tool/approval waiting. These timings **must not be extrapolated as production driver/JIT rollout cost**.

All native held cells are bit-identical. Refined held cells differ by at most 0.000244140625 m (LP) or 0.0001220703125 m (ET) from the float64 interpolated input because the source engine returns float32; this is output-cast roundoff, not zero/bit-exact invariance. LP water is unchanged. Other test windows contain no source water, so their zero water-change entries are vacuous and not coastal validation.

Local-minimum counts include flats and use the sampled grid; interpolation introduces many such flat/pit candidates. Large negative changes on refined grids do not demonstrate global drainage improvement. No full-catchment drainage, route, pass, lone-prominence, coastline cliff, height-envelope, integrity or mass-transfer acceptance gate is claimed. The bounded outlets omit upstream contributing area.

## Visual observations

* **KT low interior:** existing broad smooth upland and narrow troughs remain; the continuation softens the fine relief substantially. The high-pass falls 34.3% and the 95th-percentile physical slope falls from 116.87 to 51.01 m/km. This is a negative result for more erosion as a source of fine detail.
* **LP volcanic:** the unchanged baseline already has a branched ridge/spur system and a smoother apron. Native continuation has little compelling visual advantage despite changes exceeding 500 m locally. Refined continuation produces conspicuous fine stair-step or ladder patterns along slopes. These are not a convincing reference match.
* **LP Himalayan:** native continuation softens some high-frequency texture; refined continuation deepens organised tributaries but makes branching and benches coarser and more regular in appearance. It is not an unambiguous realism gain.
* **ET canyon:** the baseline already has a clear canyon network and caprock interiors. Native continuation scarcely improves its visual identity; refined continuation gives a more crenellated/jagged channel network. That sharper network is not automatically more realistic, and local cuts approach 600 m.

These are visual judgements of the saved panels plus array diagnostics, not blind perceptual scores. The parent audit must inspect the common-native-node renders before attributing any sharper shading to physical improvement.

## Representativeness gaps

The KT named review site `(y=972,x=1157)` lies in the mapped fjord region but its 128-cell crop contains **no water and only about 233 m p99 elevation** on evaluation cells. It is a low interior/trough test, not a raised coastal fjord headwall test. Its cells are about 0.885×0.419 km.

The LP volcanic site `(5627,7981)` contains 200 water cells near the edge and a relief-bearing core plus apron, but is **not a complete mixed volcanic/plains/cliffs/canyons island**. Its cells are about 2.246×2.202 km. The Himalayan site `(4259,3460)` is about 2.246×1.965 km/cell. ET canyon plateau 30000 `(1535,2326)` is about 1.934×1.912 km/cell. More representative full feature/catchment tests remain necessary before adopting a physical revision. No additional test was started merely to fill those gaps after the parent directed finalisation.

## Incomplete and unexecuted work retained

The KT refined2x v1 continuation started after the native result. Its native run required 173 diffusion substeps per timestep; the finer grid raises that to roughly 692, making the interpreted calculation far slower. The verified audit process PID 73380 was stopped. Its identity is preserved in `terrain_pilot_v1_kt_refined_interrupted_process.json`; the log and complete native arrays/reports are retained. No completed refined KT array exists. The initial v1 invocation had no checkpoint callback; the interrupted in-memory partial refinement could not be recovered through that interface. This is explicitly recorded rather than represented as a completed test.

`../code/terrain_pilot_v2.py` contains a proposed vectorized equivalent conservative face-diffusion stencil and two deterministic source-comparison fixtures. **It remains unexecuted and unvalidated.** Two attempts to invoke it were interrupted after long tool calls (approximately 426 s and 382 s) without returning a process result or producing its output directory. There was no fixture output or golden comparison and no confirmed automatic-review rejection, so neither success nor a numerical failure can be inferred. No acceleration/equivalence claim rests on that file.

The final read-only process snapshot found Python PID 74440 with about 367 CPU seconds, but its path was unavailable in the sandbox. It could not be attributed safely, so it was not touched. The seven completed v1 result reports and final comparison files are present; the known KT audit process had been stopped. Do not infer that every system Python process is part of this audit.

## Preserved artifacts and recommendation

`../experiments/terrain_pilot_v1/` retains four unchanged baselines, seven output arrays and delta/mask fields, per-step source-engine reports, per-run metrics, provenance, and the before/after PNG panels. `terrain_pilot_v1_*.log` retains progress. No generated production data was overwritten or deleted.

Keep the present terrain for the minimal-compute plan and prioritise reference-matched rendering and specific diagnostic evidence. A medium-compute physical proposal should target a demonstrated feature mechanism with full relevant boundary/drainage context, not apply this generic continuation. An unrestricted plan may develop genuinely finer coupled relief, erosion, routing and sediment/glacial detail, but this experiment gives **no evidence that simply doubling an interpolated grid and reusing the current erosion pass earns that cost**.
