# Cëaroi medium update handoff for Claude workers

Prepared 1 October 2026 for the physical-model integrator and Claude workers. The author has selected the **medium recomputation option**, with the additional instructions recorded in [AUTHOR_REQUEST.txt](AUTHOR_REQUEST.txt). This package specifies the work to implement and test **after the stitch and bathymetry creation finish**. It does not launch a terrain run, replace a candidate, or claim that the proposed physical methods have passed pilots.

The objective is to preserve the successful large-scale terrain while improving fine fjords, valley and ridge variety, artificial transitions, rivers, deltas and the land–sea connection. Reuse saved evolution wherever its inputs remain valid. Resolve the actual cause of a defect before choosing its repair. More erosion, more random height noise and simple interpolation followed by the old erosion pass were not successful shortcuts in the audit.

## Authority and the baseline to use

The new author direction supersedes the audit's recommendation to begin with minimal changes and the older general instruction to record defects without fixing them, **within this update's stated scope**. The numerical fjord rule and terrain-derived river routing are new requirements. They do not authorize changing unrelated authored geography, mountain height rules or unresolved class interpretations.

The historical audit is [AUDIT_REPORT_v1.md](../AUDIT_REPORT_v1.md), with its [visual comparisons](../index.html), [source review](../notes/pipeline_audit_v1.md) and [trial limitations](../notes/terrain_pilot_final.md). Preserve it as a dated record. Its seven continuation trials were not complete coastal-fjord or whole mixed-island tests; its delta paths included long flats. None is an approved physical upgrade.

**A later ruling changes the handoff baseline.** `AUTHOR_RULINGS_2026-10-01_R108.md` authorizes the 1,100 m cliff-collapse treatment and rebuilding KARAS_GURAN-ISL-017, KETHARA-ISL-040 and KAL_TORITH-ISL-019. Audit F72 records `l3_sea_cliff_collapse_v1.py`, `c1_sea_cliff_check_v2.py` and chain `c1_s12_rollout_v5.sh`; collapse-only refits were launched under `20261001_c1`, with the three island sheets following their rebuild. These are launch/state records, not a claim that every output is finished. R108 must not be treated as an unanswered cliff question or undone by this work.

Before implementation runs, the integrator freezes the **completed post-R108 continent candidates, completed Stage H islands, new stitched terrain, and the bathymetry actually selected at that time**. Resolve them from the current manifest, provenance and completion checks. Do not hard-code the audit's `20260929_*` heights or older bathymetry v7 as the future baseline. Read newer rulings if present. Keep the audit generation as a comparison, and distinguish improvements already delivered by R108 from this update's contribution.

Record native and assembled grids, vertical datum and sea level, geometry adapter, ownership/overlap rules, all water and protection masks, authored channel identities, source code hashes, climate/runoff provenance, existing accepted exceptions and available checkpoints. Native land plus native marine fields remain the working representation; a coarse climate/world raster or enlarged preview is not a detail source. Planning and code preparation can proceed before the freeze; physical candidates wait for the stipulated stitch/bathymetry baseline.

## Author requirements and their acceptance evidence

