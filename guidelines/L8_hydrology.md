# L8 — Hydrology

**Purpose.** Route water across the L3 surface: derive drainage basins, river networks, discharge, lakes (exorheic and endorheic), and the fluvial/depositional landforms (deltas, alluvial fans, floodplains). L8 makes the planet's rivers — the arteries of habitability and trade — and closes the water budget started in L6.

**Inputs:** L6 annual precipitation (Pann), L3 elevation (full-res), L5/EBM temperature (for evaporation/runoff).
**Outputs:** `l8_hydro_v12.npz` (flow accumulation, basins, discharge, lakes, runoff). Status: v13-era method built (**pysheds full-resolution D8** — Option C, invest-upfront choice §7); **v3 re-run pending**.

---

## Physics / geology this layer rests on

**Drainage basins & watersheds.** A basin = a trunk river + tributaries, bounded from neighbors by a **divide**. Structure: Upper (headwaters, erosion), Mid (low-gradient valleys + floodplains, transport), Lower (deposition). (`nps.gov/subjects/geology/fluvial-landforms.htm`)

**Flow routing (D8).** Each cell drains to its steepest downslope neighbor; accumulate to get flow paths and discharge. Requires a **hydrologically-conditioned DEM** — pits filled, flats resolved — before routing. Cëaroi uses **pysheds at full resolution** (kilometer-scale rivers expected downstream → the higher-fidelity choice, §7).

