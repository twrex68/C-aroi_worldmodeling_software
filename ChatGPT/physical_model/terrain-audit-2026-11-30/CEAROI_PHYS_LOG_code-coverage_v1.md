# Terrain source identity and semantic coverage

Date: 30 November 2026. Phase A support. This ledger extends the [terrain code evidence](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/.claude/worktrees/obligations-registry/ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_PHYS_LOG_terrain-code-evidence_v1.md>). It distinguishes a complete source roster from semantic review and from an executed, accepted terrain build. It does not declare the all-code audit complete or propose an architecture.

## Identity coverage, exact scope

The completed project traversal is identified by `F:/LP-terrain/ChatGPT/world_model/evidence/au120/INVENTORY_CURRENT.json`. Its consolidated catalog contains 42,735 code paths and 12,496 unique source byte identities. The catalog's recorded traversal errors and exclusions remain applicable; duplication removal is not permission to erase those gaps.

The source-only `au121/code_r1` worker read every directly retained file in the twelve requested historical families, plus every top-level Python module in the active checkout's `ChatGPT/world_model`. It did not import those modules. Its result is 465 files with 465 distinct whole-file SHA-256 identities, 1,200 distinct normalized top-level function/class bodies and 2,010 exact-byte aliases in the wider catalog. A filename terrain hint identifies 1,391 distinct identities in the catalog, but that hint is a search aid, not a complete semantic terrain filter.

| Historical family | Files actually indexed | Version bounds and roster qualification |
|---|---:|---|
| `l3_plains_stage` | 153 | v1-v153 |
| `l3_mountain_lem` | 63 | v1-v64; v42 absent from this direct source roster |
| `l3_uplift_field` | 35 | v1-v35 |
| `l3_source_support` | 27 | v1-v27 |
| `l3_drainage_integrity` | 17 | v1-v17 |
| `l3_seam_grade` | 15 | v1-v15 |
| `l3_mountain_interiors` | 13 | v2-v14; v1 absent from this direct roster |
| `l3_glacial` | 11 | v1-v12; v6 absent from this direct roster |
| `cearoi_erosion` | 8 | v1-v8 |
| `c1_bathymetry_stageb` | 7 | v1-v7 |
| `l3_rift_authored` | 6 | v1-v6 |
| `l3_rift_organic` | 6 | v1-v6 |
| Current top-level world-model modules | 104 | Includes infrastructure as well as scientific code; not all are terrain generators |

The absent version numbers mean absent direct files in this roster, not proven lost history. Patchers, scratch copies, source snapshots and retained worker copies require catalog reconciliation. The 2,010 exact aliases can share a source-reading finding only for the exact matching byte hash. Different constants or import bindings mean a different file even when many functions match.

## Machine-readable evidence

All paths in this list are beneath `F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r1/out/`:

- `CEAROI_PHYS_LOG_code-version-coverage_v1.jsonl`: one row per selected file, exact hash, path, version, imports, literal data/version references, function spans and hashes, predecessor identity and changed/removed function names.
- `CEAROI_PHYS_LOG_code-version-deltas_v1.txt`: normalized adjacent-version differences for every retained historical transition. These expose executable statements without treating changing header prose as scientific progress.
- `CEAROI_PHYS_LOG_code-function-bodies_v1.jsonl`: each unique normalized top-level function/class body, its source location and hash. This is reading material, not automatic semantic certification.
- `CEAROI_PHYS_LOG_code-source-aliases_v1.csv`: all 42,735 catalog code paths, exact identity, whether they match a selected source, and an explicit pending/alias status.
- `CEAROI_PHYS_LOG_code-coverage-summary_v1.json`: counts and the assertion that no world cells were read or terrain generated.

The [reader source](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/.claude/worktrees/obligations-registry/ChatGPT/physical_model/terrain-audit-2026-11-30/CEAROI_PHYS_LOG_code-coverage-reader_v1.py>) uses source bytes, AST structure, literal strings and text differences only. It strips docstrings for normalized comparison. AST equality is narrower than an execution proof: imports, globals, installed libraries, profiles and inputs still determine behavior. Class and top-level function coverage does not imply every nested branch was reviewed.

The per-source review map is `CEAROI_PHYS_LOG_code-coverage-map_v1.csv`, colocated with this ledger. Its statuses retain the distinction between delta reading, prior scoped body evidence, partial review and pending semantics. Every source begins with execution **unproven by this map**. A matching receipt must bind exact producer, selected flags, input identities and output before runtime or acceptance can be attributed to it.

## Additional operation evidence from version deltas

### Erosion kernels v1-v8

