# Island terrain class framework, 9 November 2026

**Status: STRUCTURE CONFIRMED by the author on 9 November (section 7); the four size-class rosters built on it were APPROVED by the author on 9 November ("Approve both").** This document sets out how the author's island instruction is applied, the Cëaroi demand it serves, and the author's answers. The recorded roster approvals release discovery/acquisition under the standing envelope, not source qualification or terrain acceptance.

## 1. Author instructions (9 November, this session, verbatim)

1. "Ensure there is an island class roster of terrain for huge, large, medium and small islands, divided based on latitude and formation type, again with 7-15 examples in each"
2. "vancouver island, england, scotland, new zealand, hawaii, madagascar, iceland, and greenland are must includes in the list"
3. "include japanese islands in must include."

These sit under the 9 November examples law (7-15 distinct, globally distributed Earth areas per category, each category its own module) and the adjacency law (natural-border sets), and alongside the existing island conventions: the inventory size bins and plateau contract (R100, R101-2 confirmed), the mid-mountain islands (R101-3), the hotspot and arc registry (R41, R42-2, R45) and the reef rules (R116).

## 2. Size classes (mapped to the confirmed inventory bins)

| Author's class | Inventory bin (R101-2) | Area | Cëaroi bodies (inventory v2) |
|---|---|---|---|
| huge | massive | 200,000 km2 and above | 25 |
| large | large | 20,000-200,000 km2 | 130 |
| medium | medium | 2,000-20,000 km2 | 151 |
| small | small | 100-2,000 km2 | 90 |
| (islets) | islet | under 100 km2 | 590 |

Islets are not named in the author's four classes. **Confirmed 9 November: islets fold into the small class**; islet-sized Earth examples count toward the small banks.

## 3. Latitude bands and Cëaroi demand

Proposed bands: **T** tropical (under 23.5 degrees), **M** temperate (23.5-55 degrees), **P** subpolar and polar (55 degrees and above). Measured from `rf1/island_inventory_20260926_v2/inventory.json` (bodies, total km2, largest body km2):

| Class | T tropical | M temperate | P subpolar/polar |
|---|---|---|---|
| huge | 12 / 5,865,330 / 1,231,134 | 11 / 4,144,908 / 705,588 | 2 / 1,751,781 / 1,347,515 |
| large | 61 / 4,779,948 / 172,499 | 31 / 2,290,892 / 188,103 | 38 / 2,318,159 / 152,240 |
| medium | 69 / 829,735 / 19,949 | 32 / 298,377 / 17,488 | 50 / 392,096 / 19,685 |
| small | 10 / 6,705 / 1,548 | 36 / 19,561 / 1,918 | 44 / 32,936 / 1,998 |
| islet | 122 | 263 | 205 |

The heaviest island demand is tropical (12 huge, 61 large, 69 medium), which is exactly where open bare-earth Earth data is scarcest (section 6).

## 4. Formation types (typed attribute on every example)

| Code | Formation | Earth type examples |
|---|---|---|
| HS | hotspot or ridge volcanic (shields, rift zones, calderas, flood-basalt plateaus) | Hawaii, Iceland, Reunion, Canaries |
| ARC | volcanic arc (stratovolcano chains, arc-accretionary composites) | North Island NZ, Martinique, Japan |
| ACC | accreted or collisional uplift (accreted terranes, forearc and collision ranges, ophiolites) | Vancouver Island, South Island NZ, Kodiak, Corsica |
| CONT | continental (rifted microcontinents, shelf-continental and cratonic-platform islands) | Madagascar, Great Britain, Greenland, Tasmania |
| CARB | carbonate and reef (atolls, platforms, uplifted limestone) | Gotland, Anticosti, Marie-Galante |
| DEP | depositional (glacial moraine, barrier and sand islands) | Long Island, Martha's Vineyard, Oleron |

Cëaroi islands are not yet classified by formation, apart from the registered volcanic sets (Farhold hotspot group; the Fain, Deep Channel and Sana Ger arcs; the R101-3 authored exceptions). Assigning a formation to each Cëaroi island is itself a determination for the author and the L2 registry; this framework does not presume it.

## 5. Bank structure (the collapse rule; confirmed 9 November)

A strict size x latitude x formation matrix has 72 cells; most cannot reach 7 qualified Earth examples, and several cannot exist at all (Earth has only ten islands over 200,000 km2, none of them tropical-volcanic). Proposed instead, mirroring the mountain "per occurring pair" ruling:

- **One bank per size x latitude band (12 banks)**, each 7-15 examples, with formation recorded on every example as a typed attribute so the module can condition on it.
- **A formation sub-bank is split out wherever 7 or more qualified examples of one formation exist in one size x latitude bank** (candidates now: small-tropical HS with Oahu and Lanai added; large-polar CONT; small-polar CONT with one more island).
- Strict cells under 7 are recorded in the roster as "pooled, formation attribute only", never silently merged.

