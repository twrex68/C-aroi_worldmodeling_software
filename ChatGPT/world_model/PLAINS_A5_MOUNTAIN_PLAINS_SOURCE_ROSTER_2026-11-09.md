# A5 mountain plains: global source roster, 9 November 2026

**Status: APPROVED by the author on 9 November 2026** ("Approve all", answering the approval question for the plains, fjord and alpine rosters). This releases discovery and acquisition attempts under the standing envelope; it is not qualification or terrain acceptance, and every per-source gate below still runs before an area joins the qualified bank. Category A5 of the author's own plains split ("mountain plains", 9 November law; `TERRAIN_CATEGORY_SPLITS_2026-11-09.md`). Approval authorizes discovery and acquisition attempts only; every per-source gate runs before any area joins the qualified bank. Template: `LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md`; providers: `TERRAIN_REFERENCE_PROVIDER_SHEET_2026-11-09.md`; border codes: splits record section 6.

## Signature

Intermontane parks and high basin floors: flat to gently sloping plains (roughly 600-3,000 m) enclosed or nearly enclosed by mountains; fan and pediment aprons at the margins, an axial meandering stream or a closed lake, lacustrine or outwash fill, and an abrupt break of slope to the surrounding ranges. Distinguished from A3 (open high tablelands without enclosing ranges), D (the piedmont fans themselves) and the mountain "mountain valley" subdistricts (narrow troughs rather than broad floors).

## Coverage arithmetic

Per-composition-unit sizing (9 Nov ruling). Basin floors are narrower than open plains, so footprints are +-15 km (900 km2 core each) and placed on the floor with the enclosing ranges in the border window (+-19.5 km). Eight core areas give about 7,200 km2 gross; this is near the unit-1 scale, so on approval the reserve and any recovered gap source should be added first, and further covered basins sought toward 15 before a large A5 unit is composed.

## The roster

| # | id | region | centre (approx) | half-width | provider / lineage | DTM/DSM | native | CRS / datum | licence | access risk |
|---|----|--------|------------------|-----------|--------------------|---------|--------|-------------|---------|-------------|
| 1 | south_park | South Park, Colorado (N. America) | 39.05 N 105.85 W | 15 km | US3DEP-L | DTM lidar | 1 m | NAD83 UTM13 / NAVD88 | public domain | low |
| 2 | big_hole | Big Hole Valley, Montana (N. America) | 45.65 N 113.45 W | 15 km | US3DEP-L | DTM lidar | 1 m | NAD83 UTM12 / NAVD88 | public domain | moderate: coverage to confirm |
| 3 | cerdanya | Cerdanya/Cerdagne basin (Europe, France-Spain) | 42.42 N 1.95 E | 15 km | IGNFR (north) + ICGC (south) | DTM lidar | 0.5-2 m | Lambert-93 / NGF-IGN69 and ETRS89 UTM31 / Alicante | Etalab 2.0; CC BY 4.0 (to confirm) | moderate: cross-border datum seam |
| 4 | gallocanta | Gallocanta endorheic basin, Iberian Range (Europe, Spain) | 40.98 N 1.50 W | 15 km | PNOA | DTM lidar | 2-5 m | ETRS89 UTM30 / REDNAP | CC BY 4.0 | moderate: HTTP 500 history |
| 5 | mackenzie_basin | Mackenzie Basin (Oceania, NZ) | 44.15 S 170.20 E | 15 km | LINZ (Canterbury lidar) | DTM lidar | 1 m | NZTM2000 / NZVD2016 | CC BY 4.0 | low-moderate |
| 6 | matsumoto_basin | Matsumoto basin (Asia, Japan) | 36.20 N 137.95 E | 15 km | GSI (DEM5A urban core, 5B margins) | DTM laser / photogrammetric | 5 m | JGD2011 / T.P. | GSI terms | moderate-high: failed r1; urban core exclusions |
| 7 | lungau | Lungau basin, Salzburg (Europe, Austria) | 47.12 N 13.75 E | 12 km | SAGIS | DTM lidar | 1 m (to confirm) | to confirm | open status to confirm | high |
| 8 | castelluccio | Piano Grande polje, Apennines (Europe, Italy) | 42.82 N 13.20 E | 10 km | MASE (Italian geoportal lidar) | DTM lidar | 1-2 m | to confirm | download restricted | high |