| Requirement | Required outcome and evidence |
|---|---|
| Fine fjord extensions | Existing authored main cuts remain correct. Treat 40% of eligible computed dissection systems that actually join them, favouring larger systems. Selected land-side mouths reach sea level minus 100 m and grade inland to sea level. Provide the complete eligible/selected/rejected ledger, profiles, wet-mask changes and ocean connectivity. |
| Comb cuts and artificial forms | Remove widespread repeated teeth, uniform scalloping, artificial lobes and geometric joins at their generating stage. Retain at most two compact, documented comb oddities as the operational reading of “a couple places”; retain none if no credible location merits one. This is not permission to label every artifact an exception. |
| Natural valley and ridge variety | Vary tributary lengths, spacing, junction angles, ridge widths and transitions coherently with geology and drainage. Reduce raster-induced orientation without erasing legitimate tectonic trends or making all directions equally likely. |
| Terrain-derived rivers | Derive catchments, trunk paths, outlets and discharge from the updated terrain and current runoff. Old mouths and deltas are historical comparisons only, never candidate seeds, snapping targets or optimisation targets. |
| Super rivers | Demonstrate at least one qualifying system on Ela Tarëm, two independent systems on Karas Guran and one on LP, under the standing R97 definition. Assert completed, verified systems rather than requested counts. |
| Land and bathymetry | Carry appropriate fjord beds, river-mouth deposition, submarine fans/canyons and island flanks across the land–sea join on compatible geometry and datum. Preserve unrelated marine features and explicit passage, sill and reef constraints. |
| Honest diagnostics | Equal physical footprint and final km/pixel, common colour transfer and illumination, scale bars, reference-coverage padding and an unexaggerated grayscale view. Separate native detail, preview and final presentation products. |
| End-to-end proof | Keep raw gate status tied to its stage; spatially attribute authorized differences, inherited exceptions and new failures. No unexplained failures or silent waivers. Preserve sanctioned basins and unresolved author choices. |

## Fjord extension contract

### Eligibility and selection

Work within confirmed fjord regions and ocean-connected authored fjord/channel geometry. A river, lake shore or arbitrary ocean coast is not automatically an authored fjord channel. Preserve the drawn main channel's planform and identity. Map which authored features qualify from the existing source records; do not infer a new fjord district from rough coastal relief alone.

Extract computed valley systems from the **post-naturalness, post-glacial physical terrain**, using their actual thalwegs, contributing basins, paired shoulders, incision depth and contact with the authored channel. A match requires an existing continuous dissection reaching the channel boundary; nearest-neighbour proximity across a ridge is insufficient. No straight connector cut through unrelated ground is permitted.

Count one distinct dissection system entering an authored channel as one candidate. Its upstream branches do not each earn another count; shared lower reaches are deduplicated. Measure size in physical units. Proposed size proxy: integrated incised cross-sectional area along the lower valley, giving an incised-volume proxy, with drainage area, depth, width and length also reported. This measures “bigger” without equating it to pixel count on different sheets.

The author did not specify a numerical definition of “deep”, a grading length or a width. Those are **pilot calibration choices**, not new canon. Start eligibility sensitivity tests at 50, 100 and 200 m of shoulder-to-thalweg incision, over a resolved continuous reach, and show the resulting eligible sets. Validate that the shoulders belong to the same valley. Reject unresolved one-cell notches, false integrity breaches and protected-feature conflicts before freezing the eligible population. The initial pilot default is 100 m, explicitly provisional.

Apply 40% **by candidate count across the frozen eligible population**, with deterministic rounding: `K = floor(0.4 N + 0.5)`. Report `N`, `K`, actual fraction and the unavoidable rounding difference. Zero eligible systems means zero selections, with a reason; do not manufacture eligibility. When work is distributed, calculate this once globally and partition the selected IDs among workers. Report each province's share so a global quota cannot conceal unwanted regional concentration.

Proposed reproducible weighted sampling without replacement: use `w_i = sqrt(V_i / median(V))` for positive incised-volume proxy `V_i`; draw a stable `u_i` from a recorded seed and persistent feature identity; select the K smallest `-log(u_i)/w_i`. Thus larger cuts have greater probability without always selecting only the largest. Freeze candidate definitions, size measures, seed and selection before carving. Do not reroll until a preferred picture appears. If a candidate later proves infeasible, retain the failure, revise eligibility explicitly and version the selection ledger rather than silently changing the denominator.

### Bed profile and the inland join

Let `eta` be the frozen sea-level datum, `s` physical distance inland along a selected computed thalweg, and `L` its calibrated submerged grading length. At the **land-side junction** with the authored channel, require `z_bed(0) = eta - 100 m`. For `0 <= s <= L`, a proposed smooth profile is:

`z_bed(s) = eta - 100 m * (1 - S(s/L))`, with `S(t) = 3t² - 2t³`.

