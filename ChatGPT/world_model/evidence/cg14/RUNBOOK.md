# Generic ceiling-guided routing test

Serves S1 and the reusable worldbuilding generator: find a complete alternative
forest under the original error cap, independent of any particular district or
cell. No coordinate, world name, source patch or special failing-cell branch is
permitted in the method. Keep the existing drop law, controls, bounds, targets,
seeds and morphology ranges.

Reuse check: searched drainage_contracts, pg14's request-guided prototype/tests
and tc14's conflict evidence. Reuse the existing interval flood, closure and
bounded-tree L2 fitter. The new proposal only changes the preference floor
passed into that flood, not the generator, descriptor framework or error cap.

Let L,U be the original open error box and H a previously closed feasible upper
field. G = min(max(request,L),H) satisfies L <= G <= H <= U. The old forest
certifies H under the same origin-dependent drop law, so the existing all-path
flood on G,U has a feasible witness. Close its new forest against L,U and fit
with the existing selector. Retain the stored float32 result only for strict
SSE improvement and no worse maximum error; otherwise retain the existing v146
result. A feasible clipped optimum remains exact. No upper-cap relaxation.

First run the prototype on the frozen bf14 component and predetermined transfer
cases: outlier/null, flat/tilted requests, transformed fixtures, interior fixed
controls, unequal outlets, narrow float32 intervals and variable metric widths.
No seed or amplitude search. Evaluate all four original morphology metrics on
the full small component, including its final carving, not only fit error.

If useful and independently verified, integrate only as an explicit component
option in the existing helper/producer/adapter, preserving previous options and
guards. A fresh complete local suite is required for any production/test source
change. A mechanically improved route is not scientific terrain acceptance.
No real terrain attempt, styled layout, source acquisition or full-size release.

Budget: 100 MB from existing storage, serial jobs under four CPUs/4 GiB and the
64 GiB free-disk floor. Each intended-short job has the standing 600-second
ceiling. Expected total 300 seconds including a roughly 150-second full suite
if integration is justified. One no-tool reasoning reviewer; numerical checks
use the existing owned-process runner. Retain failures and stop after two failed
method variants rather than searching noise or weakening acceptance ranges.
