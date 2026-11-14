# Bounded analytical drainage-path diagnosis

Serves S1, the 50 m Lishan/Palantine inland plate. Author explicitly releases
the prepared ia14/NEXT_STEP.json diagnosis using 60 existing seconds and 10 MB.
Starting balance 80.63 seconds and 622,863,118 bytes. No terrain attempt, layout,
production edit, source download, new resource credit or real constructor.
The late reply approving ib14's one attempt/layout confirms the il14 approval
already consumed by attempt 20 and ia14's review. Never credit it twice.

Reuse drainage_contracts.project_requested unchanged, the 9x9 transverse-trough
fixture in tests/test_requested_construction.py, and the 33x33 plane/sine/outlier
fixture in ib14/diagnose_fixture.py. Root owns setup, launch, independent readback,
central accounting, documentation and Git. A mechanical runner owns only
pd14/diagnose_paths.py. No agent launches compute or changes production files.
Report exposed preparation shell times, without inventing absent timings.

Exactly two predetermined fixture designs, each evaluated as its feasible null
(request equals base) and its documented incompatible request. Use unchanged
fixed masks, ports, physical grade and caps: 9x9 down=3 m/up=0 m; 33x33 down=up=4 m,
one +100 m outlier at (16,8), grade 0.005. No amplitude search. No real terrain.
For each case call the existing bounded_tree_l2 path under all eight dihedral
coordinate transforms (four np.rot90 rotations, each optionally fliplr).

Transform the metric basis correctly. Let T map arrays and id_map=T(original
flat IDs). Derive the integer affine Jacobian of new indices into original
indices using transformed original y/x arrays. Transform both physical basis
vectors with that Jacobian, including signs and the 9x9 anisotropic lengths.
Assert every transformed D8 step length equals its original-coordinate length.
Map returned heights, interval endpoints, receivers and drops back into original
coordinates. Verify fixed values, original physical bounds, actual positive
witness drops and complete port reachability independently. The null cases must
return the input heights bit exactly in all orientations.

Save small primitive fixture/solution arrays in ARRAYS.npz, plus REPORT.json
with exact case/configuration, transformation maps, code/input hashes, per-case
SSE/mean bias/max error, height-difference counts, receiver-change counts and
initial forest direction histograms in ORIGINAL coordinates. Do not call the
whole terrain producer. Explicitly distinguish path differences from height
differences. If a transformed-back solution improves SSE under identical fixed
values, physical caps, drops and no worse maximum request error, retain that
pair as an avoidability witness. No requirement to find one; a nondiscriminating
outcome must be reported honestly. Do not claim optimality or scientific validity.

Also independently enumerate admissible parents for the ORIGINAL orientation's
least-level flood certificate, using _interval_flood on independently rounded
raw intervals with fixed singleton controls. Count alternative equal-level
parent choices and compare certificate levels under all coordinate transforms.
The certificate levels and the arbitrary chosen tree are different claims.
This isolates frontier/tie path choice from the later L2 height selector and
differs from the rejected reversed height-selection traversal.

Execution: project-local numerical Python, owned_process_v3, serial four CPUs,
one numerical thread, 2 GiB, 35-second diagnosis cap, 5 MB output cap. Maximum
fixture 1,089 cells; at most 32 saved small solutions. No LP array loading.
Root independently reads every saved field and verifies every metric edge,
fixed value, cap, null, coordinate mapping, symmetry difference and any reported
improvement; 15-second/1MB verifier cap. Preserve failures, no automatic retry.
Reserve remaining 10 seconds for identity, preparation overhead and closure.
Carry 421 local tests only under all 10,948 unchanged inputs/file set. On a
diagnosed cause, prepare the smallest repair/test proposal without implementing
production changes during this pass. Full LP and morphology holds remain.
