**F124 — The erodibility bands are WITHDRAWN (the integrator, 2026-10-03; `<scratchpad>/bandtest/`). Chain v3; the ET pilot re-run (`20261003_m3`).**
- *The test:* driver v41 on the pilot field m1, with the chain's exact driver arguments, on two 320 × 320 windows and three settings each. In-window range means at the lowered eastern belt (yx 4142,4059):

  | setting | range mean |
  |---|---|
  | no bands | 2,833 m |
  | `strike=local` | 2,352 m (−17%) |
  | `strike=local;norm=1` | 2,621 m (−7.5%) |

  - The norm took the multiplier's mean from 1.48 to 1.00.
  - Erosion responds non-linearly to erodibility, so even mean-1 bands remove more rock.
- **The render decides it:**
  - Without bands the new field gives densely dissected ranges, like r1.
  - WITH bands, normalised or not, the ranges become long, smooth, sausage-shaped ridges with flattened lowlands between them. That is far worse than the raster lock they were meant to cut.
  - **F104 / F108 adopted the bands on the axis-lock metric alone. That was the integrator's error. They are withdrawn from the rollout.**
  - The comb repairs that remain: the Stage C v23 family warp / blend and support taper, and the guarded `--fit-texture-preserve` (tier 1).
- **The fjord-district streaks are NOT from the bands.** At the ET district window (yx 7358,3088) all three settings show the same parallel straight valleys running down the raised coastal ramp. They come from the fjord-upland regime (the same regime as the accepted LP / Kethara fjords). The R117-1 fjord carving cuts the real troughs at the coast. They go to the author on the fjord review plate.
- **Chain v3** (`scripts/c1_s12_medium_chain_v3.py`):
  - no bands; driver v41 with `--fit-texture-preserve --ftp-guard`;
  - interiors pass A reads the Stage F surface;
  - the spike grade and the 1,100 m collapse run after interiors B2, immediately before the final integrity pass.
  - The ET pilot re-run is m3 (`--upstream-tag 20261003_m1`, fresh work `<scratchpad>/_work_medium_m3`), launched detached. Without bands the tile signatures change, so Stage D re-grows in full.
- Driver v41's `norm` key stays available (default off) and is not used.

