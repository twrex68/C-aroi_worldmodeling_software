# C1 registration review — intake and author decision

## Author decision, 2026-09-18

In response to S4 §6a, the author selected:
"Refit registration first: investigate alignment before stitching, with extra work and possible continent-position changes."

Investigate candidate refits before C1 stitching. Preserve existing registration
and approved v6 elevation arrays. Show candidate placements and their changes
before adopting them. This decision does not yet choose which coastline wins
where drawings still disagree after refitting.

## Verified context

- Root `CEAROI_S4_HANDOFF.md` and `../A1_STATE.md` (S4 section) are the latest
  accessible handoff/state sources. All ten `../cont_elev_*_rf1.npy` files exist.
  Their contents have not been revalidated in this intake.
- S4 records author acceptance of build v6. Phase C has not started.
- Use component unions in `../../registration_components.json`; do not revert
  to the single-component target in `a3_registration_check.py` or
  `composite_v3flat.py`. Sironia's earlier apparent rotation problem was resolved
  by its author-approved component union, not by rotating it again.
- `CEAROI_BUILD_SCOREBOARD.md` and `CEAROI_L3_B2_HANDOFF.md` were not found under
  the accessible Documents/Claude or Pictures/Cëaroi trees.
- Actual flat source maps are in
  `C:/Users/Zakalwe/Pictures/Cëaroi/Claude output/Review/`.
  Existing scripts' relative Review paths need checking on this host.
- The old VM's CPU/RAM limits, scipy installation, and crash behavior are not
  established properties of this Windows host. The bundled Python has NumPy
  and Pillow; scipy and matplotlib were not found in that runtime. No packages
  were installed during intake.

## Findings that affect the proposed investigation

1. `scripts/c1_seam_survey2.py` uses `360 / Ww * 111.32` for kilometres per
   pixel, then planar EDT for reach and square dilation for the fringe band.
   This is Earth scaling without latitude correction. Cëaroi's current scale
   comes from `CEAROI_V3_CONSTANTS.md` (183.42 km/degree at the equator).
   Recompute physical distances on the sphere. The saved raw IoU is unaffected
   by this distance error; the kilometre figures and fringe/interior split are
   not reliable physical measurements.
2. S4's quoted 322 km grid square conflicts with the current constants' 257.9 km
   equatorial source-map cell. Its sub-cell-licence conclusion needs reevaluation.
3. The pass-2 placement removes lakes BEFORE deriving area-match scale and
   centroid. Thus it changes placement as well as the comparison mask. Separate
   those effects in a refit comparison rather than attributing all IoU change
   to lake exclusion.
4. Use the same explicit map extent throughout. Current constants specify
   longitude 0–360 and latitude ±84.375; S4's 90 px/degree example assumes a
   full 180-degree latitude extent. Do not stretch the existing map to the poles.

## Next work

Prepare a bounded, reproducible registration pilot on Kethara (largest recorded
disagreement), retaining the approved target-component union and reflection.
Compare the saved placement against candidate translation, rotation and uniform
scale fits. Report pixel overlap separately from spherical coastline distances,
and show world-only versus detail-only disagreement in before/after overlays.
Do not deform individual islands or independently reposition them to improve a
score. Expand to the other sheets after timing the pilot.

Before a long/wide run, provide scope, search bounds, estimated cost and open
questions for the master prompt's pre-flight gate. Candidate refits remain
proposals until visually reviewed. Subsequent work is C1 stitch, C2 spherical
bathymetry, C3 downsample to 481×1024, C4 validation and habitability read-out,
with visual gates between fields. Preserve explicit land/lake/rift masks:
zero-height estuaries and below-sea-level Riftlands remain land.

No fitting, elevation rebuild, stitching, or canonical transform changes were
performed during this intake.
