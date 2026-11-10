# E3 fjord-backland glacial uplands: global source roster, 9 November 2026

**Status: APPROVED by the author on 9 November 2026** ("Approve all", answering the approval question for the plains, fjord and alpine rosters). This releases discovery and acquisition attempts under the standing envelope; it is not qualification or terrain acceptance, and every per-source gate below still runs before an area joins the qualified bank. Category E3 of the fjord split the author confirmed on 9 November (`TERRAIN_CATEGORY_SPLITS_2026-11-09.md`, section 4): the inland fjordland (LP-E041 reaches "300-500 mi inland" in the author's round-4 words; R94 sets the raised fjord upland's heights). Approval authorizes discovery and acquisition attempts only; every per-source gate runs first. Template: `LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md`; providers: `TERRAIN_REFERENCE_PROVIDER_SHEET_2026-11-09.md`; border codes: splits record section 6.

## Signature

Broad low-relief summit plateaus (paleic surfaces, roughly 800-2,000 m) dissected by deep U-shaped troughs and cirques; plateau surfaces carry lakes, blockfields and shallow valleys draining to trough heads; sharp plateau-to-trough breaks; occasional residual peaks. Distinguished from E1 (the coastal trough itself), M-ALP-GM (continuous sharp alpine relief without a preserved plateau) and the future mountain-plateau subdistricts (non-glacial or tectonic plateaus).

## Coverage arithmetic

Per-composition-unit sizing (9 Nov ruling). Ten areas at +-25 km (2,500 km2) give about 25,000 km2 gross; border windows +-32.5 km. LP-E041 is very large (2,843,247 km2), so E3 composition units are expected to be among the largest; the bank should reach 13-15 once the gap sources are resolved.

## The roster

| # | id | region | centre (approx) | half-width | provider / lineage | DTM/DSM | native | CRS / datum | licence | access risk |
|---|----|--------|------------------|-----------|--------------------|---------|--------|-------------|---------|-------------|
| 1 | hardangervidda_west | western Hardangervidda margin above the Eidfjord troughs (Europe, Norway) | 60.25 N 7.05 E | 25 km | KARTV | DTM lidar | 1 m | EUREF89 UTM32 / NN2000 | CC BY 4.0 | low-moderate |
| 2 | saltfjellet | Saltfjellet plateau and troughs, Nordland (Europe, Norway) | 66.75 N 15.30 E | 25 km | KARTV | DTM lidar | 1 m | EUREF89 UTM33 / NN2000 | CC BY 4.0 | low-moderate |
| 3 | cairngorm_plateau | Cairngorm plateau and its troughs (Europe, Scotland) | 57.08 N 3.70 W | 20 km | SCOT | DTM lidar | 0.5-1 m | BNG / ODN | OGL v3 | moderate-high: coverage partial |
| 4 | beartooth_plateau | Beartooth Plateau (N. America) | 45.00 N 109.45 W | 25 km | US3DEP-L | DTM lidar | 1 m | NAD83 UTM12 / NAVD88 | public domain | moderate: coverage to confirm |
| 5 | flat_tops | Flat Tops basalt plateau (N. America) | 40.00 N 107.25 W | 25 km | US3DEP-L | DTM lidar | 1 m | NAD83 UTM13 / NAVD88 | public domain | low-moderate |
| 6 | nordenskiold_land | Nordenskiold Land plateau mountains, Svalbard (Arctic) | 77.95 N 15.20 E | 20 km | NPI Svalbard DTM 5 | photogrammetric terrain model, unvegetated | 5 m | to confirm | to confirm | moderate: licence wording |
| 7 | westfjords_plateau | Westfjords basalt plateau (Arctic Atlantic, Iceland) | 65.75 N 22.80 W | 25 km | LMI IslandsDEM | ArcticDEM-derived DSM (9 Nov ruling) | 2 m | ISN2016 (to confirm) | open (to confirm) | moderate: DSM qualification |
| 8 | baffin_plateau | high plateau inland of the Clyde fjords, Baffin Island (Arctic) | 69.60 N 71.00 W | 25 km | ARCTICDEM | stereo DSM over rock and tundra (9 Nov ruling) | 2 m | polar stereo / WGS84 ellipsoid | PGC terms | moderate: DSM qualification |
| 9 | torngat_interior | Torngat Mountains interior, Labrador (Arctic, N. America) | 59.80 N 64.30 W | 25 km | ARCTICDEM | stereo DSM over rock and tundra (9 Nov ruling) | 2 m | polar stereo / WGS84 ellipsoid | PGC terms | moderate-high: ArcticDEM southern edge |
| 10 | kepler_mountains | Kepler Mountains above Lakes Te Anau and Manapouri (Oceania, NZ) | 45.45 S 167.55 E | 15 km | LINZ (Southland 2020-2024) | DTM lidar | 1 m | NZTM2000 / NZVD2016 | CC BY 4.0 | high: Fiordland-margin coverage not confirmed |

