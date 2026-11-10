# E2 low fjard, skerry and strandflat coasts: global source roster, 9 November 2026

**Status: APPROVED by the author on 9 November 2026** ("Approve all", answering the approval question for the plains, fjord and alpine rosters). This releases discovery and acquisition attempts under the standing envelope; it is not qualification or terrain acceptance, and every per-source gate below still runs before an area joins the qualified bank. Category E2 of the fjord split the author confirmed on 9 November (`TERRAIN_CATEGORY_SPLITS_2026-11-09.md`, section 4). Approval authorizes discovery and acquisition attempts only; every per-source gate runs first. Template: `LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md`; providers: `TERRAIN_REFERENCE_PROVIDER_SHEET_2026-11-09.md`; border codes: splits record section 6.

## Signature

Low-relief (mostly under about 150 m) glacially scoured bedrock coasts: fjards (shallow, broad glacial inlets), skerry guards and archipelagos, strandflat platforms, knock-and-lochan terrain with dense small lakes, fracture-guided valleys, and short, irregular, poorly integrated drainage. Distinguished from E1 (high walls, deep troughs) and F1 (rocky coastal mosaics without glacial scour and fracture-lake organization).

## Coverage arithmetic

Per-composition-unit sizing (9 Nov ruling). Ten areas at +-20 km (1,600 km2) give about 16,000 km2 gross, less heavy water masks (archipelagos can be 50-70 percent water); land-only usable area may be nearer 7,000-9,000 km2, so the bank should grow toward 15 before a large E2 unit is composed. Border windows +-26 km.

## The roster

| # | id | region | centre (approx) | half-width | provider / lineage | DTM/DSM | native | CRS / datum | licence | access risk |
|---|----|--------|------------------|-----------|--------------------|---------|--------|-------------|---------|-------------|
| 1 | froya_hitra | Froya-Hitra strandflat, Trondelag (Europe, Norway) | 63.65 N 8.60 E | 20 km | KARTV | DTM lidar | 1 m | EUREF89 UTM32 / NN2000 | CC BY 4.0 | low-moderate |
| 2 | bohuslan | Bohuslan fjard and skerry coast (Europe, Sweden) | 58.35 N 11.35 E | 20 km | LMSE grid 1+ | DTM lidar | 1 m | SWEREF 99 TM / RH 2000 | CONFLICTING (open vs paid): confirm first | moderate-high: licence |
| 3 | turku_archipelago | Turku (Archipelago Sea) inner archipelago (Europe, Finland) | 60.20 N 21.90 E | 20 km | NLSFI 2 m DEM | DTM lidar | 2 m | ETRS-TM35FIN / N2000 | CC BY 4.0 | low-moderate: new provider |
| 4 | south_harris | South Harris "Bays" knock-and-lochan coast (Europe, Scotland) | 57.85 N 6.80 W | 15 km | SCOT | DTM lidar | 0.5-1 m | BNG / ODN | OGL v3 | moderate-high: coverage partial |
| 5 | connemara | Connemara lowland coast (Europe, Ireland) | 53.40 N 9.85 W | 15 km | IEOPEN (GSI Ireland open lidar, data.gov.ie) | DTM lidar | about 1-2 m | ITM / Malin Head | open (to confirm) | moderate-high: coverage partial |
| 6 | blue_hill_bay | Blue Hill Bay and the Maine fjard islands (N. America) | 44.35 N 68.50 W | 20 km | US3DEP-L | DTM lidar | 1 m | NAD83 UTM19 / NAVD88 | public domain | low |
| 7 | ns_eastern_shore | Nova Scotia Eastern Shore (N. America) | 44.80 N 62.80 W | 20 km | NSLIDAR / HRDEM lidar | DTM lidar | 1 m | NAD83(CSRS) / CGVD2013 | open (to confirm) | moderate |
| 8 | georgian_bay | Thirty Thousand Islands shield coast, Georgian Bay (N. America, lacustrine) | 45.35 N 80.20 W | 20 km | ONTLIDAR / HRDEM lidar | DTM lidar | 0.5-1 m | NAD83(CSRS) / CGVD2013 | OGL Ontario (to confirm) | moderate |
| 9 | san_juan_islands | San Juan Islands (N. America, NE Pacific) | 48.55 N 123.00 W | 20 km | US3DEP-L | DTM lidar | 1 m | NAD83 UTM10 / NAVD88 | public domain | low |
| 10 | brogger_strandflat | Brogger peninsula strandflat, Kongsfjorden (Arctic, Svalbard) | 78.92 N 11.90 E | 15 km | NPI Svalbard DTM 5 | photogrammetric terrain model, unvegetated | 5 m | to confirm | to confirm | moderate: licence wording |