Reserve: 9, laramie_basin, Laramie Plains, Wyoming, 41.40 N 105.75 W, US3DEP-L (held back to avoid a third US Rockies basin unless needed).

## Per-example records

| id | why it expresses A5 | natural-border set | land cover and burden | imagery |
|---|---|---|---|---|
| south_park | about 2,800 m grassland park ringed by the Mosquito and Park ranges, glacial outwash and fans | M-ALP-GM Mosquito Range; D fans; H reservoirs | ranching, reservoirs (water masks) | S2 L2A, Landsat C2 |
| big_hole | about 1,900 m broad meadow valley floor with a meandering axial river | M-COL-GM Pioneer/Beaverhead ranges; D fans | hay meadows, irrigation ditches | S2, Landsat |
| cerdanya | about 1,100 m Neogene graben floor in the Pyrenees, terraces and fans | M-COL-GM Pyrenean massifs; D fans; G Segre floodplain | farmland, towns, airfield | S2, Landsat |
| gallocanta | about 1,000 m closed basin with a saline lake on Iberian Range plateaus | H endorheic lake; M-APP-UP Iberian Range uplands | cereal; protected lake | S2, Landsat |
| mackenzie_basin | about 500-700 m tussock basin of moraine and outwash below the Southern Alps | M-ALP-GM Southern Alps; K2 outwash; H glacial lakes; K1 moraines | grazing, hydro canals (exclusions) | S2, Landsat |
| matsumoto_basin | about 600 m intermontane basin floored by coalescing fans | M-ALP-GM Hida Range; D fans; G Azusa/Narai rivers | city core excluded, rice fields | S2, Landsat |
| lungau | about 1,050 m intra-alpine basin with a flat floor and terraces | M-ALP-UP Nockberge-style uplands; M-ALP-GM Niedere Tauern; G Mur valley | meadows, villages | S2, Landsat |
| castelluccio | about 1,270 m karst polje, flat floored, closed drainage | M-COL-UP Sibillini uplands; karst forms | pasture; protected | S2, Landsat |

## Explicit gaps

Update, 9 November: under the author's confidence-weighted DSM ruling, gap-fill candidates and fallbacks for this category are proposed in `DSM_GAP_FILL_SUPPLEMENT_2026-11-09.md` (approved 9 November); the gaps below are filled by those additions where EarthDEM public strips, GSI or another route in `TANDEMX_REPLACEMENT_SOURCING_2026-11-09.md` succeeds, and stand otherwise.

- **South America:** the Andean altiplano and puna basins: no open fine DTM. These are sparsely vegetated, but no open fine stereo DSM covering them is known, so even the 9 Nov above-treeline ruling has no source to admit.
- **Asia:** Tibetan and Central Asian intermontane basins (the HMA 8 m mosaics cover glacier and snow zones, not basin floors): gap.
- **Africa:** Ethiopian and East African highland basins: gap.
- **Australia:** few true intermontane high basins exist; recorded as a natural scarcity rather than a data gap.

Spread achieved: four regions (North America, Europe, Oceania, Asia). Europe carries four areas in four ranges (Pyrenees, Iberian Range, Eastern Alps, Apennines) with distinct forms (graben, endorheic plateau basin, intra-alpine basin, karst polje), two of them high-risk.

## Cross-category flags

- matsumoto_basin borders the Hida Range proposed in the alpine glaciated-massif roster; footprints are separated (see that roster).
- mackenzie_basin borders the Southern Alps; the alpine rosters use footprints further north.
- maniototo (A3) is the closest A3 example to this category; flagged there.

## Register delta

ICGC (Catalonia), SAGIS (Salzburg), MASE (Italy).

## Order of execution on approval

Low-risk US and NZ basins first; ICGC/IGNFR datum seam check for Cerdanya; Lungau and Castelluccio only after their licences are confirmed.
