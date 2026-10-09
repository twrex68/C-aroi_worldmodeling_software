# Three topographic illustration styles for Cëaroi

23 September 2026 · Design proposals based on visual review of all **41 images** in `Review/3rd party Reference images/`.

**Recommendation: Living Atlas for the main atlas; Sculpted Copper & Teal for relief-focused plates; Prismatic Survey for elevation and drainage inspection.** They share faithful source geometry but differ in colour semantics, lighting, spatial detail, linework and typography.

This is an art-direction and implementation specification, not a new physical-model generation or an adopted house-style change. All palettes, lighting values and line weights below are **proposed artistic defaults**. They are not measurements, canon values, or claims about Cëaroi's terrain or climate. No production terrain, hydrology, climate, canon or release pointer was changed.

## What the reference collection contributes

The strongest common feature is **nested relief**: broad mountain masses remain readable while smaller ridges, tributary valleys, scarps and coastal detail remain visible within them. Flat country has its own subdued drainage texture. High detail means coherent geography at several scales, not uniform sharpness or added noise.

The reference families contribute different things:

| Family | What to carry into the synthesis |
|---|---|
| Africa, South America and US natural-colour relief | Quiet broad colour fields, distinct mountain fronts, readable branching drainage, clear freshwater |
| Europe and historical physical atlases | Balanced land and sea, restrained linework, legible labels, warm/cool separation of heights |
| Neutral Alps, India and Caribbean relief | Fine sculpted surface, matte copper/stone land, teal water, confident directional illumination |
| Washington, Oregon, Pennsylvania and other state elevation posters | Explicit elevation colour progression, sharp dissection, strong separation of plains, plateaus and ranges |
| Monterey canyons, North Atlantic, Arctic and island bathymetry | Seafloor as terrain: canyons, shelf breaks, ridges and seamounts; depth contours that follow the bed |
| Greenland surface, bed and thickness maps | Different physical quantities need different views and legends; bed elevation, ice thickness and visible surface are not interchangeable |

Some supplied images have oblique cameras, floating-sheet shadows, very deep black valleys, saturated spectral ramps or densely packed labels. Those are optional presentation effects, not prerequisites for detailed cartography. The main map stays top-down and readable. Source watermarks, existing text, borders and identifiable artwork are not incorporated into the new designs. These are visual observations, not assertions that every reference accurately depicts its named geography.

All references have stable IDs R01–R41 in `reference_review_v3/report.json` and the five contact sheets. An annotated filename index accompanies the comparison board.

## 1. Living Atlas

**Character:** a detailed physical atlas that feels natural, calm and explorable. Soft sage lowlands become olive foothills, ochre uplands and muted stone mountains. High ground is cool and pale. Oceans descend from subdued aqua to deep blue, with submarine relief almost as carefully described as the land.

**Synthesis:** the river clarity in the Africa relief image (R02), South America's continental readability (R34), the US elevation relief (R40), the balanced European physical atlas (R15), the historical Africa atlas (R35), and the continuous land–sea treatment in the global bathymetric maps (R08/R24).

**Distinguishing decisions**

- A dominant northwest light with two soft fill lights. Fine valleys remain crisp, while broad relief establishes the mountain mass.
- Moderate saturation and a generous midtone range. Avoid making every mountain dark brown or every lowland luminous green.
- Hydrography is a clear blue thread; sparse index contours support rather than dominate the relief.
- Quiet serif landform names, italic water names, sans-serif measurements. Use supplied names only.
- Green is **elevation tint** in this default. It does not claim rainforest, fertile soil or any other vegetation. A land-cover version would require its own approved layer and separate legend.

**Best use:** the main world map and regional atlas sheets. **Tradeoff:** less immediate numeric elevation separation than Prismatic Survey; keep the legend close at hand.

**Reusable generation prompt**

> Render the supplied elevation, bathymetry and explicit water masks as Living Atlas: a highly detailed, top-down physical atlas with soft sage lowlands, olive foothills, warm ochre and stone uplands, cool pale high summits, and a continuous pale-aqua-to-deep-blue seafloor. Preserve every supplied coastline, island, lake, pass, ridge and drainage course. Combine fine valley shading with broad mountain-mass shading under a dominant northwest light and gentle fill. Keep plains quiet enough to read subtle drainage, mountain crests crisp without black shadow, and submarine canyons legible. Use restrained index contours and small, clear cartographic labels. Elevation colours are a cartographic key, not vegetation; show snow only where an ice/snow mask is supplied. No invented terrain, rivers, vegetation, labels, depth shelves or perspective distortion. Implement the fixed palettes and numerical defaults in styles_v1.json, with recorded source hashes, resolution, datum and vertical exaggeration.

