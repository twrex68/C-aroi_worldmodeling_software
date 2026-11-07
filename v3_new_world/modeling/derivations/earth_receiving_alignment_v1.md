# Receiving-profile placement proposal

2 November 2026; Stage F81, opt-in preparation, not a physical erosion law.

Reuse: F80 saved connected GIS seed and six-reference context; S23 registered
geometry; the existing stable SS1 seed module. No source resampling or new engine.

Given seed height z in metres, a qualified receiving anchor p with height H,
and analysis centroid c, let u be the unit horizontal direction p to c. Use the
registered local metric (metres per row/column); d = (x-p) dot u, in metres.
All analysis cells must have d > 0. Set b = H-z(p), and

    a = max(0, max_analysis ((H + clearance - z - b) / d))
    aligned_z = z + b + a*d

Then every analysis cell meets the receiving height lower bound, and the anchor
is unchanged when its measured height is supplied. Clearance defaults to zero:
this deliberately proves only vertical feasibility, not a downstream slope.
There is no tuned slope, clipping, smoothing kernel, box-edge taper or sweep.
The smallest admissible nonnegative grade follows directly from the inequality.

A linear plane has zero second differences. Source landform curvature is
therefore retained up to floating-point error, but gradients, relative heights
between distant points, divides and flow topology can change. Compare all six
references visually and across scales. Local detail alone is not enough.
Hydrology, boundary continuation, natural receiving joins and source-copy/reuse
remain separate mandatory checks. This cannot authorize first-step erosion.
The outer numerical ring can change; it is not authored terrain. No external
terrain array changes, and any actual authored-control overlap refuses this
method pending the author's concrete decision.

Constant whole-bed translation preserves all relative elevations but translates
the receiver as well; it cannot alone demonstrate a join. Local filling risks
flattening valleys. Longer connected carving remains a valid production option,
but needs qualified complete support. The author is indifferent to pilot choice
and explicitly requires production to vary short and extensive connections.

F81 orders eligible preparation options using SS1 keyed randomness, independent
of input-list order. Equal random ordering is an implementation default, not an
authored quota. Record the measured physical extent and realized seed; qualify
each actual result and audit the regional length/method distribution. The pilot
explicitly selects alignment. Production alternatives and rollout are not yet
implemented/qualified by this entry point. One option never proves diversity.

Reproduction: make_plains_stage_v81.py and the bounded alignment qualification
record named in the current LP repair plan. The full chain remains gated until
the actual saved field passes receiving, morphology, novelty and author review.

## Connected profile continuation (F82 preparation)
The saved source-gradient energy already used by F24–F81 is reused unchanged.
The optional preparation computes the installed single-cell-width excavation
volume proxy to choose a receiving tree; this width is a cost convention, not
a claimed final channel width. Source raw-D8 pits reached from the full analysis
supply the tree endpoints. Their complete paths to the measured receiver form
the numerical profile constraints. Other source branches are not replaced by
a new procedural valley generator.

The source-gradient solve minimizes the sum of squared deviations from the
saved desired cardinal height differences, holding the connected profile and
receiver. Its correction is discrete harmonic away from those constraints;
therefore neighboring terrain adapts rather than leaving a one-cell notch.
This is a numerical preparation, not landscape-evolution physics. It can still
produce implausible broad slopes, alter divides or leave raw pits and must be
judged by the full saved six-source/multiscale/context checks and a new render.
No author-defined feature may be touched silently.

The existing integrity numerical grade, 0.001 m/km, supplies strict descent;
it is not a calibrated river gradient. A further single broad plane supplies
only the headroom required by complete receiving paths, including source pits
just beyond the original native analysis footprint. For path length L_p to the
anchor and projected distance d_p, the added grade is the nonnegative maximum
of (H + epsilon*L_p - z_p)/d_p. All d_p must be positive. The one representable
upward increment protects roundoff. Then a topological pass applies
cap_down = min(cap_down, cap_up - epsilon*step_length); it yields a cut-only
profile on the repositioned bed while keeping the receiving height H exact.
This is not evidence that this particular graph is geographically optimal.

Only the receiver/profile are held in the gradient solve. The numerical outer
ring is not promoted to authored geography. Actual upstream influence, receiving
continuation, lateral valley organization, floors, source fidelity and novelty
must be rechecked. A zero solver exit does not permit erosion automatically.
A durable pre-solve checkpoint retains exact profile and desired-gradient inputs.

## Qualification failure: do not use the numerical profile as terrain

