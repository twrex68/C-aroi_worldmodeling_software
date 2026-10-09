# Author rulings R10 — ambiguous ink, polar fill, Polnaria coastline, stale convention

**Given 2026-09-18.** Chain: R2 → R3 → R4 → R5 → R6 → R7 → R8 → R10.
(No R9 file: the fractal Riftlands rim and lone-peak skirt blending are recorded inside R8's
successor work and in derivation 18 as "R9 refinements".)

---

## R10-1 — Ambiguous ink becomes lone mountains, connected to the nearest range

R7-2 ruled the 60%/40% circle test but left the **40–60% band unruled**. Those components were
therefore given no height at all — not crest, not lone peak, and excluded from hills — so
**4,896 px of drawn mountain ink rendered as flat plain**. Maris held 3,804 px of it, 92% of
which sat at plain height. The defect was found by a validation sweep, not by eye.

**Ruling: treat them as lone mountains, connected to the nearest range via roughland/highland.**

Implemented as: ambiguous ink joins the lone-peak treatment, and a corridor of elevated rough
ground is drawn from each ambiguous component to the nearest range, raised to 45% of the
plain→hill-top span — never to crest height, and applied with `max()` so it cannot lower
anything. The peak reads as detached but related, rather than marooned on bare plain.

Only Maris (3,804 px) and Alturëasia (1,092 px) carry any ambiguous ink. After the fix Maris's
500–1500 m band moves 31.7% → 32.2% and its mean 427.5 → 430.2 m.

## R10-2 — The polar cells with no elevation take the plains formula

R6-3 gives the world map the 2,625 cells where Polnaria shows water and the world shows land.
They were land with **no elevation from any sheet**, since elevation comes from the detail sheet.

**Ruling: fill with derivation 11's plains formula**, `90 + 240(1 − e^(−D2coast/450 km))` — the
same relation every other lowland in the build uses, so nothing novel is invented for them.

Achieved: 2,625 cells, mean **157.5 m**, max **298.6 m**. Cell size is cosine-corrected for
latitude, which matters at 63–84°S.

## R10-3 — Polnaria's detail map wins on its own coastline; no collisions exist

The 1,440 detail-only cells — Polnaria land where the world map shows water — were characterised
before ruling. **97% (1,400 cells) fringe Polnaria's own body**, adjoining world components 191
(10,227 cells, −84.2° to −73.3°) and 192 (1,835 cells); component 191 is precisely the one
Polnaria's placed land covers. Only 9 cells touch anything else. They are a thin rind right
around the continent where the detail sheet draws its coast slightly wider than the world map,
spread across all longitudes — **contested coast on one landmass, not new islands.**

An earlier guess in conversation that these might be the islands below Ulthwain and Arisca was
wrong and is corrected here.

**Ruling: where Polnaria's detail map changes its own coastline, the detail map wins.** Where it
collides with another landmass, identify which.

**Measured: there are no collisions.** Polnaria's placed land overlaps **zero** cells of any of
the ten continents. The only near-neighbour is **Arisca-Ulthwain**, at 12 cells of *adjacency* —
Polnaria's coast reaching within a cell or two of its southern islands, never overlapping.

Nothing remains to arbitrate under this ruling.

## R10-4 — Correct the stale polar convention file

`intermediates/polnaria_polar.json` still recorded `rim_colat_deg: 25.0`, which R6 established is
wrong — it reprojects to 0.622 land IoU where the ten equirectangular sheets reach 0.91–0.97.

Corrected to the fitted values: rim **27.487° colatitude (−62.51°)**, 149.0 px per degree,
centre (4032, 4097.5), rotation −3°, no mirror. The superseded values are preserved in the file
under `_superseded_values` with a note saying not to use them, and the original is backed up as
`polnaria_polar.json.pre-R6-fit.bak`.

---

## Erosion library: port to scipy, do not install OpenCV

Asked which would give better erosion effects. **Neither — OpenCV does not touch the erosion
physics.** In `l3_continent_rf1` / `l3_fluvial_rf1` it is used for morphology, connected
components and resizing. Stream-power incision is numpy; hillslope diffusion is already an
explicit stencil because derivation 11 records that `cv2.Laplacian` is Sobel-scaled and blows up;
priority-flood sink removal is not a cv2 function at all.

Benchmarked on a full 8192×8192 frame: closing 1.24 s, labelling 0.47 s, dilation×5 0.80 s,
distance transform 6.65 s, gaussian σ=3 2.04 s, grey dilation 2.07 s, 5-point Laplacian 0.57 s.
All affordable.

OpenCV 5.0.0 is the library derivation 13 documents as causing the SIGFPE storm on the old VM,
where **importing it was sufficient** to corrupt ordinary numpy float math. Reintroducing it buys
speed on utilities and no erosion quality.

**Caveat that applies either way:** derivation 11's droplet texture runs at 1.5 droplets/px,
roughly 100M droplet lifetimes per 8192² sheet. It needs vectorising whatever library is used,
and if it has to be thinned that costs fine texture — not valleys, which come from stream-power.
