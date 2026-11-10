# A4 wet coastal plains: global source roster, 9 November 2026

**Status: APPROVED by the author on 9 November 2026** ("Approve all", answering the approval question for the plains, fjord and alpine rosters). This releases discovery and acquisition attempts under the standing envelope; it is not qualification or terrain acceptance, and every per-source gate below still runs before an area joins the qualified bank. Category A4 of the author's own plains split ("wet coastal plains", 9 November law; `TERRAIN_CATEGORY_SPLITS_2026-11-09.md`). Approval authorizes discovery and acquisition attempts only; every per-source gate runs before any area joins the qualified bank. Template: `LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md`; providers: `TERRAIN_REFERENCE_PROVIDER_SHEET_2026-11-09.md`; border codes: splits record section 6.

## Signature

Coastal and near-coastal plains of extremely low gradient (regional slope commonly under 0.1 percent, elevations mostly under about 30 m), with a high water table: extensive wetlands, peat, sluggish low-order channels, interfluve swamps, relict beach ridges and marine terraces, and shallow lakes or lagoons behind the coast. Distinguished from F3 (the barrier and dune shoreline itself), G (deltas, estuaries and floodplain corridors) and A2 (well-drained lowland). Exclusion cuts are central to this category: drainage ditches, dikes, polders and canals are human works, not landform.

## Coverage arithmetic

Per-composition-unit sizing (9 Nov ruling). Ten areas at +-20 km give about 16,000 km2 gross, less water and engineered-land exclusions (expected heavy: plan on 30-50 percent net loss in the Netherlands and Somerset footprints); border windows +-26 km.

## The roster

| # | id | region | centre (approx) | half-width | provider / lineage | DTM/DSM | native | CRS / datum | licence | access risk |
|---|----|--------|------------------|-----------|--------------------|---------|--------|-------------|---------|-------------|
| 1 | pamlico_albemarle | Albemarle-Pamlico peninsula (N. America) | 35.60 N 76.55 W | 20 km | US3DEP-L | DTM lidar | 1 m | NAD83 UTM18 / NAVD88 | public domain | low |
| 2 | texas_coastal_prairie | upper Texas coastal prairie (N. America) | 29.95 N 94.45 W | 20 km | US3DEP-L | DTM lidar | 1 m | NAD83 UTM15 / NAVD88 | public domain | low |
| 3 | florida_flatwoods | Osceola plain flatwoods, central Florida (N. America) | 27.50 N 81.20 W | 20 km | US3DEP-L | DTM lidar | 1 m | NAD83 UTM17 / NAVD88 | public domain | low |
| 4 | friesland_groningen | Frisian-Groningen clay and peat plain (Europe, Netherlands) | 53.25 N 6.20 E | 20 km | AHN (AHN4) | DTM lidar | 0.5 m | RD New / NAP | CC0 | low access; HEAVY exclusions |
| 5 | landes_gascony | Landes de Gascogne sand plain (Europe, France) | 44.10 N 0.80 W | 20 km | IGNFR (LiDAR HD MNT) | DTM lidar | 0.5-1 m | Lambert-93 / NGF-IGN69 | Etalab 2.0 | low-moderate |
| 6 | somerset_levels | Somerset Levels and Moors (Europe, UK) | 51.15 N 2.85 W | 15 km | EAUK | DTM lidar | 1 m | BNG / ODN | OGL v3 | low; heavy exclusions |
| 7 | hauraki_plains | Hauraki Plains (Oceania, NZ) | 37.30 S 175.50 E | 18 km | LINZ (Waikato lidar) | DTM lidar | 1 m | NZTM2000 / NZVD2016 | CC BY 4.0 | low-moderate |
| 8 | wallum_wide_bay | Wide Bay wallum coastal lowland (Australia) | 25.75 S 152.95 E | 20 km | ELVIS (Queensland lidar) | DTM lidar | 1 m | GDA2020 MGA56 / AHD | CC BY 4.0 | moderate: covered tiles |
| 9 | kushiro_lowland | Kushiro coastal lowland and mire (Asia, Japan) | 43.10 N 144.40 E | 18 km | GSI (DEM5A where present) | DTM laser | 5 m | JGD2011 / T.P. | GSI terms | moderate-high: failed r1; product code per tile |
| 10 | banados_del_este | Laguna Merin coastal plain (S. America, Uruguay) | 33.65 S 53.85 W | 20 km | URUY national MDT | photogrammetric DTM | about 2.5 m | SIRGAS-ROU98 / EGM2008 | Uruguay open data | moderate; photogrammetry over wetland water to be masked |