This reaches `eta` at `L`, increases monotonically inland and has zero endpoint slope. It implements the requested depth/grade rather than a uniform 100 m subtraction from the old terrain. The smoothstep shape is an engineering proposal; the endpoint depths and 40% rule are the author's requirements.

Test physical grading lengths of 5, 10 and 20 km as a starting sensitivity bracket, using 10 km only as the initial pilot setting. These imply maximum centreline gradients of 30, 15 and 7.5 m/km for this profile. Adjust the bracket to the measured valley geometry rather than forcing an inappropriate length into every system. The reach must fit inside a real continuous deep cut and join positive inland ground. A short ineligible cut does not acquire a newly excavated valley to satisfy the quota. Provide the selected per-feature length and its basis.

Beyond `L`, add a separately recorded positive-elevation transition back to the existing valley floor. Match height and slope without a step, secondary pit or back-climb that blocks incoming drainage. At the sides, retain the existing trough's variable cross-section and shoulders; lower a bounded corridor with a smooth lateral transition. Do not stamp identical U sections, constant widths, scallops or straight ramps everywhere. Merging corridors uses a controlled union, not addition of incision depths. Existing deeper protected beds are not raised to the target; such cases require explicit classification and preservation of their controlling depth.

A useful pilot resolution criterion is at least eight samples along the submerged grade and five across the active trough. This is a proposed numerical adequacy check, not a physical width rule. Use a bounded finer grid where necessary; do not widen a valley merely to satisfy the coarse raster. Demonstrate resolution and boundary convergence, and preserve the fine geometry in the deliverable instead of reducing it back into disappearance.

### Connection to the authored water and marine bed

Maintain a separate bed elevation, water-surface elevation and wet mask. The new mouth is 100 m below the **water surface**, not 100 m below the existing seafloor. Blend the mouth into the actual authored channel's bathymetry through a short marine connector, preserving explicit depth/sill controls and channel planform. Inspect its longitudinal profile; retain legitimate existing sills, but introduce no accidental dry barrier or disconnected submerged pocket.

The new instruction permits land to become ocean-connected water **inside the selected computed fjord corridors**. Old immutable-land/coast tests therefore need an explicit, spatially bounded exception for those cells. Do not disable them globally. Existing authored water levels remain fixed; local bed changes needed for the connection are separately recorded. No new inland lake, island split, broken land neck, moved pass or lost authored island is allowed as a hidden side effect. A conflicting candidate fails eligibility or returns to the integrator with the actual conflicting geometry.

Recalculate ocean connectivity, shorelines, per-body and province areas, cliff flags and downstream routing after inundation. Record both dry land and the canon convention that includes inland lakes in land area. The previous area figures are the baseline, not a target to recover by compensating alterations elsewhere. Apply the R108 collapse contract to newly exposed banks using water-surface level; do not measure a cliff from the bottom of the fjord. Recheck the −100 m mouth and graded profile after every later pass that could alter them.

## Removing combs and artificial transitions

Worker diagnosis must separate four causes: source/class geometry, the grown drainage skeleton, post-growth envelope fitting, and later seam/glacial/plains/integrity operators. Render these saved stages before changing parameters. R108 collapse can also create a bench where nearby coast constraints meet; inspect that case without weakening its ruled limit.

Measure repeated spacing and branch lengths, orientation relative to both physical north and raster axes, narrow spectral peaks, repeated rim curvature and overly regular intersection shapes. Compare like terrain families at equal physical scale. A folded mountain belt can legitimately be directional; the target is mechanically repeated teeth and grid imprint, not maximum directional entropy. Plain-to-upland joins should follow local slopes and drainage, rather than a universal lobed envelope.

Use the least expensive effective repair:

