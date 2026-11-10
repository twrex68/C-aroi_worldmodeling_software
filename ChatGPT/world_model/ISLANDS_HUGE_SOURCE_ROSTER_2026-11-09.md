# Huge islands (200,000 km2 and above): global source roster, 9 November 2026

**Status: APPROVED by the author on 9 November 2026** ("Approve both": the island rosters and the DSM gap-fill supplement). This releases discovery and acquisition attempts under the standing envelope; it is not qualification or terrain acceptance, and every per-source gate still runs before an area joins the qualified bank. Built on the structure confirmed in `ISLAND_TERRAIN_CLASS_FRAMEWORK_2026-11-09.md` (banks per size x latitude band, formation as a typed attribute). Approval authorizes discovery and acquisition attempts only; every per-source gate runs first. Providers: `TERRAIN_REFERENCE_PROVIDER_SHEET_2026-11-09.md`; border codes: splits record section 6 plus REEF and SHELF.

Cëaroi demand: 25 huge islands (12 tropical, 11 temperate, 2 polar; the largest 1,347,515 km2). Earth has only ten islands of this class: Greenland, New Guinea, Borneo, Madagascar, Baffin, Sumatra, Honshu, Victoria, Great Britain and Ellesmere. Every example below is therefore a fine window on one of them, plus a per-island organization record (hypsometry, coast-to-interior profile, drainage radiality, plateau share) at coarser support from the same source.

## Signature

Continental-scale islands: interior organization indistinguishable from continents at the window scale (full drainage hierarchies, multiple terrain types), with island-scale traits visible only in the organization record: coast-ward radial or asymmetric drainage, coastal-to-interior relief profiles, peripheral uplands or ice caps, and long indented coasts.

## Bank huge-P (subpolar and polar): 9 windows on 4 islands

| # | id | island | formation | centre (approx) | window | provider / lineage | DTM/DSM | native | CRS / datum | licence | risk | natural-border set |
|---|----|--------|-----------|------------------|--------|--------------------|---------|--------|-------------|---------|------|--------------------|
| 1 | greenland_kangerlussuaq | **Greenland (must-include)** | CONT (shield, ice sheet) | 67.00 N 50.50 W | +-25 km | ARCTICDEM | DSM over rock and tundra (9 Nov ruling) | 2 m | polar stereo / WGS84 ellipsoid | PGC terms | moderate | K3 ice-sheet margin; K2 outwash; H lakes; E1 Kangerlussuaq fjord head |
| 2 | greenland_nuussuaq | Greenland | CONT with flood basalt | 70.40 N 53.00 W | +-25 km | ARCTICDEM | DSM, rock and tundra | 2 m | as above | PGC terms | moderate | C1 basalt plateau scarps; E1 fjords; K3 glaciers; SEA |
| 3 | greenland_peary_land | Greenland | CONT (fold belt, ice-free north) | 82.40 N 30.00 W | +-25 km | ARCTICDEM | DSM, polar desert | 2 m | as above | PGC terms | moderate: very high latitude, imagery season | E3 dissected plateau; K3 ice caps; SEA (sea ice) |
| 4 | baffin_foxe_lowland | Baffin Island | CONT (platform lowland) | 67.50 N 75.00 W | +-25 km | ARCTICDEM | DSM, tundra | 2 m | as above | PGC terms | moderate | H lake-rich lowland; K1 till; SEA (Foxe Basin) |
| 5 | baffin_meta_incognita | Baffin Island | CONT (shield upland) | 62.80 N 68.00 W | +-25 km | ARCTICDEM (or HRDEM northern mosaic, same lineage) | DSM, tundra | 2 m | as above | PGC terms | moderate | E2 low skerry coast; M-APP-UP shield upland; K3 ice cap |
| 6 | victoria_shaler | Victoria Island | CONT (platform, Shaler Mountains) | 71.50 N 111.50 W | +-25 km | ARCTICDEM | DSM, tundra | 2 m | as above | PGC terms | moderate | C1 cuestas; K1 till; H lakes |
| 7 | victoria_wollaston_lowland | Victoria Island | CONT (platform lowland) | 70.00 N 115.00 W | +-25 km | ARCTICDEM | DSM, tundra | 2 m | as above | PGC terms | moderate | H lakes; K1 drumlinized till; SEA |
| 8 | ellesmere_hazen | Ellesmere Island | CONT (fold belt, Lake Hazen basin) | 81.80 N 71.00 W | +-25 km | ARCTICDEM | DSM, polar desert | 2 m | as above | PGC terms | moderate | K3 ice caps; A5 basin; M-COL-GM fold-belt ranges |
| 9 | ellesmere_fosheim | Ellesmere Island | CONT (sedimentary lowland and hills) | 79.80 N 85.00 W | +-25 km | ARCTICDEM | DSM, polar desert | 2 m | as above | PGC terms | moderate | E1 fjords; C1 plateau; SEA |

