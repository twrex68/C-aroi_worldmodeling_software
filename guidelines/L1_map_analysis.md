# L1 — Map Analysis

**Purpose.** Turn the drawn maps (world sheet + 11 landmass close-ups) into machine-readable masks and fields on the 256×120 grid: land/ocean, mountain ranges vs. foothills, lakes, saddle passes, special features (Riftlands, drainage), and a registered global composite. Everything downstream is built *from* these masks, so L1 errors propagate the furthest — get the masks right and validated before L2.

**Inputs:** 23 source maps in `Review\` (world grid/no-grid 8192×3848; 11 close-up pairs; Ela Tarëm 10496×16384 at 2× DPI; Polnaria world-map-only).
**Outputs:** `global_feature_map.npy` (0 ocean / 1 land / 2 foothills / 3 ranges / 4 lake / 5 Riftlands), per-continent masks, `registration_all.json`, overlays. Status: ✅ built (all 11 landmasses extracted + registered; world reconciled to B-R, 28.56% land).

> This layer is where **Rule 1 (ASK, don't decide)** bites hardest — the maps are art, and almost every mark admits more than one physical reading. Read `project_cearoi_extraction_limits` before trusting any extraction.

---

## What the drawing can and cannot tell you

The maps are age-of-sail in-world artifacts (Rule 4): **feature position and existence are canon; sub-grid detail is licence.** One cell = 160.3 mi. Coastlines may take fractal detail within ~65 mi of the drawn shore but may not move at map scale. Stamp *placement* is signal; stamp *size* is a weak, noisy proxy for magnitude (see below). Colour is unreliable for land biomes (see `extraction_limits`) — only ocean/land/ice/blight separate cleanly.

---

## Method — the validated extraction recipe

**Land / ocean = B − R > 15** (blue water). *Not* B − G: grey mountain stamps satisfy B−G's ocean test and flip dense-mountain cells to false "lakes"; B−R keeps grey mountains as land. This one-line choice was a real bug — see pitfalls.

**Mountains = full-resolution local contrast.** Local std of brightness > 9 (snow-capped stamps are high-variance against smooth grass) → morphological close to fill bodies → block-average at K=8 → density field → **ranges where coverage > 0.30**, else **foothills**. **Detect at native resolution, then block-average — downsampling before detection destroys the signal.** Colour / saturation / greenness / dark-pixel tests all fail for mountains.

**Lakes** = inland blue water not connected to the map border, minus mountain pixels. **Passes** = gaps flanked by ≥2 substantial range segments (consolidate arcs into chains first, then find the cols). **Riftlands** = the grey flat disc (unique signature) on the NW continent.

**Registration of close-ups to the world grid.** The close-ups are at **inconsistent grid scale and shown at different rotations/reflections** vs. the world map — detail is exact only in the zoom's own frame. Register by **area-matched scale + IoU + rotation(15° steps)/reflection search**, anchored on a unique landmark (e.g. Riftlands) plus coastline fit. **Do not use coastline nearest-neighbour** as the primary objective — an unconstrained coastline search hits false minima (shrink-inside). Confirmed per-continent rotations live in `rotate_fits.json` (LP 0°, Maris 90°, Kethara 15°, Karas Guran 30°, Kal Ushar 0°, Arisca+Ulthwain 0°, Alturëasia 15°, Sironia 45°, Kal Torith 330°, Ela Tarëm 0°; no reflections; IoU 0.70–0.91). The composite **must include island mountains** — place features on all land in a region, not just the main body.

**Grid detection.** Autocorrelation of the gridded world sheet: 32-px period ⇒ 8192/32 = 256 wide, 3848/32 ≈ 120 tall ⇒ the 256×120 frame. Ela Tarëm is 2× DPI (10496×16384) — use `reduce=2` in `continent_extract.py` to keep stamp scale and avoid OOM on 7 GB.

### Validation checks
- Land fraction lands near canon (world reconciled to **28.56%** with B−R; area-weighted 27.67%). A B−G run gives a different, wrong number — cross-check the two if a mask looks off.
- Overlay every mask on its source map (`renders/*_overlay.png`) and **eyeball it** — scalar tests pass on masks with visible artifacts (a recurring lesson across layers). Range/foothill/lake/pass masks each get a look.
- Registration IoU in the 0.70–0.91 band; anchor landmark lands where the world map puts it.
- **Author confirms continent→world correspondence.** Auto shape-IoU mis-slots similar continents, and the v3 redraw *repositioned* continents vs. old canon — so the correspondence was corrected by the author (confirmed positions in `project_cearoi_layers`). This is a Rule-1 outcome: ASK the author for the correspondence, don't infer it.

### Pitfalls (from the version-independent bug list — do not reintroduce)
- **B−G instead of B−R** for land/ocean → false lakes on mountainous continents.
- **Downsampling before mountain detection** → signal destroyed; always detect native, then block-average.
- **Mountain-texture classification without a hard low-pass first** → the map *grid lines* get caught as mountain texture. Downsample 8–16× with LANCZOS for the density step and eyeball the mask.
- **Longitude wrap:** any polyline (coastline, range, drainage) crossing 0°/360° must be `np.unwrap(lons, period=360)` before densifying, or it smears the long way across the planet. The v3 world map is a full 360° wrap — this matters more than in v2.
- **Coastline-NN registration** hits shrink-inside false minima — use IoU + landmark anchor.

---

## §2a material-property flags
None at L1 — this layer measures the drawing, it doesn't derive physical limits. (The relief *ceiling* that will scale the extracted stamp-density field is an L0/L3 concern.)

## ASK-don't-decide choices at L1 (the catalogue for this layer)
This layer *is* the translation layer. Recurring choices to put to the author, each with the measurement + candidate readings + implications:
- **Does stamp size encode height, extent, prominence, or nothing?** (Author ruling: size ≈ relative magnitude, but automated per-stamp size is unreliable on merged chains + coastline texture → use author's regional ordering for L3 heights, placed by the density field.)
- **Do mountain-range gaps mean open ground or brush spacing?** (Author ruling: gaps are intentional **passes** — high cols above flanking lowland.)
- **Is a colour fill terrain, ice, vegetation, or political shading?** (Land biomes unreliable from colour — see `extraction_limits`.)
- **Does a coastline wiggle carry information or is it the pen?** (Sub-65-mi detail is licence.)
- **Is a feature's absence a statement it isn't there, or that it wasn't drawn?** (e.g. canon has **no fjords** — cold coasts are ice-floe coasts and cliffs; absence there *is* a statement.)
- **Continent→world correspondence** after a redraw — always ASK.

## Habitability read-out (L1 level)
L1 doesn't produce climate, but the land distribution it measures already sets the habitability ceiling: land peaks at 40–50° and dips at 20–30°, so **the geography itself minimizes desert surface and maximizes temperate land** — the redraw succeeded at the author's goal. Flag for the author: this is the moment the *shape* of habitability is fixed. If a later layer finds a continent comes out uninhabitable, the cheapest fix is often here — moving or reshaping a landmass — so L1 masks are the thing to revisit first. That is the whole point of the read-out (§2b): name which outcomes trace to the drawing.

## Tools
- `modeling/scripts/continent_extract.py` (validated; optional `reduce` arg for high-DPI sheets), `rebuild_composite_rotated.py`, `rotate_fits.json`, `registration_all.json`.
- Python: numpy, scipy.ndimage (local std, morphology, labelling), PIL/Pillow (LANCZOS downsample), skimage (optional).
- **Reproducibility:** any helper (coarse-land builder, distance-to-coast, gradient computer) must be **saved as a versioned script** and named in the state doc — two implementations of the "same" helper differ by a few percent and that drift amplifies downstream (learned on Karas Guran, v11→v12). See `REFERENCES.md` → compute discipline.
- **Local compute:** device_bash is down on Tyler's machine; extraction runs cloud-side, masks moved with stage/commit. Watch the 7 GB / 3.8 GB VM RAM ceilings — detect native-res per-continent, not the whole globe at once.

## Sources
- Cëaroi method + bug list: `project_cearoi_layers`, `project_cearoi_extraction_limits`, `project_cearoi_map` (map frame, locked decisions).
- Method background: `references/rollforfantasy` and `references/madelinejames` (top-down map reading), `references/worldbuildingpasta` (cartography, projection). See `REFERENCES.md` → "L1 / cartography."