F83 corrected receiving-placement order and saved a profile without launching
the gradient solve. Independent readback of that exact checkpoint found
123,654 of 221,570 edges (55.8081%) at the numerical 0.001 m/km grade, with a
44.69384-km uninterrupted run. The cut-only lower envelope propagates one low
upstream height downstream; source-gradient continuation around it cannot
restore the longitudinal geometry that those hard constraints have removed.
This is a method defect, not evidence that the author-approved alignment lost
detail. F84 blocks this entry's terrain solve before allocation. Its diagnostic
path remains bit-exact; historical F82/F83 evidence stays preserved.

The six approved footprints supply measured raw headwater profiles and longer
candidate valley courses. The latter span 8.746–19.891 km with end-to-end grades
0.452–3.538 m/km. Routing-only conditioning identifies those courses; heights
are sampled from unchanged GIS. All six longer courses are cut by footprint
boundaries and have some raw uphill samples, so they are not complete verified
river systems or direct calibration of 40–105 km Cëaroi routes. Their grades
are not a universal minimum, nor a license to extrapolate short profiles.

The repair must jointly establish source-supported longitudinal geometry and
receiving placement, permitting connected-bed height adjustment and carving
instead of freezing a cut-only minimum profile. Evaluate actual routes, branch
scale, lateral landforms and source detail before a wide solve. Numerical
connectivity alone cannot clear that gate. No new slope, concavity exponent,
erosion age, calibration sweep or source footprint was adopted here.

Reading: Cordonnier et al. (2019), https://esurf.copernicus.org/articles/7/549/2019/
(routing versus physical correction); Mudd et al. (2018),
https://esurf.copernicus.org/articles/6/505/2018/ (abstract and introduction,
slope/area normalization and its limits); Carlston (1969), USGS abstract,
https://www.usgs.gov/publications/longitudinal-slope-characteristics-rivers-midcontinent-and-atlantic-east-gulf-slopes
(real profiles have multiple forms; no universal concavity prescribed).
No new equation from these readings is installed as a calibrated physical law.

## Source-guided profile initialization (F85–F86 qualification)
F85 reuses the existing inequality QP and its independent KKT checks. For
profile heights z, seed samples d, edge length ell, source guide slope s and
source course support length L, its objective is proportional to
sum_i mass_i (z_i-d_i)^2 + sum_edges mass_e (L/ell)^2 ((z_u-z_v)-s*ell)^2.
One uniform positive scaling of the objective improves numeric conditioning
without changing the optimum. Only the inherited numerical descent is a hard
inequality; the source guide is not a minimum-slope rule. The course-length
weight is an implementation choice for numerical support, not a physical law.
It still creates a2.119km epsilon reach and is not adopted as terrain.

F86's explicit height_objective=False drops the unauthored old-height term and
integrates the source-guided drops on the existing acyclic receiving tree:
z_up = z_down + 0.5*(s_up+s_down)*ell. The root retains its measured receiving
height. Each node's source-course mean slope comes from the approved source
ownership; downstream blending over observed source-course length prevents
sharp source-tile switches in the regional guide. This does not resample or
smooth the retained25m terrain or claim to preserve all profile variation.
The full surface still uses the inherited source-gradient energy and must pass
six-source longitudinal/lateral/detail checks. The integrated profile supplies
initial conditions only: release its internal numerical locks during erosion.
No source slope, course length, absolute datum or numerical profile point is
promoted to a new authored feature or universal production constraint.

## F87 actual-surface rejection (2 November)
The exact integrated F86 profile was solved with qualified optional PyAMG5.3.0 preconditioning, same gradient equations and tolerances. Numerical convergence in13iterations does not validate that prescription. Independent readback rejects the bed: Kansas/Córdoba300-600mvariation falls to0.403/0.442of source, and all analysis cells retain internal raw drainage destinations. The regional-mean profile constrains55.21%/46.64%of those comparison cores, and its correction cancels fine source relief. This supersedes any implication that releasing those constraints during later erosion makes this initial surface acceptable. A strictly descending selected path does not constrain actual flow to that path;100,808selected cells route off it. Reuse the accepted seed and local source profiles; do not repeat this dense profile prescription or the previously rejected edge-seeking basin-spill graph. Exact surface, independent checks and causal evidence are linked in the canonical repair plan's latest section.

## 3 November — opt-in inherited-profile drainage reconciliation (integrity11 / F94)

