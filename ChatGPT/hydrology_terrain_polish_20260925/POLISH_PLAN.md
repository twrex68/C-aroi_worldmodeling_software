# Plan: a bounded L8 ↔ L3 finishing loop

Proposed 2026-09-25 in response to the author's request for a final hydrology/topography polishing pass. This document designs the pass; it does not run it or adopt new terrain. The companion POLISH_INSTRUCTIONS.md is the copy-ready operating instruction set. POLISH_CONTRACT_TEMPLATE.json supplies proposed pilot limits, explicitly distinguished from existing author rulings.

**Purpose.** Make rivers, lakes and surrounding terrain agree as one natural-looking landscape. Allow modest local incision, deposition, rerouting and shoreline/interface repair to stand in for the unresolved long-term adjustment of drainage. Preserve the major geography and the numerical interfaces used by the other layers. This is a constrained landscape-consistency operation, not a simulation of millions of years or a claim about the age of a landform.

The operating loop is:

`frozen baseline → route and diagnose → propose local repairs → edit terrain/water geometry → reroute and recompute affected L8 balances → compare all interfaces → accept or roll back → diagnose again`

**1. Fit the pass into the existing build.**

Run it at the end of an L8 solve, after the terrain-changing mountain, glacial, plains, cliff, canyon and super-river stages. It can run first on the pass-2 forcing to expose defects and prepare a candidate. Repeat and certify it against the final approved forcing after climate pass 3. Changes to forcing, large-scale terrain or the partition invalidate a previous certification. The R94–R99 large uplifts and canyon construction remain structural work before this loop, not changes smuggled into the polishing budget.

The final artifact is a matched pair: a new detailed L3 terrain/partition generation and a new L8 generation derived from it, with a shared release identity. Keep the baseline immutable. Maps, globe, terrain queries and river overlays all consume the accepted pair. Derived displays must be refreshed; this is separate from rerunning unchanged ocean/climate simulations. Any already-existing local hazard product that reads the edited terrain or rivers must be regenerated or marked stale, not declared unaffected by assumption.

**2. Reuse existing capabilities, fixing the input interface first.**

| Existing work | Reuse and required adaptation |
|---|---|
| R75-5 mountain-valley breaching | The author already directs mountain valleys to drain through passes instead of becoming wholesale lakes. Use its candidates and exceptions, then realize qualifying exits in the physical terrain. Do not breach every depression simply because it is surrounded by mountains. |
| `c1_l8_route_sheet_v16.py` and `cearoi_route_v3.py` | Retain one-way lake gates, reservoir nodes, annual/seasonal mass accounting, storage routing, graph checks and the authored exceptional systems. Expose diagnostics and the actual terrain repairs implied by the routing copy. |
| `cearoi_sheet_geom_v2.py` | Reuse the native metric geometry, but replace implicit version selection with explicit frozen inputs for this pass. The inspected helper still points to older v14/v16 heights and older partitions; the existing driver's climate `--freeze` alone does not select new native terrain. |
| Stage F and existing channel routines | Reuse course and valley-shaping components where appropriate; validate each result against the final active flow network, including its junctions. Keep stable per-feature seeds. |
| Existing protection and exception ledgers | Split authored constraints from accidental implementation barriers. Do not let a synthetic restoration band automatically defeat the very repair the pass is meant to make. Conversely, never silently unlock an authored sill, fall, divide or shore. |

Create a versioned adapter that takes explicit terrain, partition, lake table, drainage graph, climate freeze, protection mask and policy paths. Log resolved paths and hashes; refuse mismatched shapes, registrations, feature IDs or missing dependency entries. Do not select a producer merely because it has the highest version: the old water-balance v3 was a declined calibration branch.

**3. Define “minor” by geometry, topology and consequences.**

Routine repairs may proceed without a question for every reach when they satisfy the adopted contract. The user's requested flexibility is operational within that envelope. Previously approved exact features remain protected unless the author explicitly extends the envelope to them.