1. If the preserved raw mountain field has good structure lost by fitting, change the fit locally and reuse evolution.
2. If a support mask or transition operator causes the artifact, correct that support/taper and retain unaffected terrain. Preserve small plateau tops and ruled sharp joins; uniform smoothing is unacceptable.
3. If the drainage skeleton itself is wrong, evolve a complete affected catchment/group with valid boundary conditions. Trial a physically consistent local metric grid and a less directionally constrained drainage method. Keep accumulation, incision, transport and depression treatment internally consistent; changing only the final flow overlay cannot repair the old ridge skeleton.
4. Add spatially correlated variation to erodibility, resistant bands and valley development where it has a geological basis. Seeds follow stable geographic/feature identities, not tile indices. Avoid independent per-pixel noise, arbitrary channel wandering, global blur, or extra erosion time as the default fix.

Keep a registry of any retained comb oddities: coordinates, area, geology, image and exception ID, at most two compact locations worldwide. The author did not supply an area cap. The integrator must define and show what “small” means at the pilot scale before freezing exceptions; no broad district exemption is acceptable. Legitimate natural parallelism is assessed separately from this artificial-comb category.

## Terrain-derived rivers and delta reconstruction

Replace the old-mouth-driven path in the current plains/super-river stage. In the audited v6/v7 code, old L8 mouths seed candidates and a 30-native-pixel search relocates the endpoint. **Both old-mouth candidate generation and snapping must be removed from this update's routing path.** Old `Q`, branch geometry and mouth rankings are not current after catchments change.

Start with the revised bed, marine/lake boundaries, sanctioned sinks and current runoff inputs. Retaining an existing climate/runoff field is permitted as an explicitly frozen forcing for this medium update; re-integrate runoff over the new catchments using physical cell areas and the model's documented time/unit conversions. Mark discharge provisional with respect to any later climate pass. Do not inherit old accumulated discharge merely because the climate forcing is unchanged.

Assess whether legacy Stage F carving/deposition is controlling the result. Where it is being replaced, reconstruct the local pre-river/pre-delta surface from saved upstream arrays and operation masks; do not subtract an invented “old river” shape. Preserve unaffected terrain and authored watercourse constraints. A newly computed mouth may naturally remain near the old one; that is acceptable if it emerges without the old coordinates being supplied as targets. Use a deliberate old-mouth perturbation/omission test to demonstrate independence.

Route over complete contributing basins, with correct inter-sheet transfers and real ocean/lake outlets. Keep authored channels, lake levels and sanctioned endorheic basins as controls. If those controls and terrain imply incompatible flow, expose the conflict and its local repair rather than fabricating a connection. The most demanding audit windows previously used artificial edge outlets; do not repeat that as a full-basin proof.

Select super rivers from the **new** catchment/discharge network using the standing qualifying criteria, copied into the frozen run configuration. Count independent trunk systems once; multiple mouths of one distributary complex do not satisfy KG's two-system requirement. Complete at least ET 1, KG 2 and LP 1. If KG has fewer than two qualifying systems, report the failed requirement and investigate its catchments; do not duplicate a record, lower the definition or force a line to an obsolete mouth.

Build deltas only at newly derived land–water transitions, with a real inlet flow and recipient water level. Carry flows through branching with continuity: tributary inflows, branch allocation, losses and outlet exports must balance within declared solver tolerance. Model a viable hydraulic gradient over flat delta ground or a resolved graded bed. The audit's “touches water and has no uphill steps” criterion was insufficient. Re-evaluate the final network after integrity, collapse, deposition and any shoreline changes; rebuilding from the original upstream input every iteration would erase the very changes being checked.

Every river/delta record must include stable basin/trunk/branch IDs; original historical mouth if available; newly derived mouth; final post-processing mouth; centreline and branch coordinates in geographic and grid units; discharge and forcing provenance; bed/water-surface profiles; split-flow accounting; delta footprint; marine recipient; final water-reach result; and any failure. Save generic and super-river deltas in one inventory with type tags and deduplicated identities. Review crops centre on the actual final mouth.

Use a bounded convergence loop: route → develop lower-course/delta/marine connection → apply relevant physical checks → route again on the changed surface. Freeze tolerances for outlet movement, branch survival, discharge balance and surface change before the production candidate; record every iteration. Proposed pilot limit is three correction cycles. Failure to converge is a failed candidate requiring diagnosis, not permission to lock the old mouth or label the last iteration converged.

