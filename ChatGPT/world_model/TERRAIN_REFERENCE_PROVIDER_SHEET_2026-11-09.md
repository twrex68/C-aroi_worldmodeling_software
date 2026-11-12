**9 November integration clarification:** provider rows below retain proposal-time source descriptions. The later vegetation-aware DSM ruling supersedes any rock/ice-only eligibility wording: vegetated fine DSM candidates can add geographic variety with confidence marked and influence weighted against better sources. Numerical tiers and weighting remain proposed; no provider or footprint is qualified by this sheet.

# Terrain reference provider sheet, 9 November 2026

Shared per-provider facts for every category roster dated 9 November (`*_SOURCE_ROSTER_2026-11-09.md`). Rosters cite providers by the codes below and repeat the datum, resolution and licence per example; this sheet holds the lineage, access and verification detail once. It is a proposal-time record: every value marked "to confirm" is checked in the discovery round (provider metadata, native support, datum, land cover; owner-run, failures retained) before any area joins a qualified bank.

Status words: **proven** = reached and delivered in a project run; **reachable** = discovery round 1 (commit a64c9cc82) reached the provider; **failed r1** = round 1 probe failed, retained; **web-checked** = facts checked by this session's web search on 9 Nov (sources listed at the end); **unverified** = session knowledge only, confirm in discovery.

## Providers already in the living register

| Code | Provider and product | Lineage | Native support | CRS / vertical datum | Licence | Access status and risk |
|---|---|---|---|---|---|---|
| US3DEP-L | USGS 3DEP lidar-derived DEM | bare-earth lidar DTM | 1 m (1/3 arc-second seamless as context) | NAD83 UTM / NAVD88 (GEOID18 or as tile metadata states) | public domain | proven (Nebraska, Kansas, Georgia). Export URLs embed per-neighbourhood mosaic rules: lock raster IDs per area (the round-1 Iowa empty export). |
| US3DEP-IFSAR | USGS 3DEP Alaska IfSAR DTM | radar-derived DTM, vegetation and structures modelled out | 5 m | NAD83 Albers / NAVD88 per a USGS product sheet; current metadata to confirm | public domain | web-checked: bare-earth DTM, about 3 m vertical at 90 percent on 0-10 degree slopes; weaker than lidar on steep walls; over glaciers the "ground" is the ice surface. |
| LINZ | LINZ Data Service, NZ regional lidar 1 m DEMs | bare-earth lidar DTM | 1 m | NZTM2000 / NZVD2016 | CC BY 4.0 | reachable. Southland 2020-2024 capture is complete (web-checked); Fiordland interior and main-divide coverage NOT confirmed. |
| ELVIS | Geoscience Australia ELVIS, state lidar DEMs | bare-earth lidar DTM | 1-5 m by survey | GDA94/GDA2020 MGA / AHD | CC BY 4.0 per dataset (confirm per survey) | reachable; patchwork coverage, pick covered tile sets. |
| IGNFR | IGN France RGE ALTI 1 m and LiDAR HD MNT | lidar DTM (LiDAR HD 0.5 m); RGE ALTI mixes lidar and image correlation outside lidar zones | 0.5-1 m | Lambert-93 / NGF-IGN69 | Licence Ouverte Etalab 2.0 | reachable. Prefer LiDAR HD MNT where delivered; record the RGE ALTI source mask per area. |
| EAUK | Environment Agency National LiDAR Programme DTM | bare-earth lidar DTM | 1 m | OSGB36 BNG / ODN | OGL v3 | reachable; England only. |
| PNOA | IGN Espana MDT02/MDT05 from PNOA-LiDAR | bare-earth lidar DTM | 2 m / 5 m | ETRS89 UTM / orthometric REDNAP (EGM08-REDNAP) | CC BY 4.0 | prior outer requests failed HTTP 500 (Cordoba, Guadalete); bounded retries. |
| AHN | AHN4 maaiveld DTM | bare-earth lidar DTM | 0.5 m | RD New / NAP | CC0 | unverified this round; heavy human works, exclusions mandatory. |
| SWISS | swisstopo swissALTI3D | lidar DTM (stereo above some glaciers) | 0.5 m / 2 m | LV95 / LN02 | free OGD, attribution | unverified this round. |
| KARTV | Kartverket national detailed elevation model (NDH) DTM | bare-earth lidar DTM | 1 m | EUREF89 UTM33 / NN2000 | CC BY 4.0 | unverified this round; carries the project's Norway history. |
| HRDEM | NRCan HRDEM (and its 1 m mosaic) | lidar DTM in the south; **north of the lidar footprint the mosaic is ArcticDEM-derived DSM** | 1-2 m | NAD83(CSRS) / CGVD2013 | OGL Canada | unverified this round; check the per-tile source flag, DSM tiles fall under the 9 Nov above-treeline ruling only. |
| GSI | GSI Japan fundamental geospatial DEM | DEM5A laser (mostly urban areas, web-checked); DEM5B/5C photogrammetric; DEM10B contour-derived | 5 m / 10 m | JGD2011 / T.P. | GSI terms, attribution | failed r1 (registration workflow). Mountain areas are mostly 5C/10B: forested slopes do not qualify as bare earth; above-treeline photogrammetry only under the 9 Nov ruling. |
| GUGIK | GUGiK NMT from ISOK lidar | bare-earth lidar DTM | 1 m | PL-1992 / PL-EVRF2007-NH (older tiles PL-KRON86-NH) | free reuse | failed r1 (WCS protocol). |
| URUY | IDE Uruguay national MDT | photogrammetric terrain model (national flight 2017-2018, to confirm) | about 2.5 m (to confirm) | SIRGAS-ROU98 UTM 21S / heights per the LP-E024 record (EGM2008) | Uruguay open data licence (to confirm) | delivery quality pending (LP-E024 anchor). |
| GEOSGB | Brazil GeoSGB | geology context only | n/a | n/a | open | not an elevation source. |
| NGI | South Africa NGI standards | specifications route; no open fine national DTM known | n/a | n/a | n/a | gap for qualification. |