| Repair class | Permitted local freedom | Boundary of the polishing scope |
|---|---|---|
| Channel continuity | Cut a narrow false sill; grade a reach across a terrain-class seam; remove a shallow artificial pit; connect a tributary to its receiving channel. | No wholesale mountain lowering or new major gorge. Preserve upstream/downstream anchors, valid falls and basin destination. |
| Channel course | Move a short derived reach within its valley, join it to an existing lower route, remove grid stair-steps, or let a tributary escape a synthetic transition ridge. | No capture across an authored/major divide; no new receiving sea, terminal basin or major lake. |
| Minor internal capture | Allow a small tributary/subcatchment to switch between branches that reconverge within the same approved major basin and before a protected lake/control. | Measure transferred area and seasonal flow. No major watershed or lake-supply reorganization just because the terrain cut is shallow. |
| Valley shaping | Add tapered banks, a small alluvial floor or shallow local infill to remove a seam and integrate a repaired channel. | No broad smoothing, new parallel berms or blanket filling of mountain valleys. |
| Lake interface | Align an inlet with the actual shore; reopen an already-authorized outlet; grade its immediate approach and departure; correct a derived edge sliver. | Preserve lake identity, authored islands, freshwater/terminal status, legal receiving system and any explicitly ruled water level/sill. |
| Derived lake adjustment | Adjust a small unprotected derived lake's level, local shoreline or connection only where water balance, storage and all cross-layer interfaces still pass. | No creation/removal/merger/splitting of an authored lake, new ocean connection, or release of the R93 infilled trough-lake candidates. |

A true terminal basin, a lake with an authorized spill regime, an authored waterfall and a declared aquifer connection are successful drainage endpoints/structures, not artifacts. A raw bed depression can be a valid pool; review the model's routing/water surface rather than demanding that every bathymetric bed pixel decrease downstream.

**Suggested pilot limits.** These are proposed engineering controls, not inferred Earth constants, approved canon or demonstrated safe thresholds. Evaluate them once on the pilot before adopting them; tighten them if the interface checks require it. No parameter sweep or full build is authorized by this document itself.

| Control | Proposed starting envelope |
|---|---|
| Routine terrain correction | At most 25 m lowering or 10 m raising per location relative to the immutable pre-polish terrain. |
| Larger local transition escape | Up to 100 m lowering over at most 10 km of newly cut barrier, only with a diagnosed artificial obstruction, existing valley/saddle evidence, and the same downstream receiving system. Review these candidates explicitly on the pilot and thereafter in the normal batch plates. |
| New excavation length | Routine also limited to 10 km per connected repair. Long course relocation can use an existing valley, but cannot evade this limit by breaking one trench into many repairs. |
| Footprint | Excavation and bank transitions remain within the diagnosed valley corridor. Proposed cumulative modified area: no more than 1% of any affected upstream-model terrain cell. All other footprint checks still apply. |
| Small internal catchment exchange | No more than 1% of the receiving approved major basin's dry area, cumulatively; exclude protected lake/control contributions. No change of major basin destination. |
| Unprotected derived-lake level | At most 2 m cumulative adjustment, only if its area, storage/outflow and upstream-layer interface tests pass. This allowance does not modify an authored level or authorized sill. |
| Shoreline motion | Stay within the latest approved Stage G displacement/area allowance, with no protected island or outlet loss. Upstream lake-fraction invariance may impose a much tighter limit, including no raster-mask change. |
| Pass budget | At most 5 accepted repair batches before review of any unresolved/stalled cases. Budget exhaustion is not convergence. |

All limits accumulate from the same baseline. Track total changed area, total absolute earthwork and cumulative cut/fill per cell/reach/basin. Never reset the budget each iteration, offset opposite-signed changes to hide work, or split a large intervention into small nominally legal ones. These are ceilings, not targets; prefer the smallest successful change. Resolve widths in physical metres/kilometres, with the actual local raster geometry. If a plausible channel is sub-grid, do not excavate an enormous raster-cell-wide trench to depict it. Use an existing supported sub-grid representation or prototype a bounded regional patch shared by routing, rendering and queries; otherwise set that case aside.

**4. Freeze an interface contract for the other layers.**

“Small height change” and “same global mean” are not sufficient. Enumerate the actual consumers and reproduce their input-building transformations for the baseline and candidate. Hash the unchanged products and compare the candidate-derived arrays. Keeping an old file on disk is not proof that the new terrain would reproduce it.