Spread: 4 islands, two regions (Greenland, the Canadian Arctic Archipelago); the polar band admits nothing else of this size. All DSM under the 9 Nov ruling (vegetation mask, void and blunder audit, geoid conversion record, DSM labels). Formation: all CONT, so no formation sub-bank is possible.

## Bank huge-M (temperate): 10 windows on 2 islands

| # | id | island | formation | centre (approx) | window | provider / lineage | DTM/DSM | native | CRS / datum | licence | risk | natural-border set |
|---|----|--------|-----------|------------------|--------|--------------------|---------|--------|-------------|---------|------|--------------------|
| 1 | england_lake_district | Great Britain, **England (must-include)** | CONT (Caledonian volcanic massif) | 54.50 N 3.10 W | +-20 km | EAUK | DTM lidar | 1 m | BNG / ODN | OGL v3 | low | M-APP-UP Pennines; M-ALP-MV-style glaciated valleys with ribbon lakes; A2 Solway lowland; SEA |
| 2 | england_salisbury_chalk | Great Britain, England | CONT (chalk downland and vales) | 51.20 N 1.90 W | +-20 km | EAUK | DTM lidar | 1 m | BNG / ODN | OGL v3 | low | A1 rolling chalk; G Avon valleys; A2 clay vales |
| 3 | england_north_york_moors | Great Britain, England | CONT (Jurassic upland plateau) | 54.40 N 0.90 W | +-20 km | EAUK | DTM lidar | 1 m | BNG / ODN | OGL v3 | low | C1 escarpment; F2 cliffed coast; A2 Vale of York |
| 4 | scotland_assynt | Great Britain, **Scotland (must-include)** | CONT (Lewisian gneiss, Torridonian outliers) | 58.15 N 5.05 W | +-20 km | SCOT | DTM lidar | 0.5-1 m | BNG / ODN | OGL v3 | moderate-high: coverage partial | E2 knock-and-lochan coast; E1 sea lochs; M-APP-UP inselberg peaks |
| 5 | scotland_southern_uplands | Great Britain, Scotland | ACC/CONT (accreted Lower Palaeozoic) | 55.40 N 3.20 W | +-20 km | SCOT | DTM lidar | 0.5-1 m | BNG / ODN | OGL v3 | moderate-high | M-APP-UP rounded uplands; G Tweed valley; A2 |
| 6 | wales_rhinogydd | Great Britain, Wales | CONT (Cambrian dome) | 52.85 N 3.95 W | +-20 km | WALES (DataMapWales lidar) | DTM lidar | 1 m | BNG / ODN | OGL v3 | moderate: new provider | M-APP-UP Snowdonia; F3 estuaries; SEA |
| 7 | honshu_sanriku | **Honshu, Japan (must-include)** | ARC (forearc uplands, ria coast) | 39.40 N 141.90 E | +-20 km | GSI (DEM5A where laser-surveyed) | DTM laser where present | 5 m | JGD2011 / T.P. | GSI terms | high: forested; only laser tiles qualify | F1 ria coast; M-APP-UP Kitakami uplands; SEA |
| 8 | honshu_boso | Honshu | ARC/ACC (forearc hills) | 35.20 N 140.10 E | +-20 km | GSI (DEM5A where present) | DTM laser where present | 5 m | JGD2011 / T.P. | GSI terms | high | A1 dissected hills; F2 cliffs; SEA |
| 9 | honshu_izu_peninsula | Honshu | ARC (Izu arc collision, volcanic peninsula) | 34.90 N 138.95 E | +-20 km | SHIZUOKA (VIRTUAL SHIZUOKA airborne lidar point cloud, ground class) | DTM from classified ground points | 16+ pts/m2, gridded 1 m | JGD2011 / T.P. | CC BY 4.0 | low-moderate: DTM gridding from points | J volcanoes and calderas; F2 sea cliffs; G short rivers; SEA |
| 10 | honshu_hyogo_tamba | Honshu | ACC (Tamba belt uplands of the Chugoku mountains) | 35.25 N 134.75 E | +-20 km | HYOGO (Hyogo prefecture open lidar DEM) | DTM lidar | 0.5-1 m | JGD2011 / T.P. | CC BY | low-moderate | M-APP-UP old rounded uplands; A5 small intermontane basins; G valleys |