Direct v1 body reading establishes three bounded primitives: epsilon filling, protected deposition bookkeeping and a downhill-consistent droplet speed update. These are repairs/tests around an earlier fluvial implementation, not a complete terrain generator. The v2 delta replaces those primitives with compiled flood ordering, accumulated area, implicit incision, sediment dispatch and nonlinear diffusion; it also retains optional Gaussian denudation as a separate height filter. v3 separates filled routing from actual bed, distinguishes trapped/exported sediment, introduces donor-clearance deposition limits, native row areas and diffusion substep estimation. v4 adds affine metric vectors, spatial coefficients and raw-bed connection checks; the prior scoped code evidence supplies the inspected numerical bodies.

v5 imports the v4 primitives and adds uplift, ceiling, stop callback and scalar channel threshold. A removed local function in this version can therefore mean import reuse, not removal of the mechanism. v6 permits a per-cell threshold. v7 adds triangular-facet dual-receiver accumulation, weighted implicit incision and sediment splitting while retaining an explicit D8 delegation path. v8's new runoff option is guarded to D-infinity and zero geometric threshold: it accumulates runoff-weighted equivalent area for incision/transport while retaining true area for volume. Its own report calls the physical calibration diagnostic. Source logic does not establish that every option was successfully exercised.

### Stage-B bathymetry v1-v7

The v2-v7 added/replaced statements were read, with the v7 broad-construction body covered by the prior note. v2 adds basin variation, bounded hotspot shallowing, minimum wet-depth clamping and an external Minith face contract. v3 introduces enclosure-driven shelf widening and depth blending, Libera pockets, outboard trench selection and constructed polar partitions. v4 changes enclosure distances, chooses equal-area meridional walls and iterates an abyssal mean-depth shift. v5 replaces full enclosure blending with a depth cap. v6 uses a compact trench influence profile, changes named depth targets and adds an analytical far-field probe. v7 makes several noise fields periodic in longitude.

These are concrete numerical/data-contract changes. They do not add a crustal-age model or detailed marine geomorphology. In v6 the reported maximum change outside influence is initialized as 0 and the explicit probe checks a small synthetic distance vector; that is not a newly measured whole-field validation. The source's stated missing ridge/transform geometry remains debt. The associated outputs are not certified current-data products by code presence.

### Drainage integrity v1-v17

The deltas show a progression from path cuts to bounded hybrid flood/cut/fill, mountain-specific cut allowances, polar/native metric support, source minimum and fixed-water preservation, a selected two-context postfit repair mode, native pass/route custody, receiving-evidence checks, blockwise raw D8/D-infinity transfer and adaptive grade logic. v15-v17 adjust grade search and triggering rather than introducing physical erosion. The prior code note identifies the inherited any-overlap sanction rule and top-forty residual list; those must not be relabelled a full residual or sanctioned-component proof.

The v1 baseline and all v2-v17 operative transitions, including the complete v11 profile helper and caller, have now been read. The selected repair mode explicitly labels geometric removal outside timed physical sediment export, which is evidence against silently treating every cut as erosion.

### Glacial v1-v12

The v2-v12 numerical deltas were inspected alongside the prior v12 body evidence. v2 adds separate fjord width/depth controls and measures newly created rather than inherited basin depth. v3 changes native geometry; v4 changes district loading. v5 adds per-glacier seeded ice-limit bands, valley-following selection, limited main-trough lists and downstream-open cirque constructions. v7 adds authored feature profiles, receiving/design floors, monotonic deepening limits and pointwise minimum combination with the native cut. v8 distinguishes receiving datum from local-upland depth. v9 adds station-specific depths, mouth-domain admission and an authored-floor zone. v10 fixes repeated-kind feature keys so multiple features cannot silently reuse one centerline. v11-v12 preserve native/source constraints and lower bounds.

The version line remains a reduced geometric glacier-landform construction, not an ice-flow or basal-thermal simulation. The feature-key repair is materially different from a fidelity improvement. Successful batched execution and author acceptance need their own exact receipts.

### Authored and organic rifts, both v1-v6

The v2-v6 added/replaced statements were inspected with the prior v6 bodies. The authored branch changes radial remapping limits, protected mountain classes, mirrored replacement of vacated strips, nearest-land sliver repair and a final smoothing blend. The organic branch changes angular wavelengths/spectral weighting, area-preserving offset search, floor-hole treatment, mountain-room constraints, retreat and northwest detail emphasis. Both update height and partition/canyon controls. Their common height output basename does not prove they are interchangeable or that either is the author's selected geometry. These are authored/geometric editing approaches, not simulated tectonic rifting.

### Mountain interiors v2-v14

The original v2 bodies and every v3-v14 operative transition have been read. The detailed baseline and transition findings are below. Interior height construction, lake adjustment, outlet geometry, patterned fill texture and protection custody remain distinct from physical erosion and terrain acceptance.

## Execution, acceptance and unresolved coverage

This source-only job ran successfully and reports no world data decoded. It does not rerun any historical producer, software test or morphology measurement. Existing bounded receipts and F3's exact replay are indexed in the prior evidence note; their results are retained at that scope. Most historical versions still lack an identity-bound execution attribution in this map. A changed filename, output string or successful AST parse is never marked as an executed terrain build.