## Joining land and bathymetric detail

Run this work on the completed stitched/bathymetric baseline, but edit valid native or nested source patches with an ownership map. Use a single vertical datum and continuous physical coordinates across sheet joins. Reassemble affected portions after changes; retain Polnaria's ruled assembly treatment. Do not apply its polar adjustment twice. Match overlap elevation, shoreline position and first derivatives within declared tolerances, with no repeated smoothing over protected features.

Appropriate coupled features are submerged fjord continuations, estuary and delta beds, connected submarine canyon/fan systems and the flanks of volcanic islands. Their shapes should follow the same catchments, sediment source or volcanic structure as the land. Give quiet seafloor room to remain quiet. Do not spread terrestrial noise over the ocean or treat every outlet as a large submarine canyon. Reefs follow their current author-approved marine rule; R107's eligibility proposal is not blanket authorization to invent reef geometry. Re-evaluate river-mouth reef exclusions where mouths change.

Preserve unrelated abyssal terrain, trenches, ridges, named passages, sill/face contracts and authored island controls. Track sediment-source, deposition and exported-volume budgets for newly generated delta/fan material; do not claim globally conserved sediment evolution if only a local geometric proxy was used. Track changes to wet area, ocean volume, area-weighted mean depth and the deepest bed. Compare with the current binding marine gates; do not secretly renormalize the whole ocean to hide a local volume change. If exact global constraints cannot be retained by the approved bounded marine method, show the measured discrepancy and resolution to the integrator before promotion.

A new wet mask or altered passage can change the physics mask and ocean/atmosphere/hydrology dependencies. Refresh derived geometry and hydrology where affected; mark unrecomputed climate/ocean solutions as inherited or stale. No habitability/canon statistic is updated from a mixed set of old and new physical inputs.

## Diagnostics and stage-specific checks

Implement one versioned diagnostic renderer shared by model and references. Use equal geographic footprint **in kilometres**, matching projection/physical orientation and final displayed sampling, identical illumination and one declared elevation-to-colour table. Fix both the fjord renderer's independent panel fitting and the ordinary review renderer's smaller-reference enlargement. Pad unavailable reference coverage, identify the missing area and include scale bars. Never stretch a smaller Earth window to fill the model extent.

Keep a common land colour transfer, with explicit over-range colours for peaks above the audit's 6,500 m comparison scale; the ocean uses the same declared bathymetric range across all panels. Do not autoscale each crop or let white saturation imply a physical cap. Include an unexaggerated grayscale diagnostic and numeric height/profile checks. Presentation palettes and exaggerated lighting can be separate labelled products. Shade native detail before preview reduction where useful. The existing plates being previews is not itself a terrain defect; final 8K and native regional crops serve different viewing scales.

Keep gate results keyed to **stage and generation**. At the audit baseline, five sheets passed all nine D gates, four passed eight, and Alturasia/Maris passed seven. Rebuild this table for the actual post-R108/stitch baseline; do not quote historical totals as current acceptance. Preserve raw false flags, classify authorized changes against explicit masks, and distinguish inherited exceptions from new failures. A gate comparing to an older protection record must not silently become a pass.

Inspect conspicuous integrity cuts up to 800 m deep and known D29 nonlocal fill/breach sensitivity. Use stable basin identities/tie-breaking and test a small unrelated perturbation. Unchanged independent basins must not acquire unexplained new physical cuts. Do not hide such differences by clipping the output difference map. If a local repair changes real upstream/downstream dependencies, include that larger affected unit in validation and the cost account.

ADQ-136 (KT band geometry), ADQ-137/D34 (range-front/circle interpretation), ADQ-138 (small plateau survival) and other still-open pass/lone/integrity decisions remain visible. The new fine-fjord rule authorizes eligible tributary inundation, not a silent widening of KT's whole fjord-upland band. Minimizing artificial joins does not decide what Polnaria's authored circles mean. Complete independent work and isolate only the genuinely dependent change if a ruling is needed. **R108 already resolves applying the cliff limit**: retain its collapse contract, use profiles and masks for attribution, and do not return that resolved issue to the author as if unanswered.

