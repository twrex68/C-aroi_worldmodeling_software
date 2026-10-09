# References — Annotated Bibliography, Tools & Compute Discipline

Every source behind the guideline set, organized by topic, each annotated with **what it's good for** and **which layer/doc it feeds**. Fetch status is marked honestly: **[read 2026-09-17]** = fetched and distilled this session; **[synthesized]** = not fetched here, content drawn from established science / the community guides / prior reference docs; **[fetch failed]** = could not be retrieved (blocked/403/robots), noted so it's not mistaken for verified.

> **Sourcing rule (Rule 4/5):** a claim tagged to a specific URL was verified from that URL. A claim tagged [synthesized] is standard science, not a citation to a page we read — don't upgrade it to a false citation. Four sources below failed to fetch; their material is covered elsewhere and marked.

---

## The community worldbuilding guides (full notes in `references/`)

| Guide | What it's good for | Feeds | Notes doc |
|---|---|---|---|
| **worldbuildingpasta.blogspot.com** (Hersfeldt, "Apple Pie From Scratch" + "Beyond Köppen-Geiger") | The most quantitatively rigorous public pipeline — tectonics, climate forcings, day-length/obliquity effects, the 95+9 bioclimate system | L2–L9 (esp. L5, L7) | `references/worldbuildingpasta-reference.md` |
| **rollforfantasy.com** (Map Creation ×3, World Building ×3, Species, City) | Top-down qualitative heuristics; visual sanity checks; settlement logic | L1–L4, L8, L10+ | `references/rollforfantasy-worldbuilding-reference.md` |
| **Artífexian** (artifexian.com / YouTube) | Astronomical setting, star/orbit/day-length, geography & climate methodology | L0–L2, L5 | `references/artifexian` (memory) |
| **Madeline James Writes** | Global geography/climate + cultural civilization-building | L1, L10+ | `references/madelinejames` (memory) |
| **World Anvil — Cëaroi (worldanvil.com/w/cearoi-gengreen)** | Tyler's own canon wiki — original/companion canon, not a method guide | all (canon) | `references/worldanvil` (memory) |

---

## L0 / astronomy & planetary parameters
- **Stefan–Boltzmann, HZ (Kopparapu), blackbody T_eq** — [synthesized] standard astrophysics; L0 stellar/insolation cross-checks. See Artífexian for the worldbuilding framing.

## L1 / cartography
- **USGS EROS GMTED2010** — https://www.usgs.gov/centers/eros/science/usgs-eros-archive-digital-elevation-global-multi-resolution-terrain-elevation — [synthesized] global multi-resolution elevation; reference for realistic elevation data structure/resolution. Feeds L1/L3.

## L2 / landmasses & plate tectonics
- **The Himalayas: Two Continents Collide (USGS)** — https://pubs.usgs.gov/gip/dynamic/himalaya.html — [read 2026-09-17] collision onset 40–50 Mya, India ~9 cm/yr, uplift >1 cm/yr, suture (no-subduction) mechanism, gravitational-spreading cap. **Best source for collision-range behavior.** Feeds L2/L3.
- **Hot Spot Volcanism (NatGeo)** — https://education.nationalgeographic.org/resource/hot-spot-volcanism/ *(original .../article/... URL 404'd; NatGeo Education mirror read instead)* — [read 2026-09-17] plume 500–1,000 km, age-progressive chains, Hawaii/Louisville/Yellowstone calibrations. Feeds L2 hotspots.
- **What Forms When Two Continental Plates Collide (Brenner, Sciencing)** — https://sciencing.com/forms-two-continental-plates-collide-8458839.html — [synthesized] collision landforms overview. Feeds L2.
- **Landforms Caused by Plate Tectonics (Ames, Sciencing)** — https://sciencing.com/landforms-caused-plate-tectonics-8039880.html — [synthesized] boundary→landform catalog. Feeds L2/L3.

