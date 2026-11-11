# District approvals, access and module-bank coverage, 11 November 2026

## Author decisions

The author answered the four continuation questions from the district collection close:

> 1. how would i enable that
> 2. yes
> 3. yes
> 4. what terrain classes and districts do we have examples for the generator module? which are we missing

Question 2 was: "Approve the proposed Haiti substitution, centred at 18.35 degrees N, 72.10 degrees W, half-width 25 km, replacing the Dominican window?" **APPROVED.** The approved large-T footprint is Massif de la Selle at 18.35 N, 72.10 W, half-width 25 km plus the established 30 percent context, replacing the Dominican Cordillera Central proposal at 19.00 N, 70.80 W. Its proposed HAITIDTM 1.5 m source still needs footprint-specific coverage, licence, datum and source qualification. This answers the explicit footprint condition in the large-island roster; it is not blanket permission to relocate other footprints. No Haiti sample has yet been acquired.

Question 3 was: "Approve the proposed vegetation-confidence tiers and uncertainty weighting, with calibration before use?" **APPROVED WITH THAT CONDITION.** The implementation basis is the T0-T6/X per-cell scheme and uncertainty weighting in `TOPOGRAPHIC_CONFIDENCE_WEIGHTING_2026-11-09.md`, including its proposed inverse-variance, scale-aware method. Its indicative sigma values are not measurements. Calibrate uncertainties and validate any canopy correction before production weighting or altering source heights. The approval is no longer pending; implementation and evidence of calibration remain outstanding. Bare-earth preference and the author's vegetation-aware variety ruling remain active.

Question 1 asks for access instructions, not account creation, credential submission or an external message. Question 4 asks for an inventory; it does not select a review priority, expand the taxonomy or approve 108 additional layouts. Three layouts remain. Composition, fitting and stereo production remain held. This documentation update acquires no terrain, runs no calibration and changes no admitted-area totals.

The 9 November rosters and proposal are preserved unchanged because the acquisition inventory binds their original hashes. This dated decision supersedes their pending-approval wording for these two items only.

## Enabling source access

