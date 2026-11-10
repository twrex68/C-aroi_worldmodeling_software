# Alpine family, glaciated massifs (M-ALP-GM): global source roster, 9 November 2026

**Status: APPROVED by the author on 9 November 2026** ("Approve all", answering the approval question for the plains, fjord and alpine rosters). This releases discovery and acquisition attempts under the standing envelope; it is not qualification or terrain acceptance, and every per-source gate below still runs before an area joins the qualified bank. The approval also accepts the alpine row of the mountain pairing table (glaciated massifs, mountain valley, uplands); the other rows remain proposals, and this roster is cut against the pairing table (`TERRAIN_CATEGORY_SPLITS_2026-11-09.md`, section 3). The author confirmed the families (Andean, collision, alpine, Himalayan, Appalachian/eroded), the subdistricts and banks per occurring pair on 9 November. This pair carries the core of legacy D01 (alpine/branching massif: 11 LP instances, 6,336,812 km2, 599 authored-stroke overlaps), the third demand priority. Approval authorizes discovery and acquisition attempts only; every per-source gate runs first. Template: `LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md`; providers: `TERRAIN_REFERENCE_PROVIDER_SHEET_2026-11-09.md`; border codes: splits record section 6.

## Signature

High (local relief roughly 1,500-3,000 m within 10 km), young, alpine-glaciated massifs: horns, aretes, cirques and cirque stairs, glacier-fed U-troughs, branching ridge networks with dense hanging tributaries, steep rockwalls with talus and moraine aprons; present or recent glaciers. Branching organization matters as much as relief: ridge-network topology (saddles, junctions), valley-spacing ratios and hanging heights are measured alongside slope and relief.

Family reading (proposed): "alpine" is taken as Alps-style alpine-glaciated relief on young ranges; each example records its tectonic setting so the author can re-sort examples into the Andean, collision or Himalayan glaciated-massif banks if preferred.

## Coverage arithmetic

Per-composition-unit sizing (9 Nov ruling). Eleven areas at +-25 km (2,500 km2) give about 27,500 km2 gross; border windows +-32.5 km. Glacier and lake masks reduce usable bare-ground area (expect 10-30 percent ice in the European massifs).

## The roster

| # | id | region | centre (approx) | half-width | tectonic setting | provider / lineage | DTM/DSM | native | CRS / datum | licence | access risk |
|---|----|--------|------------------|-----------|------------------|--------------------|---------|--------|-------------|---------|-------------|
| 1 | glarus_todi | Glarus Alps and Todi massif (Europe, Switzerland) | 46.80 N 8.90 E | 25 km | Alpine collision, Helvetic nappes and Aar massif | SWISS | DTM lidar (stereo on some glaciers) | 0.5-2 m | LV95 / LN02 | free OGD | low-moderate |
| 2 | ecrins | Ecrins massif (Europe, France) | 44.92 N 6.35 E | 25 km | external crystalline massif | IGNFR (LiDAR HD MNT) | DTM lidar | 0.5-1 m | Lambert-93 / NGF-IGN69 | Etalab 2.0 | low-moderate |
| 3 | otztal_alps | Otztal Alps, Tirol side (Europe, Austria) | 46.85 N 10.85 E | 25 km (clipped to Tirol) | Austroalpine basement | TIRIS | DTM lidar | 0.5 m / 1 m | to confirm / GHA | free; licence to confirm | moderate |
| 4 | maladeta_posets | Maladeta and Posets massifs, Pyrenees (Europe, Spain) | 42.62 N 0.55 E | 25 km | Pyrenean collision, Variscan granite | PNOA | DTM lidar | 2-5 m | ETRS89 UTM31 / REDNAP | CC BY 4.0 | moderate: HTTP 500 history |
| 5 | jotunheimen | Jotunheimen (Europe, Norway) | 61.55 N 8.30 E | 25 km | Caledonian nappe, uplifted and glaciated | KARTV | DTM lidar | 1 m | EUREF89 UTM32 / NN2000 | CC BY 4.0 | low-moderate |
| 6 | north_cascades | North Cascades crest (N. America) | 48.55 N 121.05 W | 25 km | accreted terranes and continental arc | US3DEP-L | DTM lidar | 1 m | NAD83 UTM10 / NAVD88 | public domain | low-moderate: coverage to confirm |
| 7 | wind_river | Wind River Range crest (N. America) | 43.15 N 109.65 W | 25 km | Laramide basement uplift | US3DEP-L | DTM lidar | 1 m | NAD83 UTM12 / NAVD88 | public domain | moderate: coverage to confirm |
| 8 | chugach_east | eastern Chugach Mountains (N. America, Alaska) | 61.15 N 147.60 W | 25 km | accretionary margin above a subduction zone | US3DEP-IFSAR | DTM IfSAR | 5 m | NAD83 Albers / NAVD88 (to confirm) | public domain | moderate: IfSAR on steep walls and ice |
| 9 | wapta_rockies | Wapta-Waputik icefields, Canadian Rockies (N. America) | 51.55 N 116.55 W | 25 km | fold-thrust belt | HRDEM (lidar tiles only) | DTM lidar | 1-2 m | NAD83(CSRS) / CGVD2013 | OGL Canada | high: lidar coverage not confirmed |
| 10 | arthurs_pass | Arthur's Pass main divide, Southern Alps (Oceania, NZ) | 42.95 S 171.55 E | 25 km | active oblique collision (Alpine Fault) | LINZ (Canterbury/West Coast lidar) | DTM lidar | 1 m | NZTM2000 / NZVD2016 | CC BY 4.0 | moderate-high: main-divide coverage not confirmed |
| 11 | tateyama_hida | Tateyama-Tsurugi, Hida Range (Asia, Japan) | 36.65 N 137.60 E | 25 km | arc-collision uplift | GSI (5C/10B in mountains; 5A rare) | photogrammetric / contour-derived | 5-10 m | JGD2011 / T.P. | GSI terms | high: forested slopes are not bare earth; above-treeline photogrammetry only under the 9 Nov ruling |

