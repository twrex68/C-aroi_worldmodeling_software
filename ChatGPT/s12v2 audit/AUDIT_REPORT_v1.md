# Cëaroi terrain audit and three improvement plans

Audit date: 1 October 2026. Scope: the eleven completed continent candidates represented in S12_rollout_v2, their saved arrays and producer chain, and the supplied topography and bathymetry references. This is a proposal, not a replacement candidate or a canon change.

**Recommendation: preserve the completed terrain. Finish the intended 8K presentation, correct the comparison and reporting issues, and select only specific physical improvements that survive bounded tests. The evidence does not currently justify a general multi-day recompute.** The strongest remaining opportunity is more varied, connected landform organization in particular places—not a blanket increase in roughness or erosion time.

The author clarified during the audit that the current plates are previews rather than 8K renders. Their reduced detail is therefore an expected display limitation. This report does not classify that as deficient terrain. Physical findings below use native height windows, detail crops and stored pipeline stages. An 8K image can reveal existing geometry; it cannot independently add landforms below the model's spatial sampling. Conversely, a low-resolution overview cannot establish that those landforms are absent.

## What was examined

- All eleven overviews, 167 review-crop panels, four fjord-review plates and representative site, profile and seam evidence; 63 production PNGs inventoried in total.
- All 66 images in the current topography and bathymetry reference folder, including Scandinavia, Alps/Switzerland, India/Himalaya, the western US, low-relief drainage maps, island and submarine relief.
- Per-sheet provenance, final Stage D gates, Stage F reports, integrity and routing records, archived tile inventories and measured run times.
- The v32/v33/v34 driver paths, uplift fields, glacial, seam, plains/delta and integrity producers, and the diagnostic renderers.
- Seven same-scale rendering comparisons, six five-stage terrain comparisons, two delta geometry trials and the bounded erosion experiments documented below.

Independent reviews and exact citations are in [the visual audit](notes/visual_audit_v1.md) and [the source and run audit](notes/pipeline_audit_v1.md). The source-image index maps every image to its size and SHA256. The crop index preserves all review coordinates. Detailed observations cover every sheet, not only the attractive examples used in this report.

The current set intentionally combines v32, v33 and v34: v33 repairs inverse resampling/checkpoint handling; v34 adds Polnaria's geometry adapter. This is a provenance clarification, not a demand to rerun otherwise equivalent sheets on one version number. F67 and the actual per-run commands identify the candidates.

Stage H's finishing Farhold islands are outside this completed continent plate set. R107's island layouts, ages, cliff cap and group-frame decisions were read, but these observations do not claim to accept an unfinished island output. Reuse the mixed-terrain checks below on those final islands once their own candidate arrays exist.

## What succeeds and what still differs from the references

The broad geography is well developed: mountain belts and internal valleys are coherent, major drainage crosses the plains, canyon plateaus have branching cuts and detached remnants, and the islands include deliberately quiet and more dissected treatments. The ET mixed-island sample already contains considerable fine structure before display rendering, and it survives the downstream stages. This is valuable computed terrain to keep.

The references have a recurring quality beyond simple texture density: long receiving valleys, tributaries of unequal length and spacing, changing ridge widths, varied transition zones, and distinct neighbouring landform systems. Some current areas instead repeat short parallel cuts, comb-like side valleys, broad rounded ridge skeletons or uniform scalloped plateau rims. Stronger shading often makes these forms more obvious; it does not cure them. Earth is a morphological comparator here, not authority to lower Cëaroi's illiriac peaks or erase deliberately quiet plains.

