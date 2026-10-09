# Worldbuilding Pasta — "An Apple Pie From Scratch" Reference Notes

**Source:** [worldbuildingpasta.blogspot.com](https://worldbuildingpasta.blogspot.com/p/blog-page.html)
**Author:** N. Hersfeldt (geology/planetary science background)
**Series covered:** "An Apple Pie From Scratch" (Parts I–VIII), "Beyond Köppen-Geiger" (3 parts), Climate Explorations, Tools & Resources
**Synthesised:** 2026-09-16

---

## Overview & Approach

Worldbuilding Pasta is the most technically rigorous worldbuilding reference encountered for this project. The flagship "Apple Pie From Scratch" series covers the full build chain from stellar type to cartographic output, grounded in real planetary science with quantitative models throughout. The author has also created custom tools (projectionpasta, koppenpasta, Starpasta) and developed a novel bioclimate classification system (the Pasta/Hersfeldt system) that goes significantly beyond Köppen-Geiger.

**Core philosophy:** Every layer is causally derived from the one before it using real physics, but with explicit guidance on where and how to deviate for non-Earth worlds. Strongly favours quantitative over qualitative — provides actual formulas, thresholds, and simulation tools rather than heuristics.

**Build chain:** Star → Orbit → Planet bulk → Tectonics → Climate forcings → Climate zones → Biomes → Geology/Landforms → Erosion → Terrain construction → Cartography

---

## Part Va: Constructing Plate Tectonic History

### Core Principle
**"Subduction is active; rifting and ridge spreading is passive."** Subduction zones dictate all plate motion; ridges respond passively. Design subduction zones first, then derive everything else from their pull.

### Plate Motion Mechanics
- **Slab-pull** from subduction is far more important than ridge-push
- Subduction shapes entire mantle convection patterns, not the reverse
- Plates dictate mantle flow, not vice versa

### Supercontinent Cycles (~400–750 Myr)
| Cycle type | Mechanism | Key features |
|---|---|---|
| **Extroversion** | Continents rift apart, circle the planet, re-collide on opposite side | Interior/exterior oceans with different crust ages; classic rift→spread→collide |
| **Introversion** | Continents rift then reverse course, re-collide near starting position | New subduction forms in interior ocean; mid-ocean ridges subduct |
| **Orthoversion** | Half-turn before collision, supercontinent forms ~90° from original | Hybrid pattern |

### Subduction Initiation Mechanisms
1. **Passive margin collapse** — rare; requires pre-existing faults
2. **Transform collapse** — most common; older ocean crust sinks at transform faults
3. **Plume head margin collapse** — hotspot upwelling triggers surrounding subduction

### Rift Propagation
- Mantle plumes under supercontinents form hotspots and flood volcanism
- **Triple junctions** initiate rifting in three directions
- **Failed rifts (aulacogens)** become weak points reactivated later
- Rift propagation follows zig-zag patterns along continent edges

### Quantitative Data
| Parameter | Value |
|---|---|
| Earth radius | 6,370 km |
| Crust thickness | 5–70 km (5 km young ocean, 70 km old continental) |
| Lithosphere | ~80 km (varies 5–200 km locally) |
| Asthenosphere | 80–220 km depth |
| Lower mantle | 220–2,980 km |
| Core-mantle boundary | 2,980 km |
| Max oceanic crust age | ~280 Myr |

---

## Part VIa: Global Climate Forcings

### Energy Balance
Planetary climate = heat transport between warm surface and cold space. Temperature gradients drive heat both vertically (surface → space) and horizontally (equator → poles).

### Atmospheric Circulation
Standard three-cell model (Hadley/Ferrel/Polar), but with quantitative adjustments for non-Earth parameters:

#### Day Length Effects on Cell Structure
| Day length | Cell boundaries (°lat) | Effect |
|---|---|---|
| 16 days | 0, 70 | Single massive Hadley cell; superrotation |
| 8 days | 0, 65 | Polar cells disappear |
| 4 days | 0, 55 | Three cells (shifted) |
| 1 day (Earth) | 0, 30, 60 | Standard three-cell |
| 12 hours | 0, 25, 40, 55, 70 | Five cells per hemisphere |

#### Day Length → Temperature
| Day length | Temperature shift |
|---|---|
| 4-day | +5°C |
| 16-day | −10°C |
| 256-day | −20°C |

### Obliquity Effects
| Obliquity | Effect |
|---|---|
| 0° | No seasons; permanent polar ice to ~50° lat |
| 18° | Poles receive more insolation than equator at summer solstice |
| 23.5° (Earth) | Moderate seasonal variation |
| 45° | Sun higher at poles than equator at summer solstice |
| 54° | Poles receive more annual average insolation than equator |
| >50° | Atmospheric circulation reverses; heat flows pole-to-equator |

Temperature sensitivity: ~0.22°C per degree of obliquity increase.

### Albedo Values
| Surface | Albedo |
|---|---|
| Ocean | 0.06 |
| Dense forest | 0.08–0.15 |
| Grassland/shrub | 0.1–0.25 |
| Desert | 0.3–0.4 |
| Ice/snow | 0.5–0.8 |
| Clouds | ~0.5–0.8 |

### Red Dwarf (M-type) Star Effects
- Ice absorbs more IR than visible light → warmer planets at same insolation
- Need 12% less insolation than G-type stars for same temperature
- Planetary albedo 0.1–0.2 lower
- Weaker ice-albedo feedback → more gradual climate transitions
- ~10% less precipitation at similar temperature

### Eccentricity Effects
- 0 → 0.5 eccentricity: +10–20°C warming
- Asymmetric seasons: intense periapsis summers, long apoapsis winters
- Low latitudes wetter near periapsis; high latitudes wetter near apoapsis

### Hadley Cell Width
Expands ~1° latitude per 4°C warming when ice melts.

### Climate States
| State | Description |
|---|---|
| **Hothouse** | No permanent ice; warm seas; high sea levels; can exceed 30°C avg |
| **Icehouse** (current Earth) | Permanent polar caps; glacial–interglacial cycles |
| **Snowball** | Near-total ice coverage; avg temp below −10°C |
| **Jormungand** | Snowball variant with thin equatorial ocean strip |

### Land/Water Ratio Impacts
- All-land world: ~3–4°C cooler than all-ocean (same CO₂)
- Maximum land-driven cooling: ~10°C for high-CO₂ planets
- More land = larger seasonal temperature swings
- Restricted ocean = reduced heat transport → warmer equator, cooler poles

---

## Part VIb: Biomes and Climate Zones

### Köppen Assignment Method (Step-by-Step)

**Step 1 — Temperature Band Mapping:**
1. Identify thermal equator per season (highest-temperature line per longitude)
2. Tropical band: all regions ≥18°C in coldest month
3. Temperate band: remaining regions ≥0°C in coldest month
4. Hot-summer vs cool-summer: ≥22°C or <22°C warmest month
5. Continental: remaining regions ≥10°C in warmest month; humid continental ≥10°C two months before/after peak summer
6. Tundra: remaining regions ≥0°C in warmest month
7. Ice cap: all areas <0°C in warmest month

**Step 2 — Ocean Current Adjustments:**
- Warm currents (poleward): +10–15°C at 50–70° latitude on western coasts
- Cold currents (equatorward): −10°C at similar latitudes on eastern coasts
- Minor adjustments (~5°C) at equatorial boundaries

**Step 3 — Mountain Correction:**
- Temperature decrease: **4.46°C per km** elevation above sea level
- Plateaus >4 km → average <10°C

### Key Thresholds
| Boundary | Temperature | Season |
|---|---|---|
| Tropical–Temperate | 18°C | Winter minimum |
| Temperate–Continental | 0°C | Winter minimum |
| Continental–Tundra | 10°C | Summer maximum |
| Tundra–Ice Cap | 0°C | Summer maximum |
| Hot/Cool Summer | 22°C | Summer maximum |
| Treeline | ~10°C | Summer mean |
| Coral reef habitat | 18°C | Winter |

### Preliminary Biome Sketch Rules
- **Dense forest:** within 10° of equator; extends further on eastern coasts with onshore winds; 45–60° western coasts facing large oceans; windward mountain sides
- **Desert belt:** 15–30° latitude (horse latitudes); east coasts remain wet ~1,000–1,500 km inland; interior deserts develop 2,000–3,000 km from onshore coasts
- **Rain shadow:** orographic deserts behind relief >2 km (can occur with 1 km relief at higher latitudes); peak rainfall at 1–1.5 km relief; areas >4 km generally dry
- **Altitude ≈ latitude:** 1 km elevation ≈ 8° latitude equivalent for climate effects

---

## Part VIc: Climate Zones on Exotic Worlds

### Hothouse Worlds (+10°C)
- Tropical bands extend to ~40° latitude
- Mediterranean zones eliminated
- Humid subtropical forests reach poles

### Glacial Worlds (−5°C)
- Tropical bands shrink moderately
- Ice caps expand
- Oceanic climates replace continental zones

### Long-Day Worlds (96 hr)
- Hadley cells push poleward dramatically
- Polar cells eliminated
- Subtropical highs move ~10° further poleward seasonally
- High-latitude deserts form

### Short-Day Worlds (12 hr)
- Multiple convection cells form
- Desert patches scattered rather than continuous belts

### High-Obliquity/Eccentricity
- High eccentricity (0.3): stronger tropical seasonal swings; weaker polar seasonal shifts
- High obliquity (90°): warmer poles than equator; eliminates subtropical anticyclones; extreme weather in continental interiors

### Actionable Rules
- ITCZ seasonal movement: +~10° latitude with longer days; constrained with shorter days
- Precipitation penetration: ~2,000 km inland from ITCZ under standard conditions
- Desert belt width: wider without seasonal ITCZ migration
- Ice caps: require sustained subfreezing; eliminated in hothouse; maintained in glacial states

---

## Part VIIa: Tectonic Landforms & Volcanism

### Mountain Range Taxonomy

| Type | Mechanism | Width | Height | Key features |
|---|---|---|---|---|
| **Andean** | Offshore subduction | Thin, near coast | 3–4 km | Volcanic front + forearc basin + backarc |
| **Laramide** | Flat-slab subduction | Broad plateau | 2–3 km typical | Deformation far inland; minimal volcanism |
| **Ural** | Simple collision | Single ridge + subridges | 1–2 km | Foreland basins; no volcanism |
| **Himalayan** | Complex high-speed collision | Broad plateau + bracketing ridges | 3–5+ km | Repeated microcontinental collisions |

### Foothills
| Type | Ridge spacing | Ridge elevation | Length |
|---|---|---|---|
| **Fold-and-thrust belt** | 5–50 km apart, 10–20 ridges | Up to 2,000 m (1,000 m above valleys) | Hundreds of km |
| **Basin-and-range** | Variable | Variable | Usually <100 km |

### Island Arc Evolution
| Age | Characteristics | Dimensions |
|---|---|---|
| Young (<50 Myr) | Individual rounded volcanic islands | 10–20 km across, 20–100 km spacing, 500 m–1 km above sea level |
| Intermediate (~100 Myr) | Large islands with broad plains, mixed terrain | Up to 1,000 km long, peaks 2–3 km |
| Mature (several 100 Myr) | Near-continental; Andean features emerge | Several >1,000 km long, volcanic ridgeline ~50 km wide, >3 km high |

### Rift Valleys
- Broad (not thin canyons); stepped cross-section
- Width: hundreds of km
- Water accumulates → lakes → eventually ocean flooding
- Volcanism concentrated in rift, especially near triple junctions
- Failed rifts: fill with sediment, remain as shallow river valleys, can reactivate

### Hotspot Island Chains
- Chain extends away from hotspot in direction opposite to plate motion
- Only youngest islands volcanically active
- Progressive erosion away from hotspot
- Typical: 50–150 km island diameter, ~100 km spacing, 1–4 km above sea level
- Chain length: most prominent ~600 km; seamounts/atolls extend 5,000+ km

### Volcano Types
| Type | Dimensions | Eruption style |
|---|---|---|
| **Shield** | 5–100+ km across, slopes 2–10° | Frequent effusive; low-viscosity lava |
| **Stratovolcano** | Steep, moderate footprint | Alternating effusive/explosive cycles |
| **Lava dome** | Few 100 m to several km high/wide | Viscous; pressure buildup → explosive breach |
| **Cinder cone** | Small | Short-lived explosive |
| **Fissure vent** | Few m wide, km long (Laki: 25 km) | Curtain of fire; may form cones |

---

## Part VIIb: Erosion & Deposition

### River Erosion
- V-shaped valleys through headward erosion
- Headward erosion allows river capture (breaching basin divides)
- Clast size transportable depends on water velocity: mountain rivers → cobbles; plains → fine silt
- Channels transition from steep/erosion-dominant at source to flat/deposition-dominant at destination

### Floodplain Development
- Largest clasts deposited on channel banks forming natural levees
- Yazoo streams flow alongside levees before breaching
- Nile floodplain: ~20 km across; Yellow River/Pantanal: hundreds of km

### Braided Rivers
- Form where slope suddenly decreases + high sediment + inconsistent water
- Brahmaputra subchannels: 100 m–3 km wide within larger channel 10–20 km wide, depths ~30 m

### Alluvial Fans
- Where gradient decreases sharply
- 100 m to 100 km wide, slopes 1–25°

### Canyon Formation
- Lowland plain uplifted by tectonics; river erodes down into rising plateau
- Arid climates slow tributary erosion, preserving canyon walls
- Grand Canyon: 1.8 km deep, 1–29 km wide, ~450 km long
- Himalayan canyons: exceed 600 km length, 6 km relief

### Glacial Erosion
- U-shaped valleys (vs fluvial V-shape)
- Transport unsorted mixed sediment (till)
- Isostatic rebound: ~2 cm/year in formerly glaciated regions (continuing today)
- Glacier weight depresses land by hundreds of meters

### Base Level Principle
Erosion essentially stops at base level (sea level or enclosed basin bottom). All terrain trends toward flattening unless tectonic uplift continues.

---

## Part VIIc: Constructing Global Terrain

### Process Overview
1. Assemble maps in equirectangular at ≥3,600×1,800 px
2. Section world into ~7 continent-sized pieces (boundaries in open ocean)
3. Reproject each to Hammer (oblique) projection centred on the continent
4. Create stress maps per 100-Myr period (compressive, extensive, transverse, volcanic)
5. Seed terrain with exponential elevation scale
6. Run erosion simulation (Wilbur for coarse; gospl for global-scale)
7. Reproject back to equirectangular; assemble global heightmap

### Elevation Scale (Exponential)
Formula: *k* × *x*² where *k* = 25 m base

| Step | Elevation |
|---|---|
| 1 | 25 m |
| 2 | 100 m |
| 3 | 225 m |
| 4 | 400 m |
| 8 | 1,600 m |
| 12 | 3,600 m |
| 18 | 8,100 m |

Accommodates half of Earth's land area under 400 m while providing lowland detail.

### Manual Terrain Seeding Rules
- At 2,500 m drawing height, expect final peaks ~1,500–2,000 m after erosion
- Fill most areas to ~900 m; create occasional higher plateaus
- Leave sheer coastal drops for cliff formation
- Steeper continental shelf drop-offs where tectonics is active
- Ridgelines: draw as tangled networks of shorter ridges with consistent orientation preference

### Erosion Simulation Tools
| Tool | Capability | Scale |
|---|---|---|
| **Wilbur** | River channel formation; erosion brush; Fill Basins filter | Coarse resolution; human-scale features |
| **gospl** | Fluvial erosion, sediment transport, deposition, soil creep; accounts for global precipitation, tectonics, sea level | Globe-scale; research-grade; insensitive to map resolution |

### Post-Processing
- Review eroded map for geological realism
- Compare river networks to climate/precipitation data
- Verify mountain ridgeline orientations match tectonic history
- Add glacial features, endorheic basin lakes
- Validate median elevations by continent

---

## Part VIII: Cartography

### Projection Recommendations
| Purpose | Projection | Notes |
|---|---|---|
| Input/storage | Equirectangular | 2:1; direct lat/lon mapping; universal input format |
| Area comparison | Cylindrical Equal-Area (Lambert, Gall-Peters, Hobo-Dyer) | Preserves area; distorts shape |
| Navigation | Mercator | Straight rhumb lines; extreme polar distortion |
| Per-continent work | Hammer (oblique) | Minimal distortion near centre; equal-area |
| General reference | Compromise projections | Balanced distortion |

### Technical Notes
- 16-bit greyscale for heightmaps (65,536 elevation levels vs 256 in 8-bit)
- PNG format only — JPEG compression adds noise that ruins coastline tracing
- Nearest-neighbour resampling for hard boundaries; bilinear for heightmaps
- Antialiasing must be disabled for coastline work

### Recommended Software
| Tool | Purpose |
|---|---|
| G.Projector (NASA) | Projection conversion; max 20,000 px; 8-bit only |
| projectionpasta | Projection conversion; preserves 16-bit colour depth |
| MapDesigner | Any-aspect projection; obscure projection support |
| paint.net / GIMP | Raster editing |
| Inkscape | Vector editing |
| GPlates | Globe-based tectonic drawing |

---

## Beyond Köppen-Geiger: The Pasta Bioclimate Classification System

### Why Move Beyond Köppen
1. No temperature distinctions above 22°C (fails for hot worlds >30°C)
2. Assumes single seasonal cycle per year
3. Temperature-based evapotranspiration proxy unreliable at extremes
4. Biome boundary mismatches with actual vegetation
5. Cannot handle exotic year lengths or multi-seasonal planets

### Alternative Systems Evaluated

| System | Parameters | Zones | Best for |
|---|---|---|---|
| **Köppen-Trewartha** | Months >10°C, seasonal precip | ~15 | Growing season emphasis |
| **Holdridge** | Biotemperature (capped 0–30°C), PETR | ~31 | Annual-average-only data |
| **Thornthwaite** | PET, monthly surplus/deficit | ~3,000+ | Water balance detail |
| **Whittaker** | Annual avg temp, annual precip | ~10 | Simplicity; chart-based |
| **IPCC/World Climate Domains** | Annual avg temp, PET vs precip | 12–18 | Non-specialist use |
| **Prentice BIOME1** | Coldest month temp, GDD, AET/PET | 17 | Exoplanet work (author's recommendation pre-Pasta) |

### The Pasta/Hersfeldt System
**95 land zones + 9 ocean zones**, hierarchically organised around direct ecological thresholds rather than proxies.

#### Primary Classification Parameters
1. **MinT** (minimum temperature): >10°C mild / −10–10°C cool / −40–−10°C cold / <−40°C frigid
2. **MaxT** (maximum temperature — new to this system): 50°C / 70°C / 100°C thresholds
3. **GDD** (Growing Degree Days): above 0°C, 10°C, or growth compensation threshold
4. **Growth Interruption**: winter-driven, summer-driven, or light-driven
5. **Aridity Factor** (AET/PET): growing-season specific
6. **Growth Supply Factor**: precipitation during growing season vs total annual evaporation → identifies Mediterranean climates
7. **Evaporation Ratio**: total ET ÷ total precipitation → identifies pluvial zones
8. **Ice Cover**: permanent vs seasonal sea ice

#### Top-Level Groups
| Group | Definition | Example zones |
|---|---|---|
| **T (Tropical)** | Year-round clement temperatures | TUr (rainforest), TUf (forest), TUs (moist savanna), TUA (dry savanna) |
| **C (Cold)** | Winter frost periods | CT (subtropical), CD (temperate), CE (boreal), CF (tundra), CI (ice sheet) |
| **H (Hot)** | Periods of intense heat (>50°C) | HT (supertropical), HD (swelter), HF (parch) |
| **E (Extraseasonal)** | Both frost AND intense heat | ET (extratropical), ED (extracontinental), EF (pulse) |
| **A (Arid)** | Low aridity factors | Ad (semidesert), Ah (hyperarid desert) |
| **O (Ocean)** | Marine systems | Oc (temperate), Ot (tropical), Oh (hot) |

#### Key Innovation
"Rather than picking arbitrary temperature thresholds," the system grounds definitions in "ecological reactions to fundamental environmental barriers" — frost damage limits, growth compensation temperatures, heat tolerance thresholds. This makes it extensible to non-Earth biochemistries by adjusting the tolerance parameters.

#### Implementation
Available as **koppenpasta 2.0** script: handles multiple data formats, interpolation with topographic adjustment, auto-generated map keys, climate/precipitation charts. [GitHub](https://github.com/hersfeldtn/koppenpasta/releases)

---

## Custom Tools Created by the Author

| Tool | Purpose | Link |
|---|---|---|
| **projectionpasta** | Map projection conversion preserving 16-bit colour depth | [GitHub](https://github.com/hersfeldtn/projectionpasta) |
| **koppenpasta** | Köppen and Pasta bioclimate classification from climate data | [GitHub](https://github.com/hersfeldtn/koppenpasta/releases) |
| **Starpasta** | Stellar evolution simulation | [GitHub](https://github.com/hersfeldtn/Starpasta) |
| **Worldbuilding Spreadsheet** | Star system, orbit, habitable zone calculations | [Google Sheets](https://docs.google.com/spreadsheets/d/1j6V7l9aHhqCR76e31lqfQ4EhKP2dvferRnMfWhB3ltw/edit) |

### Other Recommended External Tools
- **ExoPlaSim** — scientific-grade climate model for diverse planetary conditions ([GitHub](https://github.com/alphaparrot/ExoPlaSim))
- **GPlates** — interactive globe tool for plate tectonics ([gplates.org](https://www.gplates.org/))
- **Wilbur** — terrain erosion simulator
- **gospl** — global-scale landscape evolution modelling (research software)
- **VPLanet** — planetary evolution modelling ([GitHub](https://github.com/VirtualPlanetaryLaboratory/vplanet))

---

## Relevance to Cëaroi Physical Model

### What this source adds beyond existing references

1. **Quantitative day-length → cell-boundary table.** Directly usable as a validation check for L5 wind patterns. Cëaroi's rotation period determines which table row to use.

2. **Obliquity → temperature sensitivity (0.22°C/degree).** Quick-check formula for L5 energy balance validation.

3. **Day-length → global temperature shift table.** Cross-check for L4 ocean temperature and L5 atmospheric results.

4. **Mountain range taxonomy with quantitative dimensions.** Andean/Laramide/Ural/Himalayan widths and heights directly applicable to L3 topography validation.

5. **Island arc evolution timeline with dimensions.** Young/intermediate/mature arc sizes and spacing; useful for validating any island-arc features in Cëaroi's tectonics.

6. **Terrain construction methodology (stress maps + exponential elevation scale + erosion simulation).** The exponential scale (k×x²) and "draw at 2,500 m, expect 1,500–2,000 m after erosion" rule are practical terrain-seeding heuristics.

7. **The Pasta bioclimate system.** A potential replacement or complement for standard Köppen in L7, especially given Cëaroi's non-Earth material properties and potential climate differences. The system's explicit tolerance-threshold basis makes it adaptable to illiriac-modified biologies.

8. **gospl as an alternative to our current L8 hydrology approach.** Research-grade global erosion/sediment/river tool that handles globe-scale properly.

9. **Lapse rate: 4.46°C/km.** Specific value for mountain temperature correction, usable as a check against L5/L6 values.

10. **Precipitation penetration rule: ~2,000 km inland from ITCZ** under standard conditions. Quick validation for L6 rainfall patterns.

### What Cëaroi already covers differently
- Cëaroi uses a full 1.5-layer reduced-gravity ocean model (L4) rather than surface-current heuristics.
- Cëaroi's L5 uses a Held-Hou Hadley cell derivation from first principles, which is more rigorous than the table lookup but should agree with it.
- Cëaroi's energy balance model (L4/L5) is quantitative rather than the qualitative forcing descriptions here.
- Cëaroi's L7 already uses standard Köppen; the Pasta system is a potential upgrade path for future iterations.

### Bottom line
Worldbuilding Pasta is the **most quantitatively rigorous worldbuilding reference** in the project's collection. Its primary value is as a **validation and cross-check source** for the Cëaroi physical model pipeline — the dimensional tables for landforms, the climate forcing quantitative relationships, and the Pasta bioclimate system as a potential L7 upgrade. The terrain construction methodology (stress maps → exponential elevation → erosion simulation with gospl) is also a potential process improvement for future L3 re-extractions.
