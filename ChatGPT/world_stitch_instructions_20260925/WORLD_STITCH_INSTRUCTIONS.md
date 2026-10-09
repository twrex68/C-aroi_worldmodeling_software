# Final instructions: detailed continent and bathymetry assembly

**Sequencing update, 1 October 2026:** the next Claude step is [bathymetry creation on the new stitch](../bathymetry_creation_instructions_20260925/CLAUDE_START_HERE.md). Distinguish the **base stitch** of completed current land/Stage H and the selected structural bed from the **final detailed assembly** described below. The base stitch enables marine creation; it is not blocked by the absence of fine marine tiles. Then complete detailed bathymetry, run the author's [medium terrain update](../s12v2%20audit/medium_handoff_v1/HANDOFF_PLAN.md), refresh affected marine dependencies and produce the final stitch and 32k release. Final-input and acceptance requirements below apply to that final assembly. Preserve the provisional base's source manifest; never label its coarse marine parent finished fine bathymetry.

**Governing instructions and process for the medium terrain/hydrology update and marine refresh:** use [Claude starting instructions for the Cëaroi medium update](../s12v2%20audit/medium_handoff_v1/CLAUDE_START_HERE.md), read [HANDOFF_PLAN.md](../s12v2%20audit/medium_handoff_v1/HANDOFF_PLAN.md) in full, follow [AUTHOR_REQUEST.txt](../s12v2%20audit/medium_handoff_v1/AUTHOR_REQUEST.txt) for the exact author direction and clarifications, and use [SOURCE_MAP.md](../s12v2%20audit/medium_handoff_v1/SOURCE_MAP.md) for implementation entry points. The author explicitly designates this package for **both** the medium terrain/hydrology work and its associated marine refresh after stitch and bathymetry creation. Follow its representative pilots, distinction between author requirements and proposed calibration, logical worker packages, independent reviewer and single integrator, measured compute pre-flight, one affected full evolution tile before scaling, valid-checkpoint reuse, per-stage and final gates, preservation, and final branch/river/marine handoff. The bathymetry dependency and rebuild instructions supplement that process; they do not replace it or authorize a separate marine-refresh procedure. Where summaries differ, follow the exact author requirements and this designated package under the current ruling chain and physical-model master prompt.

Prepared 2026-09-25 for the final atlas build. This is an implementation handoff, not evidence that the stitch has run. Use the latest accepted generations at execution time. The accompanying contract template and tile schedules specify the delivery geometry and execution defaults; unresolved source entries must be filled before production.

**Objective:** assemble all eleven detailed continent sheets, all retained world-only island sheets, accepted fine-detail bathymetry and the matched final hydrology into a continuous, geographically registered world. Preserve the natural ridges, valleys, rivers, lake margins, submarine canyons and marine structures already produced. Subdivision is an execution and storage choice: it must not become visible geography. Deliver the 32,768 × 15,360 map, its numeric fields and a finer tiled source/master package, with demonstrated coverage, continuity, fidelity and reproducibility.

## 1. Keep the detailed master and the 32k export distinct

[R51-5](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-09-22_R51.md>) adopts a tiled world at approximately 259.4 pixels/degree, equivalent to 93,368 × 43,766, and the 32,768 × 15,360 intermediate. Native sheets remain the detail source; physics stays on its separately approved coarse representation. The present request selects the proposed 32k world-map delivery; do not ask again merely to confirm that size.

| Product | Required treatment |
|---|---|
| Native assets | Preserve all accepted 8k+ continent arrays, marine tiles, island sheets and regional refinements at their original resolution. Never replace them with the 32k export. |
| Detailed tiled world | Build a registered numeric mosaic/pyramid at the R51-5 nominal density; retain native refinements where their supported resolution is finer. Use the recorded 93,368 × 43,766 layout with its exact geographic bounds and independent x/y steps. These rounded dimensions are not an exact power-of-two parent of 32k. |
| Full world map | Exactly 32,768 × 15,360 pixels over 0–360°E and ±84.375°. This is approximately 2.016 km per north–south pixel and per equatorial east–west pixel, using the current radius. East–west ground distance decreases with latitude. |
| Inspection/delivery levels | 16,384 × 7,680; 8,192 × 3,840; 4,096 × 1,920, plus native and regional inspection crops. These are derived views of the same accepted sources. |

