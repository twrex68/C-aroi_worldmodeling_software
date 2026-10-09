# L3 — Topography & Bathymetry

**Purpose.** Turn the L2 tectonic story + L1 masks into a continuous elevation field (land) and depth field (ocean), obeying the relief ceiling, realistic relief bands, and post-erosion expectations. L3 is the surface every fluid layer (L4 ocean, L6 precip orographics, L8 rivers) runs on, so its gradients matter as much as its peaks.

**Inputs:** L1 masks (ranges/foothills/lakes/Riftlands), L2 belt types + kinematics, L0 relief ceiling.
**Outputs:** `l3_elevation.npy` (256×120) + `_hires.npy`, bathymetry, `CEAROI_L3_TOPOGRAPHY.md`, renders. Status: ✅ done v2 — land mean ~780 m, max 8,011 m, 9% > 3 km; ocean mean 3,834 m (4.0% deeper than Earth), deepest −12,000 m, 3 trenches at arcs.

---

## Physics / geology this layer rests on

**Relief ceiling.** h_max ∝ σ/(ρg) = **8,011 m** on Cëaroi (illiriac 1.10× × lower gravity). No peak exceeds it. Relief *bands* as a fraction of the ceiling (author-set): major collision crest ~8,010 m; typical collision range ~6,410 m; secondary ~4,410 m; dissected upland / northern ranges ~2,800 m; foothills ~1,600 m. Northern fjord-style ranges are **smaller/lower** than central collision ranges (author).

**The erosion heuristic — "draw high, expect lower."** Drawn/tectonic peak heights are *pre-erosion*. Real ranges are worn down: a feature built to ~2,500 m ends up ~1,500–2,000 m after erosion; the exponential elevation model k·x² (worldbuildingpasta) captures the steep-near-crest, gentle-near-base profile. Erosion also *builds* — sediment eroded off ranges fills basins and shelves (L8 deltas/fans downstream).

**Elevation scale & lowlands.** Lowland baseline is **low** (~380 ft / ~115 m; author) — plains dominate. Cëaroi target: plains-heavy, ~87% of land below the mid-relief band. Exponential (not linear) elevation scaling keeps a few high peaks and lots of low ground, matching Earth's hypsometry.

**Bathymetry.**
- **Shelves** — broad/slow on passive margins, narrow on active (subduction) margins.
- **Abyssal plains** — deep, gently varied (~3,800 m mean here).
- **Trenches** — at subduction arcs only (Cëaroi: 3, at the arcs). Deepest −12,000 m.
- **Ridges/swells** — low broad rises at spreading centers and hotspot swells.
- **Shallow warm seas** — the Libera Sea (W, between LP and U/A) and tropical reef shelves; shallow → warm → reef-friendly (L4 chemistry).

Ocean depth targets (author): mean 2–5% deeper than Earth (got 4.0%); deepest 5–10% deeper (got 9.7%).

---

## Method

1. **Seed peak heights from L2 belt type**, scaled to the relief bands (collision > arc > old/northern), placed by the L1 stamp-density field — **not** by per-stamp size (unreliable). Use the author's regional ordering where the density field is ambiguous.
2. **Apply the erosion transform** (exponential profile + smoothing) so crests come down to post-erosion values; keep multi-scale fractal detail so belts don't render as ruled ribbons.
3. **Set lowlands to the low baseline;** Riftlands flat (~450 m) with incised canyons; hotspot peaks per their track.
4. **Build bathymetry:** shelves by margin type, abyssal baseline with varied (noise) relief, trenches **subtracted** at arcs, ridge/hotspot swells added, Libera Sea and reef shelves shallow-warm.
5. **Emit** coarse (256×120) + hires fields, with a `_meta` string recording version + method + key stats.

### Validation checks
- No cell exceeds 8,011 m; band fractions match author intent (9% > 3 km; plains-heavy).
- Hypsometric curve looks Earth-like (few high peaks, broad low ground).
- Ocean mean/deepest within the author's "2–5% / 5–10% deeper" targets.
- Trenches only at arcs; ridges present and not blocky-erased.
- **Render and look at it** (fields, not just scalars) — L3's known weak spot is blocky ridges; a hillshade eyeball catches it.
- Gradients (dE/dx, dE/dy) are smooth enough for L6 orographics and L8 routing — no single-cell cliffs that will make rivers or rainfall spike.