## 2. Sculpted Copper & Teal

**Character:** a precise, tactile terrain sculpture viewed from above. Land resembles matte sandstone and copper-tinted clay; shelves and basins are turquoise and petrol blue. Shape and light do most of the work. Canyons, folded ranges, escarpments and seamounts are the focal points.

**Synthesis:** the neutral Alps (R04), neutral India (R21), Caribbean/Gulf relief (R10), raised survey sheet (R03), and the sculptural ridge examples (R14/R20/R38). Bathymetric structure carries the same surface treatment as terrestrial relief.

**Distinguishing decisions**

- A lower northwest key light gives longer tonal transitions across slopes; a high fill light protects shadow detail.
- A narrow land palette, richer directional contrast and modest valley darkening make structure more prominent than absolute elevation colour.
- Matte finish. Copper is a colour description, not a reflective-metal shader.
- Sparse etched index contours; hydrography is restrained slate-teal. Minimal labels and generous margins.
- A separate oblique illustration is possible, using the same data mesh. The primary cartographic export has no perspective, floating sheet, depth-of-field blur or decorative sheet shadow.

**Best use:** geological and bathymetric plates, mountain close-ups, presentation illustrations. **Tradeoff:** exact heights are harder to infer from colour alone; index contours and spot heights matter more.

**Reusable generation prompt**

> Render the supplied topographic and bathymetric arrays as Sculpted Copper & Teal: a tactile, high-detail, top-down relief atlas in pale sandstone, warm copper and muted umber, with turquoise shelves and deep petrol-blue ocean basins. Make the supplied ridges, branching ravines, escarpments, passes and submarine canyons read as a finely sculpted surface. Use a low northwest key light, soft high fill and restrained valley darkening; retain detail in both lit and shaded slopes. Keep the material matte, without metallic glare. Let relief carry most of the form, with sparse etched index contours and discreet blue hydrography. Preserve exact source geometry and water identities. No additional incision, fake satellite vegetation, automatic summit snow, thick coastline halos, cast shadows from a floating map sheet, depth-of-field blur or invented labels. Implement the fixed palettes and numerical defaults in styles_v1.json; any oblique display must be a separately labelled derivative of the same mesh, with its camera and exaggeration recorded.

## 3. Prismatic Survey

**Character:** a vivid elevation atlas with crisp, finely branching relief. Green lowlands rise through yellow, amber and coral into violet and pale cream. Cyan-to-indigo bathymetry has a separate depth key. The map makes plateaus, scarps, drainage divides and relative height patterns conspicuous.

**Synthesis:** Washington, Oregon and Pennsylvania (R41/R31/R32), the other state posters, Alabama's branching drainage (R11), the Monterey depth-contour image (R05), and the scientific Greenland and Atlantic bathymetric views (R17/R19/R25/R39).

**Distinguishing decisions**

- Elevation is explicitly encoded with a fixed multihue ramp. This is an expressive survey palette, not satellite colour.
- Fine relief gets more weight; illumination has less freedom to overwhelm the colour key.
- Thin regional contours and labelled index lines are prominent. Cyan rivers receive a narrow dark casing where needed for separation from pale terrain.
- Unshaded numeric legends are essential. Purple is high elevation, not shadow, exposed rock or a geology class; cream is the highest colour band, not automatic snow.
- The ramp is not monotonic in brightness. Keep labelled contours for exact comparisons and provide an optional monotonic-lightness accessibility export if needed.

**Best use:** elevation comparison, drainage and landform inspection, striking regional maps. **Tradeoff:** more visually assertive, and less suitable beneath another multicolour thematic layer.

**Reusable generation prompt**