**Runoff (Budyko–Fu).** Not all precipitation becomes streamflow — evaporation takes a share set by the energy/water balance. The **Budyko curve** (Fu's equation) gives the runoff fraction from the **aridity index (PET/P)**: wet-cool basins shed most of their rain; hot-arid basins evaporate most of it. This ties L8 discharge back to L6's aridity field.

**Exorheic vs. endorheic.**
- **Exorheic** — drains to the ocean (most of the wet world).
- **Endorheic** — closed basin, no ocean outlet; terminates in a lake/playa/salt pan. On Earth, endorheic basins cover **~25% of continental area** (excl. Antarctica/Greenland), form in **arid continental interiors / rain-shadow / tectonic depressions**, lose water by **evapotranspiration + percolation**, and go **saline** over thousands of years by evaporative concentration. ~6% of people live in them but they yield <2% of river discharge — **water-poor relative to population** (a habitability note). Sizes span ~8,000 km² (Titicaca) to ~3,000,000 km² (Caspian drainage). (`mdpi.com/2073-4441/9/10/798`)

**Fluvial & depositional landforms** (place from gradient + sediment + base level):
- **Meandering** channel — low gradient, fine sediment, stable banks → oxbows, point bars, cut banks, natural levees, floodplains, terraces. **Braided** — steep-ish, high/coarse sediment load, variable flow.
- **Delta** — river meets standing water with **low wave/tide energy** + high sediment + low gradient (sediment outpaces removal). Types: wave-, tide-, river-dominated.
- **Alluvial fan** — river exits a steep confined valley onto a flat → sudden gradient drop drops the load in a fan (arid mountain fronts especially).
- **Canyon / gorge / incised meander** — uplift or base-level fall makes the river cut down (Riftlands Sils, Carrand Sea stepped falls).
- **Waterfall / knickpoint** — a gradient break (fault, resistant rock, hanging valley, glacial step).
- **Natural levee → crevasse splay** — overbank deposition builds levees; a breach fans coarse sediment onto the floodplain.

**Glacial-hydro landforms** (where L5 sheets were): outwash plains, kettle lakes, eskers, glacial lakes, and — the dramatic one — **ice-dammed lake outburst floods** (a lobe dams a valley, a lake fills, the dam fails → scablands, coulees, giant ripples, dry falls; Lake Missoula: ice dam ~2,000 ft, repeated drainings ~15,000 ya). Useful for a canon catastrophe/flood-myth feature. (`pbs.org/wgbh/nova/megaflood/lake.html`)

---

## Method (v3 re-run)

1. **Condition the L3 DEM** (fill pits, resolve flats) at full resolution.
2. **D8 flow direction + accumulation** (pysheds) → river network, Strahler order, basins.
3. **Apply Budyko–Fu runoff** from L6 Pann + PET (from L5/EBM T) → discharge per reach.
4. **Identify endorheic basins** (no ocean outlet) → terminal lakes; mark salinity (evaporative) and playa where seasonal.
5. **Place fluvial landforms** from gradient + sediment + base level: deltas at low-energy river mouths, fans at steep valley exits, floodplains/meanders in low-gradient mid-basins, canyons where uplift/base-fall.
6. **Honor canon hydrography:** Carrand Sea (freshwater, uplifted basin between LP, drains north over stepped mile-wide falls), the great lakes, Riftlands drainage (Pirasian River, Sil canyons), Num Ri divide.
7. **Emit** with a `_meta` string (method + discharge/basin stats).

### Validation checks
- Every cell routes to an outlet (ocean or terminal lake); no orphan sinks after conditioning.
- Endorheic fraction plausible (Earth ~25% of continental area; Cëaroi likely *lower* given the wetter/temperate-heavy design — a lower endorheic fraction is positive drift, §2c).
- Big rivers land where geography implies (wet windward continents, not deserts); discharge scales with basin area × runoff fraction.
- Deltas only at low-energy mouths; fans only at steep exits; salinity only in closed basins.
- Carrand Sea stays **freshwater** with a **northward** outlet (canon) — if the routing closes it or reverses drainage, that's a canon violation to flag, not resolve.
- **Render the network and look** — D8 artifacts (parallel "railroad" channels on flats, single-cell diversions) show visually.

### Pitfalls
- **Coarse-then-refine was rejected** for L8 (Option B) in favor of full-res D8 — don't quietly downscale; km-scale detail is the point.
- **Unconditioned DEM** → rivers pool in pits / run off flats wrongly.
- **Great-circle distances** for reach lengths; **longitude unwrap** for any river polyline crossing 0°/360°.
- **No inherited fields** — re-route on v3 L3; don't reuse v2 hydrology.
- **Don't invent discharge** — it comes from Pann × Budyko runoff × area, not a guess.

---

## §2a material-property flags
- **Canyon-wall / gorge stability** (Riftlands Sils up to 2.10 mi deep, Carrand stepped mile-wide falls) leans on illiriac rock strength — if illiriac holds steeper/deeper walls, Cëaroi rivers can incise more dramatic canyons than Earth. Flag before setting canyon depths (shared with L3).
- Water dynamics themselves are not material-limited.

## ASK-don't-decide choices at L8
- **Is a drawn lake exorheic or endorheic?** — changes salinity, biome, and habitability; if the outlet isn't drawn clearly, ASK.
- **Delta vs. fan vs. estuary** at a given river mouth — depends on wave/tide energy (not always inferable) and coastal shape; ASK where ambiguous.
- **Canyon depths** (§2a-linked).
- **Include a glacial-outburst catastrophe feature?** — a canon-flavor choice for a flood-myth, not a physics necessity; offer, don't impose.

## Habitability read-out (L8 level)
Rivers are where civilization goes. Name: the major exorheic river valleys (fertile, navigable, trade arteries — the best land after climate); the deltas (rich, dense, flood-prone); the endorheic basins (survivable but water-poor and often saline — hard living, salt/mineral economies); the arid interiors with no perennial water (near-uninhabitable). Call out the Carrand Sea + great lakes as a freshwater heartland asset. Per §2b: **where a region is dry because a river can't reach it, that traces to L3 topography / L1 continent placement — a drawing decision the author can revisit** (open a gap, tilt a basin toward an outlet). Per §2c: a wetter, more exorheic result than canon is the wanted direction — keep and note it.

## Tools
- Cëaroi: `13_l8_hydrology.py` (pysheds D8 + Budyko–Fu). **pysheds** (flow routing), numpy/scipy.
- **Wilbur / gospl** upstream shaped the terrain; L8 consumes it.
- Estimation: full-res D8 on the conditioned DEM is **tens of minutes** at most on this grid, not hours (I/O-bound, not FLOP-bound). RAM ceiling: route on the hires field in tiles if needed.
- Reproducibility: save the DEM-conditioning + routing helpers as versioned scripts; **derivation doc** for the Budyko–Fu runoff parameters (empirical → needs one); `_meta` string.

## Sources
- Cëaroi: `project_scripts_inventory`, `project_l4_l9_v13_rebuild`, `project_cearoi_layers` (Carrand/Riftlands hydrography), `project_future_l3_reextract` (higher-res debt), `modeling/derivations/` (Budyko-Fu).
- Method: NPS fluvial (basin structure, floodplain, levees — page sparse, rest from standard geomorphology), MDPI endorheic, PBS megaflood, `references/worldbuildingpasta` (deltas/fans/erosion). See `REFERENCES.md` → "L8 / rivers & basins."