The initial 465-file direct roster did not cover all hinted source identities. Subsequent explicitly scoped body and transition readings below close the finite 1,391 hinted identity set; non-hinted code, imported dependency semantics, traversal errors and exact run/caller bindings retain their separate debt. Only 390 initial selected hashes occurred in the hint set, so subtracting 465 from 1,391 would have been incorrect. The root inventory's 166 traversal errors remain independent debt. No per-source pending status may be replaced with complete solely because it was parsed or hashed.

## Continued operation reading and archive reconciliation

The following sections record operation reading, not historical execution or acceptance.

### Source support v1-v27 and uplift v1-v35

The original source-support v1 bodies and every later numerical/custody transition have now been read. The original interface shifts absolute feature targets with a registered regional datum while retaining relative depths and process parameters. v2-v6 add separately approved physical lake beds, water identity migration, hash-bound native tile reading and land/bank ownership. v7-v13 assemble complete source fields or explicitly limited review windows, verify disjoint coverage and readback, retain failed attempts, and correct safe dtype/default handling. v14 completes a measured missing stamp-base rise using nearest donor support and a Gaussian field, applying equal increments to start, ceiling and lone target under ownership/cap guards. This is an imported height correction, not newly simulated deposition.

v15-v16 enforce exact native water/land custody and preserve incoming D8 routes plus their neighbor dependency. v17 prepares fine support by bilinear height sampling with footprint-wide class/district/protection checks; its role explicitly excludes fine terrain. v18-v23 construct and verify unchanged terminal-transfer domains, complete eligible upstream features and retained connected components. v24-v27 calculate spherical overlap ownership, anchored fine frames and complete lateral contexts around supplied D8 courses. Their topology and source-containment guards do not establish natural valley morphology.

Uplift v1 begins with authored feature domes, component normalization and family-dependent relative uplift/K fields. v2 replaces block-only mountain typing with ruled range owners/fronts and directional coefficient variation. v3-v8 add fjord masks, polar summit taper, enclosed-hole/margin extension, and noise-modulated margin starts. v9-v17 construct fjord/lone-cluster/island uplands, authored island exclusions, pass cols, procedurally placed canyon plateaus, region bindings, higher neighboring lones and recipe overrides. The canyon course and plateau outline are geometric constructions; their subsequent erosion call does not turn the initialization itself into tectonic process history.

v18-v22 implement inventory-bound island plateau cores, random but reproducible core/height selection, region-first ownership, a stratified low-detail island share and explicit pinning. v23 smooths support masks and warps/blends family lookup fields under protected masks. v24 first compresses stamp-base rise against the old ceiling; v25 instead raises start and ceiling together up to the planetary cap. v26 carries source-support fields. v27-v35 introduce exact verified-source import, immutable retry retention, single/multiple/crop review boundaries and hash-bound missing-bed completion. Import-only branches reject producer flags they would otherwise ignore. These transitions materially change custody and initialization, not only display.

### Mountain LEM v1-v64

The v1 numerical baseline and all available direct-folder v2-v64 operation transitions are now read. v1 calls the erosion engine from a low start, stops on a crest statistic, then rescales components to authored envelopes and clamps ceilings; lones are separately fitted. v2-v5 change the tracking mask, initiation/diffusion fields and permitted rescale range. v6 introduces component/bucket tiles, buffered immutable context, anisotropy resampling and checkpoint reuse. Its historical `meta.get('sig', sig)` test accepts a missing signature; its signature binds selected parameters/path, not every transitive input. v10-v11 add chunk restart and process-pool orchestration. Those historical rules must not be attributed to the present runner without an exact call record.

v12 starts raised uplands near designed heights, applies scaled erosion clocks and low ongoing uplift, carries neighboring lone/hill starts, adds family roughness, refits group means/peaks and imposes stepped canyon strata. v13 adds a geometric inner gorge, K variation and soft summit knees. v14-v18 repair lone fitting and carry hill ceiling/base increments. v19-v24 add constructed pass saddles, graph-based approach/route proof, prominence-driven lone reconstruction, explicit cone replacement, local fills and pass ramps. These operations directly explain why a source can contain genuine erosion while the final form also depends strongly on prescribed profiles, cones, frequency filtering and fill repairs.

v25-v27 bind regional pre-raise/time recipes and fit island peak limits. v28-v29 add nested fjord start relief, K variation, initiation and clock overrides. v30 provides a mean/peak fallback for low-headroom groups. v31-v32 separate broad and fine fitted relief and widen hill headroom while preserving selected local high-pass forms. v33-v34 add inverse aspect handling and non-affine geometry guards; interpolation and Gaussian resampling are explicit and require effective-resolution review. v35-v37 introduce dependency/bbox/group hashes and unchanged-group splicing. v38-v41 add D-infinity selection, oriented K bands, local strike/coherence and high-pass texture transfer with later custody/ceiling guards.