> Render the supplied terrain and bathymetry as Prismatic Survey: a vivid, precisely registered topographic atlas with green lowlands, yellow and amber uplands, coral middle mountains, violet high ranges and pale cream highest ground. Use a separately keyed cyan-blue-indigo depth ramp for the ocean. Reveal fine branching valleys, glacial troughs, plateau rims and submarine canyons using crisp multiscale northwest relief with enough fill to preserve elevation colours. Overlay scale-aware thin contours, clearly labelled index lines, distinct cyan hydrography and clean survey typography. Keep the same absolute colour breaks across every map tile and sheet, and include unshaded numeric legends. Purple and cream encode elevation, not geology or snow. Preserve source coastlines, lake levels, closed basins and approved rivers; do not normalize each crop, add decorative terrain noise, invent river branches or treat ice thickness as surface elevation. Use styles_v1.json for all proposed defaults and record every rendering input and parameter.

## Machine-readable palettes and controls

`styles_v1.json` is the exact specification. Each colour array corresponds, in order, to these **proposed display anchors**; the anchors do not assert that the source terrain reaches these heights or depths.

- Land, metres relative to the supplied datum: **−4000, 0, 200, 600, 1200, 2200, 3500, 5000, 7000, 9000, 12000**.
- Ocean depth, metres below its supplied water surface: **0, 100, 200, 1000, 2000, 4000, 6000, 9000, 12000**.
- Interpolate continuously in linear RGB after decoding the sRGB hex colours. Below or above the palette range, clamp the colour only and report the count; never clamp the source elevations. Extend the declared legend before a production export if required.
- A separately selected banded export may use these anchors as class boundaries. Label that export as banded.
- Never stretch the palette to each crop's minimum and maximum. If a regional relative-elevation study needs a different key, give it a new named configuration and its own legend.

| Proposed control | Living Atlas | Sculpted Copper & Teal | Prismatic Survey |
|---|---:|---:|---:|
| Key light: azimuth / altitude | 315° / 45° | 315° / 32° | 315° / 45° |
| Land shading exaggeration | 2.2× | 3.2× | 2.4× |
| Seafloor shading exaggeration | 2.8× | 4.0× | 3.2× |
| Fine / medium / broad relief weights | .45 / .35 / .20 | .35 / .45 / .20 | .60 / .30 / .10 |
| Default regional minor contour interval | 200 m | 250 m | 100 m |
| Index contour interval | 1000 m | 1000 m | 500 m |
| Contours at continental/world view | Sparse index lines | Usually absent | Selected index lines |

Shading exaggeration changes normals used to illuminate the terrain, **not** heights, routing, coastline position or contour elevations. The stated intervals are starting points, not a promise that 100-m contours are readable everywhere.

## Common array-to-image recipe

### A. Inputs and validation

Minimum input: `surface_z_m[H,W]`, mutually exclusive `land/ocean/lake/nodata` masks, horizontal coordinates or a geotransform/CRS, vertical datum, units and source metadata. Bathymetric rendering additionally needs **bed elevation or depth**. Optional inputs: lake IDs and levels, approved river vectors/discharge, ice/snow masks and surface elevation, spot heights and gazetteer labels.

1. Verify registration, array shape, vertical units and datum. A positive lake surface is still water; a negative dry crater is still land. Do not derive water identity from the sign of elevation.
2. Distinguish land surface, lake surface, marine bed and ice surface. For ice-covered views, shade the visible ice surface. A bed-under-ice plate is a different, explicitly labelled product. Ice thickness alone is neither elevation field.
3. Keep nodata separate from valid zero. Do not interpolate across unknown tiles or colour nodata as flat ocean.
4. Read immutable source arrays. Persist derived shading, masks and output metadata in a new generation. An image-only renderer never conditions drainage, fills depressions or re-incises terrain.

For Cëaroi, source resolution and acceptance are determined from the current manifest/freezes, not convenient file names. The native height sheets carry the detailed terrain; the world stitch is coarser. Current production bathymetry must be treated at its actual resolution. A renderer cannot supply unbuilt marine landforms or unapproved hydrology by making them look plausible.

### B. Metric geometry and resolution

For a regional export, an appropriate metric projected grid is the easiest implementation. For a geographic or rotated native sheet, calculate the local pixel-to-east/north Jacobian using the project's coordinate metadata and current radius. Do not differentiate metres of elevation with respect to degrees as though the units match. Use a proper polar treatment and wrap only an actually periodic longitude grid.

In a general grid, let `J` map pixel steps `(dc, dr)` to east/north metres. Solve `J.T @ g_EN = [dz/dc, dz/dr]` for the gradient. On a north-up metric raster, `p = dz/dEast`, `q = dz/dNorth = -dz/dRow / dy_m`.

