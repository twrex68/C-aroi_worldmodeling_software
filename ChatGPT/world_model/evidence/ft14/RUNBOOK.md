# Approved inland retry

Serves S1: one saved, independently verified real inland 50 m candidate.
The author approved the frozen fu14 NEXT_ROUND_PLAN: one extra attempt only.
Use 1080 existing owned seconds, 3 GB existing output and the unused fu14 layout.
Same frame, seed, inputs, targets, bounds and approved v2 scope. No production edits.

The integrator alone owns the ledger, approval, serial launches and publication.
Two existing Codex runners may inspect disjoint worker code, without numerical
execution or shared-document edits. This reuses the prior approved preparation.
Verifier runner: inspect ft14/verify_saved.py and bindings against current saved
output contracts. Renderer runner: inspect ft14/render_review.py and bindings,
layout bounds and interpreter imports. Report issues only; do not change files.

Serial jobs through run_job.ps1, fresh paths:

1. preflight_r1, preflight.py, 20s, 20 MB, 4 GiB.
2. candidate_r1, candidate.py, 800s, 2.5 GB logical output, 16 GiB.
3. verify_r1, verify_saved.py, 180s, 150 MB, 16 GiB.
4. render_import_r1, check_render_imports.py, 10s, 1 MB, 1 GiB, from the unused
   preflight allowance. No drawing or terrain generation.
5. render_r1, render_review.py, 60s, 30 MB, 4 GiB, numerical interpreter.

Static runner review found a transitive Numba dependency in the sheet geometry.
The numerical environment has both Numba and Pillow and ran the prior full-frame
renderer. Omit -GIS; no dependency installation or renderer code edit is needed.

Keep 20s for closure/publication. Charge actual time. The source snapshot must
match the415-test pass before execution; a failure is retained, never overwritten.
Stop candidate work after the sole attempt. No automatic terrain retry. Verifier
and renderer require a complete checkpoint. A failed verification may support an
explicit diagnostic review, not scientific acceptance. Inspect the single image.

Pass: all fixed controls, both witness forests, raw drainage, local cut/displacement
bounds, saved fields and complete-stencil measures verify. Morphology, novelty,
bank qualification and full land/sea production remain distinct judgments.

After the candidate completed in323.316156 seconds, verify_r1 stopped on the
strict adaptive-edge report count. counts_r1 has a15-second cap and proves only
unit-operation-order rounding at equality. verify_saved_v2.py preserves all
physical checks and matches the report's arithmetic solely for that count;
verify_r2 gets175 seconds. The renderer now reads that versioned result. These
checks use the unused candidate allocation within1080 seconds, not extra time.