v43-v51 change local target/cluster checks, source binding, exact review scope, no-growth reporting and durable output. v52-v54 add native pit-trace sampling and incomplete-prefix diagnostics. v55-v61 guard local cone ceilings, trace stage attribution, allow explicitly counted review exceptions, reserve roughness headroom and include that option in the tile signature. v62-v63 add local lone-core targets, monotone pass-route raises and identity-scoped lone carving. v64 repairs only an explicitly counted saved fit-floor shortfall while holding native and pass controls. None of these source changes alone proves which historical output was executed or accepted.

The direct-folder v42 gap is recovered in `v3_new_world/modeling/intermediates/archive_s12_20260925/session_ce718594_20261004_06/builder_V42/l3_mountain_lem_v42.py`, SHA256 `26723190755a3b11d309a2fa354c78c32c59b8b6cee4d9f31f227398d1973f91`. Its control hook was separately read: persistent valley/divide K and initiation changes, start-height perturbation after pre-raise, and post-fit cut-only corridor reimposition relative to the saved pre-raise field. Its nominal cut-volume estimate uses scalar step squared, explicitly approximate in the source. Exact variant comparison and runtime attribution remain separate.

### Plains operation coverage

The v1 baseline and all v2-v153 operative transitions have now been read. v1 adds pre-relief, filled-surface routing, distance-profile dissection, heuristic fans, meanders/oxbows, block-mean correction, deltas and separate lake bowls. v3 constructs random trunk/tributary/branch canyon geometry and stepped cross-sections. v4 retires that stamp by default, moves ordinary canyons to Stage C/D and adds antecedent drainage carrying. v5-v16 adjust bounds, geometry, source custody, directional artifact smoothing, approved bed binding, route preservation and observational samples. v17 adds strict recipe validation and an unconditional main-path `EARTH REFERENCE HOLD`; later helper presence does not make that legacy full-sheet main runnable.

v18-v28 add non-affine reference-feature mapping, explicit datum control, sampled triangular embedding checks, source feature/receiver transport, weighted gradient joins, constrained downhill fitting and source-guided witness trees. They separate mapping, topology and numerical reconstruction, with explicit non-acceptance limits. v130-v147 construct bounded noise-plus-dissection forms and progressively constrain receiving geometry/headroom, metric distances, feasible perturbations and witness projection. v148-v153 wrap the network-first constructor and named forms, add floor-follow/level texture configurations and correct reporting of constructor lifts/breaches. The intervening v29-v129 transition findings are detailed below.

### Hint roster and parse limits

The owned code_r2 job read source bytes for 1,391 terrain-hinted unique identities and emitted `CEAROI_PHYS_LOG_hint-identity-map_v1.csv`. Its filename-role categorization is triage only: 602 possible numerical approaches, 433 other hinted identities, 232 patchers/recipes, 41 visualization/review, 40 verification/reference, 34 tests/helpers and 9 orchestration/control. Twenty-one non-Python source parse failures are retained, predominantly PowerShell scripts handed to the Python AST parser; they are not evidence the filesystem reads failed. Missing direct-folder glacial v6 and mountain v42 exist in archived snapshots. Selected Carrand/Saral variants have now been explicitly compared below; other distinct failure-time snapshots require their own recorded operation scope rather than automatic equivalence by basename.

The per-source CSV records the written operation scope, while all execution columns continue to require exact receipts. The file inventory, normalized-function ledger and role map cannot certify every source was semantically read.

### Plains v29-v129 transition closure

All v29-v129 added/replaced operative statements have now been read, closing the direct plains v1-v153 transition line. v29-v34 pin Clarabel, independently check optimality, construct routing-only flood/spill witnesses and integrate mapped source footprints rather than treating resampling as a point-height copy. v35-v48 choose and graft whole source branch groups, balance reuse, change junction/contact metrics and assemble source gradients. v49-v55 build feasible forest bounds and a retained fine-review route. These are source-transfer and constrained reconstruction methods, not sediment/tectonic evolution.

v56 adds exact, hash-bound working-set checkpoints with primal/dual certification, history and elapsed-solver accounting. v57-v59 add a null feasible case, all-rows initialization and required edge drops. v60-v68 change branch selection from reuse priority to large-group/scale passes, preserve measured source drops through downstream height bounds, cache required floors, assign reference influence and compare slope vectors rather than datum-sensitive contacts. These choices can preserve an original branch shape explicitly; they cannot be described as freely reorganizing drainage.

v69 checks all stored map-triangle singular values to bound effective source spacing. v70-v74 build rigidly rotated neighborhood contexts, protect complete comparison cores, greedily cover remaining target support, then choose distinct source windows using reuse exposure. v73 relaxes the earlier no-repeat orientation exhaustion into counted reuse. v75-v79 add 25 m and transition scopes, retained-core ownership and multiport spill forests with immutable receiving heights. v80 joins a complete reference-derived gradient field with a rectangular Poisson solve; its status explicitly remains a seed awaiting context fidelity and review.