| Interface to preserve | Required comparison |
|---|---|
| L0/L2, registration and identities | Constants, geology, transforms and stable feature IDs unchanged. |
| L4 ocean geometry | Ocean/land connectivity, coastal boundary, bathymetry, straits and sills unchanged; no new lake–sea contact. |
| L5/L6 terrain forcing | Recompute every consumed terrain representation: coarse elevations and any barriers, gradients, roughness or other terrain summaries actually read. Require array equality under the established deterministic arithmetic tolerance, not merely a similar mean. |
| L6 lake/recycling feedback | Rebuild per-cell lake/wet-area fractions and the evaporation/recycling fields actually supplied upstream. Require equality for the strict no-impact mode. A small lake-area change can fail this check. |
| L7 and forcing release | Existing temperature, precipitation, winds, ocean and classification arrays retain their hashes; the candidate must also pass the input-equivalence tests above. |
| L8 water production | Recompute affected elevation/water-class combinations and lake losses/storage against fixed atmospheric forcing. Native elevation-band crossings can change runoff. These L8 changes are allowed only within the contract and must also pass any L6 feedback comparison. |
| Receiving waters/boundaries | Preserve lake/control inflows and annual plus phase-resolved export at any boundary that another layer actually consumes. Compare individual receiving locations as well as global totals. Unconsumed changes are still reported for fidelity and future coupling. |

Use strict interface equivalence for the final “no other-layer rerun” release. Numerical tolerance must come from deterministic replay/precision, not a newly chosen physical tolerance. If an input lacks an equivalence test, its impact is unknown and the candidate is not certified. A declared bounded-impact mode can be proposed separately when exact invariance is impractical, but it cannot be silently substituted for the user's no-impact requirement.

If a local cut changes a coarse mean, a constrained local redistribution may be considered only where it also creates a plausible alluvial/valley-floor adjustment. It must not raise ridges, dam neighbouring streams, change barriers or undo the repaired thalweg. Verify every interface again afterward. If no plausible equivalent correction exists, reject the candidate; do not manufacture hills merely to make the averages match. A refinement representation that preserves coarse cell integrals is another possible implementation, but must still pass all non-mean interfaces.

**5. Diagnose before editing.**

Review at four checkpoints within each L8 run: before conditioning, to identify raw barriers and valid depressions; after routing, to check connected reaches, junctions and destinations; after lake/storage balance, to distinguish geometric defects from water-supply problems; and after the finishing loop, to certify the matched result. Queue proposed edits during these checkpoints. Apply them between complete solver passes as transactions, rather than changing elevation underneath an active routing or storage calculation.

At the start of every pass, save the physical terrain, conditioned routing surface, their difference, receiver graph, catchments, lake/reservoir graph, discharge by phase, water masks and all gate results. Build an issue catalogue with stable IDs and causal evidence:

- positive artificial barriers or repeated reversals along a declared through-flow reach;
- streams ending at mountain/plain, tile, conservation-block or protection-mask transitions;
- large conditioning fills concealing an absent outlet or route crossing a ridge;
- tributary endpoints missing their trunk, inlet or lake port;
- raster-aligned courses, meander shortcuts, disconnected distributaries and channel/valley disagreement;
- lake-edge rings, stray wet slivers, inlet bypass, invalid spill direction or unexplained split/merge;
- local postprocessing that changed a valid river profile, confluence or shore.

Classify each as numerical roughness, construction artifact, legitimate landform, authored exception, or unresolved physical/canon choice. Use before/after stage fields and the existing rulings as evidence. A filled-DEM difference is a detector, not automatic permission to remove all depressions. Do not solve precipitation/evaporation defects, deficit lakes or unresolved storage convergence by carving an outlet that makes a diagnostic disappear.

**6. Construct and choose a repair transaction.**

For each confirmed artifact, set an upstream anchor, downstream anchor/receiving water, fixed neighbouring divides/ports, an allowed corridor, a maximum repair envelope and a downstream impact boundary. Evaluate a short deterministic set of candidates: keep terrain and move the derived course; breach the false barrier along a low-cost saddle/valley path; fill a shallow artificial pit; or combine a modest cut with a modest local floor adjustment.

Rank candidates lexicographically: satisfy authority/protection and hydrologic topology first; satisfy cross-layer invariance and cumulative budgets next; resolve the diagnosed defect; then minimize disturbed area, cut/fill volume and departure from the local landform. Use normalized, documented costs if a least-cost search combines these quantities. A straight line or the nearest coastline is not automatically the best outlet. Do not cut through a high real ridge because the route is short.

