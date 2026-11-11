# LP-E024 global source roster, 9 November 2026

The author's 9 November instruction (recorded verbatim at the head of AGENTS.md, with its same-day clarification): every terrain type subdivides into district categories (for plains: dry highland plains, lowland plains, wet coastal plains, mountain plains, and so on), EACH category gets its own bank of 7 to 15 varied examples from around the globe, and each category becomes its own generation module invoked during terrain generation where that district occurs, replacing any one-generator-per-type pattern.

This roster is the bank for ONE plains district category: LP-E024's rolling, dendritically dissected plains without caprock, the first category in production. The other plains categories and every other terrain type receive their own 7-15 banks and modules as their districts are selected; the coverage matrix's 104 blocked instances are the queue that will drive those rosters. This supersedes the same-day options A and C, which widened only the existing neighborhoods and did not satisfy the global floor. The proposal: a 13-area bank, the six existing references preserved (three widened for coverage) plus seven new candidate areas across five more regions of the globe. Approving this roster authorizes discovery and acquisition attempts only; every per-source gate (bare-earth lineage, native/effective support, datum, land cover, imagery, variety, no-copy) runs before any area joins the qualified bank, and any candidate may fail and be replaced.

Architecturally, the module shape already exists on this category: the typed slice profile route (producer v127 through runner v62) is the generation path that consumes this category's qualified bank; later categories follow the same pattern with their own profiles, banks and gates.

## Coverage arithmetic

Unit-1 editable basin: 7,774 km2. Single-use-per-source composition needs the bank comfortably above that. This roster's gross: the widened trio 3 x 2,500 km2 plus the three existing anchors (~324 km2) plus seven new areas at about +-15 km (~900 km2) each: roughly 14,100 km2 gross before exclusion cuts, giving selection slack and variety headroom.

## The roster

Existing, preserved (widen the trio to +-25 km; anchors unchanged until their providers cooperate):

| # | id | region | centre | provider / lineage | note |
|---|----|--------|--------|--------------------|------|
| 1 | nebraska_loess | US Great Plains (N. America) | 40.50 N 96.50 W | USGS 3DEP bare earth, NAVD88 | qualified; widen to +-25 km |
| 2 | kansas_west | US dissected High Plains | 39.50 N 100.50 W | USGS 3DEP, NAVD88 | qualified; widen to +-25 km |
| 3 | georgia_plain | US coastal-plain dissection | 32.50 N 82.50 W | USGS 3DEP, NAVD88 | qualified; widen to +-25 km |
| 4 | uruguay_lomadas | Uruguay lomadas (S. America) | 33.25 S 56.50 W | national MDT, EGM2008 | delivery quality pending; expansion attempt |
| 5 | campina_cordoba | Andalusian campina (Europe) | 37.55 N 4.85 W | IGN MDT05, EGM2008-REDNAP | prior outer requests failed HTTP 500; retry bounded |
| 6 | campina_guadalete | Guadalete campina (Europe) | 36.80 N 6.00 W | IGN MDT05 | as above |

New candidates (each subject to the full discovery, acquisition and qualification gates; order is priority, not commitment):

| # | id | region | centre (approx) | provider / lineage | access risk |
|---|----|--------|------------------|--------------------|-------------|
| 7 | iowa_till | southern Iowa dissected till plain (N. America) | 41.0 N 94.2 W | USGS 3DEP bare earth, NAVD88 | low: proven endpoints |
| 8 | nz_southland_downs | Southland/Otago rolling downlands (Oceania) | 46.1 S 168.6 E | LINZ 1 m LiDAR DEM, NZVD2016, open licence | low-moderate: new provider workflow |
| 9 | nsw_rolling_slopes | NSW central-west rolling country (Australia) | 34.3 S 148.3 E | Geoscience Australia ELVIS LiDAR DEM, AHD | moderate: patchwork coverage; pick a covered tile set |
| 10 | caux_picardy | Pays de Caux / Picardy dissected chalk plain (Europe, France) | 49.7 N 0.8 E | IGN RGE ALTI 1 m, NGF-IGN69, open | low-moderate |
| 11 | devon_rolling | mid-Devon rolling dissected country (Europe, UK) | 50.8 N 3.8 W | Environment Agency 1 m LiDAR composite, ODN | low-moderate |
| 12 | poland_till | north-Polish dissected till plain (Europe) | 53.0 N 19.5 E | GUGiK ISOK 1 m LiDAR, PL-KRON86/EVRF | moderate: service protocol |
| 13 | hokkaido_rolling | Hokkaido rolling farmland hills (Asia, Japan) | 43.3 N 142.5 E | GSI DEM5A (LiDAR-derived bare earth), JGD2011 | moderate: registration/download workflow |

Explicit gap, recorded rather than silently skipped: Africa currently offers no open bare-earth LiDAR/DTM lineage this subclass can qualify (continental products are surface models; GLO-30 was already ruled a discovery lineage, not qualification material). If one surfaces, it joins a later round; the 7-15 band is met without it.

## Order of execution on approval

1. Discovery/metadata round for the seven candidates (the 31 Oct pattern: provider metadata, native support, datum, land cover; owner-run, failures retained). Candidates that fail discovery are replaced or dropped, keeping at least 7 total areas.
2. Acquisition: the widened trio on proven endpoints; anchors' expansion attempts; qualified candidates' footprints. All payloads charged against the output allowance; failed requests retained.
3. Per-source qualification and exclusion-cut masks, with the confirm plate round to the author before any composition.
4. Then the recorded unit-1 order: basin arrangement, receiving-aware sampling, course constraints, the gated candidate fit.