## Providers proposed for the register (register delta)

| Code | Provider and product | Lineage | Native support | CRS / vertical datum | Licence | Status and risk |
|---|---|---|---|---|---|---|
| NLSFI | National Land Survey of Finland elevation model 2 m | bare-earth lidar DTM | 2 m | ETRS-TM35FIN / N2000 | CC BY 4.0 | unverified; named in the brief as a known candidate. |
| LMSE | Lantmateriet Markhojdmodell Nedladdning grid 1+ | bare-earth lidar DTM | 1 m | SWEREF 99 TM / RH 2000 | **conflicting**: third-party sources say open (CC0); a Lantmateriet fee schedule lists it as a paid download | web-checked product; licence must be confirmed from the product page before any Swedish area is proposed for acquisition. |
| SCOT | Scottish Remote Sensing Portal, LiDAR for Scotland phases 1-6 DTM | bare-earth lidar DTM | 0.5-1 m by phase | OSGB36 BNG / ODN | OGL v3 (phase 2 LAZ non-commercial) | web-checked: coverage is partial (phases 2011-2022, phase 5 edge artifacts); tile check per area. |
| TIRIS | Land Tirol DGM (second full ALS flight 2017-2023) | bare-earth lidar DTM | 0.5 m GeoTIFF / 1 m XYZ | to confirm (Austrian GK/ETRS89; heights GHA) | free download; formal licence to confirm on data.gv.at | web-checked: free download confirmed, licence wording not. |
| NPI | Norwegian Polar Institute Svalbard DTM 5 | photogrammetric terrain model over largely unvegetated terrain | 5 m (partial coverage, growing) | to confirm | "no conditions apply" in one record field, "other restrictions" in another | web-checked; licence to confirm. The 20 m merged model is context only. |
| LMI | Landmaelingar Islands IslandsDEM | ArcticDEM-derived stereo DSM, edited | 2 m | ISN2016 / national heights (to confirm) | open (to confirm) | DSM: admitted only under the 9 Nov above-treeline ruling (Iceland is largely treeless). |
| ARCTICDEM | Polar Geospatial Center ArcticDEM mosaic | stereo DSM | 2 m | polar stereographic / WGS84 ellipsoidal heights (geoid conversion required) | PGC terms, attribution | DSM: admitted only over unvegetated rock and ice under the 9 Nov ruling; per-example vegetation mask and void/blunder audit. |
| HMA8 | NASA NSIDC HMA_DEM8m_MOS v1 | stereo DSM mosaics of glacier and snow areas | 8 m | WGS84 | openly shared, Earthdata Login | web-checked; Himalayan family; 8 m is finer than the 25 m retained target but must pass effective-support checks. |
| DEMNAS | Indonesia BIG DEMNAS national DEM | fused surface model (IfSAR, TerraSAR-X, ALOS PALSAR, mass points) | about 8 m (0.27 arc-second) | WGS84 / EGM2008 | Indonesian government terms (to confirm); registration download | unverified; admitted with per-cell confidence tiers under the 9 Nov confidence-weighted DSM ruling (first used for the tropical huge and large islands), canopy-corrected and DSM-labelled. |
| TANDEMX | DLR TanDEM-X DEM 12 m | X-band InSAR surface model | 12 m | WGS84 / ellipsoidal | science licence by DLR proposal | **WITHDRAWN 9 Nov** (author: DLR approves only two 250,000 km2 collections; a personal project is unlikely to qualify). Replaced per `TANDEMX_REPLACEMENT_SOURCING_2026-11-09.md`. |
| EARTHDEM | Polar Geospatial Center EarthDEM, public subset | stereo DSM strips | 2 m | WGS84 / ellipsoidal | CC BY 4.0 (public strips on the AWS open-data registry); the full set is US-government-funded users only | web-checked; 60 N to 60 S excluding Alaska, Greenland, Kamchatka; only part is public, so coverage is checked per footprint. The main gap-fill route. |
| HAITIDTM | Haiti national lidar DTM (World Bank 2014-2016), via OpenTopography | bare-earth lidar DTM | 1.5 m | to confirm | open (to confirm; source HaitiData.org) | web-checked; about 29,239 km2, essentially all of Haiti. |
| LIPAD | Philippines DREAM / Phil-LiDAR LiPAD portal | lidar DTM and DSM | 1 m | to confirm | request-based licence (credit required) | web-checked; river basins across the Philippines; personal access to confirm. |
| SPOT5HRS | SPOT-5 HRS stereo via CNES SPOT World Heritage, DSM built by the project | stereo DSM | about 10-20 m | WGS84 | free non-commercial; derived DEMs must contain no imagery | raw HRS level 1A stereo confirmed free (GEODES MUSCATE_Spirit_SPOT5_1A, about 50 m initial geolocation); install APPROVED 9 Nov, Ames Stereo Pipeline in WSL2 per `STEREO_PIPELINE_INSTALL_RUNBOOK_2026-11-09.md`. |
| FABDEM | FABDEM (forest- and building-removed Copernicus GLO-30) | approximate bare-earth correction of a 30 m DSM | about 30 m | WGS84 / EGM2008 | CC BY-NC-SA 4.0 | organization records only unless the author rules otherwise; not fine grain. |
| GLO30 | Copernicus DEM GLO-30 | surface model | about 30 m | WGS84 / EGM2008 | Copernicus licence | discovery context (31 Oct) and coarse island-organization records only (huge-T, large-T); never fine texture. |
| HYOGO | Hyogo prefecture open lidar (full-prefecture point cloud, DEM, DSM) | bare-earth lidar DTM | 0.5 m / 1 m | JGD2011 / T.P. | CC BY (web-checked for the 1 m DEM; confirm for 0.5 m) | web-checked; geospatial.jp CKAN dataset 2010-2018-hyogo-geo-dem. Japan must-include route (Honshu, Awaji). |
| SHIZUOKA | VIRTUAL SHIZUOKA airborne lidar point cloud (Shizuoka prefecture) | classified point cloud; DTM gridded from ground class | 16+ pts/m2 | JGD2011 / T.P. | CC BY 4.0 | web-checked; full prefecture by fiscal 2023, AWS open-data mirror. Japan must-include route (Izu peninsula). |
| LIDARBC | GeoBC LidarBC open lidar portal | bare-earth lidar DTM | about 1 m (to confirm) | to confirm (NAD83(CSRS) / CGVD2013 expected) | OGL-BC | web-checked licence; coverage of remote coastal inlets not confirmed. |
| NSLIDAR | Nova Scotia provincial lidar (also within HRDEM) | bare-earth lidar DTM | 1 m | NAD83(CSRS) / CGVD2013 | open (to confirm) | unverified. |
| ONTLIDAR | Ontario GEOHub lidar DTM | bare-earth lidar DTM | 0.5-1 m | NAD83(CSRS) / CGVD2013 | OGL Ontario (to confirm) | unverified. |
| INEGI | INEGI Mexico lidar-derived DEM, terrain variant | lidar DTM, partial national coverage | 5 m | ITRF2008 / national heights (to confirm) | INEGI free-use terms | unverified; coverage of the chosen plain is the main risk. |
| ICGC | Institut Cartografic i Geologic de Catalunya lidar DTM | bare-earth lidar DTM | 2 m (to confirm) | ETRS89 UTM31 / Alicante (REDNAP) | CC BY 4.0 (to confirm) | unverified; cross-border pairs with IGNFR need a datum seam check. |
| SAGIS | Land Salzburg DGM | bare-earth lidar DTM | 1 m (to confirm) | to confirm | open status to confirm | unverified; high risk. |
| MASE | Italy national geoportal lidar (environment ministry) | lidar DTM | 1-2 m | to confirm | download restricted, WMS view | high risk; propose only as a reserve. |
| BBDGM | Brandenburg LGB DGM1 | bare-earth lidar DTM | 1 m | ETRS89 UTM33 / DHHN2016 | dl-de licence (to confirm) | reserve only (A2). |
| IEOPEN | Geological Survey Ireland, Open Topographic Lidar Data (data.gov.ie) | lidar DTM | about 1-2 m (to confirm) | ITM / Malin Head | open (to confirm) | web-checked provider; coverage partial. Earlier rosters called this provider IEGSI (provider then unidentified); IEGSI is retired. |
| WALES | Welsh Government DataMapWales national lidar | bare-earth lidar DTM | 1 m (to confirm) | OSGB36 BNG / ODN | OGL v3 (to confirm) | unverified; used by huge-M wales_rhinogydd and small-M anglesey. |
| DKDHM | Danish Agency for Data Supply and Infrastructure, DHM terrain model (Dataforsyningen) | bare-earth lidar DTM | 0.4 m | ETRS89 UTM32/33 / DVR90 | open (to confirm) | unverified; used by small-P bornholm and the A4 reserve tondermarsk. |
| EELB | Estonian Land Board (Maa-amet) lidar elevation model | bare-earth lidar DTM | 1 m (to confirm) | L-EST97 / EH2000 | open (to confirm) | unverified; used by medium-P saaremaa. |
| NCGOV | Government of New Caledonia geographic data service (georep.nc) lidar terrain model | lidar DTM | to confirm | RGNC91-93 / NGNC (to confirm) | to confirm | unverified, high risk; used by medium-T grande_terre_nc. |
| PEILIDAR | Prince Edward Island provincial lidar | bare-earth lidar DTM | 1 m (to confirm) | NAD83(CSRS) / CGVD2013 | open (to confirm) | unverified; used by medium-M prince_edward_island. |
| QCLIDAR | Quebec government provincial lidar terrain models (Donnees Quebec) | bare-earth lidar DTM | 1 m (to confirm) | NAD83(CSRS) / CGVD2013 | CC BY 4.0 (to confirm) | unverified; used by medium-M anticosti. |
| REMA | Polar Geospatial Center Reference Elevation Model of Antarctica | stereo DSM | 2 m | polar stereographic / WGS84 ellipsoidal | open, attribution | named as an Antarctic route in the confidence scheme and the E1 gap note; no current roster member uses it. |