The 32k raster cannot retain every native valley, island or channel as resolved geometry. Use anti-aliased reductions, retain the detailed master and feature graphs, and report unresolved features. Do not claim that adding pixels to coarse bathymetry creates fine relief, or that all continent detail survives in a single 32k image. An early 32k preview may be produced directly from the frozen sources, but must agree with the final master-derived export under the frozen resampling contract before release.

## 2. Freeze the complete input set

Create `stitch_input_manifest.json` with explicit paths, SHA-256 hashes, approval status, dimensions, units, datum, nodata/validity masks, transforms, supported ground resolution, feature IDs and producer/code versions for:

- all eleven native terrain and partition generations;
- the retained world-only islands, including Titha and Mon Alar, with their actual detailed sheets and gazetteer identities;
- accepted fine marine terrain, its structural parent, coastline constraints, island roots and passage/sill contracts;
- the accepted L3/L8 pair after the hydrology–terrain finishing loop, including river geometry, lake identity, controls, flows and exceptions;
- lake beds, water surfaces, ice surface/thickness and sediment fields where supplied, each with a declared domain;
- registration fits, the current planetary metric library, ownership/precedence rules, authoritative boundaries and style settings.

Use the current-state manifest and newer rulings/audit records together; resolve their historical entries explicitly. Never use a highest-version glob or the legacy stitcher's built-in v14/v15 paths. The inspected current manifest still selects `bathymetry_20260922_v7`, and its producer describes a **481 × 1024 structural bed**. This does not establish the existence or approval of the future fine marine package. Locate and freeze that package at execution time; if it is missing, label the affected preview coarse and leave the final fine-detail gate incomplete. Do not generate missing geology inside the compositor.

Source generations remain immutable for the run. New terrain/hydrology decisions create a new stitch generation and invalidate all affected descendants, including shading, overviews and boundary certificates. Do not mix successive sheet revisions in one final map. Preserve the upstream physical outputs and release pointers; only the integrator promotes the accepted release.

## 3. Register once, with explicit geographic ownership

Reuse the project's verified `NativeTransform` and Polnaria azimuthal-equidistant fit. Map target pixel centres back to source coordinates directly. Do not repeatedly rotate, resize and paste rendered continent images, or infer placements from bounding boxes alone. Carry reflection, crop, rotation, scale and fitted offsets exactly. Validate round trips at sheet corners, interior anchors, known shores and the polar handoff.

The 32k grid is north-up, pixel-as-area, with:

```text
W = 32768; H = 15360
dlon = 360 / W; dlat = 168.75 / H
longitude(x) = (x + 0.5) * dlon
latitude(y) = 84.375 - (y + 0.5) * dlat
corner geotransform = (0, dlon, 0, 84.375, 0, -dlat)
```

Use the Cëaroi sphere and datum from the current metric/canon source, not an Earth EPSG:4326 radius assumption. Record custom CRS/axis metadata, metres positive upward and the sea-level reference. Use 64-bit coordinates and indices for transforms, byte offsets and large-grid addressing: the detailed master has over four billion pixels.

Resolve ownership geographically before sampling. Detail-sheet coastlines take their ruled precedence; retain world-only islands where the rules require them; apply Polnaria's specific land/water precedence. Source padding is not territorial authority, and source ocean pixels do not erase another sheet's authorized land. Every overlapping authoritative claim receives an explicit decision; file order is never the tie-breaker. Track owner ID, source generation and effective resolution per patch/tile.

Longitude wraps at 0/360 without a duplicate final column. The ±84.375° edges are map boundaries, not poles. Retain Polnaria's off-frame native coverage separately. For a later full-sphere globe, add a documented polar-cap adapter using accepted north-ocean and south-cap data; never stretch the last map row to ±90° or silently assume a completely solid southern cap.

## 4. Keep physical fields separate from their appearance

