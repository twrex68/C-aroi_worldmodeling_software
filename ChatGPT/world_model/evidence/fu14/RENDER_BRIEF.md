# Full-frame R117 review preparation runner

Prepare code only, no rendering or numerical execution. Author approved one full-size inland candidate and one review layout under fm14/proposal_r1/out/NEXT_ROUND_PLAN.json. The integrating session owns all execution and ledger. You own only `evidence/fu14/render_review.py` and `RENDER_REVIEW.md`.

Reuse the existing full-frame lp5012 renderer (find its worker in render_r1_owner.start.json) and rr14 renderer. Candidate path will be evidence/fu14/candidate_r1/out and independently verified report evidence/fu14/verify_r1/out/VERIFY.json. The verifier may report failure; allow a clearly labeled diagnostic review if saved complete terrain exists, never imply acceptance. Fresh --root --work --out directories; exception receipt. GIS environment has numpy/PIL/rasterio/pyproj, no matplotlib or numba. No new dependencies.

One image only, max5000x4000, max30MB, max60seconds, 4GiB, one numerical thread. Show full baseline, requested/realized construction, final terrain, drainage and cut depth, with useful matched native-scale detail insets and continental locator. Use same scales, light and tint; preserve context and legible R117 labels without overlap. Do not resample source arrays as retained terrain. For drawing alone use bounded strides/overview views as existing renderer does. The user accepted rr14 component, not this real landscape. Explicitly label inland-only, unreviewed, no full sea connection, novelty unqualified. Prefer successful existing layout over a new complex design. No replacement image, source edit, Git or accounting changes.

Provide exact reuse, expected input schema and any integration edits the root must make after verifier filename is known.