v81-v86 translate/tilt receiving contexts, search least-excavation-cost connecting paths, construct a cut envelope and fit or integrate measured longitudinal guidance. v84 explicitly blocks the unqualified cut-only connected-bed terrain solve and allows only profile diagnostics. v87 adds a pinned AMG preconditioner. v88 measures transverse source sections. v89-v92 add held-bank inequalities, local capture corrections, bounded receiving-support release and physical minimum drops. Their mathematical feasibility guards do not establish complete bank morphology or D-infinity destinations.

v93 runs one retained D-infinity erosion step under exact source/code/context hashes; v94 instead performs zero-step saved-profile reconciliation. v95 requires bound author-reviewed receiving evidence before the named production-profile repair. v96-v100 add a direct-solver choice and memory-bounded equivalents of the rectangular and constrained gradient joins. v101 is a constant whole-field datum shift with explicit no-drainage admission. v102-v104 expose selection receipts and frequency-area reuse, require complete eligible sampling windows and reject incompatible masks.

v105-v108 substitute complete tributary source units at selected junctions, carry replacement histories and collars, and exclude known non-terrain derivative support. v109-v116 sample only fully observed cell footprints, compose connected observed contexts, replay recorded selections and sampled payloads, and optionally refuse a repeated complete source core. These paths retain source layouts deliberately; their novelty and morphological suitability require independent evidence. v117-v123 extend observed replacement composition, reserve measured receiving continuation, map adjacent course nodes and complete source observations without inventing unsupported center values or gradients.

v124-v125 solve a quantile-plus-curvature longitudinal profile objective with fixed controls, optional monotonicity and separate junction reaches, then independently check KKT residuals. v126 adds soft observed profile weights to the gradient reconstruction. v127 exposes a typed identity-checked receiving slice, retains immutable completed outputs, writes and reads back the fitted payload, and leaves the other producer main routes held. v128 changes selected bank-count contracts from 6-12 to 7-15; v129 permits observed context bounds inside the registered frame without equating that permission to measured source eligibility. These are actual source operations, not evidence of historical runtime or author acceptance. The exact source hashes, changed bodies and aliases remain in code_r1; execution remains independently unproven unless an exact existing receipt is linked.

### Original seam, interior and integrity baselines closed

The remaining original seam v1 numerical helpers and full main orchestration, interiors v2 functions/main, and drainage-integrity v1 main/kernel have now been read. This closes the direct baseline plus transition scope for all twelve direct historical families; archived/named variants remain separately tracked.

Seam v1 calibrates half-disc step thresholds and ramp grades from resampled ETOPO windows, builds typed connected units, measures oriented contacts, retains a seeded share of sharp stretches and creates nearest-contact smoothstep ramps or concave range aprons with carried median-residual texture. Water-facing stretches receive a selected land-side cutback. It runs erosion only on changed ramp cells, then clips to a prescribed ramp-relative depth and field ceiling. New-basins detection treats any overlap with a prior basin as inherited; unsuccessful input-route breaches can become capped spill fills or restored input rings. Main writes the graded drop-in and inherited Stage D report even when recorded gates are false; later versions must be checked before treating this old behavior as current. Outputs and gate summaries alone do not constitute morphology acceptance.

Interiors v2 estimates flanking crest and valley-floor percentiles on a sampled coarse grid, smooths the expanded statistic, adds a tapered floor deficit and then applies a local minimum-height clamp. The comment's claim that this cannot make a pit is not a proof of arbitrary-field drainage. Selected interior lakes rise to a surrounding-land mean minus an offset. Pass plains receive ridge-fraction base/saddle profiles plus smoothed random variance. Outlet search uses a four-neighbor minimax saddle path, imposes a linear descending thalweg and linear lateral banks under a cut cap. The operation is V-like despite a docstring calling it U/parabolic. Basin candidates come only from the integrity report's truncated `worst` list. Endorheic selection estimates balance in a square proxy window and falls back to largest candidates, so this is not full contributing-basin storage/overflow physics. v2 seeds with Python's randomized string hash; v4 changes this later.

Integrity v1 seeds sea, frame edges and sanctioned L8 terminals, uses lowest-cell stand-ins in clipped terminal-kind components, fills small pits, cuts a descending routed notch under fixed/cut limits, and widens it with nearest-notch distance and a prescribed profile. It writes float32 terrain and a top-forty residual list; a depth/fill or route result is not a physical sediment account. The full source confirms these are deliberate geometric drainage corrections with explicit unresolved capped depressions, rather than one coupled terrain-history solver.