## Worker packages and integration sequence

| Owner | Work and concrete deliverables | Depends on |
|---|---|---|
| Integrator | Freeze authority/input manifest; record this author direction in the ruling chain without inventing an ADQ/R number here; choose pilot domains; manage candidate promotion and shared files. | Completed stitch, bathymetry, R108 and Stage H inputs for physical runs. |
| Worker A | Shared equal-scale renderer, common palette/grayscale products, baseline defect atlas and metric definitions. Produce unchanged-height proofs for render-only work. | Frozen source identities; can prepare tooling earlier. |
| Worker B | Diagnose and repair comb/orientation/transition causes. Produce raw-versus-fitted evidence, bounded candidate deltas, seeds, raw-fit reuse or exact affected-tile plan. | A's diagnostics and frozen controls. |
| Worker C | Eligible fjord ledger, global weighted 40% selection, −100 m graded tributary beds, marine connector, wet-mask/area changes and final profile gates. | B's settled local terrain; coordinate land–marine ownership with D. |
| Worker D | Terrain-derived routing, independent R97 systems, complete mouth/branch records, delta and nearshore/submarine integration, reroute/convergence reports. | B/C geometry and final water mask. |
| Worker E | Independent numerical/visual review, protected-feature attribution, full-basin checks, D29 tests, new-coast R108 checks and downstream dependency assessment. | Each candidate and final integrated result. Must not merely repeat its author's pass claims. |

Workers propose versioned code and outputs in separate workspaces. Only the integrator edits root rulings, AGENTS, shared manifest, release pointers or tracked production chains. Coordinate interfaces while workers prepare methods in parallel; do not run competing full terrain jobs or compose overlapping edits in arbitrary order.

The physical order is: **frozen assembled baseline → local terrain repairs and any necessary E/seam consequences → fjord bed/wet-mask updates → terrain-derived routing and delta/marine development → R108 collapse and integrity appropriate to the new masks → final rerouting and convergence checks → affected-source reassembly → marine/area/physics-mask checks → final diagnostics and review**. Recheck the integrated result after reassembly. Any feedback from a later surface change to routing is part of the recorded convergence loop, not an untracked second recipe.

Do not replay unmodified legacy F after the new hydrology and thereby restore snapped mouths. When a D/C change requires downstream replay, preserve unchanged upstream components and replace the river/delta operation with the new terrain-derived path. Identify the exact earliest invalidated stage for each patch. Audit source entry points are listed in `SOURCE_MAP.md`; use the latest compatible versions at execution time.

## Pilot suite and advancement criteria

| Pilot | Required physical coverage and comparison |
|---|---|
| Fjords | At least one raised coastal KT problem system and one Kethara control, each including authored water, several real computed tributaries, shoulders, complete grading reach and marine connection. Include eligible selected/unselected systems. The audit's 233 m inland KT crop is inadequate for this test. |
| Mixed island | One complete existing or finished Stage H island with documented volcanic/range, plateau, plain, cliffs and canyon sectors where available. Score the entire island's contracts and coastal topology; use a second island if no one body contains every relevant family. |
| Mountain and transition | A large LP/ET mountain catchment containing the repetitive pattern, plus its valley/plain or canyon transition and a successful neighbouring control. Include actual contributing flow, not arbitrary crop-edge drainage. |
| Rivers and delta complexes | Both independent KG qualifying trunks/catchments and their final mouths; ET as a second large-delta case. Couple each lower-course patch to whole-basin runoff/routing and the recipient marine window. |
| Geometry and quiet controls | A skew/small-cell or Polnaria-adapter case, plus deliberately quiet plain/island and an unchanged marine patch. Preserve their intended low detail and spatial identity. |

