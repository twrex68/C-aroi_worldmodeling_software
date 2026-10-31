# LP Earth seeded terrain repair plan

**31 October — finer retained resolution APPROVED:** The author answered **“drop floor to 75m”**. This resolves the finer-resolution question below: retain actual terrain down to 75 m through shaping, hydrology and export, with 250 m regional representations where appropriate. It supersedes an interpretation of 250 m as the finest permitted data. The approved pilot's 3-million-cell cap and other resource/candidate limits remain unchanged. The cell cap is a bounded-test safeguard, not a scientific or final-world limit; if it prevents a representative complete feature, prepare a measured amendment rather than compromise fidelity or context. Preserve accepted carving/outlet and all earlier arrays. No finer terrain has yet been generated; source qualification and same-line implementation remain required.

**Status: revised after the consultant audit and the author's 250 m decision; no terrain launched.** The author approved raising comparison images to 18 and increasing compute/storage for **actual retained 250 m terrain/map data**. This supersedes a render-only or coarse-final-product interpretation. The audit response is `LP_EARTH_AUDIT_RESPONSE_2026-10-31.md`; it records finding dispositions, measurement qualifications and the interim runner v44 hold. Existing carving, outlet, source geography, coarse arrays, checkpoints and failures remain preserved. The larger execution envelope must be measured and the workflow qualified before a full-sheet launch; no terrain acceptance or final release is implied.

**31 October author GIS-source revision — active:** “Remove expectations around etopo, use fine Gis data from various sources instead.” Use fine-resolution GIS elevation/terrain data from multiple suitable, independently sourced datasets as the seed and final fidelity standard for every terrain subclass. ETOPO has no required seed, comparator, metric target or acceptance role. Preserve old ETOPO results as historical evidence only. Prefer bare-earth DTM/LiDAR where available; qualify DSM limitations, native/effective resolution, datum, georeferencing, land cover and scientific imagery per example. The 6–12 varied examples per subclass, no-exact-copy rule and actual retained 250 m final data remain required. The existing ten Copernicus tiles are single-source discovery material, not completed multi-source subclass banks.

## What the new evidence changes

The read-only diagnosis of ten retained Copernicus GLO-30 tiles completed in **5.370 s**, with 314,056,704 bytes peak reported job memory and 523,790 bytes output. All owned processes stopped. The source TIFF hashes were rechecked; existing F5 band metrics and renderer were reused. Receipt: `evidence/LP_R04_20261025/earth_resolution_diagnosis_20261031/READBACK.json`; image: `earth_resolution_screen.png` in that folder; owner: `evidence/earth_resolution_diagnosis_20261031_owner.result.json`.

| Earth discovery sample | 6–15 km band RMS at 250 m, m | At 2 km, m | 90th-percentile slope at 250 m | At 2 km |
|---|---:|---:|---:|---:|
| Eastern Kansas | 7.25 | 6.41 | 1.80° | 0.50° |
| Western Kansas | 5.28 | 4.71 | 1.54° | 0.39° |
| Georgia | 4.09 | 3.56 | 1.40° | 0.28° |
| Pampas | 2.45 | 2.16 | 0.50° | 0.17° |
| Brazil interior | 9.48 | 8.21 | 2.84° | 0.64° |
| Paris Basin | 7.96 | 6.76 | 2.80° | 0.62° |
| Polish lowland | 4.27 | 3.72 | 1.27° | 0.33° |
| Ganges plain | 1.47 | 1.31 | 0.41° | 0.12° |
| Loess landscape | 28.66 | 25.05 | 12.02° | 1.98° |
| Highveld | 15.86 | 14.36 | 3.05° | 1.18° |

**Finding:** the 2 km products retain roughly 85–91% of this broad band statistic, while losing substantial fine valley and slope structure. Visually inspected Kansas/Brazil examples show tributaries and interfluves that the 2 km products cannot retain. Therefore matching one RMS statistic cannot establish the required fidelity. The previous LP inset value of 5.38 m even lies within this heterogeneous Earth discovery range; that does **not** establish a correct landform match, because these are different places, landforms and supports. The earlier Appalachian 23.60 m value must not become a universal plains target.

These are diagnostic samples, not accepted reference banks. The calculation uses 4×4 native point-sample averaging, approximate latitude-centre physical spacing, Gaussian antialiasing and a 16 km frame inset. Native DSM artifacts and land use remain unqualified. The illustrated central crops are approximate 60 km contexts with grid-alignment differences up to a coarse cell; they are not a final precisely registered acceptance comparison. Signed coordinates in the image label whole source-tile bounds, not each crop's exact bounds. The one-degree frames truncate drainage. No raw connectivity, geological subclass or 30 m bare-earth accuracy is certified by this screen.

