# Initialization selection repair, 14 November 2026

Serves S1: repair the initialization flattening exposed by the saved full inland
frame, on the shortest path to generated50 m Lishan/Palantine terrain. The author
asked to proceed with fixes. This pass uses existing resources and generates no
new real terrain or styled layout. Manifestv6 and full LP holds remain unchanged.

## Diagnosed mechanisms and rejected shortcut

The saved request needs at least46.332611 m error from its raw bounds, while its
recorded feasible bracket is73.048019 m. Thus outlier clipping alone cannot
explain the real result. A separate analytical outlier changes96 remote cells
despite a known feasible clipped request. That coupling is real but is not
changed in this repair: forest search and the original request remain intact.

The fixed-forest branch fixture proves root-first selection can raise an entire
upstream subtree to satisfy a downstream request. Reversing the traversal lowers
mean bias, but the33x33 fixture's median slope deteriorates from0.118593 to
0.018106 degrees. That shortcut is rejected and retained as negative evidence.

On the same forest and closed intervals, the independent Clarabel quadratic
oracle reduces squared request error from811.338197 to550.866585 m2. Its feasible
float32 realization has550.869104 m2 error, mean upward bias0.163749 m instead
of0.436615 m, and median slope0.174099 instead of0.118593 degrees. Demeaned
perturbation variance is lower,0.338842 instead of0.450402 m2; improvement in
error/bias/median slope is not a claim that every measure of detail improves.
The unchanged requested surface has median slope0.618855 degrees, so constraints
still remove substantial detail. All1089 cells drain; fixed controls and bounds
are exact. Float32 feasibility correction is at most0.000022889 m here.

## Opt-in implementation and verification

The existing requested-path projector now offers bounded_tree_l2 selection.
It pools conflicting requests over the retained tree using original target sums,
closed bounds and stable minimum-frontier ordering, then restores exact float32
feasibility. This changes only final height selection. It is not a new drainage
framework, a new forest search, a full-grid sparse solve or an exact float32
optimizer. Continuous fixed-forest least-squares fitting and morphology acceptance
remain distinct. The bounded extension and numerical implementation are checked
independently of the [tree-pooling reference](https://web.eecs.umich.edu/~qstout/pap/StrictIso.pdf),
section4.1. The initial design's section4.2 citation is corrected separately.

Version145 comes from a patcher, changing exactly the two projection selection
arguments in v144. The existing adapter selects it only for the explicit
bounded_l2_witness recipe and binds every called code identity. Old recipe
approval cannot release this method. Existing default/null outputs remain
bit-identical. No frozen producer or manifest identity is rewritten.

All43 small comparisons against independent Clarabel optima pass, including
branching, chains, multiple roots, unequal drops, active bounds and fixed interior
nodes. A262144-node abstract forest passes exact float32 bounds and every edge
drop; its warmed pooling kernel takes0.038883 seconds. This is not real-frame
timing. Named arrays plus returned vector use72 bytes/cell plus256 bytes, or
854221288 bytes at the inland size, excluding existing callers and runtime.
No large sparse quadratic program is proposed.

Six new regressions verify branching/bound optima, pool ordering, representable
positive drops, null/default equality, determinism, infeasible/input refusal,
the complete metric constructor, stored22-field readback/resume and recipe/code
custody. Independent read-only design/code review found no actionable issue.
The full local suite passes421 tests, zero skips. All10948 pre-run identities
and the complete file set match. The prototype's function bodies match production
exactly after excluding comments/docstrings. Hosted Actions were not used.

## Readiness and next decision

Implemented and locally tested: the new opt-in selector and its existing-pipeline
integration. Analytically supported: fixed-forest fitting, exact constraints and
the small-fixture improvement. Not verified: new real-frame performance, visible
morphology, unchanged reference-range success or novelty. No new terrain is
scientifically validated or author-accepted. The eleven banks across nine held
classes, final shoreline and marine construction remain separate LP blockers.

The [prepared comparison](evidence/ib14/NEXT_ROUND_PLAN.json) requests one terrain
attempt and one R117 review layout, using500 seconds and1.3GB from existing
resources. It preserves the11.86-million-cell frame, controls, source targets,
seed, grades and local adjustment/cut bounds. The420-second candidate cap has
96.68 seconds above the prior323.32-second completion. This is a bounded allowance,
not a runtime promise. Verification45 seconds and rendering20 seconds are based
on prior32.78/7.52-second measurements. The same16GiB owner and24GiB available-host
preflight apply; four CPUs and one numerical thread remain. One candidate, no
automatic retry or replacement layout. Full LP remains held. Approval is pending
and no attempt/layout credit has been added.

Evidence: [solver and scale verification](evidence/ib14/pooling_r1/out/VERIFY.json),
[integration proof](evidence/ib14/INTEGRATION_PROOF.json),
[local attestation](attestations/20261114_ib14_local.json).

## Closed resources

Seven owners closed without failure. Charged **193.682632000 processing seconds** and **10,538,691 bytes**. Remaining **524.30 seconds and 1,823,906,266 bytes**. No new credits, terrain attempts, layouts, source admissions, deletion or move. Attempts19/19; layouts196/allowance156 retain the historical40 overrun. The proposed500 seconds and1.3GB fit the current balance; only one attempt and one layout need approval. Wall-clock since reservation: 1317.508 seconds. Files inventoried: 237.
