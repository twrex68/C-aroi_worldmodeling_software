# CEAROI LP PRODUCTION HANDOFF, 2026-11-09 (evening)

**Purpose.** The complete catch-up and continuation plan for the Lishan/Palantine (LP) high-detail production track, written at the author's request at the end of the 9 November session. Read this first, then `AGENTS.md` (the dated head entries carry the governing laws verbatim), then the documents this handoff names as they become relevant. Author rulings and live instructions always win over this document.

**Style law:** no em dashes (U+2014) anywhere, in any output.

---

## 1. The standing task

From the 8 November coding master prompt (author's words): "Continue necessary work to get to producing the lishan and palantine test plate with associated libera sea, kunis sea, and the shelfs off the remainder of the continent. Authorized scope: find shortest viable path to the high detail production run... Done means: software ready for this run that generates the level of detail necessary while observing authored work. Out of scope: redefine authored geography or features, rabbit holes unnecessary for the projects ultimate goals as outlined in the GH readme."

Canonical repository: https://github.com/twrex68/C-aroi_worldmodeling_software. PR #7 is merged into `main`. PR #9 and integration PR #10 are merged into `main`; their Windows/Linux CI passed. Southland PR #11 is merged. Solver/NSW PR #13 is merged. IGN/EA PR #14 is merged. England/Poland PR #15 is merged. GSI/source-quality PR #16 is merged. Native-source PR #17 is merged. The eight-area qualification continuation is on `codex/lp-qualification-20261110`; check its CI/merge state on GitHub. Green CI is code verification, never terrain acceptance. Project root: `C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding` (non-ASCII ë; always quote the path).

The first-build target is the author's boundary map `Review/Cearoi reference images/first build target boundaries 2026-11-09.webp` (local only, Review/ is gitignored; sha256 `0b01380787125490d8d538dbfe7feb3724d5ad6360fe447d55510778b633b772`, pinned in the records). Its registration (`first_build_target_registration_20261109`, IoU 0.944) put the LP terminal receiving water in the PALAN SEA region, not Kunis; the ledger carries the correction (`p2_receiving_water_corrected_20261109`).

## 2. The governing laws (9 November, plus the standing ones)

Recorded verbatim at the head of `AGENTS.md`; in force for all continuation work:

1. **Examples law:** each terrain type learns from 7 to 15 areas from different examples around the globe.
2. **District-category law:** each terrain type subdivides into district categories, and EACH category gets its own 7-15 varied examples and its own generation module, invoked where that district occurs.
3. **Adjacency law:** each module records the natural-border set of terrains its Earth examples adjoin; net-new generation selects neighbors from those sets; the configuration carries an explicit deviation fraction (default 0) for borders without an Earth corollary. Authored geography stays fixed and overrides adjacency selection.

Standing: retained 25 m land through every stage (1 Nov); fine multi-source GIS as seed and standard, no ETOPO role (31 Oct); the 2 Nov joining/fitting rule (authored features fixed, fitting methods open, show the author overlaps before touching identified features); the 1 Nov resource law (no cumulative file caps; audit at each 50 GB of new payloads); EARTH_WORKFLOW_HOLD and every gate/guard stay as they are; no production runs or installs without author approval; every attempt is charged, including failures.

## 3. What is proven and installed (do not redo)

- **The supported production slice:** `l3_plains_stage_v127` (sha256 `c72e8d34e3f64c395293d4a831f321556bfa76e282f1f543a26d1f8d398b8116`) with the typed `receiving-join-slice-profile-v1` (unknown-key refusal, sha-pinned inputs, atomic publish, lock plus explicit `--resume`); runner v62 (`c1_s12_medium_chain_v62`, sha `d0a6bb8a...`) binds it behind manifest-pin verification; the accepted payload (sha `02e81941...`) reproduced bit-exactly via direct CLI, the chain, and kill/resume. 266 tests green in CI.
- **Unit-1 lifecycle:** preconditions, sequencing records and the complete-support plan (`ChatGPT/world_model/LP_UNIT1_COMPLETE_SUPPORT_PLAN_2026-11-09.md`, author approved). The honest order: bank expansion, then acquisition/qualification, then basin arrangement, then receiving-aware sampling, then P1 course constraints, then the gated candidate fit (attempt 1 of the 7 remaining, 3,600 s / 32 GiB gates).
- **GIS export line:** the receiving-join GIS export with pyproj CRS equality (ignore_axis_order, exact sphere radii 10,512,070 m) and a TIFF readback.
- **Manifest:** `lp_production_manifest_v2.json` (v1 immutable) carries the v127 pin, the runner binding, and the 8 Nov reconciliation; the readiness validator refuses unobserved candidates.

## 4. LP-E024 bank state (rolling dendritic plains, the first category)

The roster (`ChatGPT/world_model/LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md`, 13 areas) is APPROVED; discovery and acquisition run under the standing envelope. Progress:

| Area | State | Grid at 25 m (50 km view) |
|---|---|---|
| nebraska_loess | widened 54 km acquired; readback green | overlap RMS 0.039 m vs approved context, texture ratio 0.9958, ring relief 149.6 m |
| kansas_west | same | RMS 0.029 m, ratio 0.9955, ring relief 195.2 m |
| georgia_plain | same | RMS 0.028 m, ratio 0.9963, ring relief 86.9 m |
| iowa_till | NEW: acquired round 3 (54 km) and read back clean | relief range 138.2 m, texture slope RMS 0.0767 (trio: 0.043-0.056; iowa is the most dissected, as a till plain should be) |

The 13.18 m/px export support is empirically validated (99.6 percent texture retention on the trio overlap); acceptability stays with the qualification review. Sampler: `c1_dem_anchors_v9` (patcher `make_dem_anchors_v9.py`; only the `_grid` capacity constant 3,000,000 to 13,000,000 cells; v8-legal requests bit-identical). The readback line runs under the GIS pilot venv (`ChatGPT/gis_conversion_pilot_20261002_v1/.venv/Scripts/python.exe`, which has rasterio/pyproj; the main Python313 does not).

Discovery round 1 plus the iowa lesson: the USGS ImageServer IGNORES a bbox parameter when objectIds is set, so each area's export must lock that area's own raster IDs from a geometry-envelope catalogue query (no objectIds). Iowa's catalogue also holds 2008 ned19 1/9-arc-second (3.4 m) tiles and the 2020 Iowa LiDAR 1 m DTM projects `IA_SouthCentral_2020_D20` / `IA_WesternIA_2020_D21` over the whole bbox: recorded bare-earth candidates for qualification preference, not acquired. Provider probes: LINZ (NZ), ELVIS (AU), IGN France, England EA all REACHABLE; the Polish GUGiK WCS capabilities call and the Japan GSI landing FAILED (retained; each needs its own protocol round). An acquisition footprint must be at least 54 km (the 50 km qualification view plus the 1.5 km collar; round 2's 40 km tripped the sampler's COMPARISON HOLD, which is the guard working).

**Next qualification step for this category (HELD):** the exclusion-cut mask round ending in author confirm plates. The author answered "Not yet" on 9 November evening; do not run it until the author says go. Layouts stand at 93 of 101; spend none without need.

## 5. The reference assembly track (integrated 9 November)

`ChatGPT/world_model/TERRAIN_REFERENCE_ASSEMBLY_BRIEF_2026-11-09.md` is the author-requested instruction set: 12 terrain types, proposed district-category splits, demand tallies from the 105-instance LP inventory (quiet veined plains 44, fjord coasts 15, alpine 11 lead), provider families with explicit gaps, the seven sampling instructions and the prohibitions. Each type's category split goes to the author before its rosters are built; completed approvals are recorded in `TERRAIN_CATEGORY_SPLITS_2026-11-09.md`. The ten A2-A5, E1-E3 and alpine rosters, four island rosters and DSM supplement are now approved for discovery/acquisition under the standing envelope. The alpine pairing row is approved; other mountain pairings and remaining category splits stay open.

The author started that session ("Assemble terrain reference banks from the 9 Nov brief", branch `claude/mystifying-mendeleev-db5cd0`, PR #9). With the author's in-session approval it went beyond the brief's documents-only scope and installed Ames Stereo Pipeline 3.7.0 in WSL2 Ubuntu (checksum-verified, functional test green, record in PR #9); the stereo step itself is untested until a real SPOT-5 pair is downloaded, which is production work. The root laws and decision queue now carry that session's approvals. Vegetated fine DSMs may add geographic variety with confidence marked and influence weighted against better sources; the numerical marking/weighting scheme remains proposed. TanDEM-X is withdrawn; footprint moves and 30 m fine-texture use remain unapproved. ASP's actual distribution name is `Ubuntu-24.04`; its checksum/version were rechecked during integration without repeating the synthetic test. Reuse the integrated rosters; the living reference register is the Google Doc fileId `1O8O5Lqu1HDhhRYF4iR6n4nOtc8lP4601ff8SH-ZaBGg` (read via the Drive connector; plain web fetch returns 401; dated snapshot at `ChatGPT/world_model/evidence/source_register_snapshot_20261109/register_cearoi_references.md`).

## 6. Resource and ledger state (original handoff; section 25 is current)

Ledger: `ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json` (read utf-8-sig; save indent=2, ensure_ascii=False, trailing newline). Status `IOWA_GRID_READBACK_RECORDED`; owners 357; the AUTHORITATIVE clock is `production_focused_plan_20261106.allowance_replacement_20261108.close_20261109`: **25,369.10 s owned remaining**; terrain attempts **7 of 14 used**; comparison layouts **93 of 101**; new-output bytes remaining 22,604,824,489. Retention at the original handoff: 13.45 GB since the last audit and 599.7 GB free. Integration adds the previously uncounted ASP install/archive (2,921,526,216 apparent bytes, conservatively including directory/symlink overhead) and imported records; see the live retention state and `ChatGPT/world_model/evidence/stereo_install_integration_20261109.json`. The fresh free-disk observation is 594,074,730,496 bytes, above the 64 GiB floor. The install session's elapsed compute and deleted smoke-test payload sizes were not retained in its record and are not fabricated.

Every execution block closes with a close script in `v3_new_world/modeling/scripts/_scratch/` that: asserts the prior owner count and status; snapshots before-close copies; appends each owner receipt row (assert active_processes 0 and not already present); charges seconds to both clocks; writes a self-sizing RETENTION.json inventory (new files only, prior inventories excluded); prepends a dated pointer to the four pointer documents (`CEAROI_CURRENT_STATE_MANIFEST.md`, `AUTHOR_DECISION_QUEUE.md`, `ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md`, `ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md`, detecting each file's line terminator); and appends the dated work-record entry to `ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md` in binary append with LF only, asserting exactly 498 CRLF line endings before and after. Charge every attempt, including failures; failed receipts are retained, and launches that die before the owner starts are charged to `unowned_failed_launch_seconds`.

## 7. Open author decisions (do not act without the author)

1. **LP-E024 exclusion-mask round** with confirm plates: author said "Not yet" (9 Nov evening).
2. **Remaining assembly decisions:** non-alpine mountain pairings and D06 placement; unconfirmed category splits; the numerical DSM confidence scheme before pooled statistics; concrete source-footprint moves after coverage discovery. Completed roster approvals in section 5 must not be requested again.
3. **Marine decisions:** bathymetry spacing (coarser than 25 m, spacing to be selected in its own plan) and the Libera/Kunis/Palan shore polygon snapping for the test plate.
4. **COMPLETE semantics** (audit TA-007) remain open.
5. **Any Opus work:** ask first (R118); Sonnet agents via the pinned `.claude/agents/` definitions.

## 8. Continuation plan, in order

1. **(Held)** The LP-E024 exclusion-mask round with author confirm plates, on the author's go. Inputs are in place: four US grids read back, round-1 imagery reused for iowa, eligibility imagery manifests at 9 km half-extent.
2. **Foreign candidate acquisitions** for LP-E024, one provider round each, failures retained, candidates replaceable while the bank keeps at least 7 areas: LINZ NZ acquisition/readback completed 10 November (qualification pending); ELVIS AU completed with a fixed-footprint coverage gap; IGN France returned 403; England EA is partial (7/32 tiles) after HTTP 429. See section 14 before further requests. GUGiK (Poland) and GSI (Japan) each need a protocol round before data. Every area: geometry-envelope catalogue query, area-locked raster or dataset IDs, at least a 54 km footprint, fresh metadata before the payload fetch (staged hrefs expire), datum and licence recorded.
3. **Qualification review** of the full bank (DSM/DTM qualification, imagery screening, no-copy variety check), then the confirm plates.
4. **Basin arrangement** for unit 1 (the cascade disposition r3 and pool hierarchy are the inputs), then **receiving-aware sampling**, then **P1 course constraints**.
5. **The gated candidate fit:** attempt 1 of the 7 remaining, under the 3,600 s / 32 GiB gates, through the typed profile and runner v62 only. Nothing bespoke.
6. **Module and adjacency software:** the district-category module registry and the natural-border deviation parameter (default 0) enter the generation configuration when the first two or three category banks are approved; design against the adjacency law entry in `AGENTS.md`.
7. **Marine:** after the author's spacing and shore decisions, the Libera/Kunis/Palan shelf work for the test plate.

## 9. Conventions and pitfalls (learned the hard way; follow exactly)

- **Owner CLI:** `python -B -m world_model.owned_process_v3` with `--project --cwd --work --out --report` ALL ABSOLUTE Windows paths, the executable after `--` absolute too; work and out must be fresh siblings created by the worker, not the owner (mkdir only their parent before launch; direct downloaders need an existing parent); report stems always fresh (`_r2`, `_r3`, ...); launch from PowerShell, not Git Bash (POSIX-style PYTHONPATH broke module resolution). Thread env vars set to 1. Runs that may exceed 1.5 h launch detached.
- **Interpreters:** use `ChatGPT/world_model/.venv/Scripts/python.exe` for numerical/test work (isolated from user-site); the GIS pilot venv has rasterio/pyproj/PIL/scipy. Anything reading GeoTIFFs runs under the pilot venv.
- **Downloader:** `c1_etopo_windows_v6.py --raw-gis-catalog` (purpose raw-gis-discovery; total campaign and per-asset caps at most 700 times 2^20 bytes; https only). One campaign per provider so an individual failure is retained without killing the round.
- **Version selection** from the manifest and approvals, never the largest suffix. Never edit a script a chain is running. Large payloads (npz, zip, TIFF) stay local; JSON/text evidence, manifests, catalog configs and receipts are committed. `test-results/` and `Review/` are gitignored.
- **Commits** end with the Claude attribution line; PR bodies end with the generated-with line; full contract suite green before any push; transient host segfaults (i9-14900F) retry once with a bit-exact check.
- The ImageServer objectIds trap, the 54 km footprint floor, and the per-area raster-ID lock (section 4) apply to every future USGS neighborhood.

## 10. Reading order for a fresh session

1. This handoff.
2. `AGENTS.md` head entries (the laws, verbatim).
3. `ChatGPT/world_model/LP_UNIT1_COMPLETE_SUPPORT_PLAN_2026-11-09.md` (the approved unit-1 plan).
4. `ChatGPT/world_model/TERRAIN_REFERENCE_ASSEMBLY_BRIEF_2026-11-09.md` (the reference law in practice).
5. `ChatGPT/world_model/LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md` (the approved roster and template).
6. The ledger and `RESOURCE_RETENTION_STATE.json` for live numbers (never trust remembered ones).
7. `ChatGPT/world_model/LP_PRODUCTION_INTEGRATION_PLAN_2026-11-07.md` and `ChatGPT/world_model/TESTING.md` (the integration plan and test contract).
8. The dated 9 November work-record entries at the end of `ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md` for the full day's chain of evidence.

## 11. Integration verification checkpoint, 9 November

**9 November (integration verification) - solver restored; all 266 tests pass without skips.** Missing Clarabel user-site packages were restored from the same three approved, hash-verified wheels using the existing owner (1.82 s; cause of the repeated absence unknown). ASP archive/version readback is recorded; real stereo remains untested. Receipt: ChatGPT/world_model/evidence/stereo_install_integration_20261109.json. Owners 358; remaining 25367.28 s; attempts 7/14, layouts 93/101; output remaining 19678554804 bytes. LP-E024 exclusion masks remain HELD.

The local solver package directory was absent again. Reuse of the approved retained wheels restored Clarabel 0.11.1; the cause remains unknown. Initial suite: 6 skips; final suite: all 266 tests pass, no skips. Manifest valid, 75 identities checked; production_ready remains false. Retention counter: 16375624320.0 bytes since audit, including a conservative ASP install/archive charge. Original install/smoke timing and deleted output sizes remain unknown. Recheck imports before the next owned production step.

## 12. Southland source checkpoint, 10 November

**10 November - Southland source acquired and read back at 25 m.** The fixed LP-E024 NZ candidate now has a 50 km view and a 53 km support grid, both reloaded exactly. Original 8 m delivery from locked 3 m LiDAR overviews and a native 1 m centre sample are retained. Qualification is pending; exclusion masks remain HELD. Record: ChatGPT/world_model/LP_E024_SOUTHLAND_ACQUISITION_2026-11-10.md. Owners 366; remaining 25265.94 s; attempts 7/14, layouts 93/101; output remaining 19322086466 bytes. Next provider: ELVIS NSW rolling slopes.

356468338 bytes newly charged; retention 16732092658.0 bytes since audit. Eight owners consumed 101.342245 s, with all children closed. All 266 local tests pass, no skips. The original service WKT needs explicit semantic/numerical checks; strict EPSG lookup and CRS equality fail. The existing sampler allows at most 20 million cells per member: lossless local tiling, with decoded equality, resolved that bound without changing guards. See the source record for exact attempts, sampling chain and limitations. The earlier four US readbacks and six original reference identities remain preserved. No mask, terrain, layout or eligibility approval is inferred.

## 13. Solver repair and NSW checkpoint, 10 November

**10 November - solver absence now fails; NSW coverage gap recorded.** Project-local numerical environment verified, 270 tests pass without skips with user-site unavailable. Fixed NSW view contains NoData; no 25 m grids or eligibility produced. Records: ChatGPT/world_model/SOLVER_ENVIRONMENT_REPAIR_2026-11-10.md and LP_E024_NSW_SOURCE_ROUND_2026-11-10.md. Owners 375; remaining 25205.72 s; attempts 7/14, layouts 93/101; output remaining 18568430411 bytes. Exclusion masks remain HELD. Next provider: IGN France.

753656055 bytes charged; retention 17485748713.0 bytes since audit. All nine owners closed; 60.221214 s charged including the pre-owner failure. NSW remains a gap requiring another suitable source at the fixed footprint, or separate approval to move it. Original data and all failed attempts retained; no source sampler or production kernel changed. Use test entry v5; prior missing-solver green reports are historical failures of test admission, not verification of the solver.

## 14. France and England checkpoint, 10 November

**10 November - France access gap and partial Devon acquisition recorded.** IGN catalogue returned 403; EA retry retained 7/32 verified 8 m tiles before HTTP 429. Native sample comparison passed; no 25 m grids or eligibility. Record: ChatGPT/world_model/LP_E024_IGN_EA_SOURCE_ROUND_2026-11-10.md. Owners 385; remaining 25130.52 s; attempts 7/14, layouts 93/101; output remaining 18504387701 bytes. Exclusion masks remain HELD. Next: resolve EA retry policy before a bounded resume; Poland/Japan protocol rounds remain independent options.

64042710 bytes charged; retention 17549791423.0 bytes since audit. All ten owners closed; 75.198255 s charged. Do not issue a third acquisition variation from the failed retry. The source record gives the smallest discriminating tests, exact partial-archive identity and the existing recovery flags. No 25 m Devon grids, masks or terrain were produced. The full bank still needs scientific qualification, followed by the held exclusion review. Marine spacing and shore decisions remain outstanding.

## 15. England and Poland continuation, 10 November

**10 November - England collar gap and Poland continuation.** England has a confirmed required-collar gap; Poland retained 35/36 tiles, all read back clean, before a second RemoteDisconnected. No complete 25 m grids or source admission. Paced raw-GIS downloader v8 passes 277 tests with zero skips. Record: ChatGPT/world_model/LP_E024_EA_PL_CONTINUATION_2026-11-10.md. Owners 401; remaining 23652.24 s; attempts 7/14, layouts 93/101; output remaining 18204029263 bytes. Exclusion masks remain HELD. Next: Stop the Polish acquisition route after two failures; retain the exact missing-tile diagnostic and native-file comparison for a later round. Japan GSI protocol discovery is the next independent approved source task. Masks remain HELD; marine spacing and shore decisions remain open.

1478.282583 s and 300358438 retained bytes charged. No source admission or production launch follows from code CI. England has a known gap in the required 53 km collar despite no invalid native centres in the acquired part of its 50 km view. Use raw-GIS v8 for future paced requests; v7 remains preserved as this round's actual acquisition producer. Stop the Polish acquisition route after two failures; retain the exact missing-tile diagnostic and native-file comparison for a later round. Japan GSI protocol discovery is the next independent approved source task. Masks remain HELD; marine spacing and shore decisions remain open.

## 16. GSI protocol and Polish source-quality checkpoint, 10 November

**10 November - GSI gaps and completed Polish grids with a quality blocker.** GSI LiDAR centre layers leave 31 shared missing cells. Poland now has verified 25 m view/support grids after one unchanged missing-tile request, but exact zeros occupy 10.027825 percent of its view and remain unqualified. Records: ChatGPT/world_model/LP_E024_GSI_PROTOCOL_2026-11-10.md and LP_E024_POLAND_GRID_CHECK_2026-11-10.md. All 284 local tests pass, zero skips. Owners 411; remaining 23567.81 s; attempts 7/14, layouts 93/101; output remaining 17989768538 bytes. Next: Compare native source files at the Polish zero regions and Japanese missing cells, retaining datum and land/water semantics. No further bulk transfer establishes quality. Exclusion masks remain HELD; marine spacing and shore decisions remain open.

84.427093 s and 214260725 retained bytes charged. No source admission or production launch. Use gsi_dem_v2 for future GSI PNG decoding; v1 remains the producer of this round's verified 8-bit samples. Mechanical coverage and finite values do not resolve the Polish zero-height regions.

## 17. Native-source checkpoint, 10 November

**10 November - Polish WCS zero artifact confirmed against native LiDAR.** The original sheet gives 127.93 m at a delivered zero; 1009/1024 colocated WCS cells differ between zero and positive terrain. Preserve the 25 m WCS grids as failed qualification evidence. One native sheet acquired; the adjacent transfer timed out. Japan's 31 missing cells are located exactly; authenticated native access is pending. Record: ChatGPT/world_model/LP_E024_NATIVE_SOURCE_CHECK_2026-11-10.md. All 284 local tests pass, zero skips. Owners 418; remaining 23406.79 s; attempts 7/14, layouts 93/101; output remaining 17953750951 bytes. Next: Test the provider-compressed native XYZ format against the retained Polish ASCII sheet before a deduplicated coverage/cost plan. Japan native files await GSI account access. Exclusion masks remain HELD; marine spacing and shore decisions remain open.

161.021966 s and 36017587 retained bytes charged. No source admission or production launch. The large Polish WCS delivery is unfit for use as terrain at the demonstrated locations; never interpret its finite-value pass as source-quality acceptance.

## 18. Eight-area qualification checkpoint, 10 November

**10 November - eight-area qualification complete to confirm plates, author review pending.** The author's "go" replaces the 9 November mask hold. Proposed dry-source area is 6,920.196875 km2, a shortfall of 853.803125 km2 against unit-1 before later selection losses; USGS supplies 92.72 percent. Eight candidates, four provider lineages; Africa/Asia gaps remain. Original heights, three anchor masks and accepted water exclusions are preserved. Record and four plates: ChatGPT/world_model/LP_E024_QUALIFICATION_ROUND_2026-11-10.md. No new area is admitted; no composition, sampling or fit before plate confirmation. Poland, Japan, NSW, France and England stay out. TA-020 is fixed: 7-15 count law, current manifest v3; all 285 local tests pass with zero skips. PR #17 already merged fec0c6033. Owners 423; remaining 23337.24 s; attempts 7/14; layouts 98/101, three remain; output remaining 17708092022 bytes. Next: author confirms the four proposed masks, then address the measured eligible-area deficit within standing authority; no provider round was reopened here.

## 19. Expanded district collection, in progress

**10 November - author confirmed the eight LP masks; collection expanded to all 23 confirmed district banks and is IN PROGRESS.** PR #18 is merged. The eight LP source masks admit 6,920.196875 km2, still 853.803125 km2 short of unit-1 under single use; USGS supplies 92.72 percent. The author instructed collection through samples for all requisite defined districts, then a consolidated question list. New windows and fragments are retained at 25 m but are not qualified bank members. Scope, source hashes, coverage gaps and transport validation: ChatGPT/world_model/DISTRICT_SAMPLE_COLLECTION_2026-11-10.md. Other mountain pairing rows and unconfirmed categories remain proposals. No composition, fitting or new numerical DSM weighting. Completed-owner checkpoint charges 4492.100101 s; 468 owners recorded; 18845.14 s remain before the still-active jobs are charged. Attempts 7/14; layouts 98/101, three remain. Full local suite: 290 tests, zero skips. Continue acquisition and qualification evidence, preserve all gaps, and ask the final consolidated questions at the authorized stopping point.

## 20. District collection stopped at explicit gaps

**10 November - district collection stopped with access and qualification gaps, not all-bank completion.** Numeric windows or fragments are retained for 164 approved rows across 20 new banks, plus the eight confirmed A1 sources: material in 21 of 23 banks. Huge-T and large-T have no numeric samples; medium-T has five. Tiny and incomplete survey fragments do not satisfy the 7-15 qualified-example law. No new source is admitted. A1 remains 6,920.196875 km2, 853.803125 km2 short; USGS supplies 92.72 percent. The expanded Uruguay read is the same source and remains unqualified. All collection jobs are closed; 3343.65 owned seconds remain after this checkpoint. Attempts 7/14; layouts 98/101, three remain. Independent saved-grid verification: 165 passed. Full local suite: 290 tests, zero skips. Exact gaps, access evidence, method limitations and consolidated continuation questions: ChatGPT/world_model/DISTRICT_SAMPLE_COLLECTION_2026-11-10.md. Do not run composition, fitting, footprint moves, stereo production or proposed numerical DSM weights from this record.

## 21. Author decisions and coverage explanation, 11 November

**11 November author decisions - Haiti substitution and calibrated DSM confidence APPROVED.** The author answered "yes" to the Massif de la Selle substitution (18.35 N, 72.10 W, half-width 25 km plus context, replacing the Dominican window) and "yes" to the proposed vegetation-confidence tiers and uncertainty weighting, with calibration before use. These two approvals supersede their earlier pending status; source coverage/licence/qualification and calibration evidence remain required. Other footprint moves and stereo production are not released. The author asked how to enable DEMNAS/LiPAD access and which classes/districts have examples; item 4 was not a layout-budget approval. Three layouts remain. The 23-bank collection counts and admitted areas are unchanged. Exact decisions, access steps, all-bank coverage and missing proposed categories: `ChatGPT/world_model/DISTRICT_APPROVALS_AND_COVERAGE_2026-11-11.md`.

## 22. Alternate-source acquisition, 11 November

**11 November - alternate-source collection checkpoint.** 171 approved new rows now retain numeric windows or fragments across 21 new banks, plus the eight confirmed A1 sources: material in 22/23 banks. Huge-T has 0, large-T has 1, medium-T has 6; these are raw counts, not qualified banks. No new source is admitted. A1 remains 6,920.196875 km2, short by 853.803125 km2, with USGS at 92.72 percent. All collection jobs are closed; 1277.86 owned seconds remain. Attempts 7/14; layouts 98/101, three remain. Independent saved-grid verification: 172 passed. Full local suite: 290 tests, zero skips. Source evidence, limitations, registered DEMNAS download plan and continuation questions: ChatGPT/world_model/DISTRICT_ALTERNATIVE_SOURCES_2026-11-11.md. Haiti and calibrated DSM confidence approvals remain effective; calibration, qualification and confirm plates remain required. No composition, fitting, other footprint moves or stereo production is released.

## 23. District gap follow-up, 11 November

**11 November - district gap follow-up checkpoint.** 172 approved new rows now retain numeric windows or fragments across 21 new banks, plus the eight confirmed A1 sources: material in 22/23 banks. Huge-T has 0, large-T has 1, medium-T has 6; these are raw counts, not qualified banks. No new source is admitted. A1 remains 6,920.196875 km2, short by 853.803125 km2, with USGS at 92.72 percent. All Codex-owned collection jobs are closed; the author-controlled DEMNAS ArcGIS job is not reconciled here; 884.26 owned seconds remain. Attempts 7/14; layouts 98/101, three remain. Independent saved-grid verification: 173 passed. Full local suite: 290 tests, zero skips. Source evidence, limitations, registered DEMNAS download plan and continuation questions: ChatGPT/world_model/DISTRICT_GAP_FOLLOWUP_2026-11-11.md. Haiti and calibrated DSM confidence approvals remain effective; calibration, qualification and confirm plates remain required. No composition, fitting, other footprint moves or stereo production is released.

## 24. DEMNAS recovery, 11 November

**11 November - DEMNAS recovery checkpoint.** 173 approved new rows now retain numeric windows or fragments across 22 new banks, plus the eight confirmed A1 sources: material in 23/23 banks. Huge-T has 1, large-T has 1, medium-T has 6; these are raw counts, not qualified banks. No new source is admitted. A1 remains 6,920.196875 km2, short by 853.803125 km2, with USGS at 92.72 percent. All Codex-owned jobs are closed; recovered DEMNAS storage is conservatively charged, while author-run execution time remains unknown; 776.94 owned seconds remain. Attempts 7/14; layouts 98/101, three remain. Independent saved-grid verification: 174 passed. Full local suite: 290 tests, zero skips. Source evidence, limitations, registered DEMNAS download plan and continuation questions: ChatGPT/world_model/DISTRICT_ALPINE_CONTINUATION_2026-11-11.md. Haiti and calibrated DSM confidence approvals remain effective; calibration, qualification and confirm plates remain required. No composition, fitting, other footprint moves or stereo production is released.

## 25. A1 expansion and priority review, 11 November

**11 November - A1 expansion and priority review checkpoint.** The author authorized the final three layouts; all are prepared and charged, layouts 101/101, zero remain. Uruguay has 578.805625 km2 of provisional additional candidate area, not admitted; if qualified and confirmed, A1 would still lack 274.997500 km2 and USGS would supply 85.56 percent. Current admission remains 6,920.196875 km2, deficit 853.803125 km2, USGS 92.72 percent. Papua's four empty tiles remain unresolved despite the author's "no errors reported"; Haiti has 258.032500 km2 of zero heights outside mapped water. Raw collection remains 173 new rows plus eight accepted A1 sources, material in 23/23 banks, not qualified-bank completion. All 11 new owners are closed; the interrupted owner is conservatively charged at 180 seconds, actual timing unknown. 423.31 owned seconds remain; attempts 7/14. Independent saved-mask/source checks passed; 290 local tests, zero skips. Review plates, exact exclusions, qualification gaps and three continuation questions: ChatGPT/world_model/PRIORITY_SOURCE_REVIEW_2026-11-11.md. Existing Haiti and calibrated DSM-confidence approvals stand. No composition, fitting, source admission, new footprint moves or stereo production is released.