| Landform | Most useful current evidence | Assessment and implication |
|---|---|---|
| Fjords | KT review rows 2–4; Kethara rows 3–5; AU rows 2/5–7; matched KT/Kethara trials | Kethara is the stronger existing interior-dissection control. KT and some AU sectors retain comparatively smooth shoulders with regular fingers. KT's taper/headroom problem is already D32/ADQ-136. Changing the coast is not required to test interior hierarchy, but the authored inlets constrain the overall fjord appearance. |
| Large ranges | LP Himalayan crop; ET dissected range; KG/Alturasia range crops | Abundant detail is present. In several samples its repetitive orientation and similar tributary length are more conspicuous than lack of amplitude. Native routing QA reports direction bias; that supports testing the receiver/geometry method, not simply turning up erosion. |
| Old-glaciated ranges | KT and Maris stage comparisons; Sironia/Polnaria detail crops | Broad smooth ridges are already present at fitted Stage D. Stage E alters valleys substantially. A final sharpening pass cannot recover an unbuilt valley hierarchy; old-glaciated smoothness itself is not an error. |
| Mixed islands and canyon country | ET island 25013, LP volcanic range/island, Kethara island crops, ET canyon 30000/30001 | There is real variety worth preserving. Some plateau/rim vocabulary repeats and some canyon support boundaries look geometric. Confirm class/field boundaries before changing an otherwise successful island. The volcanic interior test is not a complete validation of every cliff, plain and canyon on an island. |
| Plains and deltas | ET/KG river-mouth crops, Stage F source and saved delta trials | Trunks and floodplain bands exist; final distributary and depositional structure is insufficiently demonstrated. Existing reporting also boxes the old river mouth rather than preserving the final shifted endpoint. Explicit paths and final connectivity should precede artistic delta elaboration. |
| Bathymetry | Ocean/island reference images versus the rollout's flat-blue water | These plates cannot assess the underlying seafloor. Do not rebuild land because marine detail is invisible here. Review the authoritative bathymetry and land–sea join as a separate product after assembly. |

The current-state manifest separately selects bathymetry bed v7 (`bathymetry_20260922_v7`) with recorded R56-1 visual acceptance; the experimental v8 ridge is not the selected bed. That is a provenance finding, not a fresh numerical marine audit. See [the marine scope note](notes/04_marine_scope_v1.md).

The original reference folder mixes empirical maps, oblique or exaggerated relief, diagrams and stylized images. Their colours and apparent pixel roughness cannot all be literal physical targets. The cached ETOPO windows provide a numerical check; the posters inform appearance and landform variety. The local numerical descriptors are not a realism score.

## Findings that justify concrete follow-up

**1. Make diagnostic comparisons genuinely equal-scale.** The fjord renderer resamples DEMs at a common spacing, then independently fits them to the same panel width. Except for LP's regional crop, this can show a near-continent beside regional Norway while retaining a “same km/px” label. The ordinary review renderer can similarly enlarge a smaller Earth extent. Use equal physical extents, common final display sampling, scale bars and padding for missing reference coverage. This remains relevant at 8K. Source: plates_fjord_review_v1.py, approximately lines 214–218; plates_review_v1.py, fit and physical/reference layout.

**2. Keep a common diagnostic colour range.** Review crops saturate their elevation tint at 3000 m; site/overview products use 6500 m. This is not evidence that the DEM itself has a cap. Keep one declared diagnostic palette, plus a separate optional presentation style and an unexaggerated grayscale view. Native shading before reduction may improve the preview, but that is optional cartography, not a terrain correction.

**3. Correct the Karas Guran super-river count.** R97 requires at least two; the rollout supplies --super-rivers 1 and its final report contains one completed super-river record. Correct the per-sheet count in a new Stage F candidate and assert the number actually built. Other candidates may fail the current main-stem trace, so supplying 2 alone is not sufficient proof. This needs Stage F and downstream checks, not new mountain evolution.

**4. Record and inspect the actual final mouth and branch paths.** Stage F starts from old L8 mouths, snaps a super-river mouth on the modified surface, and constructs a separate delta. The saved super-river record retains the old mouth and does not retain the complete final branch paths or water-reach results. Generic delta counts also omit these separate super deltas. Save original and final endpoints, centerline/branch coordinates, source discharge, delta mask, and checks after integrity/rerouting. Do not infer “no delta” from the generic list or an incorrectly centred crop.

