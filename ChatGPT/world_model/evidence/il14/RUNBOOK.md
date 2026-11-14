# Approved inland L2 comparison

Serves S1, the50 m Lishan/Palantine inland test. Author says "Continue" after the
exact ib14 one-attempt/one-layout proposal. Reserve500 existing seconds and1.3GB
from524.30 seconds/1,823,906,266 bytes. Credit only one terrain attempt and one
R117 review layout. No added processing time/storage, automatic terrain retry,
replacement layout, source acquisition or production-code change.

Use the existing owned_process_v3 wrapper serially, four CPUs and one numerical
thread. Preflight10 seconds, candidate420 seconds/16GiB, independent verifier45
seconds/4GiB, single renderer20 seconds/4GiB, closure5 seconds. Require24GiB
available host memory before the candidate and64GiB free disk. Keep all failures
and stop rather than relaunching terrain. Carry the421-test pass only while all
10948 input identities and the complete file set remain unchanged.

The integrator owns approval, central ledger, launch, closure, shared docs and
Git. Narrow Codex runners may prepare only their assigned evidence files, with
no numerical execution, rendering, installs or edits outside those files.

Verifier runner: adapt ft14/verify_saved_v2.py into il14/verify_saved.py. Preserve
every independent all-cell custody, physical drop, raw receiver, boundary,
local bound, descriptor and saved-report check. Add explicit initial displacement
mean/demeaned variance (separate from RMS) and initial median slope on complete
measurement stencils, comparing the saved ft14 baseline metrics. Check the new
explicit method/selection metadata without claiming exact float32 optimality.
No constructor/projection/producer descriptor calls. No new terrain or image.

Renderer runner: adapt ft14/render_review.py into il14/render_review.py. Reuse
the R117 layout, shared tint/light and native whole-feature/detail views. Read
il14 verify_r1/out/VERIFY.json and candidate_r1/out. Label v145 and the L2 method;
show the previous ft14 metrics alongside new values and report bias separately
from variance/RMS where space permits. Keep output <=5000x4000 and30MB. Do not
render or create a replacement layout. Root inspects the single resulting image.

Acceptance remains separate: exact fixed controls/drainage/bounds, unchanged
reference ranges, then morphology review. Novelty, nine-class/eleven-bank,
shoreline and marine requirements still hold the full LP plate.
