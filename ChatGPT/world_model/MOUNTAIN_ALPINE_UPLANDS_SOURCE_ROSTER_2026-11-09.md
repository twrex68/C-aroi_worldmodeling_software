# Alpine family, uplands (M-ALP-UP): global source roster, 9 November 2026

**Status: APPROVED by the author on 9 November 2026** ("Approve all", answering the approval question for the plains, fjord and alpine rosters). This releases discovery and acquisition attempts under the standing envelope; it is not qualification or terrain acceptance, and every per-source gate below still runs before an area joins the qualified bank. The approval also accepts the alpine row of the mountain pairing table (glaciated massifs, mountain valley, uplands); the other rows remain proposals, and this roster is cut against the pairing table (`TERRAIN_CATEGORY_SPLITS_2026-11-09.md`, section 3). Approval authorizes discovery and acquisition attempts only; every per-source gate runs first. Template: `LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md`; providers: `TERRAIN_REFERENCE_PROVIDER_SHEET_2026-11-09.md`; border codes: splits record section 6.

## Signature

The lower uplands of young alpine ranges: prealps and intra-alpine uplands below the main glacial limit, with local relief roughly 500-1,500 m, rounded to sharp-crested ridges, dense fluvial dissection (V-valleys, steep first-order channels), landslides and occasional small cirques; mostly forested or grassed. Distinguished from M-ALP-GM (glaciated high massifs), M-APP-UP (old, eroded uplands of long-stable orogens) and A1 (rolling plains).

## Coverage arithmetic

Per-composition-unit sizing (9 Nov ruling). Eight areas at +-20 km (1,600 km2) give about 12,800 km2 gross; border windows +-26 km.

## The roster

| # | id | region | centre (approx) | half-width | tectonic setting | provider / lineage | DTM/DSM | native | CRS / datum | licence | access risk |
|---|----|--------|------------------|-----------|------------------|--------------------|---------|--------|-------------|---------|-------------|
| 1 | napf_upland | Napf molasse upland (Europe, Switzerland) | 47.00 N 7.95 E | 20 km | Alpine foreland molasse, uplifted | SWISS | DTM lidar | 0.5-2 m | LV95 / LN02 | free OGD | low-moderate |
| 2 | bauges | Bauges prealpine massif (Europe, France) | 45.65 N 6.15 E | 20 km | subalpine fold chain | IGNFR (LiDAR HD MNT) | DTM lidar | 0.5-1 m | Lambert-93 / NGF-IGN69 | Etalab 2.0 | low-moderate |
| 3 | kitzbuhel_alps | Kitzbuhel Alps greywacke uplands (Europe, Austria) | 47.42 N 12.50 E | 20 km (clipped to Tirol) | Austroalpine greywacke zone | TIRIS | DTM lidar | 0.5 m / 1 m | to confirm | free; licence to confirm | moderate |
| 4 | pallars_prepyrenees | Pallars pre-Pyrenean uplands (Europe, Spain) | 42.15 N 1.15 E | 20 km | south-Pyrenean fold-thrust units | PNOA (ICGC as alternative) | DTM lidar | 2-5 m | ETRS89 UTM31 / REDNAP | CC BY 4.0 | moderate |
| 5 | western_cascades | Western Cascades, Oregon (N. America) | 44.20 N 122.20 W | 20 km | old arc volcanics, deeply dissected | US3DEP-L | DTM lidar | 1 m | NAD83 UTM10 / NAVD88 | public domain | low |
| 6 | sierra_western_slope | Sierra Nevada western slope (N. America) | 38.65 N 120.45 W | 20 km | tilted batholith block | US3DEP-L | DTM lidar | 1 m | NAD83 UTM10 / NAVD88 | public domain | low-moderate |
| 7 | talkeetna_uplands | southern Talkeetna Mountains (N. America, Alaska) | 62.40 N 147.50 W | 20 km | accreted terranes | US3DEP-IFSAR | DTM IfSAR | 5 m | NAD83 Albers / NAVD88 (to confirm) | public domain | moderate |
| 8 | canterbury_foothills | Canterbury foothills, Rakaia side (Oceania, NZ) | 43.55 S 171.65 E | 20 km | active collision foreland ranges | LINZ (Canterbury lidar) | DTM lidar | 1 m | NZTM2000 / NZVD2016 | CC BY 4.0 | low-moderate |

