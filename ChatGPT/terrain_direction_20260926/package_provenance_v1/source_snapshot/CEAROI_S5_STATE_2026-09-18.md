# Cëaroi — session S5 state, 2026-09-18

Written so a future session can pick up without re-deriving anything. Read `AGENTS.md`, then the
ruling chain R5 → R6 → R7 → R8 → R10 at project root, then this.

---

## 1. What this session did

Resumed from S4 (which had stalled before Phase C) and worked through, in order: the registration
scale bug, the world-mask decomposition, coastline precedence, authored islands, Polnaria as the
eleventh sheet, the authored range partition, and the first height pass on all eleven sheets.

**Environment note.** This host's Python is 3.13 and was bare. `numpy 2.5.3`, `scipy 1.18.1` and
`pillow 12.3.0` were installed `--user` with the author's approval. `ChatGPT/.python-packages` is
cp312 and unusable here; there is no 3.12 interpreter on this machine, so the ChatGPT-side work
evidently ran elsewhere. **OpenCV is NOT installed**, which is why `l3_continent_rf1.py` and
`l3_fluvial_rf1.py` cannot be run from here.

**Concurrency.** A ChatGPT session was editing the same project mid-conversation (it wrote
`ChatGPT/AUTHOR_RULINGS_2026-09-18_R4.md` and appended to `AGENTS.md` at 14:14). The author later
stopped it. Two agents appending to shared files is a live hazard; R4/R5 collided on numbering and
had to be renumbered.

## 2. Ruling chain

| ruling | location | covers |
|---|---|---|
| R2, R3 | `ChatGPT/` | extraction sources, hill-art authority, terrain translation |
| R4 | `ChatGPT/` | inner foothills — marked brown contacts |
| R5 | root | extraction sign-off, registration scale fix, coastline precedence |
| R6 | root | Polnaria as eleventh sheet, poles, polar overlay precedence |
| R7 | root | mountain stamps whole, authored range circles, passes/valleys, roughness continuum |
| R8 | root | polar flattening, Sil timing, pre-erosion status, preservation |
| R10 | root | ambiguous ink as lone peaks, polar elevation fill, Polnaria coastline, scipy over OpenCV |

## 3. Current state of the pipeline

**Done and reviewed**
- Registration refit, all ten equirectangular sheets, lake-excluded area match
  (`intermediates/rf1/c1/refit_drymatched_20260918/`). All converge inside the search box; zero
  continent overlap.
- World-mask disagreement decomposed: 84% resolution/threshold, 10.3% ink read as non-land,
  5.7% added islands.
- Four authored equatorial islands built (`.../authored_islands/`).
- Polnaria extracted, projection refitted, reprojected, overlaid
  (`intermediates/rf1/polnaria_20260918_v5/`, `_v4/fit2/`, `_v4/world_fitted/`).
- Range partition from author circles, eleven sheets
  (`intermediates/rf1/ranges_20260918_v3/`). 56 ranges, 300 members, 849 lone, 3 ambiguous.
- **Height pass, eleven sheets** (`intermediates/rf1/heights_r7_20260918_v11/`). Current.

**Not done**
- Erosion: fluvial stream-power, ridged dissection, hillslope diffusion, droplet texture, cliffs.
  Needs OpenCV or a scipy reimplementation of `l3_continent_rf1` / `l3_fluvial_rf1`.
- Sil craters — R8-3 puts them after erosion.
- Phase C proper: stitch → bathymetry → downsample to 481×1024 → validation.
- L4–L9 re-run on the new terrain.

## 4. Scripts written this session

All in `v3_new_world/modeling/scripts/`:

    c1_scale_match_v1.py            R5-2 diagnostic: like-for-like area match
    c1_refit_drymatched_v1.py       R5-2 fix: lake-excluded baseline, search unchanged
    c1_translation_probe_v1.py      probe a pinned fit beyond its search box
    c1_world_mask_decompose_v1.py   R5-3: classify world-mask disagreement
    c1_world_only_land_v1.py        R5-4: inventory world land no sheet draws
    c1_placement_review_v1.py       composite renders for visual sign-off
    c1_authored_islands_v1.py       R5-4: authored terrain for the four islands
    l3_polnaria_extract_v1.py       R6: Polnaria hill-art extraction, polar frame
    l3_polnaria_elev_v1.py          R6: Polnaria native elevation (superseded by the R7 pass)
    c1_polnaria_fit_v1.py           R6: fit the polar projection to the world coastline
    c1_polnaria_to_world_v1.py      R6-3: reproject and apply the overlay rule
    l3_ranges_from_circles_v1.py    R7: range partition from the author's red circles
    l3_heights_r7_v1.py             R7/R8: the height pass, all eleven sheets

