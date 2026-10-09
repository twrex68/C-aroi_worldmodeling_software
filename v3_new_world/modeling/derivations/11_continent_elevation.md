# 11 — Per-continent native elevation (B1)

**Status 2026-09-17: first full LP build complete, pre-gate.** Scripts: `scripts/l3_continent_rf1.py` (base),
`scripts/l3_erosion_regions.py` (erosion regime map), `scripts/l3_fluvial_rf1.py` (stream-power + droplets),
`scripts/l3_b1_finalize.py` (ceiling clamp + canonical output), `scripts/l3_b1_render.py` (look test + acceptance).
Output: `intermediates/rf1/cont_elev_lp_rf1.npy` (7572×8192 float32, 2.146 km/px) + `_meta` sidecar.

## Physical target
A drawn massif is a statement about where high ground is, not about its internal height distribution. The build
turns masks (land / range / lone peak / foothill / lake / Riftlands / pass corridors) into an elevation field that
respects the author's relief bands, then erodes it fluvially.

## Governing relations and constants
| Step | Relation | Constants | Basis / sensitivity |
|---|---|---|---|
| Plains | h = 90 + 240(1 − e^(−D2coast/450 km)) | 90 m shore, 240 m rise, 450 km scale | author formula (v2 carry-over); sets 68% of land below 500 m |
| Crest | h = plain + (CEIL − plain)·dens^0.9·min(1.25·shape^0.55, 1) | dens = 32-px Gaussian of range mask, normalised at p90; shape = per-massif distance-to-edge / max | **shape term added 2026-09-17**: without it the normalised density saturates and a massif becomes a band-ceiling plateau (land mean 903 → 628 m, >3 km 8.4 → 4.3%) |
| Lone peaks | h = plain + (1680 + 2960·√(area/A_ref) − plain)·(d_edge/d_max)^0.8 | A_ref = sheet blob break (LP 10,000 px) | ruling R-B1-1; LP lone-peak p99.9 = 3,112 m |
| Foothills | h = plain + (1680 − plain)·footdens | 19-px Gaussian, p90 normalisation | author band |
| Apron | grassfire h(x) = max_src(h_src − s·d), source clipped to plain + CAP | s = 14 m/km (1.4%), CAP = 800 m, √2-weighted diagonals, ¼-res | CAP 400/800/1680 moves land mean by 25 m — insensitive; √2 weights avoid the v2 diamond artifact |
| Cliffs | coastal cells with hinterland > 350 m, or fBm selector > 0.62 | 0.5·hinterland, clipped 120–700 m | author step order |
| Dissection | h += damp·min(relief·430, 2600)·tex | tex = two ridged fBm (10 oct @ 0.58, 9 oct @ 0.56); damp = 0.45 in pass corridors | amplitude ∝ relief keeps plains flat |
| Pass saddles | crest = approach_p40 + 0.35·(flank_p90 − approach_p40), blended over 100 px | 0.35 | **ruling R-B1-2**; 69 corridors (7 author-marked + detector) |
| Riftlands | floor −250 m ± 30 m, rim +300 m over plain | canon | — |
| Sil craters | Gaussian pits at the drawn glyph positions, canon depths by drawn size | −3630/−2500/−2260/−2180 m; widths 8/6/5/4 km | **rulings R-B1-3 + R-B1-3b (applied 2026-09-17)**: canon says the glyphs are drawn oversized, so width comes from canon, not from glyph size |
| Fluvial | dz = K·A^0.5·S, A in km², S in m/m, capped at ½ the drop to the receiver | K = 200, 8 passes, sinks removed by priority flood each pass | swept 25/75/200/500 (approved) |
| Channel head | incision only where A ≥ A_crit | per-cell 400 / 120 / 40 km² | **ruling R-B1-5**: 70% / 25% / 5% of land by an erosion-expectation score |
| Hillslope | dh = D·∇²h, explicit 5-point stencil | D = 0.18 (0.09 in the high class), 6 iterations/pass | D ≤ 0.25 for stability; cv2.Laplacian(ksize=3) is Sobel-scaled and blows up — use the explicit stencil |
| Ridge grain | ridged fBm at 40-px base wavelength × relief, inside mountain classes, added BEFORE incision | amplitude 1,200 m (0 / 600 / 1,200 compared) | **R-B1-6**: raises mountain high-pass roughness 51 → 188 m so the stream-power pass carves spurs and ravines instead of parallel rills |
| Fjordland | LP north of 55°N: crest profile exponent 1.8 (vs 0.55), crest-seed range mask eroded 9 px, foothill band ×0.55, apron skirt 350 m, minor chains capped 1,500 m, erosion score +0.25 | — | **R-B1-7** (author: smooth the fjordland — rough and imposing but more habitable). Peaks still reach the 2,950 m band |
| Texture | droplet erosion, density 1.5/px, brush radius 3 | from the approved droplet sweep | adds hillslope grain; alone it does not cut valleys at 2 km/px |
| Ceiling | h = min(h, CEIL) everywhere, sea set to 0 | 8,424 m; 2,950 m north of 55°N (LP) | droplet deposition had pushed 278 cells over |

## Erosion-expectation score (proxy, to be replaced)
slope 0.45 + maritime(e^(−d_coast/300 km)) 0.25 + latitude belt 0.20 + windward aspect 0.10 − 0.35 in the Riftlands,
smoothed, then split at the 70th/95th percentile. **This is a stand-in for L6 precipitation and L8 discharge** and is
tracked debt: re-derive the regime map from real precip/runoff once those layers exist (author instruction).

## Alternatives considered
- **Droplet-only erosion** (the v2 engine): measured on LP tiles — six settings moved the land mean by 11 m and
  produced granular bumps, not valleys. Rejected: a droplet's 44-step life spans 95 km at 2.15 km/px and each step
  sees a gentle slope. Kept as a texture pass only.
- **Rougher fractal base** to give droplets channels: produced pitting (channel density 0.064 → 0.030). Rejected.
- **Stream-power without a channel-head threshold**: cut a gully every 2–3 px (hachure). Rejected.

## Achieved (LP v5, after ceiling clamp)
land mean 554 m · 75.2% < 500 m · 17.1% 500–1500 m · 3.1% 1.5–3 km · 4.5% > 3 km · max 8,424 m (ceiling held) ·
range crest p99.9 7,781 m · lone peak p99.9 3,459 m · Riftlands floor −340 m · Sil floors −3,630/−2,500/−2,260/−2,180 m ·
channel density 0.027 · channel continuity 0.995 · pit fraction 0.009.
**Fjordland (north of 55°N), before → after R-B1-7:** mean 587 → 346 m · below 500 m 54.1% → 74.3% ·
above 1,500 m 3.1% → 0.7% · highest peak unchanged at 2,950 m.

## Known limitations (all tracked)
2. **Valley planform is radial, not dendritic.** One erosion episode on a drawn massif organises flow outward from
   the range front. Author decision 2026-09-17: log as debt, revisit after L6/L7 precipitation and L8 hydrology so
   the refinement is informed by real discharge.
3. **Fine texture**: improved by the ridge term (R-B1-6) but the grain is fractal, not a true crest skeleton;
   spur/ravine spacing is set by the noise wavelength rather than by the massif's own ridge network.
4. **Lake cells are held at plain − 25 m**, which the incision then rings with a shallow moat. L8 sets real lake
   levels and outflows; revisit there.
5. Erosion-regime proxy (see above) is not climate.
