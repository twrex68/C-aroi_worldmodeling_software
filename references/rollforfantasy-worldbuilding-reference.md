# Roll for Fantasy — Worldbuilding & Map Creation Reference Notes

**Source:** [rollforfantasy.com](https://rollforfantasy.com/)
**Guides covered:** Map Creation (3 parts), World Building (3 parts), Species Creation, City Creation
**Synthesised:** 2026-09-16

---

## Overview & Approach

Roll for Fantasy offers an accessible, TTRPG-oriented worldbuilding method aimed at GMs and writers. The approach is **top-down and causally layered**: tectonics → geography → climate → biomes → nature → civilization, each step constrained by the one before it. The site's physical-geography content is lighter on numerical rigour than Artifexian or Madeline James but compensates with clear, actionable heuristics and a strong emphasis on artistic coherence. The guides are designed around an Inkarnate-style visual-mapping workflow.

**Core philosophy:** "Internal logic over strict realism." Every rule is a guideline; break it, but break it consistently and with in-world justification.

---

## Part 1: Map Types & Tectonic Plates

### Map Projection
- Recommends **equal-area projections** (Hobo-Dyer 2:1 preferred) over conformal ones. Rationale: preserves proportional area relationships so geography reads correctly at a glance.
- Alternatives listed: Gall-Peters (1.57:1), Lambert (π:1), Tobler (1:1).
- Key point: all projections distort *something*; equal-area distorts shape, conformal distorts area.

### Pre-Map Planetary Decisions
Before drawing anything, establish:
- Tectonic plate activity level
- Rotational speed and direction (determines prevailing wind deflection)
- Ocean-to-land coverage ratio
- Planetary mass (affects gravity, tides, maximum mountain height)

### Plate Taxonomy
| Category | Area | Earth count | Notes |
|---|---|---|---|
| Major plates | >20 M km² | 8 | Need at least 1 |
| Minor plates | 1–20 M km² | ~15 | Add for complexity |
| Microplates | <1 M km² | many | Island chains, detail features |

**Critical constraint:** Never let 4 plates converge at a single point. Boundaries must form lines or T-junctions only.

**Wraparound rule:** East-west plate boundary lines must reconnect on the opposite map edge. Vertical lines terminate at poles.

### Plate Boundary Types → Geography

**Divergent (plates separate):**
| Boundary | Result |
|---|---|
| Ocean–ocean | Mid-ocean ridges, new oceanic crust |
| Continent–continent | Rift valley → eventually floods to become ocean–ocean |
| Continent–ocean | Unstable; collapses into ocean–ocean over time |

**Convergent (plates collide):**
| Boundary | Result |
|---|---|
| Ocean–ocean | Denser plate subducts → volcanic island arcs + deep trenches |
| Continent–continent | Mountain ranges (slow, millions of years) |
| Continent–ocean | Oceanic plate subducts → volcanic arcs on continental edge (Andes model) |

**Transform (plates slide laterally):**
| Boundary | Result |
|---|---|
| Ocean–ocean | May produce island chains via repeated volcanism |
| Continent–continent | Wrinkled/hilly terrain, unusual rock formations after erosion (San Andreas model) |
| Continent–ocean | Hybrid of above, partially submerged |

### Step-by-Step Map Build Process
1. Draw 6–8 major plates
2. Add 10–20 minor plates for border complexity
3. Assign movement vectors (direction + rotation) to each plate
4. Designate each boundary as divergent/convergent/transform
5. Sketch land vs. ocean from boundary types
6. Add hotspot volcanoes (island chains like Hawai'i: stationary magma plume + moving plate)
7. Create preliminary height map (mountains along convergent boundaries)
8. Refine: verify no 4-plate convergences, check boundary continuity, adjust for variety

**Design note:** Avoid planning specific features until climate is established — tectonics drives initial geography, not aesthetics.

---

## Part 2: Climates

### Three-Cell Atmospheric Circulation
Standard Hadley–Ferrel–Polar model:

| Cell | Latitude band | Surface wind direction | Pressure |
|---|---|---|---|
| Hadley | 0°–30° | Toward equator, deflected west (trade winds) | Low at equator, high at 30° |
| Ferrel | 30°–60° | Toward poles, deflected east (westerlies) | Transitional |
| Polar | 60°–90° | Toward equator, deflected west (polar easterlies) | High at poles, low at 60° |

**Rotation rule:** Mirror all wind directions if the planet rotates opposite to Earth's west-to-east.

### Ocean Current Construction Method
A practical 5-step heuristic for drawing current loops:
1. At 5°, 35°, and 65° latitude, draw arrows in the prevailing wind direction until they hit a continent.
2. At the equator, where wind-driven arrows meet land, draw warm (red) return currents poleward until they hit the 35° lines or another landmass.
3. Follow the 35° wind lines to continents, then draw cold (blue) return currents back toward the equator.
4. Repeat at 65° without closing polar loops (too complex for this simplified system).
5. Ensure all loops close, with alternating circulation direction ("like mechanical gears").

**Warm current rule:** Warm currents carry warmer, moister air → rain on the coast they hit.
**Cold current rule:** Where cold currents hit a continent → desert.

### Rain Shadow Effect
"Prevailing winds blowing against a mountain cause rain on the windward side, and a lack of rain on the leeward side."
- Rain side: oceanic or cold semi-arid (depending on latitude/elevation)
- Leeward side: hot/cold desert or semi-arid
- High elevations: tundra or ice cap possible regardless of latitude

### Climate Zone Placement by Latitude Band

#### Tropical (0°–30°)
| Climate | Latitude | Key rule |
|---|---|---|
| Tropical rainforest | Within 15° of equator | Needs abundant rainfall from warm currents meeting land |
| Tropical savanna | 0°–30° | Pronounced dry season; fills remainder of low-latitude continental area |
| Monsoon | Border of savanna/rainforest | Large landmass meets ocean; differential heating; can extend along mountain ranges |
| Hot desert | ~30° | Subtropical ridge zone; intensified in rain shadows; "can stretch incredibly far" |
| Hot semi-arid | Borders of hot deserts | Milder on small islands |

#### Temperate (30°–60°)
| Climate | Latitude | Key rule |
|---|---|---|
| Humid continental | Default temperate fill | Large seasonal extremes; avoid rain shadow sides |
| Mediterranean | 30°–35°, west coasts only | Warm currents for winter rain; hot dry summers |
| Oceanic | 35°+, coastal with warm currents | Cool summers (~22°C); mild winters (>0°C); no dry season; poleward of Mediterranean |
| Humid subtropical | 25°–35°, east coasts | Hot humid summers; extends inland with geographic buffering |
| Cold desert | 30°–60°+ | Rain shadow zones |
| Cold semi-arid | 35°–60°+ | Transition zones around cold deserts |

#### Polar (60°–90°)
| Climate | Latitude | Key rule |
|---|---|---|
| Ice cap | 65°–90° | Monthly mean never >0°C; permanent ice |
| Tundra | 60°–80° | Seasonal melt; sparse vegetation possible |
| Subarctic | 50°–70° | Large landmasses only; extreme seasonal swings; more common in land-heavy hemisphere |

### Mountain Climate Modifiers
- **Rain-facing equatorial mountains:** oceanic at base, cold desert or tundra at summit
- **Leeward equatorial mountains:** hot desert at base, tundra at summit
- **Temperate mountains:** oceanic or cold semi-arid on rain side; cold desert/semi-arid on lee; tundra at height
- **Polar mountains:** tundra at lower elevations, ice cap above

### Tropical Cyclone Placement
- Form over large warm water bodies in tropical latitudes
- Impact the west coasts of continents facing the trade-wind direction
- Heavy rain extends far inland from impact zones

---

## Part 3: Nature (Biomes, Rivers, Lakes, Oceans)

### Biome Placement Rules

| Biome | Placement rule |
|---|---|
| Tundra | High mountains (3,500–4,000 m at equator; subtract 130 m per degree poleward to 50°, then 75 m per degree) or near poles |
| Boreal forest | Near poles, equatorward of tundra |
| Montane grasslands | High altitudes in tropical/subtropical/temperate zones |
| Desert | Extreme low-moisture zones; typically 10–20° from equator |
| Tropical moist broadleaf | Around equator with high rainfall |
| Tropical dry broadleaf | 10°–20° north/south; distinct dry season |
| (Sub)tropical grasslands | Within (sub)tropical zones; fauna follow seasonal rains |
| Temperate forests | Temperate climate zones |
| Mangroves | Tropical/subtropical coasts with sediment deposits |
| Coral reefs | Within 30° of equator; warm water (~27°C); away from cold upwelling and large river mouths |

**Tundra elevation threshold** (useful heuristic): starts at ~3,750 m at equator and drops with latitude — 130 m/degree to 50°, then 75 m/degree beyond. This gives a quick treeline estimate for mountain climate assignment.

**Biome transitions** are biodiversity hotspots — ecotones between biomes support disproportionate species diversity.

### River Rules
1. Rivers flow from high to low, start in mountains, take the steepest route.
2. Begin with major rivers from highest peaks in rainfall-rich regions.
3. Add secondary rivers in non-desert zones with sufficient elevation and precipitation.
4. Don't draw rivers at their source — sources are tiny streams converging into a big one.
5. Tributaries join to form larger rivers downstream.
6. More rain = more rivers and/or bigger rivers.
7. Flat terrain = longer, more meandering rivers.
8. Deserts can have rivers only if fed by external high-rainfall sources (Nile model).

**River deltas:** form at river mouths in calm water where flow slows and sediment deposits. Require slow-flowing water; rare where wave action is strong. Agriculturally critical — "incredibly fertile and thus incredibly valuable."

### Lake Taxonomy

**Endorheic (no outflow):**
- Far inland, blocked by mountains on ≥1 side
- Surrounded by higher-elevation land
- Any climate, common in deserts
- May dry seasonally; self-sustaining via evaporation–precipitation cycle

**Exorheic (with outflow):**
- Volcanic/crater lakes (in calderas or impact craters)
- Glacial lakes (irregular post-glacial erosion surfaces — Canada/Finland model)
- Subglacial lakes (beneath glaciers, pressure-induced melting)
- Rift lakes (tectonic plate separation)

### Oceanic Features
| Feature | Description | Visual cue |
|---|---|---|
| Continental shelf | Light-coloured outline around continents; variable width | Lighter ocean |
| Abyssal plains | 3,000–6,000 m deep; between continental edges and mid-ocean ridges | Darker ocean |
| Mid-ocean ridges | Underwater mountain systems at divergent boundaries | Lighter stripe in deep ocean |
| Ocean trenches | Deepest points; where one plate dives under another; parallel to volcanic chains | Dark line along collision zones |

**Coral reef types:** fringing (wedge at shore), barrier (separated by lagoon), platform (on shallow seabed), atoll (ring), cays (sandy islands on reef). Placement: 30°N–30°S, warm water, low-nutrient, away from cold upwelling and large river mouths, <50 m depth typically.

### Other Natural Features
- **Waterfalls:** anywhere with steep cliffs + sufficient water
- **Swamps/wetlands:** freshwater alongside rivers (seasonal flooding); saltwater along (sub)tropical coasts; water-saturated, slow-moving
- **Oases:** lowest parts of deserts; underground water collects from a huge area; too small for world-scale maps usually
- **Glaciers:** map as snow; minor detail unless story-critical

---

## World Building Series: Geography → Civilisation

### Part 1: Planning & Framework
- **Top-down macro-to-micro:** continental shape → climate zones → major natural features → topography → weather → ecosystems
- Scale doesn't change methodology, only iteration depth.
- **Quadrant analysis:** divide continent into directional zones, give each distinct climate, geology, and ecosystem character based on geographic position.
- **Causal chains:** northern storms → northeastern mountains → rain shadow → southeastern aridity. Geography must drive downstream features, not be assigned randomly.
- **Anti-monotony rule:** avoid "the same types of forests, mountains and fields across the globe" — achieve differentiation through systematic variation.

### Part 2: Breathing Life into the World
- Intelligent species "mold [the landscape] to their needs" — advanced civilisations transcend geographic constraints via technology.
- Settlements cluster around: resource availability, strategic defensibility, water access, trade accessibility.
- Infrastructure requirements: agricultural zones, extraction sites (mines), energy, transportation networks, political boundaries.
- Environmental realism: don't place cold-blooded animals in frozen tundra without justification — but volcanic microhabitats and hot springs can create valid exceptions.
- Historical layering: ruins, destroyed watchtowers, battlefield scars provide narrative depth passively.

### Part 3: Final Touches
- **Inter-species/cultural relations** shape the landscape: trade routes and shared cities (friendly), walls and outposts (hostile).
- **Seasonal integration:** determine number and intensity of seasons per region; architecture and culture must reflect this.
- **Natural disaster alignment:** construction style and economic investment must reflect local hazard profile.
- **Temporal dynamism:** migration seasons, hibernation periods, and weather changes make the world feel non-static.
- **Fantasy physics:** floating islands, world-trees, impossibly close moons — all permitted, but with internal consistency.
- **Wildlife depth:** seasonal migrations, hibernation, age-dependent changes, mutations as plot hooks.

### City/Settlement Placement (from City Creation Guide)
- **Water access** drives infrastructure: rivers through towns → bridges, harbours.
- **Terrain shapes layout:** hills and mountains → vertical urban organisation.
- **Climate dictates architecture:** cold → thick walls; rainy → drainage systems.
- **Trade route growth:** towns built alongside trade routes grow along the route axis, not radially.
- **Resource proximity:** settlements locate near resources; growth direction depends on whether extraction creates space (logging) or doesn't (mining).

---

## Relevance to Cëaroi Physical Model

### What this source adds beyond Artifexian/Madeline James

1. **Practical ocean-current construction heuristic** — the 5-step "draw arrows at 5°/35°/65° latitude" method is a fast sanity-check for whether current loops close and where warm/cold coasts should be. Not physically rigorous but good for visual-pass validation.

2. **Tundra elevation threshold formula** — 3,500–4,000 m at equator, −130 m/degree to 50°, −75 m/degree beyond. A quick treeline heuristic usable as a check against the full L7 Köppen classification.

3. **Coral reef placement constraints** — within 30° of equator, warm water (~27°C), away from cold upwelling zones and large river mouths, <50 m depth. Directly relevant to L4 ocean and L9+ biome layers.

4. **Delta formation requirements** — slow-flowing water + sediment transport + low wave action. Useful filter for L8 hydrology delta placement.

5. **Endorheic vs. exorheic lake taxonomy** — clear criteria for which lakes drain and which don't, useful for L8 lake classification.

6. **Settlement placement logic** — water access, trade routes, resource proximity, terrain defensibility. Relevant to the Setting & Culture prompt (L10+), not the physical model, but documented here for cross-track use.

### What Cëaroi already exceeds

- The plate tectonics treatment is introductory; Cëaroi's L2 is far more detailed.
- The climate methodology uses latitude-band heuristics rather than energy-balance models; Cëaroi's L5–L7 are quantitative.
- No ocean modelling beyond surface currents; Cëaroi has a 1.5-layer reduced-gravity L4.
- No numerical constants or derivation depth — everything is qualitative rules of thumb.

### Bottom line

Roll for Fantasy is a **visual-pass and sanity-check resource**, not a quantitative methodology source. Its value to Cëaroi is as a quick-reference checklist: "does the map look right at a glance according to these heuristics?" — especially the ocean current loop-closure check, the treeline elevation formula, the coral/delta/lake placement rules, and the settlement-geography logic for the culture track.

---

## Guide Author's Bibliography (Recommended Further Reading)

The guide author (a geology major) compiled these sources as the academic and reference foundation behind the guides. Organised by topic.

### Landmasses & Plate Tectonics
- [The Himalayas: Two continents collide](https://pubs.usgs.gov/gip/dynamic/himalaya.html) — USGS
- [Hot Spot Volcanism](https://www.nationalgeographic.org/article/hot-spot-volcanism/) — National Geographic
- [What Forms When Two Continental Plates Collide?](https://sciencing.com/forms-two-continental-plates-collide-8458839.html) — Laurie Brenner, Sciencing
- [Landforms Caused by Plate Tectonics](https://sciencing.com/landforms-caused-plate-tectonics-8039880.html) — Hayley Ames, Sciencing (2018)

### Glaciers & Physiographic Regions
- [Greenland ice sheet thickness map](https://en.wikipedia.org/wiki/Geography_of_Greenland#/media/File:Greenland_ice_sheet_AMSL_thickness_map-en.png) — Wikipedia
- [Asia: Physical Geography](https://www.nationalgeographic.org/encyclopedia/asia/) — National Geographic
- [Australia: Physical Divisions, Climate and Natural Regions](https://www.yourarticlelibrary.com/geography/australia-physical-divisions-climate-and-natural-regions/12729) — Negi Mohita
- [Could the Formation of the Black Sea be Responsible for Near-Eastern Flood Myths?](https://www.theposthole.org/read/article/484) — Jack Wilkin
- [Ice Age Lake](https://www.pbs.org/wgbh/nova/megaflood/lake.html) — David Alt, PBS/NOVA
- [Encyclopedia of the Great Plains](http://plainshumanities.unl.edu/encyclopedia/doc/egp.pe.029) — William J. Wayne
- [Where are glaciers located?](https://nsidc.org/cryosphere/glaciers/questions/located.html) — NSIDC
- [Laurentide Ice Sheet](https://www.britannica.com/place/Laurentide-Ice-Sheet) — Britannica (Amy Tikkanen)
- [Physiographic Regions](https://www.thecanadianencyclopedia.ca/en/article/physiographic-regions) — Acton, Ryder, French, Slaymaker, Brookes (Canadian Encyclopedia)
- [Geographic Regions of North America](https://www.lcps.org/cms/lib4/VA01000195/Centricity/Domain/4430/Geography%20-Regions%20w-embedded%20vocab%20and%20brochure%20proj%20for%20Website.pdf) — LCPS
- [Glaciers and Glacier Landforms](https://www.nps.gov/subjects/geology/glacial-landforms.htm) — NPS

### Elevation
- [USGS EROS Archive — GMTED2010](https://www.usgs.gov/centers/eros/science/usgs-eros-archive-digital-elevation-global-multi-resolution-terrain-elevation?qt-science_center_objects=0#qt-science_center_objects) — USGS

### Currents & Pressure
- [Intertropical Convergence Zone (ITCZ)](https://siddhartha01writes.medium.com/intertropical-convergence-zone-itcz-7de592bbd7ef) — SiDdhartha
- [Global Wind Patterns](https://sites.google.com/site/gitakrishnareach/home/global-wind-patterns)
- [Coriolis Effect](https://www.nationalgeographic.org/encyclopedia/coriolis-effect/) — National Geographic
- [How To Weather The Storm Of Prevailing Winds and Oceanic Currents](https://worldbuildingschool.com/how-to-weather-the-storm-of-prevailing-winds-and-oceanic-currents/) — Vancano, Worldbuilding School
- [Polar Vortex](https://www.britannica.com/science/polar-vortex) — Britannica
- [Upwelling](https://www.nationalgeographic.org/encyclopedia/upwelling/) — National Geographic
- [Oscillation and Dipoles](https://salinity.oceansciences.org/highlights06.htm) — NASA
- [Worldbuilding 101 – How to Map Your Fictional World – Climate](https://michaeltedin.com/worldbuilding-101-how-to-map-your-fictional-world-climate/) — Michael Tedin
- [Semi Permanent Highs and Lows](http://agron-www.agron.iastate.edu/courses/Agron541/classes/541/lesson08b/8b.1.html) — Iowa State University, Dept. of Agronomy

### Precipitation & Temperature
- [How to Design your Climate](https://imgur.com/gallery/zTR3A/) — Alratar (Imgur visual guide)
- [Creating a realistic world map — currents, precipitation, and climate](https://worldbuilding.stackexchange.com/questions/1353/creating-a-realistic-world-map-currents-precipitation-and-climate) — Vincent (Worldbuilding SE)
- [How do I figure out my planet's biomes and weather?](https://worldbuilding.stackexchange.com/questions/102798/how-do-i-figure-out-my-planets-biomes-and-weather) — Worldbuilding SE
- [Climates applying Geoff's Climate Cookbook](https://www.cartographersguild.com/showthread.php?t=27118) — Pixie, Cartographer's Guild
- [Geoff Eddy's Climate Cookbook](https://astrographer.wordpress.com/bookshelf/geoff-eddys-climate-cookbook/) — Astrographer
- [Fighting a Losing Battle — Precipitation vs Evaporation](https://www.bouldercast.com/fighting-a-losing-battle-precipitation-vs-evaporation/) — Ben Castellani, BoulderCast
- [Evapotranspiration — Potential evapotranspiration](https://en.wikipedia.org/wiki/Evapotranspiration#Potential_evapotranspiration) — Wikipedia
- [Patterns of Aridity](https://wad.jrc.ec.europa.eu/patternsaridity) — European Commission JRC

### Climate (Köppen)
- [Köppen Climate Classification](https://en.wikipedia.org/wiki/K%C3%B6ppen_climate_classification) — Wikipedia
- [Climates applying Geoff's Climate Cookbook](https://www.cartographersguild.com/showthread.php?t=27118) — Pixie, Cartographer's Guild (also listed above)
- [Geoff Eddy's Climate Cookbook](https://astrographer.wordpress.com/bookshelf/geoff-eddys-climate-cookbook/) — Astrographer (also listed above)

### Weather
- [Extreme Winds](https://www.amnh.org/learn-teach/curriculum-collections/antarctica/extreme-winds) — AMNH
- [Types of Wind](https://byjus.com/physics/types-of-wind/) — BYJU'S
- [Secondary and Tertiary Winds](https://gkchronicle.com/world-geography/Secondary-and-tertiary-winds.php) — GK Chronicle
- [Sand and Dust Storms](https://public.wmo.int/en/our-mandate/focus-areas/environment/sand-and-dust-storms) — WMO
- [Northern Lights](https://www.discover-the-world.com/northern-lights/) — Discover the World
- [How Hurricanes Form](https://oceanservice.noaa.gov/facts/how-hurricanes-form.html) — NOAA
- [Where Tornadoes Happen](https://scied.ucar.edu/learning-zone/storms/tornadoes/where-tornadoes-happen) — UCAR
- [Thunderstorms](https://scied.ucar.edu/learning-zone/storms/thunderstorms) — UCAR
- [Where are Thunderstorms Most Common?](https://geography.name/where-are-thunderstorms-most-common/)
- [El Niño–Southern Oscillation](https://www.weather.gov/mhx/ensowhat) — NWS

### Rivers & Hydrology
- [What's a River Basin? What's a Watershed?](https://www.milwaukeeriverkeeper.org/whats-a-river-basin-whats-a-watershed/) — Milwaukee Riverkeeper
- [Inland Water Ecosystems](https://www.britannica.com/science/inland-water-ecosystem#ref588602) — Britannica
- [Endorheic Basins](https://www.mdpi.com/2073-4441/9/10/798) — MDPI Water
- [Largest Endorheic Lake — Caspian Sea](https://www.geographyrealm.com/the-largest-endorheic-lake-in-the-world/) — Geography Realm
- [Fluvial Landforms](https://www.nps.gov/subjects/geology/fluvial-landforms.html) — NPS
- [Watersheds and Drainage Basins](https://www.usgs.gov/special-topics/water-science-school/science/watersheds-and-drainage-basins) — USGS
- [The Pantanal](https://www.britannica.com/place/Pantanal) — Britannica