**5. Keep gate status tied to its stage.** Five sheets have nine green Stage D gates; four have eight; Alturasia and Maris have seven. These are not whole-pipeline acceptance scores. Downstream reports contain false protection/land gates, some potentially explained by authorized upstream changes. Locate the differences before calling them loss. Integrity retains unresolved basins, including accepted intermountain cases, and can cut one-cell gorges up to 800 m. Review the conspicuous cuts; do not automatically erase sanctioned basins.

**6. Separate unresolved author choices from algorithm repair.** Range-front grading and Polnaria's circle/margin reading remain ADQ-137/D34; small plateau survival is ADQ-138; KT's narrow fjord band is ADQ-136. R107's 1100 m cliff cap is newer than the continent candidates. The existing sea-cliff checker measures adjacent-cell coastal steps, not a resolved vertical face. Use profiles and cliff masks before lowering coastal mountains. These decisions must remain visible in any candidate.

## Results of the tests

### Visibility and stage attribution

The seven rendering comparisons changed no heights and took 3.71 seconds for the bounded set. A common neutral palette and explicit 3x lighting exaggeration make existing detail easier to inspect, especially the LP high range. They also expose repetitive grid-aligned texture. KT's smooth fjord shoulder remains smooth relative to the same-scale Norway sample. Thus the display treatment is useful for review but insufficient as a physical improvement.

The six five-stage comparisons took 2.30 seconds. In the KT old-glaciated sample the seam pass makes no change, while Stage E changes 47.4% of native land cells, with a mean absolute change of 125.0 m. In the Maris sample the corresponding figures are 71.3% and 131.8 m. These are stage effects, not error estimates. The broad smooth ridge form precedes that step. In the ET mixed-island sample, fine structure remains through the sequence. This rules out a universal final-stage explanation and supports selective work.

### Delta geometry

The corrected two-window trial took 0.72 seconds. It constructed three ET and four KG paths, all terminating beside existing water, with no uphill centerline step after the cuts. A stronger independent check found 46.2–86.7% of path segments were flat; none was strictly downhill throughout. Water/protected values remained identical. Maximum cuts were 2.34 m and 0.50 m; changed cells were sparse. The before/after panels show little improvement to the overall delta form.

**Decision: do not adopt this delta geometry as a realism upgrade.** Retain its explicit path and endpoint records, but require a viable graded bed or justified hydraulic treatment over flats. Touching water without uphill steps is insufficient to validate an active channel. Its apex was inferred from low ground, not supplied by final upstream discharge, and it does not simulate sediment or validate active flow division. The first trial used an incorrect plain-class constant and produced no candidates; the corrected version and the empty attempt are both preserved.

### Physical continuation

Seven bounded continuation runs completed: native-grid windows in KT's fjord region, LP volcanic terrain, LP Himalayan terrain and ET canyon country, plus twice-finer working grids for the last three. Each starts from the completed final height window and applies 1.2 Myr of erosion/deposition/diffusion with zero uplift. The 128 × 128 native windows hold a 16-cell rim, source protections, nearby water and local summits; the refined grids contain 255 × 255 samples over the same footprint. Their initial extra samples are bilinear interpolation, not newly generated geology.

| Case | Native / refined elapsed seconds | Mean absolute height change at original movable nodes, native / refined | Visual result |
|---|---:|---:|---|
| KT fjord-region lowland | 189.3 / not completed | 4.3 m / — | Existing channels and small relief soften; no demonstrated gain. This is a low inland sample, not a coastal fjord headwall. |
| LP volcanic sector | 16.3 / 183.8 | 32.9 / 40.7 m | Broad ridge/apron organization remains similar. The finer-grid view adds conspicuous stair-stepped channels. No accepted realism gain. |
| LP Himalayan sector | 37.7 / 461.9 | 57.4 / 63.5 m | Some valleys become more pronounced, but the same broad skeleton persists. Apparent sharpness in the refined rendering is much reduced at common sampling. No clear improvement sufficient to justify rollout. |
| ET canyon plateau | 19.8 / 221.1 | 17.0 / 27.2 m | Small changes to existing channels/rims; the larger canyon organization barely changes. No worthwhile demonstrated gain. |