Preserve fine source detail until the target scale is known. Antialias when downsampling; preserve categorical masks with suitable coverage-aware handling. Upsampling a coarse field adds display pixels, not geological information. Record both source ground resolution and output ground resolution. Thin rivers should be vector overlays where possible, rather than features that disappear during raster averaging.

### C. Three-scale shading

Make three **render-only** smoothed copies using Gaussian sigma **0.65, 2.5 and 9.0 final-output pixels**. These express an artistic scale schedule at a named zoom level, not kilometre-sized terrain processes. Use the same schedule for every tile at that level. Prevent smoothing across nodata and between unrelated surfaces; do not flatten the land side of coasts by treating ocean zero as adjacent terrain.

For each scale and each light, derive:

```text
n = normalize((-exaggeration*p, -exaggeration*q, 1))
l = (sin(azimuth)*cos(altitude), cos(azimuth)*cos(altitude), sin(altitude))
h = max(dot(n, l), 0)
h_flat = sin(altitude)
```

Angles use radians in code; azimuth is clockwise from map north. Weighted light and scale sums give `H` and the equivalent flat-surface value `H0`. Each light-weight set and each scale-weight set in the JSON sums to one.

```text
d = clip(contrast * (H-H0), shade_clamp_min, shade_clamp_max)
base = linear_RGB_palette(elevation_or_depth)
lit = base * (1+d)
shadow_alpha = shadow_mix_max * clip(-d / abs(shade_clamp_min), 0, 1)
highlight_alpha = highlight_mix_max * clip(d / shade_clamp_max, 0, 1)
lit = mix(lit, shadow_colour_linear, shadow_alpha)
lit = mix(lit, highlight_colour_linear, highlight_alpha)
```

Clamp only final display RGB, then encode to sRGB. Check bright summits and dark valleys for lost detail. **Do not normalize hillshade by each tile's percentiles**: the same slope would change appearance across boundaries. Set all controls once for the style and zoom level.

An optional restrained valley accent is:

```text
mu = masked_gaussian(z, sigma=9)
sd = sqrt(max(masked_gaussian(z*z, sigma=9) - mu*mu, 0))
V = clip(max(mu-z, 0) / max(sd, 1 metre), 0, 1)
lit *= (1 - valley_accent_max*V)
```

This is a **local concavity heuristic**, not physically calculated ambient occlusion. It adds no valleys or heights. Use the same masks and halo rules as other filters. Retain the unaccented render for comparison; disable the accent if it makes unrelated texture conspicuous.

Shade the ocean **bed elevation**, not positive depth as if it were height. Reversing that sign turns trenches into apparent ridges. Colour by `depth = water_surface_z - bed_z`, while deriving the normal from `bed_z`. Lake surfaces receive the lake fill unless valid lake-bed data and an explicit lake-bathymetry view are supplied. No invented bathymetry from distance to shore.

### D. Contours, water and labels

Extract contours with marching squares from the supplied elevation/depth field in the correct mask. Interpolate crossing positions. Resolve saddle cells consistently; do not trace contour paths by thresholding the final coloured image. Use original values for labelled elevations; any cartographic generalization must be declared and must not move a contour across a protected feature.

Select intervals from the proposed default upward until the displayed map is readable. A useful initial design target is roughly 5 output pixels between ordinary neighbouring lines; locally suppress minor lines when they crowd while retaining index lines. This is a proposed display heuristic, not a terrain measurement. At overview scale, omit minor contours. Index intervals and the selected rule must appear in the legend.

Draw coastlines and lake shores from the authoritative masks, using antialiasing and the JSON line weights. Sea colour follows real depth; never create a constant-width pale shelf halo. Rivers come from approved geometry. A bounded logarithmic or square-root width mapping from supplied discharge is acceptable if `Q_ref`, width limits and season are recorded. Without discharge use documented stream-order widths; without approved river geometry omit rivers. Do not infer rivers from every dark valley.

Keep labels outside narrow passes and important ridge junctions. Use minimal halos rather than broad boxes that erase relief. Omit a label rather than invent it. Supply a north indication, units, datum, scale information appropriate to the projection, elevation/depth legends, source resolution and declared exaggeration. A global map's scale varies; do not give it a misleading single universal scale bar.

