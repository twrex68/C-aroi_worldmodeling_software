# Cëaroi — source list for scientific assumptions

**Integrator-maintained. Standing reference (R48).** Consult before asserting
a scaling law, a physical constant, or an Earth baseline. Master prompt §3c
points here.

Two kinds of entry: **in-repo** (already ingested — check these FIRST under
§3a, they cost nothing) and **external** (fetch when the in-repo material
does not cover the question).

---

## A. In-repo reference material — check first

| file | covers | note |
|---|---|---|
| `references/worldbuildingpasta-reference.md` | boundary types, subduction initiation, supercontinent cycles, island-arc stages, mountain taxonomy, climate zone construction | the fullest hard-science worldbuilding treatment; cited by `guidelines/L2` |
| `references/rollforfantasy-worldbuilding-reference.md` | map-craft: coastline shape, scale, river and mountain drawing conventions | craft-level, not physics |
| `reference/external/artifexian-worldbuilding-reference.md` | bulk properties first (mass, radius, density, gravity, rotation, tilt) before any map; orbital/astronomical framing | the "constants before cartography" discipline this project follows |
| `reference/external/madelinejames-worldbuilding-guide.md` | full 19-article extract (Sept 2026): landmasses and plates, ocean currents, winds, climate zones, biomes, then culture | **the site blocks bots — but it was already extracted into the repo, so no bypass was needed or attempted** |
| `reference/CEAROI_PLANETARY_REFERENCE.md` | the planetary block, its revisions, and which figures are retired | the constants source of record |
| `guidelines/L0…L9_*.md` | per-layer method, validation checks, pitfalls, habitability read-outs | the project's own method docs |
| `modeling/cearoi_model/VERSION_LOG.md` | every model version, what changed, what broke, what it cost | a defect register; read before re-running anything |

---

## B. External — physical science

### B1. Planetary structure and mass–radius (super-Earth regime)