## L3 / glacier, physiographic regions & elevation
- **Laurentide Ice Sheet (Britannica)** — https://www.britannica.com/place/Laurentide-Ice-Sheet — [read 2026-09-17] >13M km², 2,400–3,000 m, Hudson-Bay-centered dome, to 37°N. Feeds L5 sheets/L3 isostasy. *(Dome-profile math is [synthesized] standard glaciology — not on this page.)*
- **Glaciers & Glacier Landforms (NPS)** — https://www.nps.gov/subjects/geology/glacial-landforms.htm *(hub loads via JS; the NPS "Glacier Landforms" article series read instead)* — [read 2026-09-17] full erosional+depositional landform catalog. Feeds L5/L8. **Note: canon has NO fjords** — use the catalog minus fjords.
- **Where are glaciers located? (NSIDC)** — https://nsidc.org/cryosphere/glaciers/questions/located.html — [synthesized] glacier siting rules. Feeds L5.
- **Greenland ice-sheet thickness map (Wikipedia)** — https://en.wikipedia.org/wiki/Geography_of_Greenland — [synthesized] dome-profile visual reference. Feeds L5.
- **Physiographic Regions (Canadian Encyclopedia)** — https://www.thecanadianencyclopedia.ca/en/article/physiographic-regions — [synthesized] the shield/plains/cordillera/basin division concept. Feeds L3.
- **Encyclopedia of the Great Plains (Wayne)** — http://plainshumanities.unl.edu/encyclopedia/doc/egp.pe.029 — [synthesized] continental-interior plains exemplar. L3.
- **Geographic Regions of North America (LCPS)** / **Asia: Physical Geography (NatGeo)** / **Australia: Physical Divisions (Mohita)** — [synthesized] physiographic-region exemplars for shaping realistic continental interiors. L3.
- **Ice Age Lake (PBS NOVA)** — https://www.pbs.org/wgbh/nova/megaflood/lake.html — [read 2026-09-17] ice-dammed glacial lakes + outburst megafloods (Lake Missoula, ice dam ~2,000 ft, ~15,000 ya). Feeds L8 glacial-outburst features.
- **Black Sea formation & flood myths (The Post Hole)** — https://www.theposthole.org/read/article/484 — **[fetch failed — 403]** basin-flooding geology; covered by the megaflood mechanism (Missoula) + standard marine-transgression science. If needed later, retry or substitute the Black Sea deluge hypothesis (Wikipedia/Science.org).

## L4 / currents, pressure & upwelling
- **Global Wind Patterns (Gita Krishna)** — https://sites.google.com/site/gitakrishnareach/home/global-wind-patterns — [synthesized] wind-belt overview. Feeds L5→L4 forcing.
- **ITCZ (Siddhartha, Medium)** — https://siddhartha01writes.medium.com/intertropical-convergence-zone-itcz-7de592bbd7ef — [read 2026-09-17] ITCZ ~20°S–25°N, tilt-driven migration, land-vs-ocean asymmetry, monsoon link. Feeds L5/L6.
- **Coriolis Effect (NatGeo)** — https://www.nationalgeographic.org/encyclopedia/coriolis-effect/ — [synthesized] Coriolis basics; Cëaroi factor 0.855× is derived in L0. Feeds L4/L5/L9.
- **Prevailing Winds & Oceanic Currents (Worldbuilding School)** — https://worldbuildingschool.com/how-to-weather-the-storm-of-prevailing-winds-and-oceanic-currents/ — [synthesized] the wind→current construction heuristic. Feeds L4.
- **Polar Vortex (Britannica)** — https://www.britannica.com/science/polar-vortex — [synthesized] winter-pole cyclone; high-lat winter severity. Feeds L9.
- **Upwelling (NatGeo)** — https://www.nationalgeographic.org/encyclopedia/upwelling/ — [synthesized] coastal/equatorial upwelling → cold dry foggy coasts. Feeds L4/L6.
- **Oscillation and Dipoles (NASA)** — https://salinity.oceansciences.org/highlights06.htm — [read 2026-09-17] ENSO + IOD mechanisms, irregularity, teleconnections, dipole ingredients. Feeds L4 (thermocline tilt) / L9 (variability).
- **Semi-Permanent Highs and Lows (Iowa State)** — http://agron-www.agron.iastate.edu/courses/Agron541/classes/541/lesson08b/8b.1.html — **[fetch failed — robots]** semi-permanent pressure centers + seasonal migration; covered by the Climate Cookbook's pressure-belt treatment + standard meteorology. Verify center placement empirically in the L5 pressure solve, not by analogy.
- **Worldbuilding 101 – Climate (Michael Tedin)** — https://michaeltedin.com/worldbuilding-101-how-to-map-your-fictional-world-climate/ — [synthesized] climate-mapping walkthrough. L5/L6.

## L6 / precipitation, temperature & aridity
- **How to Design your Climate (Alratar, Imgur)** — https://imgur.com/gallery/zTR3A/ — [synthesized] the classic climate-design infographic. L5/L6.
- **Creating a Realistic World Map (Worldbuilding StackExchange)** — https://worldbuilding.stackexchange.com/questions/1353/ — [synthesized] currents/precip/climate Q&A. L4–L6.
- **Precipitation vs Evaporation (BoulderCast, Castellani)** — https://www.bouldercast.com/fighting-a-losing-battle-precipitation-vs-evaporation/ — [read 2026-09-17] aridity as an evap/precip balance; mountain surplus offsetting lowland deficit. Feeds L6/L8. *(Local relevance: Boulder — Tyler's own area.)*
- **Patterns of Aridity (EC JRC)** — https://wad.jrc.ec.europa.eu/patternsaridity — [read 2026-09-17] AI = P/PET definition, PET as "drying power." **Numeric thresholds NOT on this page** — cite them to UNEP/Middleton & Thomas 1997, not here. Feeds L6.
- **Evapotranspiration / PET (Wikipedia)** — https://en.wikipedia.org/wiki/Evapotranspiration — [synthesized] PET/AET definitions for the Budyko runoff + aridity terms. Feeds L6/L8.