### Pitfalls (bug list — do not reintroduce)
- **Trenches must SUBTRACT a depression, not `np.minimum` the field** — clamping pulls the whole ocean to abyssal baseline and erases ridges.
- **Lakes must be LAND for the elevation build**, then painted as water; set the lake surface from a LOW percentile of its own pixels, or alpine lakes end up miles high and render as rimmed craters.
- **Fractal detail must not vanish at range edges** — amplitude ∝ ORh^0.35 with multiplicative range-width/crest modulation and multi-scale coordinate warping, or belts become ruled ribbons.
- **Ocean warp gated ~7° beyond the coast** — or shelf depths get dragged into the abyss.
- **Warp every mask alongside its field** — an unwarped mask slides features into the wrong zone; anything meant to interact with rendered terrain goes in the MODEL, not the renderer (render warp displaces up to ~3.5°).
- **Cap trench-vertex snapping (~7°) and drop un-snappable vertices.**
- **Don't reuse v2 heights** — v3 ceiling (8,011 m) differs from v2 (7,707 m) because gravity dropped; recompute.

---

## §2a material-property flags
- **Peak-height ceiling (8,011 m)** — the defining §2a result; confirm the 1.10× illiriac factor before locking heights.
- **Slope / cliff / canyon-wall stability** — Riftlands crater-canyons (Sil Eterna 2.10 mi deep) and Carrand Sea stepped mile-wide waterfalls hold steeper/deeper than Earth would if illiriac rock is stronger. ASK before setting wall angles and canyon depths; these are visible, story-relevant features where the material choice shows.
- **Ice load** (isostatic depression under polar sheets) is an L5 concern but couples to L3 elevation — flag when L5 sheets land.

## ASK-don't-decide choices at L3
- **How tall is each belt after erosion?** Present drawn/tectonic height + erosion factor + candidate post-erosion values.
- **Canyon/cliff depths and wall angles** (Riftlands, Sils) — material-dependent, so a joint §2a + Rule-1 ask.
- **Shelf width per margin** — passive (broad) vs. active (narrow) is usually inferable from L2, but ambiguous margins ASK.
- **Ridge treatment** — current ridges are "functional but blocky"; whether to invest in better ridge morphology is a middle-ground/invest-upfront call (they feed L4 currents only weakly).

## Habitability read-out (L3 level)
Now the terrain a person actually lives on exists. Plains-heavy, low baseline → lots of farmable, walkable land (on-goal). Tall collision interiors → cold, thin-air highlands where the 6,815 m scale height and 4.46 °C/km lapse make even mid-peaks bitter; passes are the only ways through (airship ceiling matters). The Riftlands are a hard, canyon-scored province — survivable along the canyons, hostile on the cracked plain. Shallow warm seas (Libera, reef shelves) → rich fisheries, good sailing, future reefs. Flag for the author: **elevation is the last cheap-to-change layer before the fluids run.** If L6 later strands a region in rain shadow or L8 can't route a river out of a basin, lowering a belt or opening a pass here is the fix — after L4 currents are built on this bathymetry, changes get expensive (Rule: upstream corrections force downstream re-runs).

## Tools
- **Wilbur** (erosion/terrain sculpting), **gospl** (erosion & deposition simulation, geodynamic) — the community tools for realistic erosion if the parametric transform proves too crude.
- Python: numpy/scipy for the height build, distance transforms, gradient fields; the hires field via smooth upsample.
- **RAM ceiling (3.8 GB VM):** this is why L-stack fluid layers use coarse-solve-then-upsample; L3 hires (1024×481) is fine, but don't try to hold every layer's hires field at once.
- Reproducibility: save the height-build + erosion + helper (`dEdx`/`dEdy`, `dist_km_coast`) scripts as versioned files named in the state doc — helper drift amplifies into L6 precip (10–15% in mountain-ITCZ regions).

## Sources
- Cëaroi: `project_cearoi_layers` (L3 state, bug list), `CEAROI_L3_TOPOGRAPHY.md`, `project_cearoi_map` (relief ceiling, bands).
- Erosion/landform method: `references/worldbuildingpasta` (erosion, k·x², tectonic landforms), `references/rollforfantasy`, USGS GMTED2010 elevation reference. See `REFERENCES.md` → "L3 / elevation & erosion."