Archived glacial v6's control merge has also been read at its operative insertion: it interpolates authored trunk/tributary widths, derives target floors from a 30 km Gaussian upland field, caps added depth by local relief, merges the control centerlines with native glaciated trunks, and carves nearest-trunk corridors. Divide features are skipped. Per-station reports are derived from the imposed arrays. This is geometric landform control, not ice dynamics; it does not supersede the separate full-network fjord requirement or prove execution.

## Expanded orchestration, variants and interfaces

The source-only code_r3 job indexed 122 additional sources and exposed executable baselines/deltas. Actual operation reading now covers all 64 `c1_s12_medium_chain` versions, all ten `s13_complete` versions, carve-windows v1-v5, carve-families v1-v3, hydro v1-v3, districts v1-v2 and the selected archived/named variants. Hashes and comparison origins are retained at `F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r3/out/CEAROI_PHYS_LOG_expanded-source-map_v1.jsonl`. This is not an execution ledger.

### Chain and completion semantics

The medium-chain v1 baseline assembles region, uplift, mountain, seam, glacial and plains stages, then repeated interior/integrity stages, spike/coast corrections, routing QA and review exports. v1-v3 skip any stage whose output path exists, which can silently accept a partial or stale directory. Their retry decisions depend on whether an output was written. These are verified historical source weaknesses, not accusations about a present owned job.

v4 introduces hash-bound completion and disables full launch. v5 moves the hold before reuse. v6 separates structural completion from scientific acceptance and binds explicit stage inputs/runtime, while v8-v19 expand branch-specific source closure across uplift, mountain, seam, glacial, plains and downstream stages. v9 requires predecessors with current verified identities. v20 binds optional approved physical-lake beds. v21-v29 add source-only native imports, bounded owned resources and identity-checked retained restart. v30-v36 add scoped Stage D review, exact source receipts, host-recovery evidence, aggregate remaining wall time, bed derivatives and carved-checkpoint subsets.

v37-v42 add a separately approved downstream review route with immutable predecessor hashes, exact stage sequence, post-stage readback and optional stop. v43 adds before/after Earth-reference evidence. v44 unconditionally holds the main shaping workflow. v45-v48 allow saved comparison only; v49-v59 add explicit fine-review, transition, physical-first-step and saved-profile repair branches while leaving full production held. v60-v61 bind candidate stages to a manifest whose `production_authorized` must remain false. v62-v64 add typed receiving slices, refinement feedback and district-carver adapter calls, explicitly reporting no full real-unit generation or scientific acceptance. A pinned declaration is therefore not an operational full LP build.

Completion v1 atomically writes output records but its old reuse check can receive empty current identity sets and its acceptance validator originally checks only recorded members. v2 demands exact input/code sets and valid acceptance gates; v3 binds all outputs and COMPLETE itself; v4-v5 bind a qualified independent gate contract and checker/report identities. v6 adds explicit process context, source bank and matched-scale comparisons. v7-v9 introduce saved comparison execution/readback with shaping held. v10 parses actual affected-family masks, numeric member hashes and reference usage geography. These are useful custody safeguards. Their source-bank count and review requirements are historical policy, not new canon or justification to override the author's later revised qualification plan.

### Earlier district carving

Carve-families v1-v3 maps coarse district classes to fixed depth/prerelief/fabric/ridge/width/flat-floor recipes and climate hints; v2 increases selected quiet-ground amplitudes and v3 rejects unknown class values instead of silently using class zero. Carve-windows v1 uses filled routing and runoff-weighted accumulated area to construct nearest-channel valley profiles at three thresholds, then adds fans, ridges, floor edits, meander loops, oxbows, ceilings and separate lake bowls. v2 subtracts a smoothed block-mean correction, v3 adds micro dissection and source reversion for ordinary plains, v4 repairs NaN/masked support and exposes a plain factor, v5 narrows the released rift-floor mask. This is an explicit geometric/filter pipeline. Block mean correction is not physical sediment conservation.

Districts v1 classifies 96-cell blocks by landform fractions, latitude and coast/lake proximity, majority-smooths and absorbs tiny components. v2 applies authored overrides, selected regional directives, k-means subdivision and cold-latitude glacial defaults. These are terrain-binding candidates rather than rock-formation simulations. Other district variants remain independently owned in the expanded hint roster.

### Archived and named variants

Glacial v6 adds the control merge described above. Carrand glacial v11-v15 preserve selected submerged receiving floors, distinguish full widths from legacy radii, release only identity-bound obsolete seal cells and admit multipart complete controls. Their prototype branches omit later native-source guards present in the direct lineage, so identical version digits are not equivalence. Mountain v12 `as_run`, draft and scratch variants change fjord clocks/noise, family roughness, neighboring lone/hill treatment, pass fractions and canyon terraces; the exact compared baseline is recorded. A filename containing `as_run` alone does not prove a receipt.