| source | use |
|---|---|
| **Zeng, Sasselov & Jacobsen (2016), "Mass–Radius Relation for Rocky Planets based on PREM"**, ApJ 819:127 — [arXiv:1512.08827](https://arxiv.org/abs/1512.08827) · [IOP](https://iopscience.iop.org/article/10.3847/0004-637X/819/2/127) | **The** rocky mass–radius law: `R/R⊕ = (1.07 − 0.21·CMF)·(M/M⊕)^(1/3.7)`, valid 1–8 M⊕, CMF 0–0.4. Use for any "is this planet's radius consistent with its mass?" check |
| Müller et al. (2024), "The mass-radius relation of exoplanets revisited" — [A&A](https://www.aanda.org/articles/aa/pdf/2024/06/aa48690-23.pdf) | updated empirical relations, the rocky/volatile transition |
| Luque & Pallé / Rogers, super-Earth → sub-Neptune constraints — [arXiv:2406.04311](https://arxiv.org/pdf/2406.04311) | where the radius valley sits; when a radius implies volatiles |
| Seager et al., MIT super-Earth structure — [thesis/review](https://dspace.mit.edu/bitstream/handle/1721.1/77254/827335130-MIT.pdf;sequence=2) | interior models across compositions |

### B2. Atmospheric circulation on other rotation rates and radii

| source | use |
|---|---|
| **Held & Hou (1980)** axisymmetric Hadley theory — summarized in Showman, Cho & Menou, "Atmospheric Circulation of Exoplanets", [arXiv:0911.3170](https://arxiv.org/pdf/0911.3170) | the cell-width scaling. Width ∝ Ω⁻¹ at fixed radius; the angular-momentum-conserving wind depends on **both Ω and a** |
| Kaspi & Showman (2015), "Atmospheric dynamics of terrestrial exoplanets over a wide range of orbital and atmospheric parameters" — [arXiv:1407.6349](https://arxiv.org/pdf/1407.6349) · [IOP](https://iopscience.iop.org/article/10.1088/0004-637X/804/1/60) | **cell width AND strength vs rotation, radius, gravity, obliquity** — the one to cite for gravity effects on circulation strength |
| Guendelman & Kaspi (2019), "Limits on the Extent of the Solsticial Hadley Cell: The Role of Planetary Rotation" — [JAS](https://journals.ametsoc.org/view/journals/atsc/76/7/jas-d-18-0341.1.xml) · [GRL 2018](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2018GL080752) | seasonal/solsticial cell extent and large-obliquity limits — the seasonal envelope, not just the annual mean |
| Wang, Read et al. (2018), circulation regimes in simplified GCMs — [QJRMS](https://rmets.onlinelibrary.wiley.com/doi/full/10.1002/qj.3350) | which circulation regime a given rotation rate lands in |

### B3. Ocean circulation

| source | use |
|---|---|
| Stommel (1948) / Munk (1950) / **Godfrey (1989) island rule** — standard texts | the barotropic western-intensification and island-constant machinery this project's L4 uses |
| **Roles of shelf slope and wind on upwelling** — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S1463500313001121) | narrow/steep shelf ⇒ **more intense but narrower** upwelling; gradual shelf ⇒ weaker, more dispersed |
| Long-term coastal upwelling over a shelf–slope — [JPO 1984](https://journals.ametsoc.org/view/journals/phoc/14/6/1520-0485_1984_014_1095_ltcuoa_2_0_co_2.xml) | shelf-slope control of upwelling structure |
| Howatt & Allen (2013), canyon upwelling — [JGR Oceans](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1002/jgrc.20401) | submarine-canyon enhancement of upwelling |

### B4. Earth baselines (for "how does this compare to Earth?")

| source | use |
|---|---|
| **NOAA — "How deep is the ocean?"** — [oceanservice](https://oceanservice.noaa.gov/facts/oceandepth.html) · [Ocean Exploration](https://oceanexplorer.noaa.gov/ocean-fact/ocean-depth/) | **Earth mean ocean depth 3,682 m** (NOAA/WHOI 2010 satellite estimate). The number to compare Cëaroi's 3,834 m against |
| NOAA — ocean floor features — [noaa.gov/education](https://www.noaa.gov/education/resource-collections/ocean-coasts/ocean-floor-features) | shelf / slope / rise / abyssal plain / trench definitions |
| NOAA NCEI seafloor mapping & bathymetry — [NCEI](https://www.ncei.noaa.gov/products/seafloor-mapping) | real bathymetric data products if a quantitative Earth analogue is ever needed |
| GEBCO gridded bathymetry — [gebco.net](https://www.gebco.net/data-products-gridded-bathymetry-data/gebco2026-grid) | the annex already names this; note its nominal spacing ≠ uniform measurement density |
| NIST — [physics.nist.gov/constants](https://physics.nist.gov/cuu/Constants/) | fundamental constants (G, σ, R) when a derivation needs them exactly |
| Copernicus Climate Data Store — [cds.climate.copernicus.eu](https://cds.climate.copernicus.eu/) | ERA5 reanalysis: Earth wind stress, SST, precipitation climatologies for benchmarking |
| ECMWF ERA5 documentation — [ecmwf.int](https://www.ecmwf.int/en/forecasts/dataset/ecmwf-reanalysis-v5) | what ERA5 contains and its caveats |
| EU Copernicus Marine Service — [marine.copernicus.eu](https://marine.copernicus.eu/) | ocean reanalysis: transports, currents, mixed-layer depth |
| IPCC AR6 WG1 — [ipcc.ch/report/ar6/wg1](https://www.ipcc.ch/report/ar6/wg1/) | energy budget numbers, climate sensitivity framing, ocean heat transport magnitudes |

### B5. Atmospheric boundary layer and orographic flow (added 2026-09-24, winds v8–v10, R82-5)

| source | use |
|---|---|
| **Wallace & Hobbs (2006), *Atmospheric Science: An Introductory Survey*, 2nd ed., §7.2 (the Ekman layer)** | cross-isobar angle ~10–20° over sea, ~25–45° over land; surface wind ~2/3 of geostrophic over sea, ~1/2 over land → v8's sea 15°/0.70, land 35°/0.45 (configuration-independent, §3b) |
| Stull (1988), *An Introduction to Boundary Layer Meteorology* | the same boundary-layer numbers; Rayleigh-friction (drag–Coriolis) surface-wind balance |
| **Sheppard (1956) QJRMS**, "Airflow over mountains" — the dividing-streamline criterion | blocked layer below z_d = h(1 − Fr), Fr = U/(N h) → v8's blocked fraction 1 − Fr |
| **Smith (1989), Adv. Geophys. 31**, "Hydrostatic airflow over mountains" | flow over vs around; barrier jets deflected to the left of the incident flow in the north |
| Legacy `modeling/cearoi_model/scripts/l5_winds_v20.py` | dP/dT 55 Pa/K (unanchored, declared); the full-field thermal anomaly convention; the dynamical smoothing of the thermal pressure it applied and v3–v7 dropped |
| Earth anchors used in the wind report (NOAA/NCEI climatologies) | Siberian high ~1035 hPa Jan vs ~1005 Jul (~30 hPa swing; ~+20 anomaly for ~−15 K); Saharan heat low ~−5 to −10 hPa vs surroundings; monsoon surface inflow 5–10 m/s; eastern-boundary coastal jets 10–15 m/s in summer |

---

## C. How to use this list

1. **§3a first** — the in-repo material (section A) may already answer it.
2. Cite the source *and the number you took from it*, so a later reader can
   check the step, not just the claim.
3. **Earth baselines are comparisons, not targets.** Cëaroi is a super-Earth
   with a 28-hour day; several quantities should differ from Earth by design
   (β at 0.518×, gyre transports several× larger). Deviation is a finding
   only when the *scaling* is violated, not when the value differs.
4. When a source contradicts canon, that is an §3b/R47 event: tabulate old
   vs new, say what moves, and ask. Do not edit canon on the strength of a
   citation alone.

## D. River-profile method review — 7 November 2026, bounded qualification complete

This entry records relevant external work; it changes no author ruling or terrain method. The concrete comparison proposal and access limitations are in the final section of `ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md`.

- [Schwanghart & Scherler (2017), Bumps in river profiles](https://esurf.copernicus.org/articles/5/821/2017/esurf-5-821-2017.html): longitudinal-profile conditioning and uncertainty, not a global terrain-smoothing rule.
- [Authors' CRS implementation](https://github.com/wschwanghart/topotoolbox/blob/master/%40STREAMobj/crs.m): quantile/curvature objective, downstream constraints, confluence and specified-break handling. Reviewed only; not installed or ported.
- [Authors' tolerance discussion](https://topotoolbox.wordpress.com/2019/03/04/which-tolerance-should-i-choose-when-using-knickpointfinder/): distinguish water-surface behaviour from real bed undulations; do not classify every raw uphill step as an error.

Author approved qualification on7November. Full publisher XML/text now retained in `ChatGPT/world_model/evidence/LP_R04_20261025/river_profile_source_read_20261107` (including AppendixA1/A3/A4 and limitations). F124 independently expresses published equations in the installed Clarabel solver; no TopoToolbox code copied or installed. Mathematical checks and independent saved readback pass. Strict-order direct-bed adoption is blocked by long shelves; original GIS and accepted terrain unchanged. Derivation: `v3_new_world/modeling/derivations/river_profile_qualification_20261107.md`; actual six-source/receiving comparison and causal diagnosis are linked in the canonical LP plan.

7November connected-bank/water qualification: [Barnes, Callaghan & Wickert2021](https://esurf.copernicus.org/articles/9/105/2021/) reread for below-sill storage, connectivity and merging; previously identified3November. No Fill-Spill-Merge implementation adopted. Existing route3 equation extended opt-in as route4 for explicitly connected stage-storage geometry; no actual depression hierarchy/pond accepted. F125 separates curvature stencils touching confluences after F124 introduced trunk ripples; full saved source identity/default/objective verified. See canonical LP plan and derivations/transient_pool_qualification_20261107.md.