Grade the channel between anchors using physical along-course distance and the local water/bed representation. Match tributary elevations at confluences; connect to a lake's surface or authorized outlet control without changing the lake by accident. Preserve real knickpoints/falls, and avoid both staircase artifacts and universal linear ramps. Taper valley walls and banks into the surrounding terrain, respecting the existing V-valley, glacial trough or alluvial setting. Persist the actual geometry in the new terrain representation; routing-only burns remain explicit provisional diagnostics until terrain and map agree.

**7. Reroute the complete affected system and accept atomically.**

Recompute routing from the candidate physical terrain and supported water controls. Reapply only legitimate numerical conditioning; measure the residual, rather than hiding it. Recalculate relevant runoff combinations, lake balance and periodic storage, tributary discharge, stream order and receiving-water exports. Preserve the original forcing and compare its hashes.

Local rerouting is an optimization, not an assumption: include all changed contributing areas, potentially captured neighbouring slopes, complete affected lakes and the downstream network through the first invariant boundary. Match halo inflows/outflows against the global graph. If influence cannot be bounded safely, reroute the whole sheet. Perform a full-sheet verification after each accepted batch; the final certification checks cross-sheet/island/stitch interfaces as well.

Accept terrain, channel geometry, lake metadata and L8 outputs as one transaction only when all gates pass. Otherwise keep the rejected candidate and reasons, and restore the previous accepted state. Adjacent/overlapping repairs share a budget and must be reconciled before application. Preserve all candidates, including no-change alternatives and failed fixes.

**8. Use separate physical, topological, cross-layer and visual gates.**

| Gate | Acceptance evidence |
|---|---|
| Physical continuity | Every repaired through-flow reach has a physically represented connection to its anchors/receiver; residual conditioning is small, explained and within the policy. No unexplained ridge-crossing or hidden substantial routing trench. |
| Network topology | Directed graph acyclic; all intended tributaries joined; valid terminals retained; major destinations/protected lake order unchanged; no unintended captures. Deliberate anabranches can diverge and reconverge but require explicit water allocation, not duplicated discharge. |
| Lake consistency | Inflows can enter, outflows use legal controls; surface and shoreline agree; identities/islands/seals hold; annual and seasonal storage/mass accounting closes. No fake climate-supply fix. |
| Conservation | Full annual and phase balances, including storage change, lake rain/evaporation, authorized external inflow, terminals and aquifer export. Do not normalize an unexplained residual away and call it conserved. |
| Budget and protection | Cumulative edit limits hold; authored protections match; no masked-out failure from a denominator that excluded the repaired cells. |
| Other-layer invariance | All declared consumers' candidate-derived interface arrays pass, with immutable upstream output hashes unchanged. |
| Natural form | Rivers occupy connected valley floors; bends fit the valley; cuts have plausible shoulders and tributaries; lake edges and outlets join smoothly; no combing, pits, rings, seams, parallel trenches or identical decorative bends introduced. |

For every accepted repair family show a before/after terrain crop, actual river overlay, difference map, longitudinal profile and relevant cross-section. For lake fixes show the complete lake and its inlet/outlet graph, not just the repaired pixel. Add basin/continent views, transition sites and worst-impact cases. Use the previously indexed hydrology maps and matching terrain references at an honest ground scale. Keep rendering settings constant for comparisons.

**9. Stop at a demonstrated fixed point.**

After the last accepted batch, rerun the detector and all acceptance checks. Completion requires no unresolved automatic-scope defects, no new defects, stable lake/control states, and a verification pass that proposes no further accepted geometry changes. Replaying the accepted repair ledger on the baseline must reproduce the result; rerunning the polisher on the result must make no further changes. Report residuals and quality changes per pass, not just the final best image.

If a repair oscillates, reverses a previous patch, exhausts a budget or requires a larger watershed/lake/terrain change, preserve the last valid state and put that case in an exception report. Continue independent qualifying repairs. The author reviews a concrete set of unresolved larger choices at the normal gate; there is no need to ask again for every routine correction covered by the adopted policy.

**10. Implementation work packages and pilot.**