## Defects and limits to repair

| Finding | Evidence and consequence | Planned correction |
|---|---|---|
| Earth references do not reach the shaping calculation as terrain structure | `l3_plains_stage_v16.py:recipe_fields` consumes scalar LUTs from `cearoi_carve_families_v2.py`; named references alone do not seed geometry. | Add an opt-in Earth-seed input to the next Stage F version, with actual transformed drainage/divide structures and terrain residuals bound to source hashes. |
| The current grid cannot retain the requested small-scale forms | New resolution diagnosis; existing LP sampling is anisotropic and varies by geometry. | Preserve a native fine tile and feature network through the review output. Do not generate detail and then discard it by returning only the coarse raster. |
| Selected-channel depth response saturates | `dissect`: channels require `rel >= 1`, while `clip(rel**0.35,0,1)` is then one. Width still varies; this is not proof that every channel has identical final depth. | Qualify a hierarchical incision/profile model against subclass reference distributions; do not simply raise the clipping ceiling or globally multiply depth. |
| Physical widths are inconsistent | Recipe smoothing uses 24 pixels and some distance/width operations omit the physical metric. Other operations already use physical sampling. | Convert only the opt-in branch to explicit metre/kilometre parameters and metric distances; retain the off-path arithmetic. Test axis-swapped/anisotropic grids. |
| Local parameter edits can change remote routing | The rejected pilot changed 2,580,683 cells outside its parameter district and shifted adjacent deep courses by approximately ±900 m. Exact operation attribution remains unresolved. | Keep old full-sheet operations out of the fine pilot path; establish exact immutable interfaces and full-domain route checks. Instrument the inherited affected operations before any future full replay. |
| Reference enforcement remains partly declarative | v6 checks metadata/booleans and bound evidence but does not calculate all asserted metrics, parse the semantic inventory or produce the after-comparison receipt. | Extend the existing comparison/completion line to compute evidence, validate inventories and publish a real bounded post-comparison before COMPLETE. Test active runner entry paths, not just helper mocks. |
| Reuse of accepted historical outputs needs a valid route | Old COMPLETE records lack new Earth-reference fields and must not be rewritten. | Publish an explicit requalification sidecar binding the old COMPLETE, saved arrays, current reference bank and new readback. Missing qualification remains a hold. |

The accepted seam repair and source-route protection remain useful. They are not a substitute for the morphology repair and are not being discarded. No shoulder-ranking repair or new summit target is proposed.

## Reuse check and scientific basis

Searched the code catalogue, production scripts and current world-model records for exemplar synthesis, DEM seeds, patch-based methods and reference hooks; inspected the current F kernels, F5 metrics, DEM anchors, completion v6 and runner v43. Historical source-binding/P5 records confirm previous reference comparisons, not an already implemented Earth-seed shaping path. No competing implementation was found in this search; this is not a claim that every archived file was exhaustively audited.

| Existing asset | Reuse and extension |
|---|---|
| `c1_etopo_windows_v2.py` | Existing fine-GIS acquisition line (legacy filename; no ETOPO obligation). Add bounded multi-provider image/metadata acquisition and resumable candidate manifests as its next version; retain raw failed/partial acquisitions. No replacement downloader. |
| `c1_dem_anchors_v1.py`, `cearoi_f5_metrics_v1.py`, installed renderers | Extend these for actual TIFF/ZIP geometry, subclass classification evidence, multiscale network/shape statistics and precise comparison framing. Their inherited fixed-product assumptions, fixed pixel ridge smoothing and conditioned-network screens cannot be mistaken for complete high-resolution/raw-hydrology qualification. |
| `cearoi_carve_families_v2.py`, `l3_plains_stage_v16.py`, installed erosion/seed/source-support modules | Versioned opt-in seed adaptation and fine-grid shaping; parameters carry sheet/region identities. Reuse existing routing, erosion, deterministic seeds and effective source protections where applicable. Preserve parent arithmetic off-path. |
| Runner v43, completion v6, tracker v4 and owner v3 | Extend the same line for real pre/post comparison execution, bounded evidence assets, requalification sidecars and coherent restart. No second runner or terrain framework. |

