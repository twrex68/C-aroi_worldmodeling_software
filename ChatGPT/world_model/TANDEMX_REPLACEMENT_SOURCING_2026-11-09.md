# Replacing TanDEM-X: source search order for the DSM-route members, 9 November 2026

**Status: replacement routes PROPOSED; the approved footprints are unchanged except where marked "footprint change, needs re-approval".** Documents only.

## 1. The author's instruction (9 November, verbatim)

"find another source, DLR TanDEM-X 12 m will only approve for two collections of 250,000 km2 and it is unlikely we will get approval for a personal project"

TanDEM-X 12 m is therefore withdrawn as a planned route everywhere it appeared (the DSM gap-fill supplement, the tropical huge and large island banks, the confidence scheme and the fallbacks for high-risk lidar members).

## 2. What replaces it (checked by web search, 9 November)

| Code | Source | What it is | Support | Coverage | Access and licence | Fit |
|---|---|---|---|---|---|---|
| EARTHDEM | Polar Geospatial Center EarthDEM, public subset | stereo DSM strips from commercial imagery | 2 m | land 60 N to 60 S (Alaska, Greenland, Kamchatka excluded); **only a portion is public** | public strips on the AWS open-data registry, CC BY 4.0; the full set is restricted to US-government-funded users | the direct replacement for most members, IF public strips cover the footprint; coverage must be checked strip by strip in discovery |
| HAITIDTM | Haiti national lidar DTM (World Bank, 2014-2016), redistributed by OpenTopography | bare-earth lidar DTM | 1.5 m | about 29,239 km2: essentially all of Haiti | open via OpenTopography (source HaitiData.org); licence wording to confirm | a true bare-earth source for Hispaniola, better than any DSM |
| LIPAD | Philippines DREAM / Phil-LiDAR LiPAD portal | lidar DTM and DSM | 1 m | river basins and floodplains across the Philippines (upland coverage partial) | request through the portal; licence requires credit and restricts ownership claims; personal access to confirm | bare-earth route for Luzon and Mindanao where flown |
| IEOPEN | Ireland Open Topographic Lidar Data (Geological Survey Ireland, data.gov.ie) | lidar DTM | about 1-2 m | partial national coverage | open (licence to confirm) | resolves the earlier "IEGSI (to identify)" provider for Connemara and Wicklow |
| HMA8, ARCTICDEM, REMA, DEMNAS, GSI | as in the provider sheet | stereo or national | 2-8 m | regional | open or registration | unchanged |
| SPOT5HRS | SPOT-5 HRS stereo imagery through the CNES SPOT World Heritage programme, with a self-built stereo DSM | stereo DSM produced by the project | about 10-20 m (published HRS accuracy about 10 m at 90 percent on slopes under 20 percent) | near-global archive 2002-2015 | free for non-commercial use; derived DEMs must contain no imagery; raw level 1A HRS stereo confirmed free (GEODES collection MUSCATE_Spirit_SPOT5_1A) | install approved 9 November: Ames Stereo Pipeline in WSL2 (`STEREO_PIPELINE_INSTALL_RUNBOOK_2026-11-09.md`) |
| FABDEM / GLO30 | FABDEM (forest- and building-removed Copernicus 30 m) and Copernicus GLO-30 | 30 m global; FABDEM is an approximate bare-earth correction | about 30 m | global | FABDEM CC BY-NC-SA 4.0 (non-commercial; fits a personal project), GLO-30 Copernicus licence | coarser than the 25 m retained target, so NOT "fine grain"; usable only for coarse organization records unless the author rules otherwise |

There is no single open global replacement: EarthDEM's public subset is patchy, and everything else is regional.

## 3. Search order per DSM-route member

For each member: (1) an open bare-earth lidar or photogrammetric DTM in that place (HAITIDTM, LIPAD, IEOPEN, INEGI, GSI, national portals); (2) EarthDEM public strips covering the footprint; (3) a regional stereo DSM (HMA8, DEMNAS, ArcticDEM, REMA); (4) a self-built SPOT-5 HRS DSM, only (install approved 9 November); (5) otherwise the member enters through a coarse organization record only (FABDEM preferred over GLO-30 because it removes canopy and buildings) and is flagged as not meeting the fine-texture bar.

**Footprint flexibility (proposed):** where EarthDEM public strips exist near but not on an approved footprint, the footprint may move within the same landscape to where strips exist. Any move is recorded with its distance and presented for re-approval before acquisition.

## 4. Member-by-member mapping

