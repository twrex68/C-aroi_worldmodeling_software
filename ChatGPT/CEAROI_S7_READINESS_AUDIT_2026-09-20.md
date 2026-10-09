# Cëaroi S7 readiness audit — plan, implementation, and next steps

**Evidence captured:** 2026-09-20 UTC / September 19 in Denver. **Disposition:** retain the approved geography and calibration, but insert a targeted readiness repair before the LP erosion pilot. The handoff's assertion that every P1 is healed or gated is stronger than the implementation supports.

This is a review and repair proposal under R14-5. No root instructions, rulings, manifest, production scripts, or terrain outputs were changed. R21/R23 visual acceptance and R24 erosion authorization remain valid; these findings concern implementation correctness and readiness, not revocation of the author's decisions.

## What is established

| Item | Audit result |
|---|---|
| Current build | Manifest selects heights v12.4 (`heights_v12_20260919_v4`) on partition v2. All eleven height/report/auxiliary triplets exist. |
| Storage improvement | All eleven height arrays are float32, totaling 2,524,710,272 bytes including headers. The earlier float64 storage problem was addressed. |
| Reported invariants | All eleven height reports and partition reports record zero failures. This audit read these reports; it did not rerun all generators or independently remeasure every recorded invariant. |
| Existing regression suites | Re-executed all **nine metric fixtures and six erosion fixtures: 15/15 pass**. Additional counterexamples below still fail the intended contracts. |
| Useful architecture | Whole-member range ownership, persisted gap classes, explicit land/lake/fjord classes, preserved generations, anchored calibration, and plate-based author decisions are substantial improvements. |
| Erosion status | Authorized at moderate magnitude by R24; the current generation remains pre-erosion. A production-ready replacement erosion pipeline is not present in the inspected implementation. |
| Polar handoff | It now reads the current native elevation/land generation and fitted projection. Its area-accounting calculation is wrong. |
| Review boundary | Detailed numerical checks cover LP water, Polnaria area, a rotated-sheet coordinate example, all twenty explicitly grouped-lone components, and small synthetic cases. This is not a full L0–L9 numerical revalidation. |

The overall sequence remains appropriate: fix terrain contracts → benchmark → LP pilot → visual sign-off → remaining sheets → Sil → stitch/bathymetry/topology → climate. The error is treating the first step as finished.

## Findings requiring action before dependent work

### S7-01 — The repaired erosion module is a helper prototype, not the promised compiled pipeline [P1 before benchmark]

`cearoi_erosion_v1.py:25` imports `njit`, but **none of its seven top-level functions is decorated or wrapped for compilation**. Its functions cover filling, D8 receivers, a deposition-array helper, a scalar speed update, and accumulation. It has no incision or nonlinear-diffusion implementation, no complete repaired droplet loop, and no v12 input/protection/output driver. Searches found its only import consumer in the fixture suite. The legacy production erosion scripts still contain their own code and OpenCV dependencies.