This is a geometric post-process, not a calibrated erosion or water-storage law. It repairs a newly broken required connection in an author-reviewed physical checkpoint; it does not advance process time. E7 and its timed incision/sediment/diffusion equations are unchanged. Existing integrity10 functions/default behavior remain bit-exact; integrity11 adds `repair_required_profiles`. F94 and chain58 expose it only through the explicit saved-step scope, with frozen inputs, exact source/reference acceptance, the existing six-reference contract, tracker and independent-review stop. No automatic erosion continuation or COMPLETE.

Inputs: accepted pre-process bed b_i (m), saved physical bed z_i (m), explicit required cells and desired terminal IDs, protected cells, lower-bound field (negative infinity means no floor), and the actual metric/area grid. The caller must bind authored obligations, permitted sinks and qualified GIS evidence. The regression uses the already approved complete pilot catchment; that is not a new global requirement to remove every depression.

Follow all actual D8 and positive Dinf branches from required cells. Reject incompatible destinations and captures whose inherited course does not reach the required destination. Before correcting, include complete inherited receiving dependencies, since a breach can expose a previously unreachable downstream pit. A natural or incidental pit outside these obligations/dependencies is untouched. Iterate routing after cuts until the required destinations pass or the explicit iteration/owner guard stops; retain stopped iterates for hash-checked continuation.

For a blocked point s and a lower receiving endpoint e on its accepted descending course, define lambda = (z_s-z_e)/(b_s-b_e) > 0. The repaired course is z'_i = z_s - lambda*(b_s-b_i). Thus its distribution of drops follows the inherited fine profile instead of a numerical-epsilon trench. Seek an endpoint whose process increment is no higher than the blocked point's. At a held endpoint, use the earlier endpoint having greatest positive normalized drop; this keeps the complete intervention cut-only. Check every cut against held heights and lower bounds before changing that branch. A conflict is reported without a partial branch cut. This is a method for eligible repairs, not the author's universal production fitting strategy or a new fixed profile/geology.

No empirical slope floor, channel width, erosion time or new physical constant is introduced. Affine height scaling does not by itself prove natural longitudinal/bank morphology: examine the saved field, connected profiles and matched six-source data. The geometric removal volume is sum_i (z_i-z'_i)*A_i in m km2 using actual area. Report it separately; do not add it silently to physical sediment export or claim conservation for an unsimulated transport process. Future production sediment/water coupling and calibration remain separate qualifications.

The previously read USGS EDH Appendix 2 calls for preserving real sinks and minimizing slope changes along enforced hydrography (https://www.usgs.gov/ngp-standards-and-specifications/elevation-derived-hydrography-data-acquisition-specifications-15). This motivates the comparison, not this exact algorithm or transferring its lidar thresholds. Local derivation22/t17 already established that new pits are diagnostics unless required connections fail; the repair preserves that distinction.

Results: saved independent r6 readback routes all 321,088 pilot cells to the accepted endpoint in D8 and every positive Dinf branch, zero outside-frame inflow, exact protected heights, no floor violations. The old 372.096 m epsilon-grade reach is absent (zero analysis edges under the same screen); no universal flat-length acceptance threshold is inferred. In-pilot changes affect 1,635 cells, maximum cut 0.698764 m; six supported 300–600 m band changes are at most 0.174% relative to the accepted physical step. Outside receiving context changes 6,585 cells by up to 8.601302 m and remains unaccepted regional terrain. Total geometric removal 1.018000612 m km2 is explicitly separate from physical export. Final novelty and broad rollout are not qualified. Exact hashes, visual review and resource accounting are in the canonical repair plan's final checkpoint.
## 3 November — receiving-context admission limitation measured
Read-only same-coordinate attribution on r6 locates a6,267.496m context reach from(2703,2234) to(2813,2356), outside all321,088accepted pilot cells. The prepared bed already drops only0.006267496m along206edges; the accepted repair drops0.006274669m. The physical checkpoint has102uphill edges along that course. Thus integrity11 preserves an inherited numerical profile where the supplied reference has one. Existing required-terminal success and exact whole-file author-review hashes do not qualify every receiving profile/bank. Do not promote this to general production admission. The corrected pilot remains accepted; the context needs its own coverage/morphology evidence before correction or downstream evolution.
Actual-area geometric removal partitions into0.126532716m·km²pilot and0.891467896m·km²context. The physical step's signed net removals are−0.000452635 and+0.008713868m·km²respectively; these are not gross erosion/export and their ratio is not a physical efficiency diagnostic. No mass-conservation claim is extended to the geometric repair. Exact readback, sampled sections, inputs and proposed same-line qualification are in `ChatGPT/world_model/evidence/LP_R04_20261025/receiving_production_audit_20261103/` and the canonical plan. No field changed or new process equation adopted.