| Member | Bank | New primary route | Fallbacks | Note |
|---|---|---|---|---|
| rolling_pampa_pergamino | A2 | EARTHDEM | SPOT5HRS, FABDEM organization | no Argentine open fine DTM found |
| poltava_lowland | A2 | EARTHDEM | SPOT5HRS, FABDEM | |
| gezira_plain | A2 | EARTHDEM | SPOT5HRS, FABDEM | |
| santa_cruz_steppe | A3 | EARTHDEM | SPOT5HRS, FABDEM | |
| konya_plain | A3 | EARTHDEM | SPOT5HRS, FABDEM | |
| mongolian_steppe | A3 | EARTHDEM | SPOT5HRS, FABDEM | |
| free_state_highveld | A3 | EARTHDEM | SPOT5HRS, FABDEM | |
| mozambique_coastal_plain | A4 | EARTHDEM | SPOT5HRS, FABDEM | |
| rgs_coastal_plain | A4 | EARTHDEM | Santa Catarina state 1:10,000 photogrammetric DTM (2010-2012; published studies report systematic errors; access not confirmed), SPOT5HRS, FABDEM | a move to the Santa Catarina coastal plain would be a footprint change, needs re-approval |
| bolivian_altiplano | A5 | EARTHDEM | SPOT5HRS, FABDEM | sparse puna, tiers T1-T2 if covered |
| nagqu_basin | A5 | HMA8 (if strips reach the basin floor) | EARTHDEM, SPOT5HRS | HMA8 targets glacier and snow areas |
| seno_eyre, reloncavi, chonos_archipelago, lago_buenos_aires_meseta | E1, E1, E2, E3 | EARTHDEM (all lie north of 60 S) | SPOT5HRS, FABDEM | Southern Hemisphere fjord gap closure now depends on public strip coverage |
| kiso_uplands | alpine uplands | GSI (unchanged) | | not affected |
| viti_levu, jamaica_blue_mountains, chiloe, mauritius, tahiti_nui | medium-T, medium-M, small-T | EARTHDEM | SPOT5HRS, FABDEM | |
| crete_white_mountains | medium-M | EARTHDEM | Hellenic Cadastre 5 m DEM (access to confirm), SPOT5HRS | |
| madagascar_central_highlands, madagascar_east_escarpment, madagascar_horombe | huge-T | EARTHDEM | SPOT5HRS; organization record from FABDEM (was GLO-30) | must-include: if no fine route is found Madagascar stays in through its organization record and the analogue build, flagged |
| luzon_cordillera | large-T | LIPAD (where flown) | EARTHDEM, SPOT5HRS | footprint may need to shift onto LiPAD basin coverage: footprint change, needs re-approval |
| mindanao_bukidnon | large-T | LIPAD (where flown) | EARTHDEM, SPOT5HRS | as above |
| cuba_escambray | large-T | EARTHDEM | SPOT5HRS, FABDEM | |
| hispaniola_cordillera (Dominican Republic, 19.00 N 70.80 W) | large-T | **replaced by haiti_massif_de_la_selle, 18.35 N 72.10 W, HAITIDTM 1.5 m bare earth** | the original footprint on EARTHDEM | same island and same mountain-island role; footprint change, needs re-approval; upgrades the member from DSM to bare earth |
| sri_lanka_highlands, new_britain, hainan_wuzhi | large-T | EARTHDEM | SPOT5HRS, FABDEM | |
| Fallbacks for high-risk lidar members (fiordland_dusky, knight_inlet, wapta_rockies, arthurs_pass, matukituki, bow_valley, vancouver_strathcona) | various | EARTHDEM on the same footprint (all lie between 60 N and 60 S) | SPOT5HRS | replaces the TanDEM-X fallback |

Counts are unchanged: no member is removed. What changes is risk: every EarthDEM-route member is now "coverage to confirm", and members without public strips fall to SPOT-5 (install approved) or to organization-only use.

## 5. Decisions for the author

1. **APPROVED 9 November ("Approve install"):** installing an open-source stereo pipeline; Ames Stereo Pipeline in WSL2 was chosen and raw SPOT-5 HRS level 1A stereo was confirmed free (runbook: `STEREO_PIPELINE_INSTALL_RUNBOOK_2026-11-09.md`). The original question was whether to approve installing an open-source stereo pipeline (Ames Stereo Pipeline or MicMac) so the project can build its own DSMs from free SPOT-5 HRS stereo where EarthDEM has no public strips. It is the only near-global fine route left, it is compute-heavy, and raw level 1A HRS availability was subsequently confirmed in the install runbook; actual pair acquisition and stereo qualification remain outstanding.
2. Whether 30 m FABDEM may carry fine-texture weight (with a resolution confidence mark) for the hardest gaps, or stays organization-only as proposed.
3. Re-approval of the two footprint changes above (Haiti in place of the Dominican Republic; Philippine footprints moving onto LiPAD coverage), when discovery shows exact coverage.

## 6. Sources checked

- EarthDEM: https://registry.opendata.aws/pgc-earthdem/ ; https://www.earthdata.nasa.gov/about/nasa-support-snwg/solutions/access-high-resolution-dems
- Haiti DTM: OpenTopography Haiti national DTM listing (via https://lidarmag.com/2022/07/26/the-impact-of-open-access-lidar-topography/)
- Philippines LiPAD: https://lipad.dream.upd.edu.ph/ ; https://dream.upd.edu.ph/news/up-dream-launched-lipad-lidar/
- Ireland open lidar: https://data.gov.ie/dataset/open-topographic-lidar-data
- SPOT World Heritage: https://www.theia-land.fr/blog/produits/spot-world-heritage
- Santa Catarina survey: https://sigsc2.ciasc.sc.gov.br/1_Metadados_Matriciais_v1.pdf
