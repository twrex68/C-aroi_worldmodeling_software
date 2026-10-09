# Author ruling R146 (2026-10-06): the production Python environment RESTORED (the crash-lost packages reinstalled)

Recorded by the integrator (S13 continuation, the post-crash follow-up session). Chain: … R144 → R145 → **R146**.
Source: the author's reply to the environment-regression finding (R140's delivery section).

## The author, verbatim

> *"yes restore"*

## R146-1 — the install, executed and verified

- Into `C:\Users\Zakalwe\AppData\Local\Programs\Python\Python313` (the interpreter every tracked run's
  PROVENANCE records), via pip, pinned to the versions the 2026-10-04 provenance recorded as present before the
  crash: **numpy 2.5.3, scipy 1.18.1, numba 0.67.0 (+ llvmlite 0.49.0 as its dependency), Pillow 12.3.0**.
  matplotlib 3.11.2 had survived and imports again now that numpy is back.
- Verified: all versions match provenance; a real `@njit` smoke test compiles and runs (hot-loop 0.52 ms on a
  1 M-element reduction, cold compile 0.33 s); `cearoi_erosion_v6` imports under real numba with no shim.
- This RESTORES the R24-approved environment (numba 0.67.0 was authorized and installed 2026-09-19); it is a
  repair of crash damage, not a new capability. The builder's temporary identity-decorator shim
  (`s13_ke_kt_work/numba_shim/`) is now obsolete for execution and stays only as part of the builder workspace
  record.

*(impl, next)* The KT exhaustive re-carve (R140-5; ~28 h at the measured ~10.7 s/run on 9,406 features) is
prepared as a checkpointed, resumable harness from the builder's reviewed code (including its carve-lib feature
export extension — `datum`/`receiving_level_m` — which must be diffed and null-proven before the run), then
launched DETACHED with a log under `logs/`, per the standing host rules. The LP/KE carve previews follow on the
same machinery. The `mouth_admit_margin_m` knob stays at its default for the evidence run; the eyes-on pick
happens at the preview review (the trunk-3 profile already shows the default falling 55 m short at a
cliff-ringed mouth).

## R146-2 — the re-carve package reviewed, promoted and LAUNCHED (2026-10-06 ~21:48)