Spread: 2 islands (the only temperate huge islands on Earth), seven regions within them. Formation pooled (CONT 5, ARC 3, ACC 2). Japan is a must-include (author, 9 November): the two prefectural-lidar windows are the reliable Honshu members; the two GSI windows qualify only on laser-surveyed tiles. Reserve: Midland Valley of Scotland, 55.95 N 3.80 W, SCOT.

## Bank huge-T (tropical): 9 DSM windows on 4 islands, plus the analogue set

The author ruled on 9 November (verbatim): "tropical dsm plus analogue build to provide largest cross set of data for generation". Huge-T therefore takes BOTH routes: fine tropical surface models, labelled DSM and canopy-corrected, and an analogue set drawn from the qualified banks. Neither route is bare earth; every statistic from this bank carries its route label.

**Route 1, tropical DSM windows:**

| # | id | island | formation | centre (approx) | window | provider / lineage | DTM/DSM | native | CRS / datum | licence | risk | natural-border set |
|---|----|--------|-----------|------------------|--------|--------------------|---------|--------|-------------|---------|------|--------------------|
| 1 | madagascar_central_highlands | **Madagascar (must-include)** | CONT (rifted microcontinent, volcanic massif) | 19.30 S 47.20 E | +-25 km | EARTHDEM public strips (fallback SPOT5HRS) | DSM, partly deforested grassland | 2 m (strips) | WGS84 / ellipsoidal (geoid conversion) | CC BY 4.0 | high: public-strip coverage to confirm | M-APP-UP lateritic uplands; J Ankaratra volcanic massif; G rice-valley floors |
| 2 | madagascar_east_escarpment | Madagascar | CONT (Great Escarpment, rainforest) | 21.50 S 47.40 E | +-25 km | EARTHDEM (fallback SPOT5HRS) | DSM, forested (canopy correction) | 2 m (strips) | as above | as above | high: coverage to confirm | C1 escarpment; A4 east-coast lowland; M-APP-UP plateau |
| 3 | madagascar_horombe | Madagascar | CONT (high grassland plateau, sandstone edges) | 22.30 S 45.50 E | +-25 km | EARTHDEM (fallback SPOT5HRS) | DSM, grassland | 2 m (strips) | as above | as above | high: coverage to confirm | A3 dry high plain; C2 sandstone canyons; C1 |
| 4 | papua_mamberamo_hills | New Guinea (Papua, Indonesia) | ACC/COL (foreland fold hills) | 2.60 S 138.00 E | +-25 km | DEMNAS | fused DSM (IfSAR, TerraSAR-X, ALOS), forested | about 8 m | WGS84 / EGM2008 | Indonesian government terms (to confirm) | moderate: registration | M-COL-FR fold-thrust front; G Mamberamo floodplain; A4 swamp lowland |
| 5 | papua_central_highlands | New Guinea (Papua, Indonesia) | COL (high cordillera, montane valleys) | 4.00 S 138.90 E | +-25 km | DEMNAS | fused DSM, forest and grassland | about 8 m | WGS84 / EGM2008 | as above | moderate | M-HIM-HI-like high hinterland; M-COL-MV intermontane valley; M-COL-GM summits |
| 6 | kalimantan_schwaner | Borneo (Kalimantan) | CONT (granite uplands) | 0.70 S 112.50 E | +-25 km | DEMNAS | fused DSM, forested | about 8 m | WGS84 / EGM2008 | as above | moderate | M-APP-UP rounded uplands; G river lowlands; H peat lakes |
| 7 | kalimantan_meratus | Borneo (Kalimantan) | ACC (ophiolitic range) | 2.50 S 115.50 E | +-25 km | DEMNAS | fused DSM, forested | about 8 m | WGS84 / EGM2008 | as above | moderate | M-COL-UP range; A4 swamp plain; G Barito lowland |
| 8 | sumatra_barisan | Sumatra | ARC (Barisan arc and fault valleys) | 1.00 S 100.90 E | +-25 km | DEMNAS | fused DSM, forest and farmland | about 8 m | WGS84 / EGM2008 | as above | moderate | J stratovolcanoes; M-AND-MV Sumatran-fault valleys; H caldera lake margins |
| 9 | sumatra_riau_lowland | Sumatra | CONT (peat and alluvial coastal plain) | 1.00 N 102.00 E | +-25 km | DEMNAS | fused DSM, forest and plantation | about 8 m | WGS84 / EGM2008 | as above | moderate: plantation canopy | A4 peat plain; G tidal rivers; SEA |