The [Zhou et al. terrain-synthesis paper](https://www.howardzzh.com/research/terrain/doc/terrain_TVCG2007_lowres.pdf), introduction and method outline, supports feature-aware matching of DEM structure to authored ridges/valleys rather than treating terrain as undirected noise. It explicitly does not establish geological accuracy; its patch-copying method is **not** adopted wholesale. Cëaroi's no-exact-copy, process and hydrology requirements need additional qualification. The [USGS Iwahashi–Pike summary](https://www.usgs.gov/publications/automated-classifications-topography-dems-unsupervised-nested-means-algorithm-and-a) supports using slope, convexity and texture together for landform classification, while warning that unsupervised classes need empirical interpretation. Neither source supplies universal acceptance thresholds.

[Génevaux et al. hydrology-based terrain](https://cs.purdue.edu/homes/bbenes/papers/Genevaux13ToG.pdf) was located, but full-text retrieval timed out. Its search abstract is a research lead, not a verified physical model. Read the paper or another primary treatment before adopting any specific equation. [Kansas drainage history](https://www.kgs.ku.edu/Publications/Bulletins/99/07_drain.html) and [Kansas loess geology](https://www.kgs.ku.edu/Publications/Bulletins/GB5/Welch/) show why regional structure and sediment history matter even within “plains”; do not infer a single Kansas recipe. [Copernicus documentation](https://copernicus-dem-30m.s3.amazonaws.com/readme.html) governs source registration, latitude-dependent spacing and DSM limitations.

## Bounded implementation sequence

**31 October execution GO:** the author says “Let's start the repair plan.” Proceed within the prepared 3,600-second / 200-path / 8-GiB additional allocation (starting conservative charge 10,900 s / 2,900 s follow-on / 995 paths); cumulative comparison images 18, six already charged. No repeated approval request for this work. The first implementation increment extends the existing anchor/metric/completion/runner lines, with real-byte regression fixtures and saved Earth/Cëaroi comparison readback. Allocate at most 600 seconds / 80 path events / 1 GiB / two comparison sheets to this increment, including failures, owner records and caches. A full 250 m terrain launch remains dependent on qualified subclass banks and complete-domain source/hydrology evidence; do not weaken those gates to make the startup pass. The prior >15-file preflight is approved by this start instruction. If the premise fails, the bounded diagnostic/code work is retained; no terrain recompute is invalidated.

The first readback exposed a concrete footprint error: the old plain inset's centre is held class-10 rift floor. Its two diagnostic sheets are retained but cannot judge class-12 plains. The next repair increment, within the same approved 200-path / 3,600-second / 18-image cycle, allocates 180 seconds / 40 path events / two further sheets to binding saved class/protection masks and verifying an actual editable plain core. It also marks sub-cell drainage thresholds and sub-grid curvature as unresolved. Prior costs and images remain charged. This is a diagnosed comparator correction, not a second terrain candidate or a changed author resource cap.

After the author's fine-GIS source revision, use the prepared acquisition allowance for two bounded USGS 3DEP bare-earth service exports at the already retained Kansas discovery locations, plus local catalogue/service metadata. This adds an independent elevation lineage to the retained Copernicus discovery material; it does not qualify any subclass bank. Maximum 180 seconds / 20 further path events / 512 MiB downloaded, no new comparison images. Preserve raw GeoTIFF bytes, source catalogue and service responses; verify actual floating-point elevations and georeferencing. Report export spacing separately from native source accuracy. The historical acquisition filename is extended as v3; its default ETOPO CLI is disabled. All costs remain inside the approved cycle; no change to its author-set caps.

### 0. Repair admission and comparison lifecycle before scientific compute

The audit confirms that v43 can spend producer compute before discovering that no post-comparison producer exists. v44 now holds before compute; this is a mitigation, not a completed workflow. Extend the same completion/comparator/tracker line to execute a real comparison on saved outputs, retain PENDING_COMPARISON on interruption, and write COMPLETE only after independent evidence succeeds. Qualify actual CLI paths and restart, not just mocked receipt dictionaries. Add a shaping-profile registry and tracker admission to address legacy/direct bypass. Historical files remain frozen.

Validate reference bytes, image/raster headers, physical geometry, valid masks, vertical datum and scientific metadata. Parse reuse/overlap ledgers and calculate morphology/copy evidence. Reconcile all affected classes against the actual footprint; a user-supplied list of booleans cannot establish compliance. Real code/data qualification precedes the candidate run.

### 1. Freeze one complete pilot domain and its actual subclasses

Select one connected inland drainage unit in the already diagnosed eligible plain, with its complete receiving path and sufficient exterior source/operation support. Maximum fine-grid domain, including halo and receiving support: **3 million cells at 250 m**. Use the accepted coarse field as regional constraints, not as the source of synthetic high-frequency texture. Keep accepted mountain/lone-225 terrain, prescribed water/banks, primary channels, coast and outlet outside the mutable domain or explicitly immutable within it.

Determine the actual affected subclasses before fixing the bank and image allocation. Use separate form/subclass, geological setting and process-history fields; dendritic drainage is a property, not an interchangeable terrain subclass. Bind district codes explicitly and permit multiple class shares where terrain is mixed. Unknown codes fail rather than falling back to a generic plain; explicitly mapped neutral class zero remains legitimate. Do not omit a class to fit the earlier four-bank estimate. If complete context cannot fit the bounded domain or resource manifest, revise the manifest before execution. The universal reference rule applies to every terrain type and family, including newly identified ones.

Inventory all boundary inlets/outlets, original coarse receivers, prescribed receiving-water IDs and protected footprints. Derive how fine cells aggregate to coarse cells and how fixed source heights/masks transfer. Classify source-mask precision and physical datum separately from the elevation approximation. No invented shoreline or lake geometry is permitted. Domain acceptance must be supported by the inventory before shaping.

### 2. Qualify distinct Earth banks and pre-comparisons

For every affected subclass acquire and inspect **6–12 suitable, geographically varied examples**, including raw high-fidelity DEM/DTM or documented DSM and scientific geographic imagery/context. Initial plains discovery covers five continents; the selected banks must retain meaningful diversity, not simply six filenames. At most 40 additional candidate DEM tiles and corresponding contextual imagery are admitted in this cycle. Candidate rejection and missing data count against the resource allowance. If this is insufficient, stop with the missing coverage identified.

Use fine-resolution GIS data from multiple independent primary-source lineages in the audit bibliography and verified national/regional repositories. Record underlying acquisition lineage so a resampled mirror does not count as a second source. No ETOPO expectation or coarse ETOPO fidelity target remains. Prefer bare-earth evidence where vegetation/buildings could dominate the signal; keep the surface-model limitation explicit elsewhere. Reject or mask built features, artifacts and inappropriate physiography, retaining the reasons. Confirm coordinates, point/area registration, datum, valid coverage and effective resolution. The current ten downloaded tiles are discovery assets, not pre-approved matches.

Each bank records geological setting, climate/water, material/structure, process history, relevant erosion/transport/deposition, landform geometry, effective scale and source limitations. Distinguish plains from their local valleys and hillslopes without confusing nested classes with unrelated donor landscapes. Do not use identical banks for multiple subclasses. Reuse of a useful example across compatible subclasses must be declared and justified; cross-region donor repetition must be measured.

Compute existing-Cëaroi versus Earth comparisons on precisely matched support and also inspect the higher-resolution Earth structure. Measure branching/junction organization, valley-width and spacing distributions, ridge/divide continuity, slopes, curvature, local relief and multiscale bands. Keep raw drainage separate from filled/conditioned metrics. Establish subclass-specific reference envelopes and acceptable transforms from this evidence; do not choose a universal percentage or tune until one RMS number matches.

### 3. Repair the same producer line and qualify it cheaply

Add one explicit opt-in fine-review mode to the next Stage F version, consuming a frozen source/reference contract. The old path must reproduce its parent bit-for-bit. The new mode reads retained full-context inputs but operates only on the approved complete fine domain; it does not pretend an arbitrary crop reproduces old F's global means/routing.

The proposed construction is **feature-constrained Earth-seed adaptation**:

- Extract meaningful valley/divide networks and scale-separated surface residuals from qualified donors. Retain tributary hierarchy and full selected branches rather than reducing each component to one longest line.
- Fit a new network to Cëaroi's fixed primary drainage and divide constraints, using selected donor structural relationships and measured distributions. Use different compatible donors and deterministic per-feature seeds. Do not translate or rotate a whole recognizable Earth drainage basin into Cëaroi.
- Adapt local valley cross-sections, interfluves and slope structure in physical coordinates. Constrain transformations by subclass evidence; do not hide arbitrary anisotropic stretches or amplitude clamps inside a “seed” label.
- Apply only appropriate, documented process relaxation using the existing erosion/routing components. Incision, slope transport and any deposition must respect receiving levels and material/process context. Unsupported process equations or unexplained mass changes block the pilot rather than becoming aesthetic parameters.
- Preserve regional elevation/relief constraints and exact accepted terrain support. Diagnose rather than conceal any incompatibility between the required detail and inherited caps, means, floors or ownership rules.

This is a proposed mechanism requiring qualification, not a claim that the existing code already implements it. New helpers belong in the next versions of existing producer/metric modules. No copied paper implementation, new framework, GPU service or package installation is inferred.

Repair completion integration at the same time: real comparison invocation before COMPLETE, actual inventory/usage-ledger validation, declared scientific-image metadata, exact input/output binding, immutable sidecar requalification and missing-evidence failure paths. ZIP-retained references need explicit member identities and whole-archive hashes, bounded reads and per-call hash caching; pointing all examples at one ZIP's hash is not distinct DEM evidence.

### 4. Run one fine review candidate and verify the saved output

First measure the exact fine-domain plan and a cheap kernel benchmark. Refuse execution if its extrapolated workload cannot fit the fixed owner cap. Run one candidate, with **at most one diagnosed correction/retry of the same concept**. No parameter search, second carving concept or full Stage D growth.

The output is retained **250 m terrain data**, its feature/network data and source-interface record. The first tile qualifies the eventual fine map product; it is not a disposable rendering overlay. Existing coarse arrays remain exact historical evidence and regional constraints. Verify fine outlets and every boundary inlet through the tile to the same prescribed receiving system; an unchanged coarse raster does not prove fine drainage. Verify absence of new artificial closure or seam blockage and preserve the accepted outlet. Independent readback must recompute from saved arrays, not trust producer booleans.

Compare the actual fine result with every bank reference at matched resolution and physical support. Inspect topology, profiles, multiscale structure, copy/repetition scores and affected neighboring terrain. Evaluate downsampled output too, explicitly recording which detail is lost. Retain the fine product and network for later GIS/viewer integration; never present an enlarged coarse array as a successful detailed result.

Show separate, uncrowded model/reference review views with complete drainage context, locator, scale, exact bounds and one question per author plate. Internal comparison sheets must also be readable and their coverage counted. They all count against the comparison-image allowance below. No visual acceptance is inferred from passing numerical/source checks.

### 5. Stop at the review gate before broader downstream replay

If the candidate passes independent source, morphology and hydrology checks, deliver the four large author review views with the evidence sheets available. Obtain visual disposition before propagating the method. If it fails, retain the result and diagnose within the single retry allowance; do not advance the old smooth baseline instead.

Design and qualify native fine-data survival through downstream interiors, integrity, assembly, GIS and viewer export **before adopting the pilot mechanism**. Final fine resolution is 250 m, already decided by the author; it must not revert to a 2 km final array with detailed display overlays. Also resolve the earlier full-sheet ±900 m course-shift operation before replaying it. Larger rollout uses measured tile costs, a concrete output/checkpoint manifest and qualified additional subclass banks. Increased compute/storage is approved in direction; this does not imply unbounded resources or waive scientific/visual gates.

## Acceptance and stop conditions

- All shaped subclasses covered by their own qualified 6–12-example banks, complete source/imagery metadata and pre/post evidence. No placeholder booleans, unknown fallback or use of a search snippet as scientific qualification.
- Off path exactly matches the parent. New behavior stays in the installed chain and remains parameterized for a second sheet. An additional small non-LP input checks generality without rebuilding another sheet.
- Full pilot domain/support demonstrated before execution; every intended branch and source feature counted in analysis/rendering. Cropped networks, incomplete basin exits or missing source ownership are holds.
- Exact accepted carving/outlet/source preservation under their current contracts. All fine boundary inlets reach their original receiving systems; no new fitting/seam-created blockage. Natural basins remain classified rather than indiscriminately filled.
- Realistic subclass-specific organization, variation and transitions at the retained output scale; no acceptance on one relief statistic, pixel noise, Earth copying or repeated donor patterns.
- No unexplained remote changes, unbound artifact, unknown failure or cap overrun. All attempts retained and counted. Restart only from frozen command/input/environment and verified stopped-owner state; no relabelling or clock reset.

## Cost, file budget and approval boundary

Conservative charge after this preparation: **10,800 s cumulative; 2,800 s of the separate 7,200 s follow-on allowance; 975 path events; below 16 GiB; six comparison images**. This includes the 5.370 s diagnosis, code/source inspection reserve and all earlier attempts. No active owner exists.

Measured bases: ten DEM tiles cost 131.208 s and about 414 MB; ten resolution screens cost 5.370 s; previous full F baseline plus E cost 699.747 s, and the rejected F pilot 591.596 s. The proposed fine seed adaptation is new and has **no measured execution time yet**. Its small-domain benchmark and hard cap are necessary; full-sheet timings are context, not a promise that it will finish.

| Work allocation | Maximum additional owned seconds |
|---|---:|
| Reference/image acquisition, qualification and pre-comparisons | 1,200 |
| Implementation/null/metric/source/restart qualification | 600 |
| One bounded fine candidate | 600 |
| One diagnosed retry of the same candidate, if necessary | 600 |
| Independent saved readback, comparisons and delivery | 600 |
| **Total** | **3,600** |

The hard maximum would bring cumulative compute to 14,400/18,000 s and follow-on work to 6,400/7,200 s. Coding, reading and author review wall time are unmeasured and separate from owned compute. No completion date is promised from these caps.

Proposed **200 additional path events**, including temporary writes and failures: producer/patcher changes 24; reference archives/manifests and bank evidence 28; tests/receipts 24; owner/start/result/lock/log events 48; candidate/retry arrays, provenance and completion/sidecars 36; comparison images 12; ledger updates and reserve 28. Total cumulative maximum 1,175/1,200. The concrete per-stage output manifest must be counted before launch; a need for additional paths is a stop, not a hidden extension. At most 8 GiB additional active output keeps the cumulative output below 24/40 GiB. Memory, CPU and free-floor limits remain **32 GiB, four CPUs and 64 GiB**.

**Comparison-image cap 7 → 18 cumulative: APPROVED by the author on 31 October.** Six are already charged. Twelve remain. The old four-pre/four-post/four-author-view split is provisional: size it to actual subclass coverage and readable views. Each bank must visibly cover its 6–12 examples; individual source imagery remains source data, but every generated comparison sheet or layout attempt counts. Do not crowd sheets to conceal insufficient allocation.

**Compute/storage increase and actual 250 m maps: APPROVED by the author on 31 October.** The old 3,600-second / 200-path / 8-GiB additional pilot table above is a retained planning estimate, not a measured full-resolution cost or a request to reapprove the resolution. Actual LP geometry yields approximately **3.675 billion area-equivalent 250 m cells, 59.24 times the existing frame's cell count, and 13.69 GiB for one float32 field**. This covers the full sheet frame, not land only; projected tile allocation, halos, working arrays, checkpoints and references add costs. The audit's approximate 4 GB whole-LP figure is not a launch estimate. Use chunked physical grids and bounded workers under the unchanged 32-GiB/four-CPU/64-GiB-free safeguards. Record enlarged numerical compute/storage envelopes from measured complete-tile costs before broad execution; no flat 64× runtime assumption.

**Next action:** complete the real workflow/semantic checks, domain inventory and benchmark, then finalize the bounded execution manifest. No further question is pending about 250 m data resolution, the image increase or permission to plan increased compute/storage. Existing path limits and source/morphology gates remain. The small audit incorporation itself is separately bounded and verified in `LP_EARTH_AUDIT_RESPONSE_2026-10-31.md`.

Wall-clock spent: plan continuation on 31 October; exact start not captured, host timestamps not used for local scheduling.
Compute and disk consumed: 5.370 s owned diagnosis and 523,790 bytes output; conservative cumulative charge 10,800 s and below 16 GiB.
Files added: scratch analysis, owner start/result/log, diagnostic JSON/image and this plan, plus transient owner lock; conservative cumulative 975 path events. Six comparison images charged.
Product value: real Earth measurements separate structural failure from resolution loss and define a bounded route to a visibly detailed, source-preserving terrain prototype.


## Execution continuation

**31 October — repair plan STARTED on author GO; fine-GIS direction applied.** Author: “Let's start the repair plan.” Actual comparison/retained-readback workflow is now runner v46 / completion v8 / anchors v3 / F5 metrics v3; 13 corrected checks pass. The old inset centre was protected class-10 rift floor; saved-mask checks now reject it and bind an editable class-12 plain core. Fine-GIS acquisition v3 disables its ETOPO default and has acquired two USGS 3DEP bare-earth exports, independently read back, alongside retained Copernicus discovery data. Full record and continuation: `ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md`. No new terrain; complete catchment, qualified per-subclass multi-source banks/imagery, actual seed consumption and terrain completion integration remain open. All owners stopped. Charge 11,200 s total / 3,200 s follow-on / 1,140 paths / below 16 GiB / 10 of 18 images. The author-approved bounded repair may continue without reasking direction; count its concrete remaining manifest against 60 remaining author-cap path events (55 within the prepared allocation).

The new source exports require PixelIsArea support in the next comparator extension; its existing Point-only reader must not silently shift or accept them. See the progress record for exact remaining scientific and integration work.

## Prepared continuation after registration and full-frame context checks

**AUTHOR APPROVED:** “Approve the path-budget amendment and continue”. The following 300-event continuation manifest is authorized; cumulative cap **1,500**, prepared allocation **500**. The pending wording below is retained as the proposal that was approved. Compute, storage, memory, CPU, free-floor, image and 3-million-cell limits are unchanged. Starting charge **11,300 s total / 3,300 s follow-on / 1,195 paths / below 16 GiB / 10 images**; all earlier attempts remain counted.

**31 October, pending only the explicit path-budget amendment below.** The author applied the session primer and directed continuation. Comparator v4 / completion v9 / runner v47 now pass 20 engineering/readback checks, including real USGS Area and Copernicus Point data, analytic registration, parent Point-array null, interruption/resume and held scientific paths. The failed UTF-8/CP1252 checker startup is retained; a new escaped configuration passed. No terrain was generated or accepted. Whole-cycle raw receipts are in the fine-GIS progress record.

The full-native-frame raw routing check takes 7.690 owned seconds and 4.33 GiB peak. The source location (3403,5395) reaches the declared outlet (3870,5508) in strictly descending steps on the approved incoming Stage E surface. Its raw terminal catchment is 96,542 native cells / 385,854.87 km², does not touch the source-frame edge, and contains 96,541 class-12 cells plus one class-0 terminal. Its bounding area is 710,313.48 km² / 11,365,016 area-equivalent 250 m cells, before halo and receiving support. This is **not** a qualified 3-million-cell pilot. Raw descent does not settle flats, conditioning, semantic receiving identity or a natural landform classification.

Keep the approved 3-million-fine-cell ceiling. Use the existing routing/order kernels to identify one smaller complete tributary unit in the editable plain, retain its downstream route to the declared receiving system as explicit fixed context, and qualify every required source/operation support boundary. If the operation requires the larger connected unit or its fine support cannot fit, stop with a measured alternative before shaping. Do not clip the big catchment to pass the gate, infer that a raw catchment is a single geomorphological subclass, or silently raise the domain cap. The intended subclass bank is selected only after complete footprint/classification qualification.

**Current conservative charge: 11,300 s total / 3,300 s follow-on / 1,195 path events / below 16 GiB active output / 10 of 18 images.** The prior 200-event repair allocation is exhausted (including its reserved documentation and failure events); five remain under the 1,200 author cap. All owners are stopped. Actual new owned time is 73.917 s including the startup failure; no cache files were added, no images generated, and no terrain arrays changed. Retained evidence from this continuation is about 2.5 MiB. Readbacks/coding are included in the conservative 100-second charge. The separate requested primer is charged in the documentation reserve.

### Requested amendment

Raise the **cumulative path-event cap from 1,200 to 1,500** and the **prepared repair allocation from 200 to 500 events**. All earlier attempts remain charged. This authorizes at most 300 additional events for the same repair, yielding 1,495 charged plus five author-cap reserve. It does not authorize another framework, full-basin terrain run, changed terrain direction, package installation, agent fan-out or final release.

| Continuation output class | Maximum additional path events |
|---|---:|
| Complete tributary/source/receiving-context inventories and frozen domain contract | 16 |
| Reference archives, acquisition/source metadata, scientific imagery and subclass-bank records | 64 |
| Existing producer/patcher changes, comparison/admission contracts and qualification fixtures/receipts | 72 |
| Bounded owner start/result temporary/final records, locks, logs and retained failed attempts | 60 |
| One candidate and its one diagnosed retry: fine terrain/network arrays, recovery and readback records | 34 |
| Remaining comparison layouts, including failed layout attempts | 8 |
| Existing ledgers, handoffs, cache/temporary-path contingency and reserve | 46 |
| **Total** | **300** |

This is a ceiling manifest, not a promise to satisfy unknown subclass coverage with fewer references. Reconcile the exact paths before each increment; if any category is insufficient, use explicitly recorded reserve inside the total or stop before exceeding it. Keep the previous candidate/retry limit, 40 additional reference-candidate limit, 6–12 examples per affected subclass, 18 cumulative images and all scientific/visual gates. No fabricated bank records or incomplete views to fit the budget.

Use **at most 3,000 further owned seconds** inside the existing 18,000 total / 7,200 follow-on caps and remaining prepared 3,600-second allocation: 1,000 acquisition/qualification, 600 implementation/context/comparison tests, 500 one candidate, 500 its one diagnosed retry, 400 independent readback/delivery. The proposed maximum produces 14,300 total / 6,300 follow-on seconds; time not used by one category is not automatic permission for a new variant. Use at most 8 GiB additional output inside the existing 40-GiB cap; retain 32 GiB memory, four CPUs and 64 GiB free floor. Existing GIS acquisition measured 34.459 seconds for two exports; no runtime for the new fine shaping is yet qualified. A measured complete-domain benchmark must justify the candidate launch. If bank/source/context gates remain red, spend no candidate compute.

Operating Law §8 explicitly requires approval for “changing an author-set resource limit in either direction”; §3-G4 requires approval for this additional file volume. The direction, 250 m data, GIS-source revision and repair continuation are already approved and are not being asked again. This amendment invalidates no completed terrain or accepted carving/outlet. Independent bank coverage and scientific implementation remain prerequisites; author visual acceptance remains a later gate.
**31 October — approved amendment executed; source qualification in progress.** The author approved the cumulative 1,500-path / 500-repair-event amendment. Complete tributary v3 holds 1,978 native cells / 7,714.518 km² and a 667,628-cell 250 m comparison allocation; raw graph completeness and source-support checks pass, but fine solver/interface qualification remains open. Sixteen geographic DEM/imagery candidates are inspected; none constitutes a qualified subclass bank. Source-locked USGS Kansas independently confirms fine branching and its loss at 250 m. The chat asks whether to permit finer retained terrain within existing caps while keeping 250 m regional; **that resolution interpretation is pending**, no answer assumed. Reference qualification and source analysis may continue independently. No Cëaroi terrain/candidate attempt launched, no final release. All twelve owners stopped, first imagery failure preserved. Charge: **11,500 s total / 3,500 s follow-on / 1,400 paths / below 17 GiB / 16 of 18 images**; 95 prepared continuation events remain plus five author-cap reserve. Full results, hashes, limitations and exact next actions: `ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md`. Older pending-amendment text is retained history, not the current boundary.

### Measured 75 m pilot-domain amendment — prepared, awaiting author

The author approved “drop floor to 75m”; the 3-million-cell cap was established for the earlier 250 m pilot and is not a final-world or scientific limit. Read-only inventory v4 completed in 12.313036 owned seconds with 6.623 GiB peak. Its largest complete district-6 unit within the cap is 76 native cells / 295.696638 km², cut (3435,5433); a 1,797 × 1,625 fine rectangle is 2,920,125 cells. All basin cells are editable class12/district6 dryland and single-cut graph equality passes. The native footprint spans 42 × 48 cells despite containing only 76, an elongated small drainage unit. This selection is retained evidence, not an adequate representative landscape automatically certified by fitting the cap.

**Recommend raising only the pilot fine-cell cap from 3,000,000 to 8,000,000**, keeping the previously selected complete v3 catchment of 1,978 native cells / 7,714.518343 km². Exact 75 m rectangular sizing from its saved physical bounds and provisional collar is **3,205 × 2,312 = 7,409,960 cells**. Each float32 field is 28.266754 MiB, each float64 field 56.533508 MiB, each boolean mask 7.066689 MiB. These are exact array footprints, not total producer memory or runtime predictions. Existing full-frame routing measured 6.62 GiB; fine shaping's live-array count and throughput still require plan-only/complete-domain measurement before any candidate launch.

Keep the author-approved 18,000 s cumulative / 7,200 s follow-on / 3,000 additional-owned-second continuation ceilings, 32 GiB, four CPUs, 64 GiB free floor, 40 GiB cumulative / 8 GiB continuation output, 1,500 paths, 18 images, one candidate plus one diagnosed retry and no full rollout. No new terrain variant, Stage D growth or final acceptance. Preserve accepted carving/outlet. This amendment discards no acquired data or completed terrain. V4's twelve-second inventory remains evidence; its small unit is not silently substituted as proof for the larger landscape.

Alternatives: approve 8 million cells and qualify the complete larger 75 m pilot (recommended); retain 3 million and restrict any test claim to the small elongated tributary, with representative morphology still unresolved. If the physical solver requires more support than the saved comparison collar, remeasure before launch; 8 million is not permission to trim required support. Complete subclass banks, immutable fine-grid interfaces and actual source-conditioned shaping remain prerequisite gates. No candidate may launch merely because this resource amendment is approved.

Operating Law §8 requires approval for “changing an author-set resource limit in either direction”. Only the fine-cell cap is requested; 75 m resolution and all prior work approvals persist. Current conservative charge after read-only inventory and documentation: **11,550 s total / 3,550 s follow-on / 1,420 path events / below 17 GiB / 16 images**. There are 75 prepared continuation events plus five author-cap reserve; verify a concrete remaining manifest before each increment. All thirteen owners stopped. Measured continuation receipts total **196.0755992 owned seconds**, including failed imagery, and **373,270,367 logical output bytes**. No terrain attempt consumed.