- **The carve-lib candidate is REVIEWED AND ACCEPTED**: one additive block in `write_pair()` forwarding
  `datum:"receiving"` + `receiving_level_m` (exactly v8/v9's `--control` contract keys) only when a feature's
  `r136_2c` carries the level; null-proven byte-identical without the fields, including a real through-the-engine
  comparison under restored numba. Promoted with the harness to `scripts/_s13_carve/` (`carve_lib_patch/` holds
  the archived original, the candidate, the unified diff and the proof). **Forward flag: LP's lake-draining
  features carry the R138 marker STRING in `receiving_level_m` — those must resolve to numbers before any LP
  carve uses this path (KT has none; this run is safe).**
- **Timing truth-squad (builder):** real-JIT KT_trunk_3 = 13.0 s vs 571.8 s shimmed (~44×), and the shim run's
  output proven `np.array_equal` to the real-JIT run's — the shim-era evidence stands on correctness. Measured
  average ~15.4 s/run → **ETA ~40 h** (above the historical 10.7 s figure; the harness reports a live ETA).
- **Integrator review fixes applied to the promoted harness before launch** (the builder's sha 58b5bc34… is the
  delivered base): (1) the running-combine save made ATOMIC (tmp file handle + `os.replace`) — it is the one
  file not reconstructable from `results/`; (2) the full-directory progress rescan throttled to every 25th
  feature (was O(n) per feature ≈ hours by the end). The harness's own safety design is kept: engine-hash gate
  (refuses a modified `l3_glacial_v9.py`), fold→save→delete→mark ordering with idempotent elementwise-min,
  per-feature 600 s timeout that never stops the batch, per-feature knob recording, ~330 MB total footprint
  (bulky per-feature arrays folded into one running array and deleted).
- **LAUNCHED detached** after a 2-feature foreground smoke (2/2 green, 15.4 s avg): PID 18820, production
  Python, control `control_KTF-b1_full.json` (558b61ab…), LEM copied to
  `intermediates/_work_s13_kt_recarve/lem/`, output `intermediates/_work_s13_kt_recarve/run_v1/`, log
  `logs/kt_exhaustive_recarve_20261006_v1.log`. **Resume after ANY interruption = re-run the identical
  command** (the RUNBOOK is in the harness docstring; completed features skip via `results/<id>.json`).
  Afterwards `kt_carve_merge_and_plate.py` produces the merged array, summary and the R140-5 evidence plates.
- Watch item carried from the builder: the 3-feature validation merge showed `max_deepening_m ≈ 2,988 m` at one
  pixel (suspected trough-lake/sink artifact, not chased) — to be checked at the merge review.

## R146-3 — the run's outcome (2026-10-09): all 9,406 carves green; the COMBINE poisoned by hard-crash
## page-cache loss; the diagnosis found a 100× architecture win (glacial v10 ordered)

- **The compute succeeded**: 9,406/9,406 features carved green across SEVEN host hard crashes (Kernel-Power 41
  events; every "failure" was a transient import-time kill that passed on retry; the one no-progress flag,
  KT_trunk_10, passed on a foreground retry — a repeated-transient, not deterministic). `LOOP_DONE.json`
  sealed 12:35.
- **The merged combine is UNUSABLE**: 4,999,151 land px at exact 0.0. Root cause: the running combine was
  rewritten every feature via `os.replace`, which is atomic against process kills but NOT crash-durable without
  fsync — each hard crash left allocated-but-unflushed extents zero-filled, and the elementwise-min fold then
  preserved the zeros permanently. The per-feature arrays had been deleted by the fold-then-delete design, so
  the combine is not rebuildable from what was kept. **Integrator accounting: the crashes are the host's; the
  non-crash-durable combine write and the deletion of its only recovery inputs are OURS.** Lesson recorded: a
  file rewritten throughout a run on this host must fsync before replace, and inputs that cannot be recomputed
  cheaply must not be deleted while the fold is unverified; the 2,988 m validation anomaly should have been
  chased BEFORE launch (it was benign — but proving that before 40 h of compute was the correct order).
- **The diagnosis (from the surviving smoke/null outputs) found the real prize**: each per-feature run =
  the IDENTICAL native glacial carve (618,278 px; the 2,988 m "anomaly" is the native pipeline legitimately
  carving a 4,017 m baseline spike) **plus only ~308 px of that feature's own corridor** — the per-feature
  harness recomputed the same fixed-cost native pipeline 9,406 times. Also found latent: v9's control npz keys
  are per-KIND (`trunk_centre_y`), so a multi-feature control would silently give every same-kind feature the
  same centreline. **Glacial v10 ordered (builder):** per-feature (fid-keyed) npz contract with old-style
  fallback + null proofs; then the ENTIRE re-carve runs as ONE invocation (the fixed cost paid once) —
  minutes-scale, near-zero crash exposure, and the multi-feature contract the production chain needs anyway.
  Validation contract: bit-exact to the null run outside the corridor union; KT_trunk_3's profile matches its
  surviving single run; zero land-zeros; stats split native vs control.
- The 9,406 kept per-feature JSON reports (targets, datum summaries, knob records) remain valid audit evidence
  of the completed runs.

## R146-4 — glacial v10 DELIVERED, REVIEWED, INSTALLED; the one-run re-carve DONE in 17.3 s (2026-10-09)

- **`l3_glacial_v10.py` INSTALLED** (sha 9f14efd5…; patcher `_s12_patchers/make_glacial_v10.py`, 07cc6b83…,
  v9-sha-gated, asserted-unique edits): per-feature (fid-prefixed) control npz keys; old per-kind keys accepted
  only when ≤1 feature of that kind (and a multi-same-kind old-style control is REFUSED, closing v9's latent
  silent-shared-centreline bug). Nothing else touched; report schema unchanged. **Null proofs ALL PASS** on the
  production Python with real JIT: old-style pair v9-vs-v10 array-equal; new-style vs old-style through v10
  byte-identical; the refusal path fires correctly. Proof artifacts installed beside the tools in
  `scripts/_s13_carve/` (one transcription slip in the builder's first message — validate script sha is
  26c2d95e…, not …54 — resolved by the full hash in the hand-back).
- **THE ONE-RUN RE-CARVE: all 9,406 features in a single 17.3 s invocation** (write_pair v3 =
  `build_full_control_pair_v3.py`, installed; same LEM/field/control-set/default knobs as the harness), all
  five gates green, per-feature reports for all 9,406. **~5,000× cheaper than the per-feature harness** and
  near-zero crash exposure. The good array is secured at
  `intermediates/_work_s13_kt_recarve/v10_full_run/` (kal_torith_glacial.npy a5dff597… + both reports); the
  poisoned harness merge is quarantined as `run_v1/merged_POISONED_20261009_crash_pagecache_zeros/`.
- **Validation vs the R146-3 contract**: (c) zero land-zeros — the poisoning symptom absent. (a) and (b)
  deviate from the strictest literal phrasing, both chased to mechanism and **ACCEPTED by the integrator as
  correct behaviour of the real contract**: (a) 26,989 far-field px (median 0.88 m, max 39 m, up to 775 km
  away) are the engine's own global basin-infill responding to the carved surface — a v9 property too
  (infilled_px 89,211 → 103,639); (b) KT_trunk_3's profile differs from its isolated single run by max 29.4 m
  near junctions because the multi-feature profiler lets an attached branch's nearer floor point win —
  junction blending, i.e. R136-2's intent; the isolated runs were the artificial condition. The null proofs
  exclude the key-collision bug byte-for-byte.
- **The R140-5 evidence plates are STAGED from the good array**:
  `S13_compositions/PLATE_KT_before_after_profiles_v10.png` (f4b14e97…) and
  `PLATE_KT_carve_vs_markings_v10.png` (2978a9dc…; 755,445 px deepened > 1 m, max 2,988 m = the real native
  carve of the 4,017 m baseline spike). The profiles make the open knob concrete: mouths stop near 0 m against
  −100…−122 m design targets under the default `mouth_admit_margin_m=5` — the eyes-on pick at the author's
  review decides it.
- Builder note carried: the report schema string stays `…_report_v3` (shape unchanged) — flagged, accepted.
  The (a) check used a documented KD-tree corridor proxy, not the engine's internal mask — methodology noted.
- **Consequence for LP/KE and the chain**: all further carve previews and the production fjord step run the
  v10 one-invocation contract; the per-feature harness is retired to single-feature diagnostics.