**DEMNAS, Indonesia:** use the official [Ina-Geoportal](https://tanahair.indonesia.go.id/portal-web/). Select Masuk/Daftar (sign in/register), then registration. The official guide asks for full name, valid email, WhatsApp number and a password. Request an OTP by email or WhatsApp, enter it and activate the account, then sign in. After login, use the download sidebar and DEMNAS download selection. Sources: [registration guide](https://tanahair.indonesia.go.id/portal-web/static/Panduan%20Registrasi%20Inageo%20V3.pdf), [download guide](https://tanahair.indonesia.go.id/portal-web/static/Panduan%20Unduh%20Data%20Demnas.pdf). An activated account is an access prerequisite, not proof that a particular download will work; the public service requests failed in the preceding collection. The nine approved Indonesian windows cover Papua, Kalimantan, Sumatra, West Java, Central Sulawesi and West Timor. Madagascar still needs a different fine source.

**LiPAD, Philippines:** the [current official request page](https://lipad.dream.upd.edu.ph/?id=14) routes data access through a [requester registration form](https://forms.gle/i1NESc5MsS4LoevZ6) and a [data request form](https://forms.gle/HtrMCkEmNpUpzwmT7), followed by a formal request letter and an area-of-interest shapefile sent by email. It specifically directs private or commercial use to its Business Development Officer, bdo@dream.upd.edu.ph. For this personal worldbuilding project, clarify permission through that route rather than implying institutional affiliation or automatic entitlement. The old FMC self-registration instructions are not the current main portal's request process. The requested product is numeric bare-earth DTM, not the freely available flood-hazard map. The two approved footprints are Luzon Cordillera, 16.80 N, 121.00 E, and Mindanao Bukidnon, 8.00 N, 125.00 E, each half-width 25 km with the established context. Request approval and survey coverage remain provider decisions.

No forms or messages were submitted. Account activation can be completed by the author in the provider's site; passwords do not need to be shared in chat. Exact AOI request files and a letter can be prepared once the chosen access route is known.

## What the generator reference banks currently contain

These are reference examples intended to inform district modules. Collection counts do not prove an implemented, calibrated or production-ready generator module. Counts below are distinct approved source rows with any retained numeric coverage, including incomplete windows and tiny fragments. Every district requires 7-15 distinct, globally varied, qualified examples; geographic variety, imagery, no-copy checks, datum, effective support and source masks remain substantive gates.

Only A1 currently has eight author-confirmed source masks. They admit 6,920.196875 km2 against the 7,774 km2 first composition unit, a shortfall of 853.803125 km2, with USGS contributing 92.72 percent. The larger Uruguay read remains the same source and is unqualified. No new source in the other 22 banks has been admitted.

| Terrain class | District bank | Retained examples | Illustrative retained areas |
|---|---|---:|---|
| Plains | A1 rolling dendritic/dissected plains | 8 confirmed masks | Nebraska loess, Iowa till, Uruguay lomadas |
| Plains | A2 lowland plains | 7 raw | Illinois Grand Prairie, Texas Blackland, Beauce |
| Plains | A3 dry highland plains | 8 raw | Llano Estacado, Snake River Plain, Montana Hi-Line |
| Plains | A4 wet coastal plains | 9 raw | Pamlico-Albemarle, Texas coastal prairie, Florida flatwoods |
| Plains | A5 mountain plains/intermontane basins | 7 raw | South Park, Big Hole, Gallocanta; partial Lungau |
| Fjord/glacial coasts | E1 deep fjord coasts | 10 raw | Inner Nordfjord, Lyngen, Hood Canal |
| Fjord/glacial coasts | E2 low fjard/skerry/strandflat coasts | 7 raw | Froya-Hitra, Blue Hill Bay, San Juan Islands |
| Fjord/glacial coasts | E3 fjord-backland glacial uplands | 10 raw | Western Hardangervidda, Saltfjellet, Beartooth Plateau |
| Mountains, alpine family | M-ALP-GM glaciated massifs | 9 raw | Maladeta-Posets, Jotunheimen, North Cascades |
| Mountains, alpine family | M-ALP-MV mountain valleys | 7 raw | Valle de Tena, Sunndalen, Sawtooth Valley |
| Mountains, alpine family | M-ALP-UP uplands | 8 raw | Bauges, Pallars Pre-Pyrenees, western Cascades |

Each island cell below is a separate district bank. Formation is recorded per example; separate formation banks are not established merely by naming their formations.

| Island size | Tropical | Temperate | Subpolar/polar |
|---|---:|---:|---:|
| Huge | **0** | 7 | 9 |
| Large | **0** | 9 | 10 |
| Medium | **5** | 8 | 7 |
| Small, including islets | 11 | 9 | 7 |

All island counts are raw windows/fragments, not qualified or whole-island coverage. Overall: 164 new source rows across 20 banks, plus A1's eight confirmed sources, giving some numeric material in 21 of the 23 approved banks. Nineteen new banks reach seven at the raw-count level, but that is not proof that their qualified banks meet the minimum.

## Missing within approved banks

- **Huge tropical islands:** no numeric samples. All three Madagascar windows and the six approved Indonesian windows remain missing.
- **Large tropical islands:** no numeric samples. Indonesian and Philippine access, empty public EarthDEM searches and unverified alternative coverage remain obstacles. Haiti's footprint approval is now resolved, but the data and qualification are still outstanding.
- **Medium tropical islands:** five raw examples, Hawaii (two), Puerto Rico (two), Reunion (one). Missing roster members are Grande Terre/New Caledonia, Melville Island, Groote Eylandt, Viti Levu and Jamaica. At least two additional qualified distinct examples are needed, and current raw examples must still qualify.
- **Mandatory named examples:** England and Madagascar remain missing. Scottish coverage is partial. A bank count elsewhere does not waive these named examples.
- **Partial examples in otherwise populated banks:** Dusky contains only 241 cells, Connemara about 8.78 km2 and Lungau about 50.35 km2. Lewis, Shetland, Napf and Canadian windows also have incomplete coverage. A tiny fragment is not a complete usable example; island context rectangles also include sea, so rectangle coverage is not surveyed-land coverage.
- **Global variety remains open:** the missing African, South American and Asian candidates are not waived because a bank has seven raw rows. A full per-source missing list is preserved in `evidence/LP_R04_20261025/district_snapshot_r4_20261110/out/STATUS.md`.

## Other terrain classes still without assembled district banks in this program

The mountain families and subdistrict names are confirmed, but only the three alpine pairings have approved rosters and this collection. The other 17 pairings below remain proposals; they are not newly approved by this inventory question.

| Mountain family | Proposed district banks still to approve and assemble |
|---|---|
| Andean | Collision front, glaciated massifs, mountain valleys, mountain plateaus |
| Collision | Uplands, collision front, hinterland, mountain valleys |
| Himalayan | Collision front, hinterland, glaciated massifs, mountain valleys, mountain plateaus |
| Appalachian/eroded | Uplands, eroded intermountain terrain, mountain valleys, mountain plateaus |

Fault-block basin-and-range terrain (D06) also still needs its family placement resolved. Mountain plains (A5) are not automatically a substitute for a mountain-plateau module.

The remaining proposed class splits have no dedicated approved/assembled 7-15 banks in this district collection:

| Class | Proposed districts or terrain scope |
|---|---|
| C, plateaus and canyons | Plateau/escarpment country; canyon systems |
| D, piedmont and foothills | Fans, bajadas and foothill belts |
| F, ordinary coasts | Rocky coastal mosaics; cliffed coasts; barrier/lagoon/dune coasts |
| G, river-mouth and lake-margin lowlands | Deltas, estuarine lowlands and lake margins |
| H, lake-rich lowlands | Lakeland terrain |
| I, rift corridors | Rift/graben terrain |
| J, continental volcanic terrain | Continental volcanic districts; separate from the approved island banks |
| K, glacial/periglacial lowlands and polar margins | Drumlin/till fields; outwash/braidplains; ice-sheet/ice-cap margins |
| L, marine | Shelf, slope, submarine canyon, trough, basin and reef categories; bathymetry spacing and shoreline decisions remain open |

Features may occur incidentally inside acquired windows, and historical reference material is preserved. Neither establishes a dedicated district bank. The proposed taxonomy is not an exhaustive waiver for unnamed terrain families.

## Evidence bindings and publication baseline

PR #19 merged as `748aec879a286b9a9aa4fecd7c39989cc5770b45`; its head `6c172be5d92f671995dbb35d877260f415978d87` passed all four push/PR checks, and both merge-commit checks passed. Prior collection validation: 290 local tests with zero skips; 165 independent source-readback checks. This update is documentation only.

| Preserved evidence | SHA-256 |
|---|---|
| `TERRAIN_CATEGORY_SPLITS_2026-11-09.md` | `6c758d10d0c60cc3f3eb894a922a796eeeace748f9ae0fc68b18fcc81b6b3f88` |
| `TOPOGRAPHIC_CONFIDENCE_WEIGHTING_2026-11-09.md` | `8e7e732bbd44c71dc94c25271f8d62a7eb1e771b05b9e30acb0b39d7e7cd60b4` |
| `ISLANDS_LARGE_SOURCE_ROSTER_2026-11-09.md` | `6b6049c4361adabe95c5ae08de9c61bbf08b332e0b86468887478b77756eae97` |
| `district_snapshot_r4_20261110/out/SNAPSHOT.json` | `96b6b0422282ff2edfd4ef6d26c544fc14599589c188f1940065db2e4f205719` |