For each, retain baseline, render-only control, physical candidate and ablations separating the contributing mechanisms. Use a real outlet/boundary halo or complete small group. Enlarge the halo and alter working-grid orientation/origin to expose boundary or raster artifacts; keep the same physical forcing/time when comparing solvers. Evaluate at common physical sampling as well as the finer native display. Document all calibration attempts and rejected seeds; do not select a scenic crop after seeing the result.

Mandatory gates include: exact fjord quota/selection ledger; −100 m mouth and monotone inland sea-level grade within solver tolerance; continuous marine wet connection; no unapproved topology/area changes; preservation of authored heights, passes, lones, plateaus and intended quiet allocations; applicable R108 cliff checks; complete river records and actual post-processing water reach; R97 completed-system counts; branch water/discharge balance; no new unexplained closed basin or long artificial gorge; valid stitch/marine constraints; and deterministic unchanged-path outputs.

Quantify comb spacing/orientation and transition artifacts before and after, but do not equate a texture score with realism. **Proposed trial targets**, to be frozen after baseline/reference measurement: at least a 30% reduction in the diagnosed comb/periodicity measure in each targeted problem area, and at least a 25% reduction of excess raster-alignment signal above its appropriate reference/control where that excess exists. These are engineering screening targets, not author height rules or a guarantee of visual improvement. Reject a candidate that meets them by smoothing away detail or damaging a correct control. Show equal-scale before/after/reference panels and the worst changed locations to the integrator.

Advance only when the improvement is visible in landform organization, every applicable physical gate passes or has a clearly inherited/authorized exception, and resource use is measured. The previous audit's negative trials do not validate these new methods. A failed pilot stops its mechanism, not unrelated completed work.

## Keeping this a medium recomputation update

Global work may include read-only scans, selection bookkeeping, routing/QA and final assembly. Physical evolution stays selective. First reuse valid saved raw D fields for fit-only changes, then bounded late-stage operators, then genuinely affected complete tiles where necessary. Copy checkpoints to new work directories; never point `--work` at an archive. Hash actual per-tile input content and parameters, including halo dependencies, and prove untouched outputs identical. Never force a saved signature onto changed inputs or assume a new field filename is harmless.

Historical cost anchors: downstream calls took about 11–27 minutes per sheet; the audited all-sheet seam/E/F/integrity/QA/render sum was 185.48 minutes excluding site selection and hill-cap checks. Individual giant D tiles took roughly 7.7–13.1 hours. These are not estimates for the new algorithm or the newer post-stitch baseline. A tiny feature inside a giant tile is not necessarily cheap, and more workers do not accelerate one serial tile.

After bounded pilots, the integrator issues a concrete compute pre-flight: selected features, patch/halo sizes, earliest invalidated stages, reused checkpoints, affected full tiles, measured runtime/memory, disk requirement and restart plan. The first scale-up is **one affected full evolution tile at most**, plus the necessary downstream validation. Do not silently turn the selected medium option into an all-sheet growth rerun or global mesh replacement. If the effective repair requires that, document the evidence and request a scope change under the master prompt's long/wide-compute pre-flight. This does not require re-asking whether the author wants the medium plan or its already specified fjord rule.

## Required handback and audit trail

Use new versioned generations and a dedicated update workspace. Retain the frozen baseline, raw proposed deltas, source and output masks, selection seeds, all iterations, logs, failed candidates, metrics, matched panels, profiles, runtime/memory and producer/environment hashes. Every empirical setting needs a derivation with units, basis, sensitivity and limitations. Preserve expensive checkpoints frequently enough for reboot recovery.

The handback must contain: a concise result by author requirement; the full fjord eligibility/selection ledger; river/delta and marine records; the independent gate table with spatial exception masks; changed-cell and changed-dependency manifests; before/after/native/reference plates and final 8K products; actual compute spent/reused; all remaining decisions; and exact resume/reproduction instructions. Separate **measured improvement**, **inherited behavior**, **unvalidated hypothesis** and **remaining failure**. Update current-build pointers only through the integrator after the candidate is accepted under the project's normal review workflow.

This handoff is complete as a plan. No physical update, new pilot, dispatch to Claude, or production promotion was performed while preparing it.
