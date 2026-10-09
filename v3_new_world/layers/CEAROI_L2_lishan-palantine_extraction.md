# Cëaroi v3 — L2 Continent Extraction: Lishan & Palantine (method validation)

**2026-09-16.** First continent extracted, chosen because it carries Tyler's
annotated freshwater/drainage reference sheet — the ideal place to validate the
method before running the other ten landmasses.

## What was extracted

| Feature | Result |
|---|---|
| Mountain ranges | 2.5% of continent land — the western double-arc, the Num Ri arc curling around the Riftlands, the diagonal SW chains, the southern chains |
| Foothills / rough country | 4.2% — the dissected northern coast (scattered stamps) and range fringes |
| Riftlands | canon feature located (grey disc + four Sil crater spots); marking needs refinement |
| Freshwater (Carrand Sea + great lakes) | 4.1% — large central Carrand Sea, northern great lake (drains north over the falls), western lake — all from the annotated sheet |
| Drainage | routes from the annotated yellow lines |

## The extraction method (validated — for reuse on all continents)

The mountain-stamp signal was the hard part and took many iterations. Findings:

1. **The reliable mountain signal is FULL-RESOLUTION local contrast.** These
   Inkarnate stamps are detailed snow-capped glyphs: white/silver caps + dark rock
   flanks on green grass. That gives high *local brightness variance*. Grass is
   smooth. Local std (window 5 px) at native resolution cleanly separates them
   (mountain p75 ≈ 17 vs grass ≈ 3).

2. **Downsampling destroys the signal — detect at full res, then block-average.**
   At reduce-4 the stamps blend into grass: mountain regions average the *same*
   green and saturation as grass, and dark-pixel fraction collapses from ~25% to
   ~2%. The working pipeline is: compute the texture mask at native 8192 px →
   morphologically close it into stamp bodies → block-average (K=8) into a density
   field → threshold. Block-averaging a full-res mask preserves density that
   thresholding-after-downsampling loses.

3. **Colour, saturation, greenness, and dark-pixel density all failed** as primary
   signals. Grass is mottled and its greenness varies (11–53); saturation Otsu
   splits *within* grass; dark pixels are contaminated by coastlines and the
   Riftlands, and don't fill stamp bodies. Local contrast is the one robust signal.

4. **Ranges vs foothills** = neighborhood coverage of the mountain-body cells.
   Dense contiguous coverage (>0.30 in a ~12-cell window) = range; sparse/scattered
   = foothills / rough country / lone peaks. This matches Tyler's rule (thick
   clustered stamps = ranges; spread-out stamps = foothills where the true range ends).

5. **Coastline false positives** are removed by eroding the land mask inward a few
   px before classifying (the shoreline blend reads as ink/texture otherwise).

6. **Lakes and drainage** on this continent come from the annotated sheet, not
   inference: red outlines (fill → freshwater bodies), yellow lines (drainage),
   black marks (falls). Extracted by colour-difference from the base sheet. For the
   other continents (no annotation) lakes must be identified from the base and
   drainage routed to the nearest coast via valleys.

## Stamp size = relative mountain magnitude (Tyler, 2026-09-16)

**Canon rule for L3 heights:** a stamp's drawn size roughly encodes the *relative*
size/height of the mountains. The **northern fjord-structure ranges are smaller and
lower** than the large central-continent ranges (the western double-arc, the SW
diagonals, the Num Ri arc around the Riftlands).

**Automated per-stamp size measurement is unreliable on this sheet** and was not
trusted. Tested and rejected: blob-size (confounded — dense chains merge into big
blobs reflecting chain length, not stamp size), contrast amplitude (small northern
stamps still shade sharply), range thickness (dominated by the closing op), and
isolated-stamp size (the dissected northern coastline texture closes into large
blobs, which perversely made the north measure *larger*). This is the skill's own
limit: individual glyph size is only recoverable from an exposed foot, not inside
merged chains.

**Therefore L3 height assignment uses the author's stated regional ordering** —
central collision ranges high, northern dissected uplands low — placed by the
density/presence field, rather than an automated size proxy. This follows the
skill's governing principle: where extraction is ambiguous and the author has
stated the answer, use the author's answer.

## Refinements — DONE (2026-09-16)

- **Riftlands disc** ✅ detected as the smooth grey-flat region (green≈0, low local
  variance, mid-brightness) enclosed by the Num Ri arc; ~870 cells, marked.
- **Saddle passes** ✅ 7 passes detected as gaps that bridge two *substantial* range
  segments (consolidate arcs first, then a gap flanked by ≥2 real segments = a
  saddle). Requiring substantial flanking segments killed 100+ false passes in the
  fragmented northern scatter. Coordinates in `intermediates/lp_passes.json`.
- **Registration** ✅ Riftlands-anchored coastline fit. The world Riftlands disc is
  at world cell (59, 28) = **lon 83°E, lat 45°N**. Continent placement: **cols
  16.5–78.5, rows 4.8–61.8 → lon ~23–110°E, lat ~0–78°N**, coastline median 0.57
  cell (~90 mi). Coarse — it hit the upper search bound, so the true width may be a
  touch smaller; scale to be tightened when all continents are registered together
  for the global composite. Details in `intermediates/lp_registration.json`.

Note on method: an unconstrained coastline search found a false minimum in the
southern hemisphere (the skill's "spurious global minimum" warning). Anchoring on
the Riftlands disc first, then fitting scale+offset by coastline, avoids it — a
reusable pattern where a continent has a unique landmark on both sheets.

## Artifacts

- `renders/lp_deliverable.png` (side-by-side), `lp_composite.png`, `lp_texmap.png`.
- `intermediates/lp_ranges.npy`, `lp_scatter.npy` (foothills), `lp_rift.npy`,
  `lp_lakes.npy`, `lp_drain_annot.npy`, `lp_tex.npy` (mountain intensity field),
  `lp_land.npy`.
- `scripts/lp_mountains.py` (v20, the validated extractor), `lp_annotations.py`,
  `lp_composite.py`, `lp_deliverable.py`.