## Per-example records

| id | why it expresses M-ALP-GM | natural-border set | land cover and burden | imagery |
|---|---|---|---|---|
| glarus_todi | glaciated nappe and crystalline peaks, cirques, branching troughs | M-ALP-MV Linth/Reuss troughs; M-ALP-UP prealpine hills; H valley lakes | pasture, dams, roads (exclusions) | S2 L2A, Landsat C2 |
| ecrins | very steep crystalline massif with glaciers and deep radiating valleys | M-ALP-MV Romanche/Durance; M-ALP-UP Vercors-side prealps; D fans | national park, few works | S2, Landsat |
| otztal_alps | broad glacier-mantled massif, long tributary troughs, high plateau-like ridges | M-ALP-MV Inn/Otz valleys; K3 glacier margins | ski areas (exclusions) | S2, Landsat |
| maladeta_posets | granite and metamorphic massifs with cirque lakes and small glaciers | M-COL-FR Pyrenean front; M-ALP-MV Esera/Garonne valleys; A5 basins | ski areas, reservoirs | S2, Landsat |
| jotunheimen | Scandinavia's highest massif: alpine peaks above a dissected paleic surface | E3 plateau fjell; E1 fjord heads to the west; H lakes | tundra, hydro works | S2, Landsat |
| north_cascades | rugged glaciated crest, very high valley density, hanging cirques | M-AND-GM Cascade volcanoes; M-ALP-MV Skagit/Stehekin; E1 to the west (Puget) | wilderness, one highway, dams | S2, Landsat |
| wind_river | granite crest with cirque glaciers above a high bench | A5 Wind River basin; D fans; E3-like benches; H cirque lakes | wilderness | S2, Landsat |
| chugach_east | icefield-dominated coastal range with tidewater outlets | E1 Prince William Sound fjords; K3 icefield margins; M-ALP-MV Copper River | wilderness, pipeline corridor off-core | S2, Landsat |
| wapta_rockies | castellated limestone peaks, icefields and outlet glaciers | M-ALP-MV Bow/Yoho valleys; M-COL-FR Rocky Mountain foothills; K3 | national parks, highway | S2, Landsat |
| arthurs_pass | young, rapidly eroding greywacke divide with glaciers and screes | M-ALP-UP Canterbury foothills; K2 braidplains; M-ALP-MV Waimakariri | national park, road and railway | S2, Landsat |
| tateyama_hida | steep granite and volcanic peaks, cirques, very deep gorges | A5 Toyama/Matsumoto basins; M-ALP-MV Kurobe gorge; D fans | hydro works, alpine route (exclusions) | S2, Landsat |

## Explicit gaps

Update, 9 November: under the author's confidence-weighted DSM ruling, gap-fill candidates and fallbacks for this category are proposed in `DSM_GAP_FILL_SUPPLEMENT_2026-11-09.md` (approved 9 November); the gaps below are filled by those additions where EarthDEM public strips, GSI or another route in `TANDEMX_REPLACEMENT_SOURCING_2026-11-09.md` succeeds, and stand otherwise.

- **South America:** Andean glaciated massifs (Cordillera Blanca and others) have no open fine DTM, and no open fine stereo DSM covering them is known to this session; they belong to the Andean family anyway.
- **Asia:** Himalayan, Karakoram, Tian Shan and Caucasus massifs belong to the Himalayan and collision families; HMA 8 m covers the Himalayan glacier zones for that family's bank.
- **Africa:** Rwenzori and the Atlas high massifs: no open fine DTM; natural scarcity of glaciated massifs.
- High-risk members: wapta_rockies, arthurs_pass, tateyama_hida. If all three fail, the bank keeps 8 areas in two regions (Europe, North America), which meets the count but NOT the four-region floor; replacements would then come from the Andean or Himalayan DSM routes with the author's re-sort.

Spread achieved (if the high-risk members pass): four regions (Europe, North America, Oceania, Asia).

## Cross-category flags

- jotunheimen is about 100 km from the E1 nordfjord_inner footprint; no overlap.
- tateyama_hida is placed about 59 km from the A5 matsumoto_basin centre so their windows do not overlap.
- chugach_east is about 80 km from the alpine-valley matanuska_valley footprint.

## Register delta

TIRIS (Tirol). Others are in the register.

## Order of execution on approval

Swiss, French, Norwegian and Pyrenean areas and the North Cascades first; IfSAR qualification for Chugach (steep-wall support test); coverage checks for the Rockies, Southern Alps and Hida; replace failures before acquisition.