**What counts as an example for islands (proposed):** a small island is normally one whole-island example inside its window (island plus about 30 percent border context, which brings in the sea, shelf, reef and neighbours for the adjacency law). Medium, large and huge islands cannot fit a 30-50 km footprint, so each example is a fine window (30-50 km at full support) on a named island, and the module additionally takes an island-organization record per island (hypsometry, coast-to-interior profile, drainage radiality, plateau cover share) derived from the same qualified source at coarser support. Several windows may come from one large island when they are morphologically distinct and separated; each roster states the island count as well as the window count, because a bank of 9 windows on 2 islands has less variety than 9 islands.

## 6. Data reality and decisions surfaced

- **Huge-tropical and large-tropical have no qualified open bare-earth source.** Madagascar (a must-include), New Guinea, Borneo, Sumatra, Luzon, Java, Sulawesi, Cuba, Hispaniola and Sri Lanka all lack open fine bare-earth DTMs. The author's ruling (section 7) feeds them by a tropical DSM route plus an analogue build.
- **Polar island banks are DSM-heavy** (ArcticDEM, IslandsDEM, NPI photogrammetry) under the 9 November rock-and-ice ruling, with low tundra confirmed as unvegetated (section 7).
- **Temperate huge has only two Earth islands** (Great Britain, Honshu); its bank is windows on those two. Japan is a must-include: GSI mountain products are mostly photogrammetric or contour-derived (not bare earth in forest), so the Japanese members lead with the open prefectural lidar of Hyogo and Shizuoka, with GSI DEM5A tiles where laser-surveyed.

## 7. Author's answers, 9 November (this session)

| Question | Answer |
|---|---|
| Bank structure | **Size x latitude** (recommended option): 12 banks, formation per example, formation sub-banks wherever 7+ qualified examples exist. |
| Tropical huge and large, Madagascar included | Verbatim: **"tropical dsm plus analogue build to provide largest cross set of data for generation"**. Both routes: fine tropical surface models (Indonesia DEMNAS about 8 m; TanDEM-X was withdrawn on 9 November and replaced by EarthDEM public strips, Haiti and Philippine lidar, and a self-built SPOT-5 route (install approved): `TANDEMX_REPLACEMENT_SOURCING_2026-11-09.md`), canopy-corrected and DSM-labelled, PLUS analogue inputs from the qualified temperate, polar and tropical medium/small banks. This extends the 9 Nov rock-and-ice DSM exception to tropical huge and large islands only. GLO-30 is used for coarse island-organization records only, flagged. |
| Islets | **Fold into small** (recommended option). |
| Low Arctic tundra under the DSM ruling | **Yes, tundra counts** as unvegetated (recommended option). |
| Vegetated DSMs generally (later the same day) | Verbatim: "for target terrain that is desirable due to geographic variation, accept fine grain satellite/photogrammetric that has vegetative cover, but mark the exact topographic confidence by the amount (so tundra gives close to bare rock, jungle has a higher variance), it is still useful data to use and include as long as its confidence is marked appropriately and thus its influence weighted against better sources." Superseding the mask-out of shrub and forest: vegetated cells are kept with confidence tiers (`TOPOGRAPHIC_CONFIDENCE_WEIGHTING_2026-11-09.md`); island additions are in `DSM_GAP_FILL_SUPPLEMENT_2026-11-09.md`. |

## 8. Rosters

| Roster | Banks | Examples (core) | Must-includes placed |
|---|---|---|---|
| `ISLANDS_HUGE_SOURCE_ROSTER_2026-11-09.md` | huge-T, huge-M, huge-P | 9 DSM windows + analogue set / 10 / 9 | Greenland, England, Scotland, Madagascar, Japan (Honshu) |
| `ISLANDS_LARGE_SOURCE_ROSTER_2026-11-09.md` | large-T, large-M, large-P | 10 DSM windows + analogue set / 13 / 10 | Vancouver Island, New Zealand (North and South), Iceland, Japan (Hokkaido, Kyushu) |
| `ISLANDS_MEDIUM_SOURCE_ROSTER_2026-11-09.md` | medium-T, medium-M, medium-P | 8 / 10 / 8 | Hawaii (Island of Hawaii), Japan (Shikoku) |
| `ISLANDS_SMALL_SOURCE_ROSTER_2026-11-09.md` | small-T, small-M, small-P | 11 / 15 / 11 | Japan (Awaji, Sado, Yakushima, Okinawa), Hawaii (Maui, Kauai, Molokai), England (Isle of Wight), Scotland (Mull, Arran, Shetland, Orkney), New Zealand (Stewart, Great Barrier) |

Providers: `TERRAIN_REFERENCE_PROVIDER_SHEET_2026-11-09.md` (plus the island deltas listed in each roster). Border codes: `TERRAIN_CATEGORY_SPLITS_2026-11-09.md`, section 6, with **REEF** (fringing or barrier reef, R116) and **SHELF** added for islands.