These elapsed times are interpreted audit runs, not estimates for the compiled production driver. Heights can change much more locally than the means suggest: extrema among completed trials reach roughly −598 m and +325 m. These are not harmless display operations.

For a fairer visual check, `experiments/terrain_pilot_common_v1` places all completed variants back on exactly the original 128 × 128 physical nodes with identical lighting, geometry and elevation palette. The refined grid's every second node coincides with the original grid; this is explicitly point sampling, not an antialiased area average. All held original nodes are unchanged, as are water nodes in the volcanic sample. The other three windows contain no water cells and therefore cannot establish coastal preservation. At full refined resolution the interpolated held samples differ by up to 0.000244 m from the double-precision initial field because the engine returns float32; that must not be called full refined-grid bit-exactness.

The native KT sample's 3 km high-pass height standard deviation falls from 13.47 m to 8.85 m. All seven trials reduce that within-grid descriptor; none demonstrates a general increase in useful fine relief. The engine's final check reports 17–86 new interior pit cells across these trials. Those are cells flagged by the local checker, not counts of complete closed basins. The separate minimum-filter counts include flat cells and should not be used to claim that a refined trial improved global drainage. These diagnostics and the panels argue against adopting this particular extra-erosion treatment, not against every possible future physical method.

**Decision: retain the completed baseline; reject blanket late-stage erosion and simple interpolation-plus-erosion as demonstrated upgrades.** More promising selective work would investigate the source of a specific bad valley skeleton or fitting boundary, while preserving successful neighbours. The alternative routing/mesh, full mixed-island and sediment-process methods in Plans B/C remain research hypotheses, with mandatory pilot gates before recomputation is commissioned. No improvement percentage is assigned to those unbuilt methods.

The pilot used the production erosion engine's Python kernel bodies through an explicit decorator shim because Numba was unavailable. Its compiled-kernel assertion was bypassed only within the isolated audit harness; numerical equivalence with the compiled production runtime has not been verified. It is a test of this conservative late-stage continuation, not a complete replay of driver v33. The attempted accelerated v2 harness has no completed execution or equivalence result and is not evidence. The original KT refined attempt was interrupted for cost; its completed native output and process record are retained. The two v2 invocations were aborted before a process result returned; no fixture success or failure is claimed.

The spatial coverage limits matter: the KT test is low ground within a fjord region (native movable p99 approximately 233 m), not a representative raised coastal fjord; the volcanic crop covers only one sector of an island/range. The broader high-fjord comparisons and mixed-island stage comparisons elsewhere in this audit are visual/source attribution tests, not new physical fjord or whole-island candidates. Their missing full-complex proof is why this report does not recommend a medium or unrestricted physical rollout now. The detailed pilot note and all original numerical records remain under `notes` and `experiments/terrain_pilot_v1`.

No local test establishes full-sheet drainage, global island allocation, final pass accessibility or a new canonical generation. Interpolating a DEM to a finer working grid creates room for an algorithm; it does not recover new observations. A local visual gain would still need the relevant downstream stages and frozen author constraints.

## Three plans

| Plan | Physical work | Reused computation | Likely benefit | Cost basis and status |
|---|---|---|---|---|
| A Minimal recomputation | Complete intended 8K presentation; repair diagnostic scale/palette and run records; optionally correct KG's river count through F and downstream | All Stage C/D terrain and completed islands | Fairer inspection; compliance/reporting fixes; no claimed new mountain morphology | Existing preview render calls total 8.66 recorded minutes, not an 8K estimate. KG's recorded F call is 6.35 minutes, downstream total 14.09 minutes. The new 8K/assembly cost is unbenchmarked. Recommended now as the next plan, not executed here. |
| B Selective physical refinement | One high-value fjord/catchment and one final delta/mixed-island complex, progressing from late-stage/raw-fit reuse to one affected evolution tile only if justified | All unaffected tiles, sheet geometry, protections and calibrated terrain | Potentially better valley hierarchy, transitions and delta organization in specific places | Recorded seam/E/F/integrity/QA/render calls across all eleven sheets totalled 185.48 serial minutes, excluding review-site selection and hill-cap checks. An affected giant D tile can take 7.7–13.1 hours by itself. Budget one selected full tile rather than promising a cheap “local” change. Pilot results do not yet approve a rollout. |
| C Unrestricted recomputation | Redesign drainage/metric representation and process-specific terrain, then rerun affected or all sheets and downstream dependencies | Author geography, height rules, existing calibration/evidence; current outputs retained as baseline | Highest possible ceiling for new geomorphic detail, but benefit is unproven | Multi-day risk is real. Current mixed fresh/refit D calls sum to roughly 50 hours serially; that is neither a clean fresh baseline nor a forecast. Higher sampling and new solvers require a benchmark before a total estimate. Not recommended from present evidence. |

