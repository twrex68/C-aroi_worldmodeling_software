# DSM gap-fill supplement to the 9 November rosters

**Status: APPROVED by the author on 9 November 2026** ("Approve both": the island rosters and the DSM gap-fill supplement). This releases discovery and acquisition attempts under the standing envelope; it is not qualification or terrain acceptance, and every per-source gate still runs before an area joins the qualified bank. Each addition now belongs to its category bank as a DSM-route member. The weighting formula in `TOPOGRAPHIC_CONFIDENCE_WEIGHTING_2026-11-09.md` remains a proposed implementation for the author's check before any pooled statistic is computed. These are additions made possible by the author's 9 November confidence-weighted DSM ruling (`TOPOGRAPHIC_CONFIDENCE_WEIGHTING_2026-11-09.md`): vegetated fine satellite or photogrammetric surface models accepted for geographic variation, with confidence marked by vegetation amount and influence weighted against better sources. They fill the continental gaps each roster recorded. The approved plains, fjord and alpine core rosters are preserved; the approved additions join their category banks as DSM-route candidates, with qualification still required. Every bank stays within 7-15.

Expected tiers (T1 bare to T6 jungle) and grades (A/B/C) are proposal-time estimates from known land cover; the discovery round measures them per cell. TanDEM-X was withdrawn on 9 November (the author: DLR approves only two 250,000 km2 collections and a personal project is unlikely to qualify). Unless stated, each addition now follows the source search order in `TANDEMX_REPLACEMENT_SOURCING_2026-11-09.md`: an open local DTM where one exists, then EarthDEM public 2 m strips, then regional stereo products, then a self-built SPOT-5 stereo DSM (install approved 9 November), else a FABDEM organization record. Public-strip coverage per footprint is now the supplement's main risk.

## Plains

| Category | id | region | centre (approx) | half-width | expected tiers / grade | why it adds variety | natural-border set |
|---|---|---|---|---|---|---|---|
| A2 lowland | rolling_pampa_pergamino | rolling Pampa, Argentina (S. America) | 33.90 S 60.60 W | 20 km | T2-T3 cropland / A-B | the world's classic loess lowland plain; Argentina had no open lidar | A1 dissected margins; G Parana tributaries; A4 Salado depression |
| A2 lowland | poltava_lowland | Dnieper left-bank lowland (Europe, Ukraine) | 49.60 N 34.00 E | 20 km | T2-T3 cropland / A-B | East European steppe lowland, a recorded gap | G Dnieper terraces; A1 ravine-dissected edges |
| A2 lowland | gezira_plain | Gezira clay plain (Africa, Sudan) | 14.40 N 33.30 E | 20 km | T1-T3 irrigated and bare / A | first African lowland plain; extremely low gradient | G Blue and White Nile; A3 dry plains |
| A3 dry highland | santa_cruz_steppe | Patagonian steppe tablelands (S. America) | 49.00 S 70.00 W | 20 km | T2 steppe / A | the recorded Patagonian gap | C1 basalt mesetas; H endorheic pans; D glacial-outwash terraces |
| A3 dry highland | konya_plain | Konya high plain (Asia, Turkey) | 37.90 N 32.70 E | 20 km | T2-T3 steppe and cropland / A-B | the recorded Anatolian gap; endorheic high plain | H Tuz-type salt flats; J volcanic cones; M-COL-UP Taurus front |
| A3 dry highland | mongolian_steppe | central Mongolian steppe plateau (Asia) | 46.30 N 103.50 E | 20 km | T2 steppe / A | the recorded Central Asian gap | M-APP-UP Khangai foothills; H lakes; A5 basins |
| A3 dry highland | free_state_highveld | Free State highveld (Africa, South Africa) | 28.30 S 26.80 E | 20 km | T2-T3 grass and crops / A-B | the recorded Highveld gap; pans | H pans; C1 dolerite-capped koppies; G Vaal tributaries |
| A4 wet coastal | mozambique_coastal_plain | southern Mozambique coastal plain (Africa) | 25.00 S 33.60 E | 20 km | T3-T4 savanna, crops, wetland / B-C | first African wet coastal plain | F3 dune coast; G Limpopo floodplain; H interdune lakes |
| A4 wet coastal | rgs_coastal_plain | Rio Grande do Sul coastal plain (S. America, Brazil) | 31.00 S 50.80 W | 20 km | T2-T3 grass, rice, wetland / A-B | a second South American wet coastal plain on a lagoon barrier | F3 barrier; H Lagoa dos Patos margins; A2 |
| A5 mountain plains | bolivian_altiplano | northern Altiplano basin floor (S. America) | 17.30 S 68.20 W | 15 km | T1-T2 sparse puna / A | the recorded Andean altiplano gap | M-AND-GM Cordillera Real; H Titicaca-basin lakes; D fans |
| A5 mountain plains | nagqu_basin | Tibetan intermontane basin, Nagqu (Asia) | 31.30 N 91.90 E | 15 km | T2 alpine steppe / A | the recorded Tibetan gap | M-HIM-MP Tibetan plateau; H lakes; D fans |

Resulting counts: A2 12, A3 14, A4 12, A5 10. Regions gained: Africa in A2, A3 and A4; South America in A3 and A5; Asia in A3 and A5; Eastern Europe in A2.

## Fjords