Nothing here is terrain, admission or acceptance; the roster bounds discovery and acquisition attempts only, inside the standing resource envelope.

## 10 November acquisition checkpoint

**10 November - Southland source acquired and read back at 25 m.** The fixed LP-E024 NZ candidate now has a 50 km view and a 53 km support grid, both reloaded exactly. Original 8 m delivery from locked 3 m LiDAR overviews and a native 1 m centre sample are retained. Qualification is pending; exclusion masks remain HELD. Record: ChatGPT/world_model/LP_E024_SOUTHLAND_ACQUISITION_2026-11-10.md. Owners 366; remaining 25265.94 s; attempts 7/14, layouts 93/101; output remaining 19322086466 bytes. Next provider: ELVIS NSW rolling slopes.

## 10 November NSW coverage checkpoint

**10 November - solver absence now fails; NSW coverage gap recorded.** Project-local numerical environment verified, 270 tests pass without skips with user-site unavailable. Fixed NSW view contains NoData; no 25 m grids or eligibility produced. Records: ChatGPT/world_model/SOLVER_ENVIRONMENT_REPAIR_2026-11-10.md and LP_E024_NSW_SOURCE_ROUND_2026-11-10.md. Owners 375; remaining 25205.72 s; attempts 7/14, layouts 93/101; output remaining 18568430411 bytes. Exclusion masks remain HELD. Next provider: IGN France.

## 10 November France/England checkpoint

**10 November - France access gap and partial Devon acquisition recorded.** IGN catalogue returned 403; EA retry retained 7/32 verified 8 m tiles before HTTP 429. Native sample comparison passed; no 25 m grids or eligibility. Record: ChatGPT/world_model/LP_E024_IGN_EA_SOURCE_ROUND_2026-11-10.md. Owners 385; remaining 25130.52 s; attempts 7/14, layouts 93/101; output remaining 18504387701 bytes. Exclusion masks remain HELD. Next: resolve EA retry policy before a bounded resume; Poland/Japan protocol rounds remain independent options.

## 10 November England/Poland continuation

**10 November - England collar gap and Poland continuation.** England has a confirmed required-collar gap; Poland retained 35/36 tiles, all read back clean, before a second RemoteDisconnected. No complete 25 m grids or source admission. Paced raw-GIS downloader v8 passes 277 tests with zero skips. Record: ChatGPT/world_model/LP_E024_EA_PL_CONTINUATION_2026-11-10.md. Owners 401; remaining 23652.24 s; attempts 7/14, layouts 93/101; output remaining 18204029263 bytes. Exclusion masks remain HELD. Next: Stop the Polish acquisition route after two failures; retain the exact missing-tile diagnostic and native-file comparison for a later round. Japan GSI protocol discovery is the next independent approved source task. Masks remain HELD; marine spacing and shore decisions remain open.

## 10 November GSI and Polish quality checkpoint

**10 November - GSI gaps and completed Polish grids with a quality blocker.** GSI LiDAR centre layers leave 31 shared missing cells. Poland now has verified 25 m view/support grids after one unchanged missing-tile request, but exact zeros occupy 10.027825 percent of its view and remain unqualified. Records: ChatGPT/world_model/LP_E024_GSI_PROTOCOL_2026-11-10.md and LP_E024_POLAND_GRID_CHECK_2026-11-10.md. All 284 local tests pass, zero skips. Owners 411; remaining 23567.81 s; attempts 7/14, layouts 93/101; output remaining 17989768538 bytes. Next: Compare native source files at the Polish zero regions and Japanese missing cells, retaining datum and land/water semantics. No further bulk transfer establishes quality. Exclusion masks remain HELD; marine spacing and shore decisions remain open.

## 10 November native-source checkpoint

**10 November - Polish WCS zero artifact confirmed against native LiDAR.** The original sheet gives 127.93 m at a delivered zero; 1009/1024 colocated WCS cells differ between zero and positive terrain. Preserve the 25 m WCS grids as failed qualification evidence. One native sheet acquired; the adjacent transfer timed out. Japan's 31 missing cells are located exactly; authenticated native access is pending. Record: ChatGPT/world_model/LP_E024_NATIVE_SOURCE_CHECK_2026-11-10.md. All 284 local tests pass, zero skips. Owners 418; remaining 23406.79 s; attempts 7/14, layouts 93/101; output remaining 17953750951 bytes. Next: Test the provider-compressed native XYZ format against the retained Polish ASCII sheet before a deduplicated coverage/cost plan. Japan native files await GSI account access. Exclusion masks remain HELD; marine spacing and shore decisions remain open.

## 10 November qualification checkpoint

**10 November - eight-area qualification complete to confirm plates, author review pending.** The author's "go" replaces the 9 November mask hold. Proposed dry-source area is 6,920.196875 km2, a shortfall of 853.803125 km2 against unit-1 before later selection losses; USGS supplies 92.72 percent. Eight candidates, four provider lineages; Africa/Asia gaps remain. Original heights, three anchor masks and accepted water exclusions are preserved. Record and four plates: ChatGPT/world_model/LP_E024_QUALIFICATION_ROUND_2026-11-10.md. No new area is admitted; no composition, sampling or fit before plate confirmation. Poland, Japan, NSW, France and England stay out. TA-020 is fixed: 7-15 count law, current manifest v3; all 285 local tests pass with zero skips. PR #17 already merged fec0c6033. Owners 423; remaining 23337.24 s; attempts 7/14; layouts 98/101, three remain; output remaining 17708092022 bytes. Next: author confirms the four proposed masks, then address the measured eligible-area deficit within standing authority; no provider round was reopened here.