The six tests demonstrate useful helper behavior. They do not execute the defective droplet's bilinear deposition pathway or an integrated erosion pass. The suite's last line reports whether Numba imports, not whether any function compiled. Installing Numba does not compile ordinary Python functions automatically; see the [Numba compilation documentation](https://numba.readthedocs.io/en/stable/user/jit.html).

Two new small checks expose missing routing contracts:

- An all-land 7×7 tile with an interior depression has no ocean seed: filling changes **zero pixels**, and **33 land cells remain unrouted**. An inland benchmark tile cannot use this boundary policy as-is.
- On the audit basin with an 8,424 m rim, float64 epsilon filling routes every interior cell. Casting that routing surface to float32 brings back **nine unrouted cells**. The epsilon is 0.0001 m; float32 spacing at 8,424 m is 0.0009765625 m. This is a prospective integration trap, not a claim that the current helper already performs that cast.

**Proposed fix:** implement one explicit v12 erosion entry point and connect the repaired mechanisms to it. Require compiled signatures in the production environment, with separately recorded cold-start and warm timings. Specify crop boundaries and upstream inflow; an interior crop needs a routing context or supplied edge conditions. Keep terrain elevation separate from routing order/conditioning, and retain true lakes, endorheic basins, Riftlands and later craters. Prefer a persisted parent/rank graph for flats, or preserve adequate precision through the whole routing stage.

Define physical units for receiver lengths, contributing area, slope, erosion increments and deposition volume. `accumulate()` defaults to cell counts, D8 currently uses pixel lengths, and `deposit()` sums height increments as its blocked budget. Those values are not yet a physical sediment budget on cells of unequal area. Express the critical slope in the units the diffusion routine actually expects; 45° corresponds to a dimensionless slope of one. Add integrated protected-neighbor deposition, mass/volume balance, rotation/reflection, timestep, and restart tests before benchmarking the production chain.

**Evidence:** `small_checks.json`; source snapshot `cearoi_erosion_v1.py`, `test_cearoi_erosion_v1.py`, `l3_erode_rf1.py`, `l3_fluvial_rf1.py`.

### S7-02 — LP channels do not provide the intended downhill lake connection [P1 before LP erosion]

The largest native channel component has **10,835 pixels, all at exactly 60.0 m**, and connects lake IDs 3 and 1: Saral and the Carrand system. Their surfaces are approximately **287.15 m and 85.08 m**. At the Carrand end, the connecting channel lies **25.08 m below the receiving lake**, so routing on the stored L3 elevation encounters an uphill step into Carrand. It does not supply the promised descending surface connection. A submerged channel bed can physically sit below a receiving lake; that interpretation would require an explicit bed/surface distinction and hydraulic transition, which this single-height representation does not provide. This finding concerns the model's routing contract, not a claim that such a river is physically impossible.

Across LP, **10,849/24,127 channel pixels (44.97%)** are exactly 60 m. There are 29 D8-connected channel components; 24 fragments totaling 1,676 pixels touch neither a lake nor marine water directly. Those fragments warrant reconciliation, though their count alone does not prove that every fragment is physically invalid or that no unmarked terrestrial path exists.

The implementation explains the failure (`l3_heights_v12_v1.py:400–460`): it sorts all channels by graph distance from one falls seed, applies a global cumulative minimum, then assigns lake levels afterward. This permits long flats, couples unrelated branches, and never constrains channel endpoints to the lake surfaces. Unreachable nodes are included in the cumulative-minimum ordering before being restored, so their values can also affect reachable nodes. The graph comment says lake shores, but dilation includes lake interiors too.

**Proposed fix:** build a body/reach/junction/falls graph first. Retain the accepted R21 shore constraint for lake levels; solve directed reaches jointly with those levels and explicit outlet elevations. Use physical distance along each reach, with a flat-routing policy where needed, and demonstrate non-increasing downstream potential without an uphill receiving-lake step. Do not fix this by filling the canonical lakes or indiscriminately lowering all shores.

Produce longitudinal profiles along the actual channels, with lake endpoints, incision relative to the pre-channel terrain, and the specified falls. Close ADQ-4 using the resulting profiles. The present vertical N–S falls transect is not a longitudinal channel test. Add the Saral→Carrand route as an acceptance fixture; the seven current height invariants contain no channel endpoint, reachability, or flat-run check.

**Evidence:** `lp_water.json`, `water_followup.json`; S6 plan B.5; height source lines 400–460 and 490–517.

### S7-03 — The native height pipeline does not use a correct geographic metric [P1 before physical erosion]

The shared library's great-circle helpers work, and its nine tests pass. Its callers do not complete the repair:

- `native_lat_rows()` maps a source image's rows directly onto the placed bounding-box rows, ignoring rotation, reflection and crop geometry. It assigns one latitude to an entire native row.
- Coast and range distances then use a single **mean latitude for the entire sheet**, although the library itself warns against this on wide latitude spans.
- Polnaria is assigned latitude −75° and passed through the equirectangular scale helper, despite being azimuthal-equidistant. Its x distances are multiplied by cos(75°) = **0.258819**. That is not a polar projection metric.

A continuous pixel-center reconstruction of Kal Torith's saved transform gives **69.675°N and 58.885°N** at two positions on the same middle native row, 60% of the image width apart. The height routine assigns **64.725°N to both**. This affects the northern taper as well as physical distances. The reconstruction is a diagnostic application of the saved transform, not a new placement fit.

There is a second approximation problem: `edt_km_coarse()` claims error ≤q pixels but point-samples its mask. A one-pixel target at an unsampled location disappears entirely. With q=2, a 21×21 counterexample gives **15.62 pixels of distance at the actual target**, and maximum error 17.02 pixels. This disproves the stated bound; it does not quantify the native fields' total distance error.

**Proposed fix:** finish the shared forward/inverse native transform and use it for latitude, neighbor lengths, area and gradients. Use transformed coastal samples with chunked spherical queries or properly bounded projected tiles. Give Polnaria its own metric/Jacobian. If coarsening masks, preserve target occupancy and measure approximation error against native fixtures. Validate a rotated northern crop and polar crop before regenerating affected heights. Keep artistic stamp-size proxies distinct from physical kilometers.

**Evidence:** `native_transform.json`, `small_checks.json`, `polar.json`; height source lines 78–94 and 130–150; metric library scale/EDT docstrings.

### S7-04 — Seeded terrain changes between Python processes [P1 before any regenerated baseline]

The R23 jitter, plateau and cliff seeds use Python `hash()` on tuples containing strings (`l3_heights_v12_v1.py:98,157,177`). String hashes are process-salted, as documented by [Python](https://docs.python.org/3/reference/datamodel.html#object.__hash__). The explicit terrain seed therefore does not make the result reproducible between ordinary launches.

Using the same code and feature key `('lp','env',6)`, two fresh processes with hash seeds 1 and 2 produced jitter factors **1.0291003841** and **1.0126833605**. Plateau and cliff seeds also differed. Repeating hash seed 1 reproduced its earlier values. This is a controlled reproducibility check, not a terrain-parameter sweep.

**Proposed fix:** derive seeds from a stable digest of a canonical serialization of project seed, immutable feature ID, process name and version. Persist the resulting seeds/configuration with the generation. Test across fresh processes and changed work order. A fixed `PYTHONHASHSEED` can reproduce a documented process environment, but is a weaker long-term contract than stable feature seeds. Preserve v12.4 as-is: a corrected seed scheme will intentionally produce a new generation, not a bit-identical reconstruction of an unrecorded old hash salt.

**Evidence:** `small_checks.json` → `process_seeds`.

### S7-05 — Protection and authored-feature data are incomplete [P1 before erosion]

The proposed erosion protections include lake seals, pass floors, the rift floor/rim and cliff edges. The saved partition carries only `cls`, `valley_id`, `corridor_id`, `lake_id`, `land_final` and metadata; height auxiliary files retain the base field and report. The actual generated cliff arcs, modified rift boundary/rim and seal masks are not persisted.

This is already a measurable geometry mismatch: **3,953 negative LP height pixels are classified as plain**, outside the canonical rift class, following the height-stage fractal expansion. Protecting only `cls == rift` would miss that terrain, and the raised rim also occupies plain pixels. There are additionally 53 negative hill pixels; the audit does not relabel them as rift or ocean.

R22's **ET-61 drainage** is still only prose in an authored-component note. Ela Tarëm's current partition has **zero channel pixels across the entire sheet**. The ET-61 neighborhood includes a lake and measured corridors, but no authored-pass pixels or channel pixels. Its 265,332 source component pixels retain the lone evidence class while receiving range-height treatment. Retaining an evidence class is not itself wrong—R18 explicitly distinguished source classification and treatment—but an erosion consumer cannot infer the updated range/pass/drainage semantics from `cls` alone.

ADQ-9 is also still open: the rift mask is smaller than the drawn full basin. The S7 handoff postpones that re-extraction to the stitch, after erosion. That order risks protecting and draining the wrong footprint during the pilot.

**Proposed fix:** persist source-evidence class, effective terrain treatment, stable feature identity and protection masks separately. Include seal, rift floor, rim, cliff edge, authored pass and outlet geometry, with governing rulings. Resolve the already-directed full-basin extent before affected erosion, or explicitly exclude and reserve the whole pending region from the pilot. Translate ET-61's already-approved pass/drainage into graph/mask data and a lake-to-sea reachability check; ask only about genuinely unresolved placement details. Do not ask the author again whether this drainage exists.

**Evidence:** `inventory.json` → partition keys; `lp_water.json`; `water_followup.json` → `et61`; partition source lines 90, 150–157, 216, 288–291; height source lines 187, 474–481, 546–548; R22-2; ADQ-9.

### S7-06 — Current outputs can still be overwritten, and downstream refusal is not implemented [P1 before new production outputs / downstream runs]

The plan's A.5 was supposed to make generations immutable and consumers refuse non-manifest inputs. Current partition, height and polar generators instead have hardcoded current output directories, `mkdir(exist_ok=True)`, and normal saving to the same filenames. A routine rerun can overwrite v12.4 or partition v2. An interruption between height, auxiliary and JSON saves can leave a mixed triplet without a completion marker.

The manifest explicitly remains **v0 with no input hashes**. Height metadata still calls the full generation `v12-pilot`, omits complete input/code/config hashes, and cites an incomplete authority chain. The partition still discovers fjord overrides by filename existence, despite B.6 prohibiting that pattern. `l4_acc.py:4` still infers ocean from `elev < 0`, and L6/L7 still open fixed historical paths. The climate phase is procedurally deferred, but those entry points are not mechanically gated.

**Proposed fix:** accept explicit input-manifest and new output-generation arguments. Refuse existing output files/directories; stage a complete set, validate it, then atomically write a completion manifest/pointer. Preserve failed-run evidence. Include source/transform/override/code/config/runtime/seed hashes and array units/shapes. Make downstream loaders validate the accepted release and use marine/freshwater/land masks. Negative land must remain land. Mark existing downstream products stale without deleting them.

A small change should rebuild only affected stages/sheets once dependencies are explicit. Reuse unaffected immutable artifacts by hash with a recorded reason, consistent with the master's prohibition on silent inheritance.

**Evidence:** current manifest introduction; height source lines 41–44,115,519–549; partition source lines 90–95,103,270–273,288–294; polar source lines 39,96–102; downstream sources in snapshot.

### S7-07 — Polnaria's reported off-grid area is approximately halved by an incorrect Jacobian [P1 before world-area / climate accounting]

The new handoff weights each native pixel by colatitude. That double-counts the radial growth already present in the planar pixel grid. For an azimuthal-equidistant sphere, the area conversion is proportional to **sin(c)/c**, where c is colatitude in radians, with limit one at the pole:

`dA_sphere / dA_plane = (R² sin(c) dc dθ) / (R² c dc dθ) = sin(c)/c`.

On the current partition-v2 land mask:

| Quantity | Result |
|---|---:|
| Native land pixels | 7,430,153 |
| Off-grid native pixels | 2,185,230 |
| Off-grid pixel fraction | 29.4103% |
| Saved area-weighted fraction | **14.4048%** (report rounded to 14.40%) |
| Correct area-weighted quadrature | **29.4906%** |
| Off-grid area estimate | **3.309 million km²** |

The changed land mask explains the small difference from the prior audit's 29.34% area estimate; it does not explain 14.40%. The current report also mislabels the older 29.26% pixel figure as an area-basis comparison.

**Proposed fix:** use the correct Jacobian and add an independent spherical-cap/annulus area fixture. Rebuild this small handoff report as a new generation. Carry physical area and boundary/flux information for both omitted polar caps into downstream models; a corrected scalar fraction alone does not couple them to climate.

**Evidence:** `polar.json`; polar handoff source lines 71–94. This is a derived numerical correction, not a new canon-area ruling.

## Remaining gaps and inefficiencies

### S7-08 — Island-inventory execution was repaired; completeness was not [P2 before stitch]

The directory-enumeration crash was fixed. The substantive F12 logic remains: `c1_world_only_land_v1.py:70` labels an entire component fringe if **any** pixel is within three cells of placed land. It still uses the cached world mask and does not reconcile the earlier fresh-world disconnected components. Regenerating a four-component inventory does not establish that all world-only islands survive.

**Fix:** retain a reviewable per-component ledger with source footprint, relationship to detail coast, preserve/exclude reason and ruling. Distinguish a nearshore island from a contested coastal fringe. Reconcile the earlier source discrepancy without unioning every fresh-world pixel into the model. Verify Minith and the Jenti entrance separately at native, composite, solver and display resolutions.

### S7-09 — Declared terrain debt has no explicit position in the next-step list [P2, dependency-sensitive]

Every current height report still lists **skirt blending** and **rough/badlands continuum amplitudes outside the rift** as not applied. These are acknowledged omissions, not newly discovered concealment. But the handoff says the author's corrections are all implemented and sends S7 directly to erosion. R19/R22 terrain context such as badlands, rough country and elevated separation plains is not generally consumed from the authored component notes.

**Fix:** list each debt with an owner and dependency. Resolve base/skirt continuity and protection-relevant context before final erosion, or explicitly document the approximation accepted for the pilot and the later rebuild it entails. Erosion should not be expected to supply missing authored semantics by accident. Preserve approval of the general terrain appearance while reviewing any material changed base/profile.

The grouped-lone core split was checked for all **twenty** explicit group records: each yielded enough foreground cores in this snapshot. No current missing-peak finding is raised. There remains an unguarded failure branch if a future mask yields too few cores: zero/background can enter `cores`, and `reg == 0` includes pixels outside the stamp. Assert the requested count, exclude zero and constrain every region to its source ink.

### S7-10 — Status, review panels and lessons need a current operational summary [P2 now]

Specific stale/conflicting items:

- ADQ-3 and ADQ-5 still say awaiting author, despite R21 and R24. ADQ-4 remains legitimately open. The old micro-range ADQ-10 resolution needs an R22 supersession note.
- The manifest names the S7 handoff in its current pointer but calls S6 the current handoff elsewhere; its ruling index stops at R16 and some tables still point to superseded inputs.
- Erosion/calibration proposal headers still say unapproved. Preserve the proposal text, but append an authoritative disposition linking the approving/superseding rulings.
- The current cross-section figure still labels C2 as micro-range ~2,950 m and E as ~2,250 m after R22. Horizontal distances are normalized to 0–1 and not labeled in kilometers; five panels omit the authored-pass and rough-country anchors. A fixed 0–8,424 m scale hides water-level differences of tens of meters.
- The current height/erosion heuristic implementation lacks the dedicated current derivation documents required by the master. Derivation 18 describes the older R7 pass; the proposal is useful but is not a full as-built method record.
- The worker template tells workers to append directly to the decision queue, then separately declares that queue integrator-only. Route proposed questions to the integrator instead.
- The environment text is host-bound and stale. This audit used the existing bundled **CPython 3.12.14**, NumPy 2.5.3 and SciPy 1.18.1 after sandbox-approved access to the existing project packages. Numba was unavailable in this audit runtime. That does **not** disprove installation in the Claude-side 3.13 environment; record interpreter paths and package versions per runtime, and benchmark the actual production runtime.

**Fix:** generate one current operational status table from the release record, and maintain a short supersession index over the older lessons/build instructions. Keep history intact and unmistakably historical. Regenerate review panels from current feature metadata with physical distance axes, fixed pre/post transects, dedicated water/pass scales and explicit generation IDs.

The most consequential old lesson to qualify is “hydraulic droplets are the correct mechanism.” It records one successful attempt, not a reason to require droplets regardless of cost or correctness. The R24 proposal's optional, benchmark-gated detail pass is a better operational rule. Likewise, old VM timings and memory ceilings should inform expectations, not substitute for measurements on this host and the actual implementation.

## Recommended next steps

1. **Freeze the audit baseline and correct the operational status.** Keep v12.4/partition v2 unchanged. Integrator links this report, closes stale ADQs by their existing rulings, and records which gates are repaired, failing, deferred or untested. No repeat author approval of R21/R24 is needed.
2. **Complete the contracts that erosion depends on.** Stable seeds; exclusive generation outputs; real native/polar geometry; effective treatment/protection fields; LP lake/channel graph; full-basin rift handling; ET-61 authored drainage. Settle whether the outstanding base/skirt work is included before the final pilot.
3. **Integrate and test the erosion engine on small cases.** Test actual incision/diffusion/deposition pathways, preserved water/special features, routing precision, boundaries, units/budget, rotation and restarts. Confirm real compiled signatures in the intended runtime. Preserve routing and terrain as separate products.
4. **Run a staged representative benchmark.** Start with a small correctness crop, then the authorized representative tile. Measure compilation, loading, routing, incision, diffusion, save time and peak memory separately. Supply crop boundary/inflow context. A 2048² tile has 4.19 million cells; it is outside the old “<3 million cells” estimate rule. An 8192² sheet has sixteen times as many cells, but Python heaps, global routing, sorting and memory costs need not scale linearly. Do not extrapolate full-sheet performance from an all-land tile that did no filling.
5. **LP moderate pilot and existing visual gate.** Use R24's K multiplier and slope constants as implementation values, preserve the input generation, and report their exact realized seeds. Define the 8–12% crest-lowering diagnostic before the run: fixed feature/crest samples, exclusions and pre/post base/prominence statistics. Do not force every peak to lose an identical fraction. Show the same source/terrain/profile sites plus actual channel, pass, coast and rift checks. Then obtain the already-planned erosion visual sign-off.
6. **Remaining sheets, then Sil, then drainage checks.** Reuse the validated pipeline. Include the northern and polar companion cases and ET-61; recheck channel/lake/pass/protection contracts after each operation. Sil stays after erosion under R8-3.
7. **Finish Phase C.** Correct polar area, reconcile the island ledger, stitch, build L2-constrained bathymetry, and persist topology through the solver/display handoffs. Validate Minith width/depth/connectivity and Jenti access. Publish the accepted manifest with hashes and explicit masks.
8. **Only then activate the frozen L4–L9 register.** I did not locate a standalone completed A.6 register or effective A.1 specification in the searched current project files. Create the promised concise records before Phase D, drawing from the existing proposal rather than redesigning it: orbital inputs still needing reconciliation; 16 seasonal phases versus calendar months; 620-day totals versus 360-day precipitation normalization; annual temporal weighting; one lapse-rate treatment; complete polar budgets; explicit marine topology; regional goals versus hard constraints; and uncertainty limits for hazards. No climate implementation or new dependency installation is needed for the readiness repairs.

## Efficiency and lessons to carry forward

| Change | Practical benefit |
|---|---|
| Match a release claim to an executable end-to-end check | “Helper passed” cannot become “pipeline fixed”; source and consumer behavior must both be exercised. |
| Add adversarial fixtures alongside historical regression numbers | The 7×7 historical basin passes while all-land boundaries, float32 flats, channel endpoints and projection area fail. |
| Freeze geometry/protection before visual tuning | Avoids eroding a field that must later be rebuilt for the correct basin, channel or coordinate system. |
| Cache immutable geometry and use component bounding boxes | Height code still labels `owner > 0` into an unused `objs` variable, builds whole-frame component masks repeatedly, and the partition allocates whole-sheet temporary masks for individual small gaps. |
| Reduce graph size semantically | Contract level lakes to body nodes and route along reaches; the current “shore” graph includes all lake interior pixels. |
| Preserve float32 terrain but choose routing precision deliberately | Keeps the storage gain without losing sub-millimeter flat ordering. Int32 local receiver indices suffice for current native sheet sizes if the sentinel/range contract is checked. |
| Use stage-specific hashes and declared reuse | A lake-only correction should not redraw every sheet's random plateaus/cliffs or trigger an unexplained world-wide rerun. |
| Make approvals artifact-specific and status summaries generated | Prevents asking already-answered questions and prevents approval of an old figure from silently attaching to a new file. |
| Separate numerical correctness, authored intent and visual quality | Pixel partitions cannot prove downhill connectivity; good-looking plates cannot validate area/units; a mathematically smooth surface can still violate the drawing. All three checks remain necessary. |

The likely practical consequences of the unresolved defects are unreliable lake outlets, river barriers, changed mountain approaches/tapers, and incorrect later polar area/heat budgets. Those can affect freshwater access, farming valleys, travel passes and regional climate. This audit does not quantify new habitability or climate outcomes. Existing positive-habitability preferences and adverse-drift review requirements remain unchanged.

## Evidence and reproducibility

Evidence directory: `ChatGPT/physical_model/outputs/s7_readiness_audit_20260920_01/`.

- `inventory.json`: all eleven current triplets, report contents, partition keys, source hashes and file state.
- `source_snapshot/`: 21 small source/status/configuration files captured before measurement; follow-up confirmed every captured live source hash was unchanged.
- `small_checks.json`: 15 existing fixtures, compilation inspection, separate-process seeds, crop/float32 routing and distance-decimation counterexamples.
- `lp_water.json`, `water_followup.json`: saved-field channel heights/components/endpoints, rift-class mismatch and ET-61 treatment evidence.
- `polar.json`: current native pixel counts, corrected area quadrature and comparison with the saved report.
- `native_transform.json`: rotated-sheet coordinate example and method.
- `environment.json`, `completion.json`: runtime and completed initial audit record. Initial checks completed in about six seconds; this was not an erosion performance benchmark.

Producer scripts are `ChatGPT/physical_model/scripts/audit_s7_readiness_20260920_v1.py` and `audit_s7_water_followup_20260920_v1.py`. They read existing fields and write only new audit evidence. The first accepts a new exclusive `--out` directory; the follow-up deliberately refuses to overwrite its evidence JSON. For a new audit, version the follow-up output target as well. No package was installed.

Primary project sources reviewed: AGENTS and ChatGPT/AGENTS; physical master; S7 handoff, manifest, S6 plan and S5 state; S5 audit; R14–R24; calibration/erosion proposals and decision queue; current constants/build instructions; relevant L3 scripts/reports, metric/erosion tests and downstream entry points; v3 L3 lessons/audit log; September 13 lessons; and the L3–L9 proposal. The LP v12.4 cross-section image was visually inspected. File size/mtime checks bracketed the LP and polar native measurements; live source hashes were unchanged at close-out. Full terrain-array content hashes, full-sheet erosion, all-island re-extraction and climate reruns were outside this audit.