Preserve distinct fields for ground/marine bed, freshwater surface, lake bed, ice surface/thickness, dry/freshwater/ocean fractions and categorical IDs. A below-sea-level land basin is not ocean; a lake's render bed is not its drainage surface. Store explicit validity masks—zero is a legitimate value, not nodata.

Keep the hydrologic graph and protected passage contracts alongside rasters. Numeric terrain remains unshaded, lossless and in physical units. Rendered colour, hillshade, linework and labels are derivatives; none becomes a replacement physical input. Do not re-derive runoff, rivers, coastlines or marine exchange from a generalized display raster.

## 5. Subdivide for stability, checkpoint after every unit

Use the accompanying schedules as the canonical storage layout:

| Item | Execution default |
|---|---|
| 32k core tiles | 2,048 × 2,048; 16 columns × 8 rows = **128 tiles**. The last row is 1,024 pixels high. |
| Detailed master cores | Same maximum size; 46 columns × 22 rows = **1,012 tiles**, with clipped east/south edges. |
| Batch progression | One tracked coordinator and one tile worker initially; finish/checkpoint tiles in deterministic row bands. More workers only after measuring aggregate memory, I/O and determinism. Do not overlap tracked producers. |
| Adaptive subdivision | Split a demanding work unit into 1,024 then 512 pixel children, clipping partial edges. Children inherit exact global coordinates, ownership and dependencies. Stitch their non-overlapping cores into the canonical tile. Do not silently reduce resolution. |
| Halo | Compute from the entire operation chain. A 64-pixel halo is an initial benchmark example, not a universal guarantee. Physical-radius kernels require latitude-aware x/y support; composed filters may require summed radii. Source resampling kernels also need source-side padding. |

Core bounds use half-open intervals `[x0,x1) × [y0,y1)`. Each target pixel is committed exactly once. Read full required halo/context, compute, validate, then write only the core. Longitude halos wrap. North/south halos use the declared boundary/cap policy, never longitude-style wrapping or automatic reflection across a false pole. A larger halo cannot substitute for a global river graph, long-range shadow calculation or other nonlocal dependency; precompute that dependency or process a sufficiently large shared domain.

A single full 32k Float32 field is **1.875 GiB**; the nominal fine master is **15.223 GiB per field**. A 2,048 core plus 64 pixels on each side is approximately **18.06 MiB per Float32 field**, before masks, Float64 coordinates, temporary buffers, libraries and compression. Estimate total peak memory from all live arrays and measured overhead. Check available disk for immutable sources, fields, overviews, temporary exports, failed attempts and replay copies; do not budget on an assumed compression ratio.

Benchmark land, coast, complex island/lake and marine tiles before the wide run. Set an explicit memory ceiling and OS reserve from the host's available resources. If a worker exceeds the ceiling, checkpoint, preserve the failed attempt and subdivide. Do not retry the identical over-budget job indefinitely. The full build's time and storage estimate comes from this pilot, including encoding and independent verification.

Write each attempt to a new temporary path, flush/close it, read it back and validate dimensions, masks, metadata and canonical decoded-data hash. Commit by same-volume atomic rename, then append the successful checkpoint. On restart, reuse a tile only when its input dependency digest, code, policy, grid, halo and checksums match. A file existing or a log saying “done” is insufficient. Preserve interrupted/corrupt attempts under their attempt IDs; do not adopt or overwrite them. Changing tile order/subdivision must not change content or feature seeds.

## 6. Resample by field semantics and actual ground scale

For reducing continuous terrain, integrate the valid source contribution over the target footprint with appropriate area weights and anti-aliasing. For enlargement, use a bounded, tested interpolant that does not invent oscillatory peaks/deeps; tag the actual source resolution. Perform geometry calculations at adequate precision, then store the agreed data precision. Do not repeatedly blur intermediate tiles or sharpen numeric heights to make them look detailed.

Classify target coverage from authoritative source geometry. Preserve area fractions for dry land, freshwater and ocean; their sum must be one in the covered world, within recorded arithmetic precision. Aggregate areas using the planetary metric, not raw pixel counts. For the world grid, an independent area check may use `R² × dlon_radians × (sin(lat_north) − sin(lat_south))`. Do not revive the old stitch's “any land in a coarse cell means a fully land cell” inflation.