Also `l3_render_heights_r7_v1.py` (review renders).

Derivations: `15_registration_scale_match.md`, `16_authored_islands.md`, `17_polnaria.md`,
`18_heights_r7.md`. All written.

## 5. Defects found and fixed — do not reintroduce these

1. **Lake-inclusive area match.** `baseline_transform` matched lake-inclusive source area against
   a lake-free world target, biasing initial scale by `1/sqrt(1-L)`. LP exhausted its search
   budget on it. *The general 1–4.5% growth is NOT this bug* — that is the IoU optimum differing
   from the area match, and is the search working.
2. **`search_boundary_hit` is a false positive detector.** It flags a fit sitting on the box edge
   without testing whether the score is still rising. Probe before escalating.
3. **`foot` is not foothills.** R3 forbids lifting terrain from it — it is a mountain-ink fringe.
   Use `hill | inner_foothills` from `resolved_fields.npz`.
4. **Polnaria: white page read as land** (45.8% vs a true 10.9%); **filling the disc returned the
   ocean as land**; **the coastline stroke became a mountain ring** via antialiased snow-like
   pixels; **lone stamps were swallowed by the hill mounds they sit on**.
5. **Mountain stamps must not be split by ink colour** (R7-1). An attempt to fix (4) that way
   halved Polnaria's mountain share and double-counted pixels.
6. **The inherited Polnaria projection was wrong.** `polnaria_polar.json` said rim = 25°
   colatitude; the true value is 27.5° (149.0 px/degree), confirmed independently by the sheet's
   own drawn parallels. **Corrected under R10-4**; old values kept under `_superseded_values`
   and in a `.pre-R6-fit.bak`.
8. **Unruled bands get no treatment unless you check.** The 40–60% ambiguous components fell
   through every branch of the height pass and rendered as flat plain — found by a validation
   sweep, not by eye. Fixed under R10-1. Sweep for silent holes after any classification change.
7. **No apron left plains and mountains separated by a cliff** — LP had 4.1% of land in
   500–1500 m against v6's 22%.

## 6. Open items for the next session

1. **Visual sign-off on the eleven height fields** (`heights_r7_20260918_v8/_R7_HEIGHTS_ALL.png`)
   before anything builds on them. Shown to the author; not yet explicitly approved.
2. **Erosion passes** — the largest remaining piece. R10 rules: **port to scipy, do not install
   OpenCV.** The physics is numpy already; cv2 only accelerates morphology and labelling, and it
   is the library derivation 13 blames for the SIGFPE storm. Benchmarks for the needed scipy ops
   are in R10. Droplet texture (~100M lifetimes/sheet) needs vectorising either way.
3. **Sil craters** after erosion (R8-3).
4. **Phase C**: stitch → bathymetry → downsample to 481×1024 → validation. Must test land with
   the land mask, never `h > 0`.
5. **Non-Polnaria southern land** (to −74.9°) is covered by no flattening rule (R8-1).
6. **A lone 6,500 m peak at 5°S 13°E** implies a hotspot; L2 has never been asked.
7. **35% of Polnaria is off-grid** beyond 84.375°S, preserved natively but absent from every
   world-grid field. Any polar area or albedo budget computed on the grid alone is truncated.
8. **L4–L9 re-run** on the new terrain.
9. Carried from S4: droplet directional gouging bias; valley planform radial not dendritic.

## 7. Preservation

Per R8-4, nothing is deleted or overwritten. Superseded generations are kept beside the current
one and are the defect record: Polnaria `polnaria_20260918`, `_v2`-`_v4`, **`_v5`** (masks), with `_v4/fit2`, `_v4/world_filled`;
ranges `ranges_20260918`, `_v2`, **`_v3`**; heights `heights_r7_20260918`, `_v2`-`_v7`, **`_v8`**. Current generation in bold. Every output carries a producer string, its inputs and its
parameters.