## Confidence inputs for DSM-route examples (9 Nov confidence-weighted ruling)

| Code | Product | Use | Licence |
|---|---|---|---|
| WORLDCOVER | ESA WorldCover 10 m land cover | vegetation tier per cell | CC BY 4.0 |
| ETHCH | ETH Global Canopy Height 10 m (Lang et al. 2023) | canopy-height bias correction and its uncertainty | CC BY 4.0 |
| METACH | Meta/WRI global canopy height 1 m | finer canopy correction where it covers | CC BY 4.0 |
| GEDI | NASA GEDI L2A footprints | independent ground and canopy checks | open |

Scheme: `TOPOGRAPHIC_CONFIDENCE_WEIGHTING_2026-11-09.md`.

## Scientific imagery (every example)

Sentinel-2 L2A (10 m, Copernicus open licence) as primary and Landsat Collection 2 Level-2 (30 m, public domain) as secondary, per the register. High-latitude examples (Svalbard, Greenland, Baffin) need snow-free late-summer scenes; Sentinel-2 covers to 84 N. US examples may add NAIP as context only (not in the register; listed here as an optional delta).

## Sources checked on 9 November

- Lantmateriet grid 1+: https://lantmateriet.se/en/geodata/our-products/product-list/terrain-model-download-grid-1 ; fee schedule https://lm.se/globalassets/geodata/geodataprodukter/avgifter_och_leveransinformation_for_geodata.pdf ; https://help.emd.dk/mediawiki/index.php/Swedish_Elevation_Model
- LINZ Southland: https://maps.es.govt.nz/image/rest/services/LiDAR/Southland_2021_2023_NZVD2016_DEM/ImageServer/info/iteminfo ; https://www.spatialsource.com.au/?p=41788
- NPI Svalbard DTM 5: https://www.geonorge.no/geonetworktest/srv/api/records/010bfb4a-65aa-4d30-aba9-7d090a432df7
- Scottish lidar: https://remotesensingdata.gov.scot/about ; https://spatialdata.gov.scot/geonetwork/srv/api/records/4b8b5236-5620-4d5c-8b8e-cd79b578d633 ; https://community.openstreetmap.org/t/scottish-lidar-data/138813
- HMA 8 m: https://nsidc.org/data/HMA_DEM8m_MOS/versions/1
- South Tyrol 0.5 m DTM (elevation range 144-2,060 m, so it does not reach high massifs): https://geonetwork1.civis.bz.it/geonetwork/srv/api/records/p_bz:Elevation:DigitalTerrainModel-0.5m
- Tirol DGM: https://tirol.gv.at/sicherheit/geoinformation/geodaten-tiris/laserscandaten
- LidarBC: https://www2.gov.bc.ca/gov/content/data/geographic-data-services/topographic-data/lidarbc
- Alaska IfSAR: https://catalog.data.gov/dataset/5-meter-alaska-digital-elevation-models-dems-usgs-national-map-3dep-downloadable-data-coll ; https://www.nauticalcharts.noaa.gov/hsrp/meetings/juneau-2018/amec-materials/usgs-ifsar-interferometric-synthetic-aperture-radar.docx
- TanDEM-X replacements (EarthDEM, Haiti, LiPAD, Ireland, SPOT World Heritage): see `TANDEMX_REPLACEMENT_SOURCING_2026-11-09.md`, section 6.
- GSI 5 m product codes: https://www.gsi.go.jp/common/000254433.pdf
- Hyogo open lidar: https://zenn.dev/boiledorange73/articles/0028-qgis-hyogo1mdem ; https://www.geospatial.jp/ckan/dataset/2010-2018-hyogo-geo-dem
- VIRTUAL SHIZUOKA: https://registry.opendata.aws/virtual_shizuoka/ ; https://www.pref.shizuoka.jp/machizukuri/1049255/1052183.html