Carrand mountain44, plains10 and seam8 substitute source-reference/datum helpers; Saral mountain45-48 carry fixed bank/water controls, exact growth state and later dry-outlet exclusion. Carrand uplift26-29 rebase source fields and attach receiving-seal masks. Source-support14 q1/q3/q4 variants change full versus active stamp footprint selection and only update selected coordinates in q4. The test-only uplift23 permits an environment data-root override. These operation differences matter for custody and reproduction even where the numerical family remains inherited.

The imported Carrand source-support v1-v2 bodies were read separately: shift all absolute feature targets with the regional datum under an 8,424 m cap, treat ordinary plain separately, carry selected water stages and later blend/dry-shore minima. Saral controls v1-v2 hold approved banks/water and later remove dry fixed cells from outlet seeds. Growth-state v1-v4 retain float64 callback state, original pits and convergence history, first as rolling atomic output and later immutable signed journal, with explicit implementation/library hashes and optional floor-aware stepping. Carrand erosion-floor v1-v2 limit incision and outgoing diffusion face volume against available donor material; v2 compiles that bounded operator. This is a real conservation mechanism at the face-update scope, not proof the whole pipeline conserves sediment or reproduces F3 morphology. Receiving-seals v1-v3 and control-pack v1 verify exact released cells, full corridor coverage and multipart immutable controls, rejecting out-of-window centers rather than clipping them.

Root-owned [island/coast evidence](CEAROI_PHYS_LOG_island-coast-code-evidence_v1.md) closes fourteen additional legacy families at the stated exact hashes. [Historical hydrology evidence](CEAROI_PHYS_LOG_historical-hydrology-evidence_v1.md) closes routing v1-v16, water-balance v1-v3, routing QA v1-v5 and boundary contracts v1-v4. Current module closures are in [current module body evidence](CEAROI_PHYS_LOG_current-module-body-extension_v1.md) and the sibling's coverage JSON; those closures do not imply current scientific acceptance.


## Retained workers, dependencies and integrated closure

The [retained-worker evidence](CEAROI_PHYS_LOG_worker-source-evidence_v1.md) closes operative baselines/replacements for retained numerical workers and full bodies of the legacy render core/hydrology dependencies. [Small numerical operators](CEAROI_PHYS_LOG_small-terrain-source-evidence_v1.md), [inherited landform construction](CEAROI_PHYS_LOG_inherited-landform-source-evidence_v1.md), [early structural sources](CEAROI_PHYS_LOG_early-structural-source-evidence_v1.md) and [retained hash snapshots](CEAROI_PHYS_LOG_hash-snapshot-source-evidence_v1.md) record additional actual operations, including sources that cannot be dismissed as harmless render/control files. The last note also closes complete bodies of MarineGrade, ro28 regional ground and erosion_calibrate, superseding its earlier selected-callable-only status.

The integrated CSV currently records **3112 exact source identities with scoped closure**. Fifty-nine are explicitly proved typed-literal template bodies, distinguished by their own status from direct body/baseline reading. It includes all104 current top-level modules,196 corrected/rechecked patchers and nine external patcher dependencies, parent island/coast/hydrology/polar/tools/lake/generic-adapter closures, forty-three climate sources,440 direct Carrand/Saral interface bodies, the66 retained hash snapshots and76 additional historical numerical candidates. Exact aliases are counted once. Original extractor PENDING labels are not the later completed semantic status. This is a scoped source-reading count including the separately proved typed-literal templates, never an execution or terrain-acceptance count.

The updated remaining-hint CSV has no unmatched rows: all **1,391 filename-hinted identities** match a scoped reviewed hash. The final Other160 source cohort combines the data agent's110, the parent's42 and [eight historical source closures](CEAROI_PHYS_LOG_other-eight-source-evidence_v1.md). All34 test/helper and36 visualization/review bodies or complete baselines plus every exact delta are also body-read, with thirteen immediate helper bodies separately recorded. These are actual operation/role readings, not execution of tests or renders. The [remaining numerical evidence](CEAROI_PHYS_LOG_remaining-numeric-source-evidence_v1.md) records substantive reference and numerical operations that filenames could not establish. This finite search-aid closure does not establish every-code or dependency closure.
The [fjord dependency evidence](CEAROI_PHYS_LOG_fjord-dependency-source-evidence_v1.md) closes all63 fa33/fs34/rr46 and selected mountain/refinement dependencies, including their retained operative transitions. These are integrated in the total, together with28 separately read Carrand source workers and two legacy orchestration bodies. Many lie outside the filename-hinted set. Root generic adapters are closed in [their source note](CEAROI_PHYS_LOG_generic-adapter-source-evidence_v1.md). The broad catalog also has non-hinted sources and166 traversal errors; completing hinted matches alone would not establish every-code completion.
The source-only closures do not equate registered target statistics, raw-route preservation, effective resolution, cargo geometry or an installed release with accepted F3 morphology. [Attempt 1-26 primary receipt evidence](CEAROI_PHYS_LOG_attempts-1-26-evidence_v1.md) now closes the selected real-attempt documentary cohort, with its subordinate-array and check limitations retained. Root owns the finite final source boundary, authority reconciliation and global Phase A/B assessment. No all-code completion or architecture recommendation is declared here.