Reserve: 11, tondermarsk, Tonder marsh, Denmark, 54.95 N 8.80 E, Danish Agency for Data Supply DHM terrain 0.4 m, DVR90 (register delta; held back as morphologically close to friesland_groningen).

## Per-example records

| id | why it expresses A4 | natural-border set | land cover and burden | imagery |
|---|---|---|---|---|
| pamlico_albemarle | low interfluve pocosins and peat on a Pleistocene marine plain | F3 Outer Banks barriers; G Pamlico/Albemarle estuaries; A2 inner coastal plain | farmland, ditch networks, forest; ditch exclusions | S2 L2A, Landsat C2 |
| texas_coastal_prairie | Beaumont-surface coastal prairie with pimple mounds and depressional wetlands | F3 Gulf barriers; G Trinity delta; A2 | rice fields, refineries away from core; canals | S2, Landsat |
| florida_flatwoods | relict marine terrace with pine flatwoods, wet prairie and sloughs | H central lake district; G Kissimmee floodplain; A2 ridges | ranching; canal C-38 style works excluded | S2, Landsat |
| friesland_groningen | marine clay and peat lowland at or below sea level | F3 Wadden coast and barrier islands; G Ems estuary | intensive agriculture, terps, dikes, canals: exclusion-led | S2, Landsat |
| landes_gascony | very flat aeolian sand sheet with a perched water table and lagoonal lakes | F3 Aquitaine dune coast; H coastal étangs; G Leyre | pine plantation; drainage crastes excluded | S2, Landsat |
| somerset_levels | peat moors and clay levels behind a coastal clay belt | M-APP-UP Mendip/Quantock uplands; G Parrett estuary; A2 | pasture, rhynes (ditches), embanked rivers | S2, Landsat |
| hauraki_plains | peat and alluvial plain draining to a shallow gulf | G Firth of Thames; M-COL-UP Coromandel/Kaimai ranges; H peat lakes | dairy pasture, stopbanks, drains | S2, Landsat |
| wallum_wide_bay | sandy coastal plain with heath swamps and perched lakes | F3 dune barriers; G estuary; A2 | forestry, national park | S2, Landsat |
| kushiro_lowland | large natural mire on a coastal lowland with meandering channels | A1 terrace hills; G Kushiro River; F3 coastal ridge | protected wetland; town at the coast | S2, Landsat |
| banados_del_este | lagoon-backed wetland plain of the Merin basin | H coastal lagoons; F3 barrier; A1 cuchillas | rice paddies, wetlands | S2, Landsat |

## Explicit gaps

Update, 9 November: under the author's confidence-weighted DSM ruling, gap-fill candidates and fallbacks for this category are proposed in `DSM_GAP_FILL_SUPPLEMENT_2026-11-09.md` (approved 9 November); the gaps below are filled by those additions where EarthDEM public strips, GSI or another route in `TANDEMX_REPLACEMENT_SOURCING_2026-11-09.md` succeeds, and stand otherwise.

- **Africa:** Niger delta margins, Mozambique coastal plain: no open fine DTM.
- **South and Southeast Asia:** Bengal and Mekong coastal plains: no open fine DTM (and largely delta, type G).
- **South America beyond Uruguay:** Brazilian and Argentine coastal plains: no open bare-earth lineage known.

Spread achieved: six regions (North America, Europe, Oceania, Australia, Asia, South America).

## Cross-category flags

- Several A4 footprints border G and F3 tightly; when G and F3 rosters are built, their footprints must not reuse these areas without the author's flag.
- banados_del_este is about 250 km east of the A1 anchor uruguay_lomadas; no overlap.

## Register delta

Denmark DHM (Dataforsyningen) if the reserve is promoted.

## Order of execution on approval

GSI protocol work and Uruguay delivery check first, then the US/EU/NZ/AU acquisitions; exclusion masks for engineered drainage are built before any statistic is taken.