Reserve: 11, padjelanta, Padjelanta plateau, Swedish Lapland, 67.30 N 16.60 E, LMSE grid 1+ (licence to confirm; about 80 km from saltfjellet, so held as reserve).

## Per-example records

| id | why it expresses E3 | natural-border set | land cover and burden | imagery |
|---|---|---|---|---|
| hardangervidda_west | Europe's largest paleic plateau, breaking west into deep fjord-head troughs | E1 Hardangerfjord troughs; H plateau lakes; M-ALP-GM Hardangerjokulen | tundra, hydro reservoirs and dams (exclusions) | S2 L2A, Landsat C2 |
| saltfjellet | plateau fjell between ice caps, cut by troughs to Saltfjorden and Ranafjorden | E1 Nordland fjords; K3 Svartisen ice cap margin; H lakes | tundra, a road and railway corridor | S2, Landsat |
| cairngorm_plateau | rolling granite plateau with cirques and through-troughs (Lairig Ghru type) | M-APP-UP eroded Caledonian uplands; G Spey/Dee valleys; K2 outwash | moorland, ski area (exclusions) | S2, Landsat |
| beartooth_plateau | about 3,000 m glaciated plateau cut by troughs, thousands of lakes | M-COL-GM Laramide basement ranges; A5 park floors; D fans | wilderness, one highway | S2, Landsat |
| flat_tops | basalt-capped plateau with glacial troughs and cirques at its edges | C1 plateau and escarpment; M-COL-UP; H plateau lakes | wilderness | S2, Landsat |
| nordenskiold_land | flat-topped plateau mountains between broad glacial valleys | E1 Isfjorden-side troughs; K3 glacier margins; E2 strandflat | tundra, roads off-core | S2, Landsat (snow-free) |
| westfjords_plateau | stepped basalt plateau dissected by fjords and cirques | E1 shallow Westfjords troughs; F2 basalt cliffs; H plateau lakes | grazing, low burden | S2, Landsat |
| baffin_plateau | high plateau with ice caps and deeply incised troughs | E1 Clyde fjords; K3 Barnes-type ice caps; H lakes | tundra, wilderness | S2, Landsat |
| torngat_interior | dissected high upland with cirques and troughs draining to fjords | E1 Labrador fjords; M-ALP-GM peaks; H lakes | tundra, protected | S2, Landsat |
| kepler_mountains | glaciated range with benches and troughs above large glacial lakes | E1 Fiordland sounds; H Te Anau/Manapouri lakes; M-COL-GM | beech forest below about 1,000 m: forest limits bare-earth support only if lidar is absent | S2, Landsat |

## Explicit gaps

Update, 9 November: under the author's confidence-weighted DSM ruling, gap-fill candidates and fallbacks for this category are proposed in `DSM_GAP_FILL_SUPPLEMENT_2026-11-09.md` (approved 9 November); the gaps below are filled by those additions where EarthDEM public strips, GSI or another route in `TANDEMX_REPLACEMENT_SOURCING_2026-11-09.md` succeeds, and stand otherwise.

- **South America:** Patagonian and Chilean fjord backlands: no open bare-earth lineage; forested lower slopes exclude the DSM exception; the unvegetated high plateaus have no open fine stereo DSM known.
- **Russia and Greenland interiors:** ArcticDEM-covered and admissible, but Greenland's backland is mostly ice sheet; not proposed until the lidar and Svalbard members are tested.
- kepler_mountains is the only Southern Hemisphere member and is high-risk.

Spread achieved: five regions (Scandinavia, the British Isles, the North American Rockies, the North Atlantic Arctic, Arctic Canada), plus Oceania if kepler_mountains passes.

## DSM members under the 9 Nov ruling

westfjords_plateau, baffin_plateau and torngat_interior are DSM examples admitted only by the 9 November ruling, with the same procedure as the E1 roster (vegetation mask, void and blunder audit, geoid conversion record, DSM labelling). Low Arctic tundra counts as unvegetated (author's confirmation, 9 November); shrub tundra and forest stay masked out.

## Cross-category flags

- beartooth_plateau and flat_tops may also suit the mountain "mountain plateau" subdistricts; they must not be reused across categories without the author's flag.
- cairngorm_plateau has no fjord in its own border window; it is proposed for its paleic-plateau-and-trough form. Its border set honestly omits E1.
- hardangervidda_west and the E1 nordfjord_inner footprint are about 190 km apart.

## Register delta

LMI, ARCTICDEM, NPI, SCOT; LMSE if the reserve is promoted.

## Order of execution on approval

Norway pair and Flat Tops first; the Scottish and Beartooth coverage checks; the NPI licence check; then the DSM trio with the DSM procedure.
