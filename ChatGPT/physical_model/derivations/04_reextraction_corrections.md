# Fresh extraction correction, 2026-09-18 R2

Authority: `ChatGPT/AUTHOR_RULINGS_2026-09-18_R2.md`, recording the author's latest
instructions. The earlier v6 validation labels are revoked. Hash agreement proves
file identity, not physical validity or author approval.

## Implemented preparation

`prepare_reextract_v2.py` inventories the ten original art pairs directly from
root `Review`, hashes each source, records dimensions, and renders unchanged
authoritative-art previews. Ela Tarëm selects its hill sheet (4914 x 8192).
All other sheets select their base art for mountains/coast and their hill sheet
for the additional hill layer. No inherited masks or elevations are loaded.

`prepare_registration_targets_v2.py` adds the 23 demonstrated missing Kethara
world components to a separate target configuration. These components were
unassigned to other sheets and overlapped the prior candidate placement; the
author has now confirmed that Kethara's islands belong on the composite. This
repairs known omissions, but is not proof that the whole island inventory is
complete. Component IDs are bound to the exact world-mask SHA-256 and labeling
convention, not transferable to a newly segmented mask without correspondence.

`refit_registration_v2.py` requires explicit mask and corrected-target paths,
reads the native frame from the input, and rejects a mismatched world-mask hash.
It uses the unchanged previously authorized bounded silhouette search from v1:
IoU = intersection / union of continental silhouettes; local rotation +/-10
degrees, relative scale 0.94–1.06, centroid translation +/-4 review pixels, then
the existing fine search. These are computational search bounds, not physical
constraints. Boundary hits require further investigation, never acceptance as
converged fits. All trials and transforms are persisted; geometry uses current
planetary constants through the existing spherical evaluator. No placement is
automatically adopted and no new physical latitude field is implied.

## Saved / checked

- `outputs/reextract_v2_sources_20260918_01/source_manifest.json`: all ten sheets.
- Same directory: ten unaltered source previews and `registration_targets_v2.json`.
- Ela Tarëm preview inspected: mountain glyphs on the western island and eastern
  chains are present alongside brown hill glyphs. This is source inspection,
  not validation of an extracted class mask.
- Existing ten geometry/refit tests passed, 0.238 s. They test reused geometric
  primitives/search, not a new native extraction or the full v2 command.

## Not yet run / remaining limitations

Native re-extraction and new terrain construction have **not** run in this
correction stage. The author subsequently authorized package installation. SciPy
1.18.1, opencv-python-headless 5.0.0.93 and NumPy 2.5.3 were installed from PyPI in
`ChatGPT/.python-packages`. `scripts/project_python.py` selects those packages
without changing the bundled runtime. `scripts/verify_dependencies_v1.py` passed
numerical checks for box filtering, connected components and hole filling; the
version/import-location record is `dependency_verification_20260918.json`.
The sandbox denied network access during installation and later denied reading
the installed SciPy directory; authorized execution outside the sandbox succeeded.
This is an execution-permission limitation, not a missing package or art decision.
The v2 refit command awaits fresh masks.

Ela Tarëm's new mountain shading defeats the old hill difference assumption:
new brown pixels are not necessarily hill stamps. Class separation needs native
visual checks before deriving hill density. The source ruling itself is clear.
Existing non-Ela extraction interpretations should be preserved on fresh runs.

The old LP abrupt polar cap, row-only latitude calculation on rotated sheets,
and biased droplet incision remain implementation work before any new elevation
build. Fresh extraction/placement visual sign-off comes first under master §7.
Residual coastline disagreements, if any, will be shown after corrected fitting;
there is no pending question about whether Kethara exists on the world.

No habitability conclusion can yet be drawn: these outputs change source
selection and registration targets, not a validated physical terrain field.