### Plan A execution and acceptance

1. Keep the completed candidate heights. Finish Stage H and the prescribed assembly/8K workflow when that run is ready; retain Polnaria's ruled polar reduction in assembly. No new mountain evolution is part of this plan. Verify that the 8K renderer samples the intended terrain sources and records its reduction method, rather than enlarging a preview or the coarse climate grid; retain native regional crops beside the world presentation.
2. Produce a locator plus fixed-kilometre native crop for each complex family. Keep equal-scale Earth comparisons, an unexaggerated neutral diagnostic, declared palette/exaggeration and one quiet control. Do not mistake intentional preview reduction for missing terrain.
3. Repair super-river records and review-site selection in a new producer. Add the KG per-sheet count and completed-count assertion. Preserve old and actual final mouth coordinates. If the count correction is selected, rerun F → integrity → routing QA → review/hill checks on KG, from the existing upstream terrain.
4. Attribute downstream red gates to specific cells and authorized changes. Review pass failures, conspicuous breach profiles and R107 cliff flags without widening scope into an automatic terrain overhaul.

Accept when the physical DEM hashes remain identical for presentation-only changes, scale labels match final panels, all river records locate their actual candidate paths, and any new F candidate receives the applicable final connectivity/protection checks, with inherited or authorized exceptions explicitly attributed and no new unexplained failures. A prettier render alone does not close a physical issue.

### Plan B execution and acceptance

**B1 Fjord or old-glaciated test.** Select one KT problem catchment and use Kethara as an existing successful control. Separate three possible causes: the taper/headroom contract, post-growth fitting, and the drainage skeleton. First inspect the preserved raw D field against its fitted field. If useful detail is already there, test a fit-only correction while meeting the ruled height profile; this avoids evolving mountains again. If it is absent, change the catchment method on a bounded complete drainage unit. A proposed continuous-direction or equal-distance-grid solver must be compared at unchanged physical time and uplift, not merely with more steps. Do not quietly reinterpret ADQ-136.

**B2 Mixed-island and boundary test.** Use ET island 25013 or an explicitly identified Kethara mixed island. Keep a successful volcanic/mountain sector, plateau blocks, plains, cliffs and canyon outlets in the same test. Compare the authored family masks before naming the mountain sector volcanic. Evaluate the whole island's plateau area/height and coastline, not only a scenic crop. Preserve the deliberate quiet-island allocation and authored geological exceptions. For geometric canyon support edges, change the generating support/taper or fit locally, not the whole mountain range.

**B3 Delta test.** Start at the final traced inlet and actual outlet, with the coarse model's discharge/boundary elevations. Use a finer nested delta/floodplain field only where needed for channel width, levees, interdistributary ground and mouth transitions. Require all intended branches to reach water with viable grades after integrity; carry a flow/sediment interpretation rather than accepting connected decorative lines. The present trial proves this instrumentation is cheap but has not proved meaningful visual improvement.

**B4 Reuse and integrate.** Resume only genuine unchanged checkpoints from copies of the archives. A changed global parameter or field path can invalidate every tile. Implement per-tile input-content hashes if the new field is local; prove unaffected tile outputs are identical. Never force an old signature onto changed inputs. Re-run the affected sheet's downstream chain because a local outlet is not a complete-basin proof. Preserve pass/peak/coast and plateau contracts, including the final raw gate statuses.

