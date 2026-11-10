# A3 dry highland plains: global source roster, 9 November 2026

**Status: APPROVED by the author on 9 November 2026** ("Approve all", answering the approval question for the plains, fjord and alpine rosters). This releases discovery and acquisition attempts under the standing envelope; it is not qualification or terrain acceptance, and every per-source gate below still runs before an area joins the qualified bank. Category A3 of the author's own plains split ("dry highland plains", 9 November law; `TERRAIN_CATEGORY_SPLITS_2026-11-09.md`). Approval authorizes discovery and acquisition attempts only; every per-source gate runs before any area joins the qualified bank. Template: `LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md`; providers: `TERRAIN_REFERENCE_PROVIDER_SHEET_2026-11-09.md`; border codes: splits record section 6.

## Signature

Semi-arid to subhumid plains standing high (roughly 600-2,000 m) with very low local relief over broad tablelands; poorly integrated drainage (playas, pans, endorheic hollows, ephemeral channels), wide undissected interfluves, and abrupt edges where they meet escarpments or breaks (caprock, páramo rims, glacis edges). Distinguished from A5 (enclosed by mountains, basin-floor form), C1 (the escarpment and plateau-edge country itself) and A1 (dense dendritic dissection, as on the dissected High Plains already in the A1 bank).

## Coverage arithmetic

Per-composition-unit sizing (9 Nov ruling). Ten areas at +-20 km give about 16,000 km2 gross; border windows +-26 km. Dry plains carry large uniform areas, so composition units here may be big: if one exceeds about half the net bank, the bank grows toward 15 from the gap list as sources appear.

## The roster

| # | id | region | centre (approx) | half-width | provider / lineage | DTM/DSM | native | CRS / datum | licence | access risk |
|---|----|--------|------------------|-----------|--------------------|---------|--------|-------------|---------|-------------|
| 1 | llano_estacado | Llano Estacado caprock plain (N. America) | 34.00 N 102.60 W | 20 km | US3DEP-L | DTM lidar | 1 m | NAD83 UTM13 / NAVD88 | public domain | low |
| 2 | snake_river_plain | eastern Snake River Plain (N. America) | 42.90 N 113.90 W | 20 km | US3DEP-L | DTM lidar | 1 m | NAD83 UTM12 / NAVD88 | public domain | low-moderate: coverage to confirm |
| 3 | montana_hiline | northern Montana glaciated high plains (N. America) | 48.70 N 108.60 W | 20 km | US3DEP-L | DTM lidar | 1 m | NAD83 UTM12 / NAVD88 | public domain | moderate: coverage to confirm |
| 4 | alberta_palliser | Palliser Triangle dry prairie (N. America, Canada) | 49.90 N 111.60 W | 20 km | HRDEM (lidar tiles only) | DTM lidar | 1-2 m | NAD83(CSRS) / CGVD2013 | OGL Canada | moderate-high: lidar coverage to confirm |
| 5 | mexican_altiplano | Zacatecas-San Luis Potosi altiplano plains (N. America, Mexico) | 22.60 N 101.80 W | 20 km | INEGI lidar terrain DEM | DTM lidar | 5 m | ITRF2008 / national heights (to confirm) | INEGI free use | high: coverage and terms to confirm |
| 6 | tierra_de_campos | Tierra de Campos and páramos, Duero basin (Europe, Spain) | 42.00 N 5.00 W | 20 km | PNOA | DTM lidar | 2-5 m | ETRS89 UTM30 / REDNAP | CC BY 4.0 | moderate: HTTP 500 history |
| 7 | la_mancha | La Mancha endorheic plain (Europe, Spain) | 39.35 N 3.15 W | 20 km | PNOA | DTM lidar | 2-5 m | ETRS89 UTM30 / REDNAP | CC BY 4.0 | moderate |
| 8 | guadix_glacis | Marquesado glacis plain, Guadix-Baza altiplano (Europe, Spain) | 37.25 N 3.05 W | 15 km | PNOA | DTM lidar | 2-5 m | ETRS89 UTM30 / REDNAP | CC BY 4.0 | moderate |
| 9 | monaro_tableland | Monaro tableland (Australia) | 36.45 S 149.25 E | 20 km | ELVIS (NSW lidar) | DTM lidar | 1-2 m | GDA2020 MGA55 / AHD | CC BY 4.0 | moderate: pick covered tiles |
| 10 | maniototo | Maniototo plain, Central Otago (Oceania, NZ) | 45.10 S 170.10 E | 15 km | LINZ (Otago lidar) | DTM lidar | 1 m | NZTM2000 / NZVD2016 | CC BY 4.0 | low-moderate: coverage to confirm |