For thematic overlays, suppress the bathymetric ramp and use the existing house neutral-ocean convention where required. Reduce terrain saturation before placing another multicolour layer over it. The Prismatic Survey version is generally best as its own elevation map.

### E. Tiling and reproducibility

Use a halo at least `ceil(4*largest_sigma)+2` pixels for the specified truncated Gaussian kernels and gradients, enlarging it for any other operator with a larger footprint. Filter the halo, then crop the tile interior. Use global contour levels, light directions, palettes and coordinate-anchored optional texture; never seed texture separately per tile. No random texture is needed for these default styles. If later enabled, use `cearoi_seeds_v1` and record its seeds.

Persist the configuration, source hashes, source generation/freeze, projection, datum, crop, resolution, scale level, filter rules, selected contour interval, exaggerations, environment and output hashes. Store elevation tint, relief and final composite separately when building the actual renderer. Run every producer through `c1_tracked_run_v1.py`; record ChatGPT-side provenance explicitly because that wrapper's automatic discovery only scans its listed production roots.

Suggested implementation modules: `validate_inputs`, `metric_gradient`, `masked_multiscale_shade`, `apply_palette`, `contour_overlay`, `water_overlay`, `label_layout`, `export_with_provenance`. Python/NumPy plus an appropriate installed raster/vector library is sufficient; this proposal does not require an image-generation model. No new packages were installed for this study.

### F. If the starting point is a map image

- **DEM/GeoTIFF/NPY/NPZ:** use the numeric heights directly with their coordinate metadata.
- **A georeferenced contour map with labelled levels:** retain/digitize contour vectors and spot heights, mask water correctly, and construct a constrained interpolated DEM. Preserve the vectors for validation. Mark interpolated regions and uncertainty; do not claim recovered sub-contour detail.
- **A colour elevation map with a known, unshaded legend:** the key may support an approximate inverse palette, after separately masking text, linework and water. Quantization and compression limit accuracy; record those limits.
- **An arbitrary shaded-relief or pictorial image:** brightness is not uniquely elevation. Obtain the source DEM or use the image only for aesthetic reference. It cannot support exact terrain reconstruction or physically meaningful re-lighting by itself.

### G. Appearance and integrity checks before adoption

Use the same mountainous crop, lowland crop, shoreline/lake crop and submarine-canyon crop for all three candidates. Include dry below-sea-level terrain and, when available, a separate ice surface. Inspect at final overview size and 1:1 pixels.

Check that source geometry and masks remain unchanged; trenches read as depressions; a known northwest-facing test slope receives the intended light; freshwater is not replaced by ocean; contours carry correct values; tile seams are invisible; labels remain readable; and shading does not erase the palette's distinctions. An attractive palette board alone does not verify these checks. Final topographic samples still require rendering and author review before any house-style adoption.

## Relationship to prior project rendering work

The repository already has earlier A/B/C studies in `v3_new_world/modeling/scripts/l3_styles.py` and the September 2026 v2 renderer in `v3_new_world/modeling/render/styles.py`. The latter identifies C, “Survey Atlas (Swiss Relief),” as the 16 September house choice. Those are relevant historical art-direction records, not a substitute for reviewing these 41 references.

The old styles demonstrate palettes, directional shading and contour treatment, but also contain OpenCV operations, procedural colour/terrain context and display effects such as distance-to-coast rings. They are **not adopted or executed here**. Current `cearoi_render_v1.py` is a useful record of the later tint/hillshade discipline, but its per-image percentile normalization is not a suitable default for a consistent tiled style. The present specification proposes fixed lighting transfer and explicit water identity instead. Adoption of a replacement renderer remains a separate decision.

The three new IDs are `atlas`, `copper` and `prismatic`; they deliberately do not reuse the historical A/B/C identifiers, whose meanings changed between older experiments.

## Delivered and not yet implemented

Delivered: this guide; exact JSON palettes and parameters; three standalone prompt files; a palette/linework comparison board; five contact sheets covering every reference; an annotated reference index; generation metadata and rerunnable contact-sheet/board scripts.

The comparison board shows **palette and graphic treatment**, not a generated terrain map. The full terrain renderer described above is an implementation recipe, not a claimed tested implementation. No native height render, new physical solve, generated river network, reconstructed DEM or production-style adoption is part of this study.