Resample categorical IDs with an ownership-aware categorical rule, not numeric interpolation. Keep fractional coverage separately from the display's dominant-class choice. Aggregate continuous land and water values within their valid domains before colour compositing; averaging mountain heights with deep ocean into one mixed coastal elevation creates false shelves and submerged coasts. Document how a consumer obtains the appropriate surface in mixed cells.

Preserve small islands, lake islands and narrow passages as fractional/feature records when unresolved; never dilate them into full pixels to preserve a count. Keep authorized connectivity through explicit graph/face representations where the raster cannot resolve it. Publish a list of display-level omissions or generalizations. Point queries return the supported native value and its source/scale; a cell-average product must identify itself as such.

Use the same canonical sampler for maps, globe tiles and query services. Compare like with like: a 2 km mean is not expected to equal a native summit point. Preserve extrema and named spot heights in the native/feature records, measure expected loss on each reduced level and do not force a lost peak back by planting a spike.

## 7. Join land, water and marine provinces without inventing seam repairs

Establish a shared coastal boundary and vertical datum before combining terrain and bathymetry. Match the accepted river mouths, estuaries, fjord mouths, shelves and island roots. Compare coastal cross-sections on both sides; diagnose dry/wet overlaps, gaps, artificial ramps, depth-sign errors and misregistration.

Do not feather across a coastline, cliff, protected sill, lake shore or real scarp merely to hide a disagreement. Marine depth must meet the accepted shore/rock geometry appropriately; not every rocky coast has zero-height land at its first cell. A real cliff or shelf break is allowed to be steep. Generic land–ocean averaging, global depth rescaling, coast rings and masked blur are prohibited seam fixes.

Where accepted fine marine tiles overlap a structural parent, use the marine producer's existing scale/boundary contract. Any transition blend must be explicitly licensed, confined to compatible same-domain terrain, preserve features and pass its gates. Do not create an ad hoc blend at each execution-tile boundary. If a gap or misfit requires changing physical geometry, return a located defect to the terrain/marine producer or the bounded hydrology polishing loop; rebuild the affected source and dependent tiles. The compositor does not silently perform another erosion pass.

## 8. Preserve connected hydrology and other-layer compatibility

Consume the accepted output of the [hydrology–terrain finishing instructions](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/hydrology_terrain_polish_20260925/POLISH_INSTRUCTIONS.md>). Retain basin IDs, tributary junctions, lake sequence, one-way gates, terminal basins, the Riftlands exceptions, river class and phase metadata. Split geometry for storage at tile edges with stable feature IDs and paired crossing records; clipping must not introduce a new endpoint, duplicate flow or disconnect a confluence.

Check continuity through every tile/source boundary, river mouth and lake inlet/outlet, including 0/360°. A river still follows its accepted terrain when viewed at native resolution. Its thin cartographic line may be wider than its physical channel for legibility; record this as symbology rather than widening or cutting the DEM. Active distributaries require the accepted flow allocation; do not turn candidate geomorphic branches into flowing rivers.

This assembly changes representation, not the approved coarse ocean/climate solve. Preserve those output hashes and their input interfaces. If a new detailed source does not meet the approved coarse-interface contract, record that incompatibility rather than silently feeding the 32k raster back into physics. A display-only downsample is not a hydrologic rerun. Any final source change through polishing requires its full L3/L8 and cross-layer checks before restitching.

## 9. Render with one global style and consistent context

Use the adopted palette/style, lighting, vertical exaggeration, physical gradient scales and colour profile globally. A style proposal is not automatically an adopted setting. No per-tile min/max normalization, histogram equalization, adaptive palette, new random texture or local contrast tuning. Use latitude-aware east/north slopes so high-latitude shading is not distorted by pretending degrees are metres.

Render fine relief from the validated numeric terrain with sufficient context. Multiscale shading uses fixed, documented support at each level. Keep an unlabelled relief base, separate hydrography and separate labels. Plan labels globally per display level (stable priorities, collision rules and wrap handling), then clip buffered artwork into tiles; never lay out labels independently per tile. Handle antialiasing/alpha consistently to avoid light fringes and duplicated strokes.