DSM procedure for this bank (proposed): canopy-height correction using an independent canopy product (for example GEDI or a published canopy-height map), with the correction and its uncertainty stored per cell; DSM and route labels on every statistic; void and blunder audit; ellipsoid or EGM2008 to local conversion recorded. Madagascar's fine route now depends on EarthDEM public-strip coverage, or a self-built SPOT-5 DSM if the author approves the install (TanDEM-X was withdrawn on 9 November; `TANDEMX_REPLACEMENT_SOURCING_2026-11-09.md`); until one is confirmed Madagascar enters only through the organization record below.

**Island-organization records (coarse support, all four islands):** hypsometry, coast-to-interior profile, drainage radiality and plateau share from FABDEM (forest- and building-removed Copernicus, about 30 m), with GLO-30 as fallback. This uses these 30 m products only at coarse organization scale, consistent with its 31 October "discovery context" status, never as fine texture; flagged for the author.

**Route 2, the analogue set (not counted toward the 7-15, listed for the cross set):**

| Analogue input | Source bank | What it supplies |
|---|---|---|
| Island organization of continental-scale islands | huge-M (Great Britain, Honshu) and huge-P (Greenland, Baffin, Victoria, Ellesmere) | coast-to-interior structure, peripheral upland patterns, drainage hierarchy at island scale |
| Tropical weathering and surface texture | medium-T (Island of Hawaii, Puerto Rico, Reunion, Grande Terre) and small-T (Maui, Kauai, Martinique, Guam and others) | tropical valley form, amphitheatre heads, karst, reef-fringed coasts, deep-weathering slopes |
| Tropical lowland forms | A4 wet coastal plains (Florida, Wide Bay) | swamp and peat-plain organization |

Spread (route 1): four islands, three regions (the Indian Ocean, the Sunda shelf, Melanesia). Formation pooled (CONT 5, ACC/COL 3, ARC 1).

## Cross-category flags

- greenland_kangerlussuaq is about 1,500 km from the E1 sermilik_east_greenland window; no reuse.
- baffin windows avoid the E1 clyde_inlet_baffin and E3 baffin_plateau footprints (over 300 km away).
- england_salisbury_chalk is about 66 km from the A4 somerset_levels centre; windows do not overlap. england windows avoid the A1 devon_rolling, A2 norfolk_till_plateau and the E/E3 Scottish footprints.

## Register delta

WALES (DataMapWales lidar, Welsh Government, OGL v3), HYOGO, SHIZUOKA, ARCTICDEM, SCOT, DEMNAS (Indonesia BIG), EARTHDEM (public subset), SPOT5HRS (only if the install is approved), FABDEM and GLO30 (organization records only).