The [patcher/verifier evidence](CEAROI_PHYS_LOG_patch-verifier-source-evidence_v1.md) closes49 actual bodies, including embedded transformations. The [delivery/preservation evidence](CEAROI_PHYS_LOG_lake-delivery-preservation-source-evidence_v1.md) closes63 historical PowerShell identities in31 families. Their custody checks are distinguished from numerical or morphology acceptance. The source counts above include these closures and the parent's separate73 PowerShell identities. Remaining numerical imports and the finite non-hinted boundary remain under the parent's audit gate.


[Immediate numerical helper evidence](CEAROI_PHYS_LOG_numerical-helper-source-evidence_v1.md) closes route4, tf111 growth/continuous and inspector33-35 plus three makers. [Exact F3/helper body evidence](CEAROI_PHYS_LOG_f3-helper-source-evidence_v1.md) closes five further exact construction/comparison bodies. Their numerical imports and retained execution remain separately scoped.




[Carrand dynamic-source evidence](CEAROI_PHYS_LOG_carrand-dynamic-source-evidence_v1.md) closes all103 frozen dynamic-cohort identities and the imported metrics3 delta, preserving embedded source transformations and complete version transitions. It distinguishes data retention, exact argument/geometry replay, synthetic operator tests and sentinel-boundary recovery from a full terrain execution. Data-agent r22 merges only440 DIRECT_BODY_REVIEW entries. Its broad allowed-import/call grammar classifications remain tentative syntax-level role candidates, not proven metadata-only operations or semantic body reading. That grammar can admit arithmetic/comprehensions and list mutations. The exact59 typed-literal template bodies retain their separate proof scope.



[Carrand/Saral design evidence](CEAROI_PHYS_LOG_carrand-design-source-evidence_v1.md) closes23 exact source identities through full literal baselines and every captured delta. Conversation numeric101 and followup19, root numeric59, and the42 record PowerShell bodies are integrated by exact identities. Source-only proposals and custody reports do not establish execution, cargo hydraulics or terrain acceptance.


[Immediate Carrand helper evidence](CEAROI_PHYS_LOG_carrand-immediate-helper-evidence_v1.md) closes nine further exact bodies and checks thirteen immediate imported source identities against the integrated reviewed map. No producer or chain was executed.


[Process-next100 source evidence](CEAROI_PHYS_LOG_process-next-source-evidence_v1.md) completes the frozen100 identities with all long embedded source/document strings and exact deltas read. Root-next36 and [four Falls presentation identities](CEAROI_PHYS_LOG_falls-presentation-source-evidence_v1.md) complete the separately assigned40-source cohort at team scope. All source reading remains separate from target execution, historical receipt attribution and scientific acceptance.


Conversation's [second numeric100 cohort](CEAROI_PHYS_LOG_numeric-next-evidence_v1.md) is integrated by exact unchanged hashes, with82 whole-body and18 complete baseline/delta readings. Source reading and saved-run attribution remain separate; no semantic credit is assigned to tentative broad syntax-role candidates.



[Process-followup101 source evidence](CEAROI_PHYS_LOG_process-followup-source-evidence_v1.md) closes all76 frozen families and101 identities, complete literal baselines and every forward delta. The sources include numerical candidate builders and actual engine/fixture verifiers as well as documentary surveys; none was executed during this audit. Exact version differences include the type3 verifier history-variable shadow correction, the tile28 float32 return correction and evaluated replacements for literal estuary checks. Imported operators, receipts, numerical suitability and author adoption remain separately scoped. The r22 data merge adds only actual DIRECT_BODY_REVIEW identities; tentative syntax-role candidates are excluded.


[Native-return followup11](CEAROI_PHYS_LOG_native-return-followup-evidence_v1.md) closes the parent's delegated producer/verifier bodies, complete version transitions and the consulting area/mask supervisor. The one remaining direct texture-context helper is read and pinned separately in the process-followup note. Lineage's six explicitly read broader metadata/control bodies are integrated from their exact ledger, without promoting package implementation, library installation or broad syntax-role screens. No target execution is inferred.


Root's final39 direct verifier/presentation identities are merged from the complete-state rows only. Together with the separately delegated eleven, these close the root followup50 at source scope. No captured-pending row is promoted; aliases and prior delegated hashes are counted once.



[Eight historical physical helpers](CEAROI_PHYS_LOG_physical-helper-evidence_v1.md) are integrated by exact complete-state source identities. Their loader admission, selective freeze checking, province membership, historical geometry, routing and greenhouse experiment operations are source-level findings; no demonstrated runtime failure, current adoption or physical acceptance is inferred.

