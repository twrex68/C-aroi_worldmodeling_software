# D08: plateau and escarpment country

Run `ncr13`, Stage 1 screening signature proposal, 2026-11-13. Scope is C1 only. C2 canyon systems are outside this bank. No source, numerical envelope or carver is qualified by this card.

## LP demand and authority

D3 records seven instances, LP-E012 through LP-E018, with block-area sum 6,384,099.578125 km2. Representative LP-E015 lies near 22.2918350050 N, 76.9588167992 E; its native parent steps are approximately 2.246174 by 2.089412 km. Class native slope p50/p90 is 0.432500/1.700511 degrees. This coarse context does not constrain 50 m escarpment slopes. Source: `consulting - claude/d3_20261112/runs/facts_r4_out/FACTS.json`, SHA256 `900850b8ac429f623b69aca364c89bd02a786db46cd8f409a31fd5dec64ad7a3`.

Authored boundaries, prescribed hydrology, fixed features and accepted neighboring terrain remain obligations. This card cannot move divides or outlets to resemble Earth. D08 is a no-bank class under D3; labelled fill and the full LP plate remain held.

## Mechanism and measurable signature

A C1 landscape combines a plateau surface with mapped escarpment organization and lower surrounding terrain. Caprock, tilted sedimentary benches, volcanic plateaus and glacially modified remnants must retain subtype labels. High elevation alone is insufficient. [Qu et al. (2025)](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2024JF007928) show how drainage reorganization can embay shoulder-type escarpments. Their two Negev escarpments were analyzed using approximately 11 m TanDEM-X plus field and image checks. This is mechanism evidence, not a qualifying bare-earth source or a universal plateau range. Their study also distinguishes escarpments with divides at the edge from those with inland divides.

1. **Escarpment area fraction:** proposed `eligible mapped escarpment plan area / eligible mapped C1 core plan area`. The core denominator comprises plateau surfaces plus their escarpment faces, excluding separately labelled lower-plain/piedmont context, canyon-system context, water, works, missing observations and uncertain boundaries. Map upper and lower break lines from geology, terrain and imagery, before calculating the fraction. Report both areas and the excluded area so the fraction cannot hide a face-only or plateau-only crop. Use physical ground-plan area, not steep-surface area. Fixed 50 m comparison cells require complete source support and unambiguous role. Do not invent a universal slope threshold to locate scarps.
2. **Escarpment step height:** proposed elevation difference between upper and lower locally mapped reference surfaces across the same scarp. Place transects every 1 km along the mapped upper break, normal to a 1 km local break-line chord. Use a fixed 4 km profile centered at that station. Fit each reference elevation as the median of the 250 m profile segment immediately beyond its respective mapped break, on the plateau and lower surface. Report upper minus lower in metres. Both breaks and both complete reference segments must lie within the profile. Multi-step profiles are separated by mapped scarp identity; no jumping across an intervening bench. A scarp too wide for this support is unavailable under this definition rather than cropped or silently lengthened.

These support lengths are proposed measurement design choices. They are not literature-derived acceptance intervals. Neither measure is implemented or independently validated in the present descriptor framework. Roster screening is ordinal: documented plateau-and-scarp organization, interpretable boundaries, separated incision context and plausible bare-earth support.

| Quantity | Published observations | Native LP context | Proposed screening interval |
|---|---|---|---|
| Escarpment fraction | Edge geometry and embayment vary with drainage and substrate; no transferable area fraction adopted | Not measured | `null`: mapped denominators and qualified examples absent |
| Step height | The two-site Negev study concerns particular shoulder-type escarpments; no population-wide range adopted | Not measured | `null`: compare proposed fixed-support heights only after validation |
| Slope | No literature slope target imported | Class p50 0.432500, p90 1.700511 degrees at native kilometre support | `null`: parent slopes are not fine escarpment targets |

## Roles, neighbors and holds

Core must contain a defensible plateau surface and associated scarp, not only a flat interior or a rugged canyon crop. Lower plains, piedmont fans, receiving valleys, major incision and neighboring mountains supply transition context. Canyon walls cannot silently inflate scarp fraction. Where C1 cannot be separated from canyon-dominated terrain, hold the example instead of redefining C1. Preserve distinctions among glacial walls, volcanic margins, fault scarps, coastal cliffs and erosional escarpments; source maps must support the assigned subtype.

Map explicit core/context polygons and uncertain bands using actual geological, positional and image uncertainty. Expand holds by the complete derivative support; an uncertain border never becomes a good cell simply because its center lies inside core. For fraction, uncertain face/core cells are excluded from numerator and denominator and reported; for step height, any required uncertain segment makes that profile unavailable. Report retained eligible core area separately from gross proposed landscape size. A lower reference surface used for step height remains context and contributes no plateau-only statistics.

Natural neighbors include D09 plains, D11 piedmont, D05 dissected uplands, D02/D06 structural ranges and basins, plus separately labelled canyon terrain. Glacial or volcanic overlays require explicit subtype evidence. This does not assign a new LP neighboring district. Exact cross-bank reuse and shared geographic parents must remain visible.

Hold mining, quarries, cut-and-fill benches, reservoirs, artificial terraces, roads and unresolved canopy/ground classification. Plateau grassland does not prove that a surface DEM is bare earth. The [USGS specification](https://www.usgs.gov/publications/1-meter-digital-elevation-model-specification) describes a hydroflattened bare-earth product, but site metadata, local support and imagery still decide suitability. Geological documentation cannot replace a qualified DTM. In particular, TanDEM-X in the scientific paper is not admitted by citation.

## Shared descriptors and unresolved evidence

Use `reference_use.py` and compliant `district_descriptors.py` under manifest v6: 50 m complete source blocks, slope distributions, complete 1 km and 4 km relief, complete-segment roughness/Hurst and supported 4 km hypsometry. Report plateau and face component summaries alongside the explicitly defined composite C1 core; contexts remain separate. No partial-window substitutions. Truncated-mask drainage density and graph values are diagnostic only. No absolute-height fusion, Earth patch seed, invented error weights or erosion-rate calibration.

Bank laws remain 7-15 distinct regional examples, each 1,000-5,000 km2, at least 10,000 km2 total and three continents where possible. T6's conditional five-example exception requires demonstrated open bare-earth shortage; this card establishes none. The main open issues are reproducible scarp mapping, sensitivity to core denominator and profile orientation, feature support at 50 m, substrate/glacial/volcanic subtype balance and actual non-US bare-earth availability.

The local assembly brief and preserved 2026-11-09 reference snapshot were read. The live register remains inaccessible per CONTROL.json and was not consulted live. No catalogue selection, download, numerical job or layout occurred. Integrator hash acceptance precedes Stage 2.