## L7 / climate classification
- **Köppen Climate Classification (Wikipedia)** — https://en.wikipedia.org/wiki/K%C3%B6ppen_climate_classification — [synthesized] the standard thresholds used in L7. Feeds L7.
- **Geoff Eddy's Climate Cookbook (astrographer)** — https://astrographer.wordpress.com/bookshelf/geoff-eddys-climate-cookbook/ — [read 2026-09-17] full 6-step method + 18-type classification + forest sub-rules + monsoon override + tilt sensitivity. **A primary method source for L5–L7.** Feeds L5/L6/L7.
- **Cartographer's Guild — Geoff's Cookbook applied (Pixie)** — https://www.cartographersguild.com/showthread.php?t=27118 — **[fetch failed — robots]** worked example; the Cookbook itself (above) carries the method. Substitutes surfaced but unverified: a Scribd copy of the Cookbook PDF, worldbuildingworkshop.com/2015/11/27/climate/.
- **YouTube climate video** — https://www.youtube.com/watch?v=LifRswfCxFU — [synthesized] video walkthrough (not fetched; listed for completeness).

## L8 / rivers & basins
- **What's a River Basin/Watershed? (Milwaukee Riverkeeper)** / **Watersheds & Drainage Basins (USGS)** — https://www.usgs.gov/special-topics/water-science-school/science/watersheds-and-drainage-basins — [synthesized] basin/divide/watershed structure. Feeds L8.
- **Fluvial Landforms (NPS)** — https://www.nps.gov/subjects/geology/fluvial-landforms.htm — [read 2026-09-17 — page "under development," sparse] basin structure, floodplain, natural levees, crevasse splays; the rest of the landform catalog (delta/fan/braided conditions) is [synthesized] standard geomorphology. Feeds L8.
- **Endorheic basins (MDPI, Water 9(10):798)** — https://www.mdpi.com/2073-4441/9/10/798 — [read 2026-09-17] ~25% of continental area, saline over millennia, examples with sizes, 6% pop / <2% discharge. **Best endorheic source.** Feeds L8.
- **Largest Endorheic Lake (GeographyRealm)** — https://www.geographyrealm.com/the-largest-endorheic-lake-in-the-world/ — [synthesized] Caspian as endorheic exemplar. L8.
- **Inland Water Ecosystems (Britannica)** / **Pantanal (Britannica)** — https://www.britannica.com/place/Pantanal — [synthesized] wetland/floodplain exemplar. L8.
- **Fluvial Landforms (NPS, fluvial)** / **Ice Age megaflood (PBS)** — see L3 for the glacial-outburst entries that also feed L8.

