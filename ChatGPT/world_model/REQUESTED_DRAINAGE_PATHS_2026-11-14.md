# Requested terrain guides bounded drainage paths

The v143 component route removes the compulsory incidental baseline receiver directions that caused the held v142 terrain to develop horizontal stepped valleys. Actual fixed heights, declared outlets, local displacement and cut budgets remain hard bounds. The implementation now chooses a numerical receiving forest from the requested terrain within those bounds. It does not repair or replace either saved failed candidate, and does not release the full Lishan/Palantine build.

## Method and limits

REUSE CHECK: `drainage_contracts.py` already supplies inward-rounded float32 intervals and feasible selection on a given forest. `cearoi_erosion_v4.py` supplies the established heap and physical edge-length kernels, but its flood has no cell ceilings and finalizes cells when queued. The repair extends those assets with an interval flood that finalizes cells when removed from the queue, allowing unequal edge costs and alternative paths. `l3_plains_stage_v143.py` is generated through the existing patcher convention from v142; only the opt-in constructor changes. The existing component adapter and journal remain the execution path.

For each candidate path, the height extension is monotone and strictly positive. The smallest feasible label can therefore be finalized in height order. An extension above a cell's upper bound is discarded, without discarding other paths into that cell. Every accepted non-outlet has a lower parent already finalized. Finite strictly decreasing raw routing must terminate at a declared outlet. An independent synchronous path-relaxation calculation checks the minimal labels, including impossible fixed-height cases.

After proving feasibility over the full allowed intervals, a 32-step bounded search narrows a uniform error bracket around the float32 requested field. It retains a feasible certificate at every accepted step, then uses the existing two-sided closure and selection on that forest. A feasible requested field is preserved exactly. This is a finite numerical search, not an exact optimum, a physical erosion model, or a morphology/novelty acceptance criterion. Fixed-control requests are replaced by their exact required heights before measuring request error. No smoothing or source-target adjustment is used.

The local grade target stays explicit. As before, an edge descending in the origin may use half its available fall when that is below the target; other directions use the physical target drop. That fallback supplies a positive local certificate without compelling the original direction. There is no universal 0.005-grade claim. Initialization and carving select their own forests and retain both in the journal. Final terrain never exceeds the initialized height; relaxing a requested cut remains separately disclosed.

## Verified analytical results

- The temporary graph proof matches independent synchronous relaxation on 160 cases, including 141 infeasible cases. A competing fixed-anchor example succeeds through an alternative path and fails when that route is removed.
- The identical-field regression preserves a feasible north/south trough exactly; the old compulsory baseline projection changes that same request by more than one metre. At least one chosen edge runs uphill in the incidental baseline, proving that those directions are no longer mandatory.
- Independent checks on a temporary 121 by 131 spherical fixture verify drainage for all **15,851 cells** and preserve all **501 fixed controls**. Initialization and final carving each retain **15,720 checked witness edges**. Of these, 392 initialization edges and 45 carving edges run uphill in their respective origins while descending in the constructed output.
- Independent great-circle nearest-control distances verify the complete local taper budgets. Initial displacement is at most **10 m**, total cut at most **4 m**, and final conditioning raises are zero. The fixture retains **98.9074%** of requested perturbation RMS; maximum relaxed requested cut is **3.236298 m**. These values describe this fixture only.
- Historical default output is bit-exact. The existing real-unit route and pre-constructor full-size hold remain unchanged. The journal retains requested and realized stages and both receiving forests.

The fresh complete Windows local suite passes **410 tests, zero skips**, with Clarabel required, in 109.87 suite seconds. All **10,942** pre-run input identities and the exact file set still match. [Local attestation](attestations/20261114_rp14_local.json). The 180-second job allocation is below the author's 300-second ceiling. No hosted or new Linux run is claimed.

## Next review and unchanged source gates

The next proposal is one saved 65,536-cell component attempt and one R117 comparison layout using the existing corrected spherical chart, controls, scalar targets, seed and physical limits. Only the selected producer/code identities change. The exact profile and plan are retained under `evidence/rp14/prepare_r1/out/`. The proposal uses 90 seconds and 100 MB from existing resources, with no additional time or storage requested. Both the terrain-attempt and layout allowances are exhausted, so those two items require approval. No automatic retry or replacement layout is included.

The comparison must inspect the horizontal terraces, channel direction and segment lengths, relief/slope/Hurst measures, requested versus realized cuts, fixed controls and complete raw drainage. Compare the identical requested initialization field against br14; later carving requests can differ because initialization changes. A numerical improvement does not establish an acceptable visual outcome or novelty. The saved v142 candidate and layout remain preserved.

Death Valley remains five complete mixed-context windows plus partial W1, totaling 5.8425 km2 within one landscape. It is not a qualified D11 bank. The eleven missing-bank qualification gates, manifest v6 limitations, authored geography, full inland drainage failure and full LP hold remain. This engineering repair requires no additional source acquisition.

## Closed validation and resources

All six owners closed successfully. Total processing: **133.091695200 seconds**; **153.36 seconds and 3,079,176,312 output bytes remain**. 410 local tests pass with zero skips; all 10,942 input identities and file set match. No hosted run, terrain attempt, layout or source admission. The one-attempt/one-layout proposal is pending and uncredited; it requests no extra seconds/storage. Attempts16/16; layouts194/allowance154 preserve the historical40 overrun. No files deleted or moved.

Wall-clock since reservation: 449.142 seconds.
Compute and disk consumed: 133.091695200 owned seconds; 8,473,765 conservatively inventoried bytes.
Files inventoried: 185.
Product value: removes the demonstrated compulsory-direction defect while retaining drainage/control/bound guarantees; the next single comparison can judge morphology before any full-size proposal.

Publication reconciliation: one sandbox-refused read-only launch was retained and conservatively charged one second. No test or scientific rerun. Current balance: **152.36 seconds and 3,076,127,736 output bytes**. The original close remains preserved in publication/before.

Wall-clock: see original close and timestamped publication reconciliation.
Compute and disk consumed: 133.091695200 owned seconds plus1 administrative second; publication adds 3,048,576 conservatively inventoried bytes.
Files inventoried in publication reconciliation: 17.
Product value: passing repair and unchanged source evidence are ready for publication; no extra time/storage request.
