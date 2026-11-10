# E1 deep fjord coasts: global source roster, 9 November 2026

**Status: APPROVED by the author on 9 November 2026** ("Approve all", answering the approval question for the plains, fjord and alpine rosters). This releases discovery and acquisition attempts under the standing envelope; it is not qualification or terrain acceptance, and every per-source gate below still runs before an area joins the qualified bank. Category E1 of the fjord split the author confirmed on 9 November (`TERRAIN_CATEGORY_SPLITS_2026-11-09.md`, section 4). D15 is the second-largest demand (15 LP instances, 4,582,114 km2) and carries the heaviest authored load (21,552 stroke overlaps; LP-E041 alone 16,443). Approval authorizes discovery and acquisition attempts only; every per-source gate runs first. Template: `LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md`; providers: `TERRAIN_REFERENCE_PROVIDER_SHEET_2026-11-09.md`; border codes: splits record section 6.

The authored fjords stay authored: under the 2 November joining rule the author-drawn LP fjord compositions (LP-b1 and the S13 controls) are fixed obligations; this bank supplies the morphology the modules adapt around them, never a replacement layout.

## Signature

Glacially overdeepened troughs with walls of roughly 500-1,500 m or more; U-shaped cross-profiles; hanging tributary valleys and waterfalls; rock thresholds and sills; steep, short side drainage; narrow or absent strandflat; trough heads at glaciers, plateaus or trough confluences. Measured per example: wall height, trough width, wall slope distribution, tributary hanging height, sill spacing (bathymetric side where a survey exists), and drainage density on the walls.

## Coverage arithmetic

Per-composition-unit sizing (9 Nov ruling). Fjord footprints are elongate; each is a +-25 km window (2,500 km2) centred on the trough with the border window at +-32.5 km. Eleven core areas give about 27,500 km2 gross before water masks (expect 20-35 percent water). The project's existing Norway calibration history is historical evidence only (31 Oct GIS revision); these are fresh fine-GIS examples.

## The roster

| # | id | region | centre (approx) | half-width | provider / lineage | DTM/DSM | native | CRS / datum | licence | access risk |
|---|----|--------|------------------|-----------|--------------------|---------|--------|-------------|---------|-------------|
| 1 | nordfjord_inner | inner Nordfjord, western Norway (Europe) | 61.90 N 6.40 E | 25 km | KARTV | DTM lidar | 1 m | EUREF89 UTM32/33 / NN2000 | CC BY 4.0 | low-moderate: new provider workflow |
| 2 | lyngen | Lyngenfjord and Lyngen Alps (Europe, Arctic Norway) | 69.60 N 20.20 E | 25 km | KARTV | DTM lidar | 1 m | EUREF89 UTM34 / NN2000 | CC BY 4.0 | low-moderate |
| 3 | endicott_arm | Endicott Arm and Holkham Bay, SE Alaska (N. America) | 57.60 N 133.30 W | 25 km | US3DEP-IFSAR | DTM IfSAR | 5 m | NAD83 Albers / NAVD88 (to confirm) | public domain | moderate: IfSAR support on steep walls |
| 4 | kenai_fjords | Aialik and Harris bays, Kenai coast (N. America) | 59.85 N 149.70 W | 25 km | US3DEP-IFSAR (lidar where present) | DTM IfSAR | 5 m | NAD83 Albers / NAVD88 (to confirm) | public domain | moderate |
| 5 | hood_canal | Hood Canal and the Olympic front (N. America) | 47.60 N 123.00 W | 25 km | US3DEP-L | DTM lidar | 1 m | NAD83 UTM10 / NAVD88 | public domain | low |
| 6 | knight_inlet | Knight Inlet, BC Coast Mountains (N. America) | 50.75 N 125.60 W | 25 km | LIDARBC or HRDEM lidar | DTM lidar | 1 m | NAD83(CSRS) / CGVD2013 | OGL-BC / OGL Canada | high: coverage not confirmed |
| 7 | fiordland_dusky | Dusky and Breaksea sounds (Oceania, NZ) | 45.75 S 166.80 E | 25 km | LINZ (Southland 2020-2024) | DTM lidar | 1 m | NZTM2000 / NZVD2016 | CC BY 4.0 | high: Fiordland coverage not confirmed; forested, so no DSM fallback |
| 8 | loch_hourn | Loch Hourn and Knoydart (Europe, Scotland) | 57.12 N 5.55 W | 20 km | SCOT | DTM lidar | 0.5-1 m | BNG / ODN | OGL v3 | moderate-high: phase coverage partial |
| 9 | tempelfjorden | inner Isfjorden, Tempelfjorden (Arctic, Svalbard) | 78.45 N 17.20 E | 20 km | NPI Svalbard DTM 5 | photogrammetric terrain model, unvegetated | 5 m | to confirm | to confirm | moderate: licence wording |
| 10 | sermilik_east_greenland | Sermilik fjord system, East Greenland (Arctic) | 65.90 N 37.80 W | 25 km | ARCTICDEM | stereo DSM over rock and ice (9 Nov ruling) | 2 m | polar stereo / WGS84 ellipsoid (geoid conversion) | PGC terms | moderate: DSM qualification, ice masks |
| 11 | clyde_inlet_baffin | Clyde Inlet region, Baffin Island (Arctic) | 70.20 N 68.80 W | 25 km | ARCTICDEM (or HRDEM mosaic north, which is ArcticDEM-derived) | stereo DSM over rock and tundra (9 Nov ruling) | 2 m | polar stereo / WGS84 ellipsoid | PGC terms | moderate: DSM qualification |

