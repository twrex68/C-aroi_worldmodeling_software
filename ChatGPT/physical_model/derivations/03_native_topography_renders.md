# Full native topographic review maps

Producer: `render_native_topography_v1.py`. Input: verified Claude RF1/v6 terrain
and explicit land/lake masks, used with their original nominal source-sheet
scale. This is rendering accepted data, not re-deriving or endorsing unresolved
terrain rules. Every output names and hashes its source arrays.

One map pixel equals one native array cell. Shade uses surface normal
(-2.6 dh/dx, -2.6 dh/dy, 1), normalized, dotted with a NW light at altitude 42
degrees. Brightness is 0.25 + 0.95 max(0, dot), clipped to display range. Palette,
exaggeration and lighting follow the existing v6 review style in
`l3_b1_render.py`; they are display parameters, not physical terrain constants.
Rows are rendered in bands with a one-row gradient halo to avoid tile seams.

The pixel distance is the legacy source latitude span times pi R / 180 divided
by source height. This scalar is only the inherited nominal review scale. Source
frames may be rotated relative to geographic north; no latitude grid or claim of
geographic orientation is added. A production georeferenced stitch must resolve
registration and physical latitude/scale dependencies first.

Land is classified by the land mask, never height sign. Lakes use their separate
mask and appear blue. Dry Riftlands can remain below sea level. The sea is a
flat neutral background because Phase C bathymetry is not built yet. Title,
legend, embedded provenance, sidecar JSON and reduced preview accompany each
native PNG. The sidecar records the map's offset within its title/legend frame.

Limitations: the inherited droplet texture, lake levels, erosion proxy and LP
finalizer cap issues remain; rendering does not solve them. Colors below -3700 m
saturate at the palette end, though source values remain in the numeric data.
These are native-sheet review products, not finished globally stitched maps.
