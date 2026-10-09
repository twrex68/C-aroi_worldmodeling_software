# Author rulings R5 — extraction sign-off, registration scale, coastline precedence

**Given 2026-09-18, in a Claude session running concurrently with a ChatGPT session.**
Supersedes conflicting parts of `ChatGPT/AUTHOR_RULINGS_2026-09-18_R3.md`; everything in R3
not touched below still stands. Placed at project root rather than in `ChatGPT/` because these
rulings govern both agent workspaces.

**Numbering note.** These rulings were first written as R4 and renumbered on discovery that
`ChatGPT/AUTHOR_RULINGS_2026-09-18_R4.md` (inner foothills / marked brown contacts) had been
written concurrently at 14:14 and already cited from `AGENTS.md`. That R4 stands unchanged and
is not superseded here; it governs mountain/hill classification, this governs extraction
sign-off, registration and coastline precedence. The two do not overlap. Chain: R2 -> R3 ->
R4 (inner foothills) -> R5 (this).

---

## R5-1 — The R3 hill-art extraction is signed off

The R3 ten-sheet hill-art extraction has the author's visual approval and is now the
**production source set** for terrain.

**Which generation.** The sign-off was given against
`ChatGPT/physical_model/outputs/hill_art_v3_20260918_01/`. The R4 inner-foothills ruling then
produced `inner_foothills_v4_20260918_01/`, which reclassifies mountain vs hill ink and
recomputes mountain density. Verified: `land_frame_pct` and `lakes_pct` are **identical across
both generations on all ten sheets** — only `ranges_pct`, `lone_pct`, `foot_pct` and pass
counts differ. The approval therefore carries to the v4 generation for coast, water and lakes,
which is what registration consumes. Mountain/hill fields follow R4, not this ruling.

This clears the master prompt's "show the intermediaries" gate for the extraction fields
only. It does **not** approve placements, elevations, or any downstream field. Claude v6
terrain remains unapproved per R2.

## R5-2 — The registration scale bias is a derivation bug; fix it, do not widen the bound

All ten sheets required a scale factor above 1.0 (mean 1.031, range 1.010-1.060). LP hit the
1.06 search ceiling with its IoU curve still accelerating, so its fit was truncated, not
converged.

**Cause.** `baseline_transform` in `c1_registration_review_v1.py:119` derives nominal scale as
`sqrt(target.sum() / a.sum())` where `a` is full continent land **including lakes** and the
world `target` paints interior water as ocean, **excluding** them. The source area is inflated
by the lake fraction, so nominal scale is too small by `1/sqrt(1-L)` and the bounded search
must spend its budget growing the continent back. Required scale tracks lake fraction at
r = 0.82; LP has 5.48% lakes, more than double the next sheet, so it alone runs out of room.

**Ruling.** Re-derive nominal scale from **like-for-like masks — land minus lakes on both
sides** — then re-run the bounded search unchanged. Do not widen the search bound: that lets a
fudge factor absorb a derivation error.

**Two residuals are known and must not be silently absorbed by the fix:**

1. A **~1.7% floor**. Sironia, Maris and Kal Torith carry ~0% lakes yet still want 1.010-1.030.
   Expected to share a cause with R5-3.
2. An **LP-specific remainder**. Lakes predict 1.029 for LP; with the floor that is ~1.046, but
   LP wants >= 1.060. LP carries the Carrand Sea and the Riftlands, whose land/water
   classification is the most arguable on the planet.

After the fix, all ten scale factors should centre near 1.00 with room on both sides. Whatever
LP still wants is then a real signal. Report the residuals; do not tune them away.

## R5-3 — The world-mask discrepancy: author's reading confirmed

The 8,518-of-492,544-cell difference between direct thresholding of the flat world art and the
inherited registration mask (6,307 source-only, 2,211 cached-only) is attributed by the author
to some combination of: resolution, hill stamps not captured, and islands added to the world
map that were never drawn on the continent zoom-ins.

Confirmed as the working explanation. It is **not** an unexplained defect and does not block
the stitch on its own. Decompose it by signature — whole detached components indicate added
islands; thin coastal fringes and single-pixel glyph holes indicate resolution and ink loss —
and report the split. This is a measurement, not a question for the author.

## R5-4 — Coastline precedence: detail wins on shape, world wins on existence

Where the detail continent sheets and the world map disagree:

- **The continent sheets govern the shape of every coastline they draw.** Where both drawings
  show the same landmass, the detail sheet's coast is canon and the world outline yields.
- **A landmass drawn on the world map over blank ocean on the detail sheet survives.** New
  islands on empty ocean win. They are carried into the stitch as their own components and are
  **not** discarded by detail-sheet precedence.

The zoom-ins' silence is not a deletion. This preserves the Kethara islands R2 required, and
the ~2,300 detached cells across LP, Karas Guran, Arisca Ulthwain and Ela Tarem.

Detail-sheet precedence therefore applies to **contested** coast, never to **uncontested**
world-only land.

## R5-5 — The four carried debts are to be cleared next, one at a time

In order, each opened with its evidence and closed before the next begins:

1. Polar-cap handling
2. Transformed latitude and physical scale
3. Directional erosion bias (the droplet-pass gouging)
4. Per-stamp sizing, required before R3's size-dependent height/thickness rule can be applied

The first two change the coordinate frame everything else is measured in, hence the order.
Phase C (stitch -> bathymetry -> downsample -> validation) follows these.

---

## Provenance

Diagnostic evidence for R5-2 and R5-3: per-sheet `placement*/report.json` and `trials.jsonl`
under `ChatGPT/physical_model/outputs/hill_art_v3_20260918_01/`. The scale/lake correlation and
the LP IoU-vs-scale curve were computed from those trial logs; no array was modified.

**Caveat carried from `v3_new_world/modeling/intermediates/rf1/c1/REGISTRATION_REVIEW_2026-09-18.md`:**
kilometre figures produced by `c1_seam_survey2.py` used Earth's 111.32 km/degree rather than
Cearoi's 183.42, and are not reliable physical measurements. Raw IoU and cell counts are
unaffected. This is subsumed by debt 2 above.