Reserve: 12, tysfjord, Tysfjord granite fjord, Nordland, 68.10 N 16.25 E, KARTV 1 m DTM (held back to keep Norway at two core areas).

## Per-example records

| id | why it expresses E1 | natural-border set | land cover and burden | imagery |
|---|---|---|---|---|
| nordfjord_inner | deep trough arms below an ice-capped plateau, hanging valleys, sills | E3 fjell plateau; M-ALP-GM Jostedal ice cap massifs; E2 outer coast; SEA | farms on deltas, villages, roads on benches | S2 L2A, Landsat C2 |
| lyngen | fjord flanked by 1,500 m glaciated alpine peaks, cirque glaciers to sea level | M-ALP-GM Lyngen Alps; E2 outer skerries; E3 inland plateau | sparse settlement | S2, Landsat (late summer) |
| endicott_arm | 1,000-2,000 m walls, tidewater glacier heads, very long narrow arms | M-AND-GM Coast Mountains (continental-arc batholith); K3 icefield margin; SEA | wilderness; minimal human works | S2, Landsat |
| kenai_fjords | short steep fjords below an icefield, accretionary-margin rock | M-AND-GM or M-COL-GM Kenai Mountains (family to be confirmed); K3 Harding Icefield; F1 rocky headlands | wilderness | S2, Landsat |
| hood_canal | long glacial trough with a lower-wall east side and Olympic walls to the west | E2 Puget lowland; M-COL-GM Olympic Mountains (accretionary uplift); K1 drumlinized lowland | forest, shoreline homes | S2, Landsat |
| knight_inlet | over 100 km long trough with 2,000 m walls, glacier-fed head | M-AND-GM Coast Mountains; E3 upland remnants; SEA | logging roads on lower walls | S2, Landsat |
| fiordland_dusky | branching sounds with islands, steep forested walls, hanging valleys | M-COL-GM Fiordland massifs; E3 benches; F1 headlands | rainforest; no human works | S2, Landsat |
| loch_hourn | sea loch with a threshold, about 1,000 m walls, Caledonian bedrock | M-APP-UP eroded Caledonian uplands; E3 rough plateaux; E2 Sound of Sleat | moorland, very low burden | S2, Landsat |
| tempelfjorden | trough with a glacier at its head between flat-topped plateau mountains | E3 Svalbard plateau mountains; K3 glacier margins; E2 strandflat outward | tundra and rock; small settlements far off-core | S2, Landsat (snow-free scenes) |
| sermilik_east_greenland | ice-choked deep fjord system with 1,500 m walls and nunataks | K3 Greenland ice sheet margin; M-ALP-GM coastal alpine massifs; SEA | rock and ice; one settlement off-core | S2, Landsat |
| clyde_inlet_baffin | deep trough cut through a high plateau, sheer granite walls | E3 Baffin plateau; K3 ice caps; SEA (Baffin Bay) | tundra; one hamlet off-core | S2, Landsat |

## Explicit gaps

Update, 9 November: under the author's confidence-weighted DSM ruling, gap-fill candidates and fallbacks for this category are proposed in `DSM_GAP_FILL_SUPPLEMENT_2026-11-09.md` (approved 9 November); the gaps below are filled by those additions where EarthDEM public strips, GSI or another route in `TANDEMX_REPLACEMENT_SOURCING_2026-11-09.md` succeeds, and stand otherwise.

- **Chile and Patagonia:** Chilean fjords have no open bare-earth lidar; their temperate rainforest also excludes DSM use under the 9 Nov ruling (rock and ice only). Gap.
- **Antarctic Peninsula:** REMA 2 m DSM over rock and ice would be admissible under the ruling, but Antarctic fjord coasts are almost wholly ice-covered; deferred, recorded here.
- **Kamchatka and the Russian Pacific:** ArcticDEM covers parts north of about 60 N; not yet proposed.
- Fiordland and Knight Inlet are high-risk; if both fail, the Southern Hemisphere has no E1 member and the NE Pacific falls to three US areas.

Spread achieved (if the high-risk areas pass): five regions (Scandinavia, British Isles, the North Atlantic Arctic, the NE Pacific, the SW Pacific). Floor without the high-risk areas: four (Scandinavia, the Arctic, the NE Pacific, the British Isles if the Scottish tiles exist).

## DSM members under the 9 Nov ruling

sermilik_east_greenland, clyde_inlet_baffin (and the HRDEM northern mosaic, which is ArcticDEM-derived) are DSM examples admitted ONLY because the 9 November ruling allows fine stereo DSMs over unvegetated rock and ice. Each needs a vegetation mask, a void and blunder audit, an ellipsoid-to-geoid conversion record and DSM labelling in every downstream statistic. Low tundra on Baffin is treated as unvegetated for this purpose, as the author confirmed on 9 November; shrub tundra and forest stay masked out.

## Cross-category flags

- clyde_inlet_baffin and the E3 baffin_plateau footprint are separated by about 70 km; windows do not overlap.
- tempelfjorden and the E3 nordenskiold_land footprint are separated by about 70 km.
- nordfjord_inner and lyngen border the alpine glaciated-massif bank; the alpine roster uses Jotunheimen, not these footprints.

## Register delta

ARCTICDEM, NPI, LIDARBC, SCOT (all listed in the provider sheet).

## Order of execution on approval

1. Kartverket protocol and the two Norway areas (the archetype), Hood Canal (proven provider), the Alaska IfSAR pair.
2. Coverage checks for Fiordland, Knight Inlet and Loch Hourn; replace failures from the reserve and the gap list.
3. The ArcticDEM pair with the DSM qualification procedure above; the NPI licence check for Svalbard.
4. Water and ice masks; bathymetric sides only where a qualified survey exists (marine type L remains gated).