## Per-example records

| id | why it expresses M-ALP-UP | natural-border set | land cover and burden | imagery |
|---|---|---|---|---|
| napf_upland | densely dissected conglomerate upland, sharp ridges, deep V-valleys | A1 Swiss plateau rolling country; M-ALP-GM Bernese Alps beyond; G Emme valley | forest and pasture, farms | S2 L2A, Landsat C2 |
| bauges | limestone prealps with cliffs, high karst plateaus and V-valleys | M-ALP-MV Isere/Combe de Savoie; A5 Chambery basin; C1 cliffs | forest, pasture | S2, Landsat |
| kitzbuhel_alps | rounded grassy greywacke ridges below the glacial massifs | M-ALP-MV Inn/Salzach valleys; M-ALP-GM Hohe Tauern | ski areas (exclusions) | S2, Landsat |
| pallars_prepyrenees | folded sandstone and limestone uplands with gorges | M-COL-FR south-Pyrenean front; M-ALP-GM Pyrenean axis; A3 Ebro basin margins | forest, reservoirs | S2, Landsat |
| western_cascades | old volcanic upland with extremely dense fluvial dissection and landslides | M-AND-GM High Cascades; A2 Willamette valley; G river corridors | forestry roads and clearcuts (exclusions of road cuts) | S2, Landsat |
| sierra_western_slope | tilted granite and metamorphic upland cut by deep river canyons | M-ALP-GM High Sierra crest; C2 river canyons; D foothill margins | forest, reservoirs | S2, Landsat |
| talkeetna_uplands | rounded to sharp uplands between glaciated cores | M-ALP-GM Talkeetna cores; M-ALP-MV Matanuska valley; K2 outwash | wilderness | S2, Landsat |
| canterbury_foothills | steep greywacke foothill ranges with gorges, between alps and plains | M-ALP-GM Southern Alps; K2 Canterbury braidplains; D fans | pasture, forestry | S2, Landsat |

## Explicit gaps

Update, 9 November: under the author's confidence-weighted DSM ruling, gap-fill candidates and fallbacks for this category are proposed in `DSM_GAP_FILL_SUPPLEMENT_2026-11-09.md` (approved 9 November); the gaps below are filled by those additions where EarthDEM public strips, GSI or another route in `TANDEMX_REPLACEMENT_SOURCING_2026-11-09.md` succeeds, and stand otherwise.

- **Asia:** Japanese alpine foothills are forested and GSI mountain products are not bare earth: no member. Himalayan foothills belong to the Himalayan family.
- **South America and Africa:** no open bare-earth lineage.

Spread achieved: four orogenic regions (Alps, Pyrenees, the North American Pacific ranges including Alaska, the Southern Alps); continental spread is Europe, North America and Oceania only, with Asia, South America and Africa recorded as gaps. The author may judge this short of "globally distributed"; replacements would need a new qualified provider or a DSM ruling that does not currently apply to forested uplands.

## Cross-category flags

- kitzbuhel_alps was placed so its window clears the M-ALP-MV zillertal window; pallars_prepyrenees clears the M-ALP-GM maladeta_posets window; canterbury_foothills clears arthurs_pass.
- western_cascades may be re-sorted to the Andean family (continental arc) if the author prefers.

## Register delta

TIRIS (Tirol).

## Order of execution on approval

US and French areas first (proven or reachable providers), then Swiss, Spanish and NZ, Tirol after its licence is confirmed.
