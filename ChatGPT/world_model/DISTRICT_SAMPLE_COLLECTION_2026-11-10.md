# Approved district sample collection, 10 November 2026

Status: IN PROGRESS. No new bank admission or terrain composition is implied.

Author instruction, verbatim: "keep through this until you have samples for all the requisite defined districts then stop with a list of questions that need answered to continue".

The active scope is the 23 confirmed banks: A1-A5, E1-E3, M-ALP-GM/MV/UP, and huge/large/medium/small islands in T/M/P latitude bands. Other mountain pairings and the remaining type splits are proposals. Marine work remains gated. Formation sub-banks require seven qualified members and are not created from roster names alone.

The approved rosters and supplement contain 242 candidate rows across the 22 banks beyond A1. Their source rows, coordinates, footprint rules and document hashes are captured in `evidence/LP_R04_20261025/district_inventory_20261110/out/INVENTORY.json`. A1 has eight author-confirmed masks, bound by `qualification_confirmation_20261110/APPROVAL.json`. Its admitted area is 6,920.196875 km2 against the 7,774 km2 unit-1 basin: a measured deficit of 853.803125 km2. The source-mask confirmation is not final terrain acceptance.

## Evidence and distinctions

- A roster entry is not an acquired sample. A retained numeric window is not a qualified source. No new source is admitted until the datum, support, imagery, land cover, exclusions, variety and author-confirmation gates are complete.
- Public PGC metadata was checked on exact approved footprints. All 28 EarthDEM-route searches returned zero public strips, with no next page. This covers the three Madagascar windows and all 22 supplement additions other than Kiso, plus the other EarthDEM island candidates. The individual search receipts are retained in `district_native_catalogues_20261110/out`. HMA8 remains a separate possible route for Nagqu.
- The public ArcticDEM mosaic has fine coverage over the approved polar candidates. Its water substitution, vegetation, vertical reference and blunders still need screening. No numerical DSM confidence or weighting proposal is implemented.
- USGS catalogue results retain every returned source attribute, including actual support and vertical datum. The catalogue request uses the footprint geometry; it never reuses another area's raster IDs.
- The first ArcticDEM window passed complete numeric readback. Sunndalen passed on the documented 10 m DTM service product. The broader mixed-resolution service locks timed out for Norway and the US; failures and partial original payloads remain retained.
- PGC's Python TLS issuer failure was discriminated with installed Windows Schannel. Raw importer v10 adds that opt-in verified client, with the original archive, size, deadline and recovery contracts preserved. Its default archive matches v8 in the focused fixture. Candidate v9 failed a missing-import test before live acquisition and is preserved.
- Direct GDAL reads initially failed because rasterio set `GDAL_CURL_CA_BUNDLE` to a certifi file under the accented project path. Reading GDAL's original error identified the cause. Setting that process-local variable to the existing trusted ASCII-path bundle restored a real native Illinois read. No TLS verification, system setting or trust store was changed.

The numerical envelope remains in force. All data work uses owned processes, bounded memory, CPU, output and wall time, and the 64 GiB free-disk floor. The three remaining layouts are preserved during acquisition. Source acquisition does not spend a terrain attempt. Current jobs and their payloads must be charged to the shared ledger before closing this collection session.

## Questions to consolidate when acquisition reaches its stopping point

The final list must distinguish unavailable public data, explicit source-access decisions, footprint changes, unresolved category definitions, DSM-confidence implementation, source-mask confirmations and actual resource shortfalls. Complete accessible approved work first. Do not ask the author to reconfirm already approved rosters or the eight A1 masks.

No composition, adaptation, sampling into Cëaroi, or terrain fit runs in this collection phase.

## Completed-owner checkpoint 1

**10 November - author confirmed the eight LP masks; collection expanded to all 23 confirmed district banks and is IN PROGRESS.** PR #18 is merged. The eight LP source masks admit 6,920.196875 km2, still 853.803125 km2 short of unit-1 under single use; USGS supplies 92.72 percent. The author instructed collection through samples for all requisite defined districts, then a consolidated question list. New windows and fragments are retained at 25 m but are not qualified bank members. Scope, source hashes, coverage gaps and transport validation: ChatGPT/world_model/DISTRICT_SAMPLE_COLLECTION_2026-11-10.md. Other mountain pairing rows and unconfirmed categories remain proposals. No composition, fitting or new numerical DSM weighting. Completed-owner checkpoint charges 4492.100101 s; 468 owners recorded; 18845.14 s remain before the still-active jobs are charged. Attempts 7/14; layouts 98/101, three remain. Full local suite: 290 tests, zero skips. Continue acquisition and qualification evidence, preserve all gaps, and ask the final consolidated questions at the authorized stopping point.

This checkpoint is not the end of collection. Still-active owner start records: ChatGPT\world_model\evidence\district_japan_samples_20261110_owner.start.json, ChatGPT\world_model\evidence\district_scotland_cog_p0_20261110_owner.start.json. Completed job failures and their payloads are charged. Native archive integrity checks passed for Mayotte, Reunion, Guadeloupe and Martinique. Japanese decoding matched 259,002 original GSI cells exactly; two anomalous Hyogo cells interrupted Awaji and remain preserved for exclusion review. Several metadata interruptions were local child-process quota failures; using the existing two-CPU owner setting gave the child chain room and recovered them. Public DEMNAS catalogue and uniform product export requests timed out.