Build overview levels from the canonical field/feature representation using the declared reduction rule. Render vectors and labels at their intended level; do not shrink a labelled world poster into every overview. Use a seamless image pyramid for viewing and a streamed full-size lossless export for the complete world map. Never build a giant in-memory image solely to join completed tiles.

## 10. Integrity gates: every category must pass

| Gate | Required evidence |
|---|---|
| Inputs and authority | Every source hash/status verified; eleven sheets and all required islands/marine coverage inventoried; matched L3/L8 identity; no unlabelled coarse fallback, stale helper path or unresolved owner conflict. |
| Grid and coverage | Exact dimensions/bounds/centre convention; round-trip and independent landmark checks; no missing or doubly written core pixels; complete expected tile list; no NaN/Inf on required valid domains. Optional fields may be nodata only where their domain says so. |
| Area and identities | Fraction closure; physically weighted dry/freshwater/ocean areas and per-sheet/per-lake/per-island accounting; stable IDs; no false lake–sea contact, deleted island or new land. Compare with the frozen accepted source, not a forced historical global target. |
| Numerical fidelity | Source-to-target control samples, independent single-window resampling comparisons, datum/sign/range tests, protected controls and quantified reduction loss. No overshoot, clipping terraces, repeated smoothing or fabricated texture. |
| Tile independence | Recompute selected seam/corner/latitude fixtures as one larger window, as normal tiles and with shifted/smaller work tiles. Compare **the same geographic samples** and their gradients/rendered pixels. Do not demand equality of adjacent terrain columns: a real slope has a real difference. |
| Source and ocean seams | Inspect all joins, 0/360°, Polnaria handoff, shore profiles, shelves, marine patch edges and protected passages. Use cross-boundary slope/curvature statistics plus matched source profiles; distinguish real scarps from tile-shaped discontinuities. |
| Hydrology | All cross-tile endpoints paired; accepted graph/receivers and lake controls retained; mouths/inlets aligned; no tile-edge terminals, duplicate discharge or invented capture. Test protected marine sections/connectivity at every consuming resolution with their contracts. |
| Detail and appearance | Before/after equal-ground-scale crops, neutral hillshade, colour relief, rivers, bathymetry and difference fields. Inspect region, native and 32k views; reject rectangular texture, periodic seams, halos, blur, combing and line/label cuts. Report under-resolved features. |
| Files and recovery | Read-back decoded checksums; source/code/parameter digest; all channels/blocks readable; interrupted-run/resume and shuffled-order reproduction; partial files refused. Verify both whole-file and per-tile data hashes in the assembled export. |
| Release consistency | Master, 32k, overviews, native views and queries use the same release and sampling semantics. Upstream physical hashes/interfaces remain valid; all mandatory gates pass; visual sign-off is recorded. |

Freeze field-specific numerical tolerances from the existing contracts and bounded pilot before rollout. Do not invent a permissive universal metre threshold or relax a failing gate after seeing the result. Exact invariants—ownership, IDs, coverage, protected topology and same-environment deterministic tile output—remain exact. Reduction error is assessed against the declared resampling reference, not against an impossible requirement that every native pixel survive unchanged.

The host's recorded silent-corruption risk makes checksums alone insufficient: a consistently saved wrong result can still hash correctly. Before adoption, independently recompute every numeric master/export tile in a separate process on the pinned environment and compare canonical decoded arrays. Preserve replay evidence and required intermediates. Independently check geographic landmarks and raw source samples as well; deterministic repetition does not prove correct registration.

## 11. Pilot, rollout and completion order