Proposed stopping rule: fund a single high-value pilot and at most one expensive tile, then compare it to the existing baseline before widening. Accept only a visible improvement in valley hierarchy or landform integration, no new geometric seams, preserved authored controls, and successful downstream checks. This plan is preferable to C if it establishes a gain; the tests here do not authorize its automatic deployment.

### Plan C execution and acceptance

The strongest unrestricted hypothesis is a more coherent multiscale physical construction: consistent local metric meshes, a less directionally constrained routing method, correlated erodibility/resistant strata tied to landform regions, process-specific glacial and volcanic treatment, and a separate sedimentary delta/coast stage. This would aim to create varied tributary hierarchy and lithological structure during evolution rather than adding final noise.

Continuous-angle routing over triangular facets is an established alternative to eight-neighbour selection, but it must be integrated into accumulation, incision, sediment routing, depression handling and validation together. A new final flow overlay cannot undo mountains already grown on the old drainage skeleton. [TauDEM method documentation](https://hydrology.usu.edu/taudem/taudem5/help/DInfinityFlowDirections.html) and [Tarboton 1997](https://doi.org/10.1029/96WR03137) support that method description, not a promise of better Cëaroi output.

Before any all-sheet run, use the same fjord, mixed island, large range, canyon and delta cases and a quiet control. Hold authored geography and measured output scale constant. Compare native and refined results after reducing them to the same physical sampling, test sensitivity to grid rotation and boundary placement, and inspect the resulting hierarchy, protected heights and final drainage. Add a mixed-island/volcanic-age and submarine-flank case once Stage H and marine inputs are complete.

Proceed only if the new method materially outperforms B and the existing terrain in those tests. Otherwise stop. More computation is not itself evidence of greater realism. No blanket new erosion time, global noise layer, or complete rebuild is recommended by this audit.

## Costs and preservation

Recorded runtimes are valuable because several previous “local” changes touched huge connected group tiles. The longest complete tiles in these records are approximately 7.7–13.1 hours; the saved current full D calls range from a 3.51-minute heavily resumed ET fit to 793.11 minutes on Maris. Do not extrapolate ET's resumed cost as a fresh-run estimate. A finer grid grows cell count quadratically and can alter timestep/convergence cost; there is no defensible universal multiplier without a benchmark.

All complete current candidate checkpoints are inventoried in the archives. This audit checked names and sizes, not a full checksum/replay of every checkpoint. Never point a new --work directory at the archive. Retain old candidate arrays, provenance, reports and plates; issue new generation IDs and a changed-input manifest for any future adoption.

No production terrain, canon file, release pointer or running island job was changed. New arrays are isolated audit windows and rejected/unaccepted experiments. No software was installed. Source snapshots and hashes, trial code, inputs/masks, results and failure notes are retained under this audit directory.

## How to review the evidence

Start with the native geometry comparisons, not the small overview contact sheets. The folder contains:

- `experiments/render_v1`: seven equal-scale presentation/neutral comparisons and source windows.
- `experiments/stage_transfer_v1`: six sites traced through five saved terrain stages.
- `experiments/delta_v2`: original/candidate/cut arrays, connected paths and before/after plates; v1 is the retained empty attempt.
- `experiments/terrain_pilot_*`: versioned bounded physical continuation tests, numerical checks and limitations.
- `evidence/visual_detail_*`: all 167 original review panels preserved for close inspection; reference/overview contact sheets and indices accompany them.
- `evidence/pipeline_*`: copied metadata and derived tables; `sources/snapshot_v1`: inspected code and authority documents as captured during the audit.
- `notes`: independent reviews, derivations, corrections and this report's development; `code`: reproducible helpers; `ARTIFACT_MANIFEST_v1.json`: hashes of the final audit artifacts.

The full 8K world presentation, complete Farhold islands, final marine relief, new L8 routing/climate consequences, whole-inventory plateau retention and full production validation are not claimed by these local tests. No habitability/canon figures changed. Any adopted physical change must rerun or explicitly assess its downstream hydrology and other affected layers before those figures are updated.
