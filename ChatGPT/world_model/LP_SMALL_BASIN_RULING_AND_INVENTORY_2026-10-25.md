# LP small basins — author ruling and saved-result inventory, 25 October 2026 MDT

## Author direction and interpretation

The author said, verbatim: **“if they are small (sub 250km2) basins that naturally occur from the process note them and leave them. if they impact hydrology in a way we want to fix later we can make specfic adjustments.”** This supersedes the prior site-specific presumption that any enclosed low at the marked R point must be removed. It does **not** approve an artificial circular crater, an encircling moat, an invented lake, or a disrupted named watercourse. The operative reading is: record process-generated basins below **250 km²**, retain the saved terrain, and evaluate hydrologic consequences at the relevant feature rather than automatically filling every closed cell. A numerical closed-depth screen alone is not a physical artificial-form finding. Existing approved Carry sources and water identities stay fixed.

**REUSE CHECK:** this is read-only application of the retained [v54 300-step terrain](LP_H7_FULL_TILE_V54_RESULT_2026-10-25.md), its exact Carry source, H7 v4 mask/fill method, native LP sheet geometry, and the installed F5 drainage-network extractor. No new producer, model equation, data format or GIS layer was made. The bounds are LP global y1592–1783, x4400–4591; the full 5,058-cell lone and H7 collar are inside the window.

## Measured connected areas

Using H7's edge-fill positive depths on the lone footprint plus its two-cell ring, eight-connected patches were measured with **per-cell native GIS area** (rather than H7's single summit-cell area approximation). The prior answer of **24.3 km²** at R covered only the ring portion. The **complete connected R depression crosses into the footprint and measures 34.016 km² across 14 cells**. This correction changes no saved pixel or threshold ruling.

| Surface | Connected patches | Closed cells | Total closed area | Largest patch |
|---|---:|---:|---:|---:|
| Saved Stage D start | 6 | 8 | 19.295 km² | 4.837 km² |
| Raw after 300 steps | 32 | 69 | 168.045 km² | 21.873 km² |
| Fitted after 300 steps | 37 | 84 | 204.520 km² | **34.016 km²** |

Every fitted connected patch is below **250 km²**. The combined 204.520 km² is the sum of **37 separate depressions**, not one basin. Within the fitted surface, R at y1658 x4549 belongs to the 34.016 km² patch (12.879 m closed depth at R); the deepest footprint site y1672 x4490 belongs to a 17.116 km² patch (87.512 m maximum); and the deepest ring site y1634 x4543 belongs to a 12.048 km² patch (48.303 m maximum). A full-window edge-fill calculation gives the same depth at those three sites, so these readings are not caused by the two-cell H7 measurement boundary. The saved Stage D start has no closed depth at those three sites but has other small closed patches; raw growth adds most of the measured closure, with further changes in fitting. This establishes **pipeline occurrence**, not yet geological naturalness for each patch.

## Hydrology flag for later feature-level treatment

The installed F5 diagnostic computes drainage **after filling the height surface to route flow**. At its 40 km² contributing-area channel threshold, 77 of the 84 fitted closed cells lie on derived channel cells: **12/14 at R**, 7/7 at the deepest footprint patch and 4/5 at the deepest ring patch. F5 reports `outlet_connected_frac=1.0` for the window's derived network, but that value is measured on its filled routing surface. It **does not prove** that an unmodified closed DEM drains at the surface, that these basins are lakes, or that a named channel is unaffected. Record their basin IDs/coordinates and re-evaluate when the LP hydrology and GIS network layers are reconciled; a specific adjustment can then be proposed if a required connection is lost. Do not apply a blanket fill or breach now.

For the eventual GIS handoff, each retained basin needs a stable feature ID, native-area polygon, source generation, maximum closed depth, outlet/drainage status and review standing in a standard vector format. This diagnostic has not yet promoted those polygons into an accepted GIS layer.

## 25 October continuation — hydrology work item

The author directed: **“Note enclosed basins for addressing in hydrology step, and proceed.”** Carry these 37 measured patches as **retained terrain with hydrology review pending**, rather than as a request to smooth or breach the Stage D surface. The 300-step saved surface, Carry source and failed/held diagnostic reports remain unchanged. This disposition applies only to small process basins in this measured window; it does not establish naturalness or grant an exception to artificial crater/moat, lake-identity or required-flow gates.

At the LP hydrology stage, inventory connected depressions on the **final saved sheet** with native-cell areas and stable generation-scoped IDs; crosswalk the three marked sites above and the other 34 current window patches without assuming their geometry survives later stages. For each final basin, record polygon, area, depth, spill elevation/point/receiver, nested catchment, water identity, inflow and outflow or authorized terminal balance. Compare drainage and named connections on the unmodified elevation with F5's filled routing surface. The current F5 channel overlap makes R and the other marked sites priority checks, not proven failures. Apply a specific, versioned adjustment only if this comparison demonstrates a blocked required connection or an unacceptable water balance, and recheck the affected terrain and GIS network. H3 and H11 review must use the author's newer **sub-250 km² natural-process** ruling in place of the older proposed tiny-pit screen where they conflict.

## Acceptance boundary

The author's **size condition is met** in this one verified window, and the terrain is retained unchanged. The H7 v4 `shape_status=hold` is a depth-screen outcome based on the older 5 m footprint / 10 m ring rule; it must not be read as an automatic rejection of a small basin under the new ruling. Conversely, the 300-step radial landform and its small closed patches have not been independently established as natural Alpine morphology, and the F5 channel overlap leaves actual hydrology to check. Those are narrower open acceptance items. This record releases **no new terrain run, whole LP sheet or GIS promotion**; later producer launch gates still apply. It makes no claim about the frequency or sizes of basins elsewhere on LP.

**§7 spend:** read-only source/report inspection and several seconds-scale saved-array calculations; zero new terrain compute or source edits. One new Markdown record; the author queue and v54 result are updated in place. Value: precise native-area inventory, correction of the earlier R area, and a hydrology-specific follow-up instead of an automatic small-basin removal.