1. **Preflight:** freeze sources, unresolved items, dependency graph, field schema, style and tiling policy. Check installed capabilities; no new package is a prerequisite. Measure disk/RAM requirements and publish a realistic full-run estimate under the project's existing compute policy.
2. **Geometry/null proof:** inverse-map test anchors without altering geography; verify ownership, pixel-centre conventions, polar coverage and a longitude-wrap fixture.
3. **Representative pilot:** include a rotated continent edge, mountain–plain terrain, a great lake with islands, a river crossing a tile junction, Minith, a fjord coast, Titha/island root, a marine canyon or ridge/transform, Polnaria, and a 0/360° seam. Use the actual fine sources where available; a synthetic fixture cannot certify missing marine coverage.
4. **Stability proof:** compare normal/shifted/subdivided tiles with a monolithic pilot window; interrupt and resume an attempt; deliberately supply one corrupt/missing tile and prove it is refused. Benchmark the worst tile, not just quiet ocean.
5. **Detailed assembly:** produce/checkpoint numeric master tiles and their coverage/feature layers in bounded batches. Resolve source-boundary defects before rendering. Complete the detailed master before certifying its overview products.
6. **32k and display products:** resample using exact target footprints, verify all 128 core tiles, render and assemble by streaming. Generate the overview pyramid, contour/hydrology/label layers and 11 continent views from the same release.
7. **Global verification and review:** run all gates; independently replay numeric tiles; inspect a world overview, all continent/source joins and a fixed set of native/32k/worst-case plates. A preview success does not certify the 503-million-pixel export.
8. **Preserve and promote:** write the release manifest, checksums, provenance, known limitations and visual acceptance; refresh the generation registry. The integrator changes the current-build pointer only after the release is complete. Preserve prior builds and partial/rejected evidence.

Stop with a named incomplete/failed gate if required source data or integrity evidence is missing. Continue independent valid tiles where useful, but do not call the global release complete or paint over the missing area. A completed instruction set does not authorize adopting an unseen candidate.

## 12. Required delivery package

Deliver `stitch_input_manifest.json`, `grid_and_datum.json`, `source_ownership.json`, `field_schema.json`, `resampling_contract.json`, `tile_dependencies.json`, `tile_ledger.jsonl`, all numeric tiles and masks, feature/crossing ledgers, the display pyramid, full 32k lossless relief map, separate hydrography/labels, 11 continent exports, native/regional views, `integrity_report.json`, review plates, replay records, `checksums.sha256`, `PROVENANCE.json` and a release manifest with an explicit completion status. Record which fields and display levels each checksum covers. Emit a small preview suitable for ordinary viewers without replacing the large artifact.

Prefer existing installed windowed-array/tile tools. A lossless tiled BigTIFF/GeoTIFF or COG may be an export when supported; otherwise retain lossless numeric tiles plus an explicit index and a streamed image export. Use a custom planetary CRS and tested viewer interpretation. For TIFF exports that may exceed 4 GiB, explicitly select BigTIFF rather than trusting compressed-size guesses. Validate the chosen format with the installed version's reader. Never use JPEG/lossy compression for numeric terrain; lossless masters remain available even if lightweight viewing tiles are lossy. [GDAL's COG documentation](https://gdal.org/en/stable/drivers/raster/cog.html) describes block sizing, temporary-storage requirements and BigTIFF controls; format support must be checked locally.

### Project basis

- [S11 delivery and globe handoff, §4–5](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_S11_HANDOFF_2026-09-23.md>) and [R51-5](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/AUTHOR_RULINGS_2026-09-22_R51.md>): target products and native-detail retention.
- [S12 architecture, stages H–I](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_S11_TERRAIN_DETAIL_ARCHITECTURE_2026-09-24.md>) and [current topography audit](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md>): islands, current fidelity requirements, assembly and current candidate status.
- [Current-state manifest](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/CEAROI_CURRENT_STATE_MANIFEST.md>), [metric library](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/cearoi_metric_v1.py>) and [native transform library](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling/scripts/cearoi_native_geom_v1.py>): source selection, datum, cell centres, registration and polar geometry.
- [Marine detail contract](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/CEAROI_BATHYMETRIC_DETAIL_PROPOSAL_2026-09-20.md>) and [complete reference-image index](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/terrain_fidelity_review_20260925/REFERENCE_INDEX.md>): marine continuity, state separation, passage preservation and visual targets.
- [GDAL geotransform convention](https://gdal.org/en/stable/tutorials/geotransforms_tut.html): corner coordinates versus pixel-centre offsets. The planetary extent and radius above come from the project, not an Earth CRS.