## L9 / storms & variability
- **How Hurricanes Form (NOAA)** — https://oceanservice.noaa.gov/facts/how-hurricanes-form.html — [synthesized] TC genesis (warm water, Coriolis, humidity). Feeds L9; Cëaroi Coriolis shift derived in L0.
- **Where Tornadoes Happen / Thunderstorms (UCAR SciEd)** — https://scied.ucar.edu/learning-zone/storms/tornadoes/where-tornadoes-happen ; https://scied.ucar.edu/learning-zone/storms/thunderstorms — [synthesized] tornado/thunderstorm ingredient stacks. L9.
- **Where are thunderstorms most common (geography.name)** / **ENSO (NWS)** — https://www.weather.gov/mhx/ensowhat — [synthesized] convection geography + ENSO framing. L9.
- **Extreme Winds (AMNH)** / **Types of Wind (BYJU'S)** / **Secondary & Tertiary Winds (GK Chronicle)** — [synthesized] wind taxonomy (primary/secondary/tertiary, foehn, katabatic). L5/L9.
- **Sand & Dust Storms (WMO)** — https://public.wmo.int/en/our-mandate/focus-areas/environment/sand-and-dust-storms — [synthesized] dust-storm siting (arid margins). L9.
- **Northern Lights (Discover the World)** / **Polar Vortex records (Baltimore Sun)** — [synthesized] aurora/cold-outbreak flavor. L9 (aurora = flag as flavor, verify magnetosphere first).

## L10+ / setting & culture (handoff)
- rollforfantasy species + city/settlement guides; Madeline James cultural method; World Anvil canon; `CEAROI_WORLD_REFERENCE.md` §3 (illiriac). See `L10plus_handoff.md`.

---

## Software & tools

| Tool | Use | Layer |
|---|---|---|
| **ExoPlaSim** | Full intermediate-complexity GCM — the physical cross-check if a parametric layer is doubted | L4–L9 |
| **GPlates** | Plate-boundary modeling / reconstruction | L2 |
| **gospl** | Global landscape evolution — erosion & deposition, geodynamic | L3 (+L8) |
| **Wilbur** | Terrain sculpting / erosion | L3 |
| **koppenpasta** | Automates Köppen *and* the Hersfeldt 95+9 bioclimate classification from monthly grids | L7 |
| **projectionpasta** | Map reprojection between equirectangular/globe/other | L1, globe |
| **Starpasta** | Stellar/planetary parameter helper | L0 |
| **pysheds** | D8 flow routing / DEM conditioning — used at full res (Option C) | L8 |
| **Geoff Eddy's Climate Cookbook** | The hand method (pressure→wind→current→precip→classify) | L5–L7 |
| **numpy / scipy / PIL / skimage** | The project's own pipeline (`modeling/scripts/`) | all |

**Project pipeline:** see `project_scripts_inventory` for the numbered script list, constants, execution order, and data-file sizes. Key constants live in `00_constants.py`; canon values in `project_cearoi_map`.

**Local-compute reality on Tyler's machine:** **device_bash / the isolated Linux VM FAILS TO START** — so the master prompt's "do bounded compute locally via device_bash" rule can't run here. Move files with `device_stage_files` / `device_commit_files` and run compute cloud-side. Watch the **3.8 GB VM RAM** and **~7 GB** ceilings (they drive coarse-solve-then-upsample and per-continent native-res extraction).

---

## Compute & reproducibility discipline (from the master prompt — applies to every layer)

- **Estimation calibration:** for a bounded step on <3M-cell grids with scipy/numpy, estimate **minutes to tens of minutes**, not hours. Reserve "hours" for full baroclinic solvers, Monte-Carlo ensembles, or >10M-unknown iterative PDEs. FLOPS isn't the constraint; token generation + I/O are. The RAM ceiling shapes *what's possible*; within it, everything is fast.
- **Derivation-doc rule:** any script using an empirical/parametric/heuristic formulation ships with `modeling/derivations/NN_topic.md` **written at the same time** — physical target, equations+units, constants table (value/basis/sensitivity), alternatives rejected, achieved results, limitations, sensitivity analysis, reproducibility path, improvement priorities. If you can't defend every constant from first-principles Cëaroi physics, it needs one. (7 retroactive derivations already exist — see `modeling/derivations/00_README.md`; future scripts must ship theirs.)
- **Meta-string rule:** every pipeline npz carries a `_meta` field summarizing what produced it + key params (e.g. "L6 v13 parametric: P_base×oceanicity×oro×ITCZ×subsidence×lake; Pann 980.7 vs canon 980.6").
- **Reproducibility of helpers:** every helper (coarse-land builder, distance-to-coast, elevation-gradient computer, `land_c`/`dist_km_coast`/`dEdx`/`dEdy`) **saved as a versioned script** and named in the layer's state doc — two implementations differ a few %, and L6 orography amplifies that into 10–15% precip drift (Karas Guran, v11→v12). No saved helper → no bit-reproducible re-run.
- **Backup-before-overwrite:** `reference/data-archive/v12/_pre-rerun/` holds a copy of every overwritten layer output; `cp` the current npz there (version-suffixed) before any script overwrites it. Saved data once already (npz corruption mid-write).
- **Data-preservation rule:** never discard computed data (even intermediate) without asking — describe what it is, why it exists, current + possible future uses (downstream layers, sanity checks, cross-track), and let the author decide. Same for adding fields to a file.
- **No inherited fields / no lazy reasoning:** when a re-derivation is authorized, everything the re-run touches is re-derived; a field on disk is not evidence it's current. Don't inherit a field across versions (the v17/v18 two-calibrations bug), don't derive a quantity from an unrepresentative subset (the q_ocean 2.1%-of-cells bug), don't call one loop pass converged (report per-pass movement + contraction ratio).
- **Render and look:** scalar/budget/edge tests pass on fields with visible artifacts (v19's 19.8 °C hot spot). Prefer a **provable bound** (upwind advection-relaxation carries a maximum principle) to a **chosen clamp** — if a term needs a clamp to be presentable, the clamp is the result.
- **Track debt, don't skip forever:** name what's deferred, what the approximation misses, where it's documented (e.g. `project_future_l3_reextract`).
- **Middle-ground / invest-upfront:** default to pragmatic full-featured over min-viable or max-fidelity; lean higher-fidelity when the fidelity is needed downstream; present options with disadvantages explicit.