## Per-example records

| id | why it expresses A3 | natural-border set | land cover and burden | imagery |
|---|---|---|---|---|
| llano_estacado | about 1,000 m caprock tableland, playa-dotted, almost no integrated drainage | C1 Caprock escarpment; C2 canyon heads; A1 rolling plains below | irrigated circles, feedlots; centre-pivot rims are mapped human works | S2 L2A, Landsat C2 |
| snake_river_plain | about 1,300 m semi-arid lava and loess plain, ephemeral drainage | J basalt flows and vents; D basin-range fans; M-COL-MV basin-range valleys | rangeland, irrigation canals; lava microrelief is natural, not an artifact | S2, Landsat |
| montana_hiline | about 900 m semi-arid glaciated plain with coulees at its edges | A1 Milk River breaks; K1 till; J Bears Paw-style isolated uplands | dryland wheat, strip farming | S2, Landsat |
| alberta_palliser | about 750 m semi-arid prairie with sparse coulees and sloughs | C2 badland coulees; K1 hummocky moraine; H pothole margins | rangeland, cropland | S2, Landsat |
| mexican_altiplano | about 2,000 m semi-arid basin plains with playas between sierras | M-COL-HI sierras; D bajadas; H ephemeral lakes | rangeland, scattered irrigation | S2, Landsat |
| tierra_de_campos | about 800 m sedimentary plain with flat páramo tablelands above campiña | C1 páramo rims; G Carrion/Valderaduey valleys; A1 campiña | cereal, villages | S2, Landsat |
| la_mancha | about 650-700 m nearly flat endorheic plain with saline lagoons | H endorheic lagoons; M-APP-UP Montes de Toledo; C1 Campo de Montiel edge | vineyards, irrigation | S2, Landsat |
| guadix_glacis | about 1,100 m glacis surface ending in badland-dissected edges | C2 badlands; M-COL-GM Sierra Nevada; D fans | dryland cereal; badland edges must stay out of the core | S2, Landsat |
| monaro_tableland | about 900-1,000 m treeless rain-shadow tableland on basalt and granite | M-APP-UP Snowy uplands; J basalt flows; A1 dissected edges | grazing | S2, Landsat |
| maniototo | about 400 m semi-arid intermontane plain, the driest NZ inland plain | M-COL-UP block ranges; D fans; A5 basin character | pasture, irrigation | S2, Landsat |

## Explicit gaps

Update, 9 November: under the author's confidence-weighted DSM ruling, gap-fill candidates and fallbacks for this category are proposed in `DSM_GAP_FILL_SUPPLEMENT_2026-11-09.md` (approved 9 November); the gaps below are filled by those additions where EarthDEM public strips, GSI or another route in `TANDEMX_REPLACEMENT_SOURCING_2026-11-09.md` succeeds, and stand otherwise.

- **South America:** Patagonian steppe and Argentine high plains: no open bare-earth lineage (national MDE-Ar is not lidar DTM).
- **Asia and the Middle East:** Anatolian plateau, Iranian plateau, Mongolian steppe: no open fine DTM. Under the 9 Nov ruling, sparse steppe is not "unvegetated rock and ice", so DSMs stay excluded.
- **Africa:** Highveld, Karoo and the Atlas high plateaus: no open fine DTM (NGI standards route only).

Spread achieved: four regions (North America, Europe, Australia, Oceania); North America carries five areas across the US, Canada and Mexico because the other continents are gaps.

## Cross-category flags

- llano_estacado is about 560 km from the A1 member kansas_west; different form (flat caprock versus dissected), no overlap.
- maniototo sits in an intermontane setting that also fits A5; it is placed here for aridity and tableland character. Flag for the author.
- snake_river_plain may also serve the volcanic type J later; it must not be reused across categories without the author's flag.

## Register delta

INEGI (Mexico lidar terrain DEM). All other providers are in the register.

## Order of execution on approval

Discovery first for alberta_palliser, mexican_altiplano and montana_hiline (coverage risks), then acquisition and qualification as in the A2 roster.