## Per-example records

| id | why it expresses E2 | natural-border set | land cover and burden | imagery |
|---|---|---|---|---|
| froya_hitra | type strandflat with thousands of skerries and low hills | E1 Trondheimsfjord-side troughs; F1 rocky headlands; SEA | sparse settlement, fish farms (water) | S2 L2A, Landsat C2 |
| bohuslan | fracture-valley fjard coast, bare granite, skerry guard | E1 Gullmarsfjorden; H inland lakes; F1 | holiday homes, small towns | S2, Landsat |
| turku_archipelago | very low glacially scoured archipelago on a rising coast | H Finnish lakes inland; K1 moraines and eskers; SEA | farmland on clays, villages | S2, Landsat |
| south_harris | gneiss knock-and-lochan coast with countless lochans | E1 Loch Seaforth trough; H lochan fields; M-APP-UP Harris hills | crofting, very low burden | S2, Landsat |
| connemara | low ice-scoured lowland with lakes and indented coast | H lake-rich lowland; M-APP-UP Twelve Bens; F1 | peat, pasture | S2, Landsat |
| blue_hill_bay | drowned glacial coast with islands and low granite hills | M-APP-UP Mount Desert hills; F1 rocky coast; K1 till | forest, villages | S2, Landsat |
| ns_eastern_shore | drowned glacial inlets, drumlins and bedrock barrens | K1 drumlins; H barrens lakes; F3 small barriers | forest | S2, Landsat |
| georgian_bay | Canadian Shield coast scoured into tens of thousands of islands (lake, not sea) | H Shield lakelands; F1; SEA analogue (Great Lake) | cottages, low burden | S2, Landsat |
| san_juan_islands | glacially scoured rock islands and inlets in a sound | E1 Haro Strait troughs; K1 drumlinized lowland; F1 | rural, small towns | S2, Landsat |
| brogger_strandflat | Arctic strandflat below plateau mountains | E1 Kongsfjorden; E3 plateau mountains; K3 glacier fronts | research station off-core | S2, Landsat (snow-free) |

## Explicit gaps

Update, 9 November: under the author's confidence-weighted DSM ruling, gap-fill candidates and fallbacks for this category are proposed in `DSM_GAP_FILL_SUPPLEMENT_2026-11-09.md` (approved 9 November); the gaps below are filled by those additions where EarthDEM public strips, GSI or another route in `TANDEMX_REPLACEMENT_SOURCING_2026-11-09.md` succeeds, and stand otherwise.

- **Southern Hemisphere:** Chilean archipelagos (Chonos, Chiloe margins), Tierra del Fuego and the Kerguelen are bare-earth gaps; Chilean coasts are vegetated, so the 9 Nov DSM exception does not apply. NZ and Australia have no glacially scoured low coasts of this type (natural scarcity). E2 is therefore Northern-Hemisphere only; recorded, not skipped.
- **Russia and Arctic Canada:** low skerry coasts exist (White Sea, Canadian Arctic Archipelago) and are ArcticDEM-covered; not proposed yet because the lidar members already meet the floor.

Spread achieved: five regions (Scandinavia, the British Isles, NE North America, the NE Pacific, the Arctic), all Northern Hemisphere.

## Cross-category flags

- georgian_bay is lacustrine; it is proposed because Cëaroi's fjordlands border the Carrand lakes, but the author may prefer marine-only E2; flag.
- san_juan_islands is about 105 km north of the E1 hood_canal footprint; no overlap.
- The E2/H boundary (knock-and-lochan versus lake-rich lowland) needs care when the H roster is built.

## Register delta

LMSE, NLSFI, SCOT, IEOPEN, NSLIDAR, ONTLIDAR, NPI (provider sheet).

## Order of execution on approval

Low-risk US and Norway areas first; the Lantmateriet licence confirmation before any Swedish request; Ireland after its open-lidar tile coverage is checked.