| Category | id | region | centre (approx) | half-width | expected tiers / grade | why it adds variety | natural-border set |
|---|---|---|---|---|---|---|---|
| E1 deep fjord | seno_eyre | Seno Eyre and the Southern Patagonian Icefield edge (S. America, Chile) | 49.20 S 74.00 W | 25 km | T1 rock and ice, T5 forest on lower walls / B | first Southern Hemisphere tidewater-glacier fjord | K3 icefield margin; M-AND-GM; SEA |
| E1 deep fjord | reloncavi | Estuario de Reloncavi (S. America, Chile) | 41.70 S 72.40 W | 25 km | T5 temperate rainforest / C | a forested northern Patagonian fjord | M-AND-GM volcanoes; G river heads; E2 inner sea |
| E2 low fjard | chonos_archipelago | Chonos archipelago (S. America, Chile) | 45.30 S 74.00 W | 20 km | T4-T5 forest and bog / C | first Southern Hemisphere skerry archipelago | E1 channels; F1; SEA |
| E3 backland | lago_buenos_aires_meseta | Meseta del Lago Buenos Aires (S. America, Argentina) | 46.80 S 71.20 W | 25 km | T1-T2 basalt and steppe / A | Southern Hemisphere glaciated plateau above a glacial trough lake | E1-like troughs; H glacial lake; A3 steppe |

Resulting counts: E1 13, E2 11, E3 11. Southern Hemisphere candidates for all three fjord categories are listed in this supplement (the rosters point here); the qualified coverage gap remains open until acquisition and qualification succeed.

## Alpine

| Category | id | region | centre (approx) | half-width | expected tiers / grade | why it adds variety | natural-border set |
|---|---|---|---|---|---|---|---|
| Alpine uplands | kiso_uplands | Kiso Mountains foothills (Asia, Japan) | 35.80 N 137.60 E | 20 km | GSI DEM5B/5C photogrammetric, T5 forest / C | first Asian member; forested alpine uplands | M-ALP-GM Kiso and Hida ranges; M-ALP-MV Kiso valley; A5 Ina basin |

Status change for an approved member: tateyama_hida (alpine glaciated massifs) is now admissible on GSI photogrammetric products with confidence marks (T1-T2 above treeline, T5 below), so its risk drops from high to moderate. Resulting counts: alpine glaciated massifs 11 (unchanged), alpine valley 9 (unchanged), alpine uplands 9.

## Islands (rosters and these additions approved 9 November)

| Bank | id | island | formation | centre (approx) | expected tiers / grade | why it adds variety |
|---|---|---|---|---|---|---|
| medium-T | viti_levu | Viti Levu, Fiji | ARC/ACC | 17.80 S 178.00 E | T3-T6 grass and rainforest / C | a Melanesian arc-composite island with a windward/leeward contrast |
| medium-T | jamaica_blue_mountains | Jamaica | ACC and CARB | 18.10 N 76.60 W | T5-T6 forest / C | a Caribbean range and karst island beyond Puerto Rico |
| medium-M | crete_white_mountains | Crete | ACC (forearc uplift) | 35.30 N 24.00 E | T2-T3 scrub / A-B | the recorded Mediterranean gap; gorges and karst plateaus |
| medium-M | chiloe | Chiloe | ACC | 42.60 S 73.90 W | T4-T5 forest and pasture / C | a Southern Hemisphere temperate medium island |
| small-T | mauritius | Mauritius | HS | 20.25 S 57.55 E | T3 cane fields, T5 forest / B-C | an old eroded Indian Ocean shield with a plateau |
| small-T | tahiti_nui | Tahiti | HS | 17.65 S 149.45 W | T5-T6 forest / C | a young high Polynesian shield with deep radial valleys |

Resulting counts: medium-T 10, medium-M 12, small-T 13.

Status changes for island members already listed: every Japanese GSI-route member (Honshu Sanriku and Boso, Hokkaido Daisetsuzan, Kyushu Kirishima, Shikoku, Sado, Yakushima, Okinawa) is now admissible on GSI photogrammetric products with confidence marks (mostly T4-T5, grade C), so none depends solely on laser tiles. The tropical huge and large banks keep their DSM routes and now carry tier marks in place of the earlier rock-and-ice limit.

## Fallbacks for high-risk approved members

If an approved lidar member fails discovery, an EarthDEM public-strip (or GSI photogrammetric) window on the same footprint may replace it as a marked DSM member rather than dropping it: fiordland_dusky (T5), knight_inlet (T1/T5), wapta_rockies (T1-T4), arthurs_pass (T1-T5), matukituki (T2-T4), bow_valley (T3-T5), vancouver_strathcona (T4-T5). Using a fallback needs no new footprint approval, only a record in the qualification note.

## Register delta

EARTHDEM (public subset, the main gap-fill route), HAITIDTM, LIPAD, IEOPEN, SPOT5HRS (install approved), FABDEM (organization records), ESA WorldCover, ETH Global Canopy Height 10 m, Meta/WRI 1 m canopy height, GEDI L2A.

## Order of execution on approval

1. Discovery: list the EarthDEM public strips (and LiPAD, Haiti DTM and HMA8 coverage) over every footprint, record which members have a fine route, and present any footprint moves for re-approval (`TANDEMX_REPLACEMENT_SOURCING_2026-11-09.md`).
2. Acquire cover and canopy-height layers for each footprint and build the tier and sigma grids before any statistic is taken.
3. Qualify each member with its marks and report its effective weight beside every pooled statistic.