1. **Input/consumer adapter:** explicit native terrain/partition/graph inputs; baseline freeze; consumer interface inventory and replay comparisons. Deliver a null run that changes nothing and reproduces current L8 behavior on the selected baseline.
2. **Read-only diagnostics:** issue catalogue and plates from raw terrain, conditioning, graph and lake balance. Include the Ela Tarëm raw-profile cases identified in the prior review and the existing R75 mountain breaches. Resolve any already-known L8 accounting defect before using that calculation as a gate; do not treat the polish as its fix.
3. **Bounded patch operators:** local course relocation, least-change breach, shallow fill, graded confluence and lake-port repair. Add cumulative budgets, protected-feature checks and transactional rollback.
4. **Pilot cases:** a mountain-valley exit; a foothill/plain false sill; a tributary junction/meander shortcut; an authored lake inlet/outlet with islands; a derived lake edge; a real terminal basin that must remain closed; the Riftlands exception; and a high-latitude/tile-seam case. Exercise at least one knowingly over-budget repair and one shallow cut that would capture too large a basin: both must be rejected.
5. **Integrated verification:** route–patch–reroute on LP and Ela Tarëm with fixed forcing, then complete-sheet interface, water-balance, visual, replay and no-further-change checks. This verifies the loop before the eleven-sheet and world-island rollout.
6. **Release:** publish matched physical and L8 generations, updated shared relief/river displays, issue disposition, interface certificate and source/code/seed provenance. Certify again after any pending climate or structural terrain update.

Benchmark the bounded pilot before estimating full rollout cost. Existing efficient routing and geometry kernels should be reused; installing a new GIS package is not a prerequisite. Do not start a large sweep or rerun the million-year landscape-evolution stage as part of polishing.

**11. Deliverables and audit record.**

Persist: `baseline_contract.json`, `consumer_interfaces.json`, `issues_before/after.json`, `repair_ledger.jsonl`, per-pass terrain deltas and masks, lake/control tables, actual channel graph and phase flows, conditioning-difference maps, interface comparisons, water-balance reports, visual plates, rejected candidates and `completion.json`. A repair entry records cause, authority, baseline hashes, stable IDs, operation, anchors, corridor, cut/fill/footprint, transferred catchment area, before/after receiving flows, lake changes, all interface results and final status. Every producer runs through the existing tracked wrapper, writes provenance, uses the project seed service and creates a new generation. Refresh the generation registry and pass the accepted pair to the integrator for the current-state pointer.

**Basis and limitations.** This extends the physical-detail intent of [R82](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-09-24_R82.md>) and the drainage precedent in [R75](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-09-23_R75.md>), under the author's present request for a bounded two-way loop. The old R75 routing-copy-only implementation is retained as a historical baseline, not as a reason to keep new accepted physical repairs invisible. Named-feature protections and the latest R93–R99 decisions still govern. The [previous fidelity review](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/terrain_fidelity_review_20260925/REVIEW.md>) supplies the observed terrain/routing mismatch; its [image index](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/terrain_fidelity_review_20260925/REFERENCE_INDEX.md>) supplies the visual targets.

The inspected [L8 driver](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/c1_l8_route_sheet_v16.py:262>) loads native terrain through the older geometry helper, uses 50 m native elevation bands in the water calculation, and preserves routing-copy burns. The [lake-field producer](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/c1_l8_lake_field_v1.py>) and [S10 record](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_S10_COMPLETE_RECORD_2026-09-23.md>) establish that lake area and evaporation can feed upstream. The [earlier hydrology audit](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/environmental_gap_audit_20260923/reviewer_terrain_hydrology.md>) identifies accounting/forcing issues to check against the subsequently repaired implementation; this proposal does not claim those older findings remain unfixed in every newer branch.

As methodological support, [USGS conditioning guidance](https://www.usgs.gov/ngp-standards-and-specifications/elevation-derived-hydrography-data-acquisition-specifications-15) distinguishes artificial obstructions from real sinks and requires agreement between a conditioned surface and its flow network. [Whitebox's breach method](https://jblindsay.github.io/ghrg/Whitebox/Help/BreachDepressions.html) describes selecting non-straight breach paths by the terrain change they require. These support constrained repair as a method; their terrestrial data thresholds are not imported into Cëaroi. The proposed limits and work packages above remain to be validated on the project's pilot.
