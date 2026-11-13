# Approved rosters, source coverage and supervisor repair

The author approved all eleven roster pages and continued source qualification toward the 50 m Lishan and Palantine plate. [Exact authority](evidence/nq13/APPROVAL.json) retains the wording and page hashes. [Independent bindings](evidence/nq13/verify_r1/out/VERIFY.json) also verify the eleven unchanged catalogue hashes. Preferred leads proceed to qualification; rejected examples remain rejected. This supersedes the batch-decision and diagnostic stops in the closed ncr13 record without rewriting that evidence. No further approval of these same rosters is required.

## Napf and Maniototo: why the blanks differ

**Napf is principally an incomplete acquisition.** The complete retained catalogue contains 2,859 latest 2 m tiles. The earlier bounded job selected 800, successfully read 574, and left 226 unattempted; another 2,059 catalogue tiles were outside that selected batch. All 574 reads succeeded. The old 52 km context contains 901,301 numeric cells of 4,326,400 at 25 m, or 20.8326 percent. There was no project canopy or occlusion exclusion mask.

Of the 3,425,099 missing cell centres, 3,408,608 (99.52 percent) fall in unattempted tiles. The remaining 16,491 lie within 25 m of an attempted tile edge, independently checked row by row. This is consistent with edge resampling. Catalogue tile footprints cover every cell centre of the retained frame; that demonstrates available catalogue coverage, not inspected heights for unrequested tiles. Full recovery still requires reading and checking the missing data. Current complete 50 m numeric support inside the approved 50 km study is only 551.1725 projected km2, before scientific exclusions.

The provider describes swissALTI3D as a terrain model without vegetation and development, distributed in 1 km tiles. Its fine spacing is not evidence that the missing local tiles were acquired. [swisstopo product specification](https://www.swisstopo.admin.ch/en/height-model-swissalti3d).

**Maniototo is a provider coverage gap in the retained lidar product.** All four requested LINZ tile rectangles cover every cell centre of the 39 km retained context, and all four reads succeeded. Only 400,491 of 2,433,600 cells are numeric (16.4567 percent); 2,033,109 missing cells are inside those requested rectangles. The acquisition applied no project exclusion mask. A 2025 GNS report explicitly identifies the Maniatoto Basin lidar gap and describes a basin-wide 1 m photogrammetry DSM. This independently supports the coverage diagnosis, while leaving the current alternative product's access, quality and usable ground area unverified. [GNS Science report 2025/48, methodology pages 2-3](https://maps.orc.govt.nz/hazards/ArchiveDocs/Review%20and%20update%20of%20active%20geological%20fault%20and%20fold%20characterisation%20in%20the%20Otago%20region%20%28August%202025%29.pdf).

Neither gap establishes inaccessible national data, a vegetation mask, or an occlusion affecting every available product. A DSM remains a possible source where dated imagery and vegetation/works screening establish usable ground representation. Maniototo remains rejected as a positive D06 extensional-range example because of its compressional setting, independently of coverage; obtaining more pixels would not fix that class mismatch.

## Supervisor failure: reproduced cause and bounded fix

The full diagnostic with the suite inside the owned worker passed all 394 unchanged tests. A focused reproduction restored the extra Python launcher used by the failed ncr13 wrapper and reproduced the assertion in 0.579 seconds. Its retained worker error is **WinError 1816**, raised while creating the grandchild. This is an exhausted process quota, not expiry of the four-second readiness deadline.

The existing four-CPU owner permits eight simultaneous processes. Windows project-venv invocations use a launcher plus a base interpreter. The suite/controller/worker/grandchild tree fits eight; an additional Python wrapper requests ten. The corrected owned worker calls the existing validator and v5 test entry point in process. No owner cap, CPU limit, startup deadline or production supervisor behavior was loosened.

A second defect obscured that failure: the controller fixture called `.get()` on a null completion. The new regression first reproduced the resulting AttributeError, then the fixture was corrected to return failure normally. Startup failures now retain controller output, owned worker errors and the attempt receipt in the assertion before temporary cleanup. This preserves future diagnosis instead of discarding the cause.

Evidence: [nested reproduction](evidence/nq13/nested_r1/out/CONTROLLER.json), [regression before the fix](evidence/nq13/regression_red/out/TESTS.json), [corrected full suite](evidence/nq13/checks_r1/out/TESTS.json), [in-process checks](evidence/nq13/run_checks.py). The corrected full run passes **395 tests, zero skips**, under the unchanged 300-second cap. Manifest v6 remains valid and explicitly not production-ready.

## Source qualification checkpoint

The approved study geometries are now bound to exact retained support. All 29 source grids retain their original hashes and heights. Complete registered 50 m support uses four valid 25 m cells; transformed study corners are screened inside the approved square. The independent checker verifies every raw numeric cell and every four-cell support intersection. Study-area figures remain projected numeric-support screens, not eligible ground areas, geodesic accepted areas, role masks or calibrated envelopes. Literal sentinels are unavailable; exact zeros remain unclassified, including the known Maladeta and coastal holds.

| Bank | Preferred roster leads | Retained preferred entries | Numeric support at least 1,000 projected km2 |
|---|---:|---:|---:|
| D02-front | 8 | 3 | 3 |
| D02-hinterland | 8 | 2 | 2 |
| D05 | 7 | 4 | 3 |
| D06 | 7 | 0 | 0 |
| D07 | 8 | 1 | 1 |
| D08 | 7 | 2 | 2 |
| D11 | 7 | 2 | 2 |
| D13 | 7 | 0 | 0 |
| D16 | 8 | 3 | 3 |
| D17-lake | 8 | 1 | 1 |
| D17-mouth | 7 | 1 | 1 |

Canterbury appears in two banks with unresolved distinct roles; these entries are not independent landscapes. Eighteen entries clearing this numeric screen do not become eighteen qualified examples. Inherited provider-route labels can be prospective fallbacks; actual retained provider identity comes from each readback. All eleven new banks still have zero newly qualified examples and zero newly admitted area. The existing eight A1 landscapes and manifest v6 use restrictions remain unchanged. T6 is not invoked.

The [source report](evidence/nq13/retained_r1/out/RETAINED_QUALIFICATION.json) and [bank qualification state](evidence/nq13/retained_r1/out/BANK_QUALIFICATION_STATE.json) distinguish missing acquisition from pending scientific qualification. Dated imagery, local geological roles, water/works/canopy/ice masks, boundary uncertainty, complete measurement support and regional independence remain gates. The 7-15 / 1,000-5,000 / 10,000 km2 / three-continent laws continue to apply, with the documented conditional T6 exception only where supported.

D06 lacks a retained preferred positive example. One approved Ruby Valley window was therefore prepared for bounded USGS 3DEP acquisition: unchanged 50 km study, 65 km context, 50 m export, explicit 1/3-arc-second source-item locking and retained interpolation metadata. Regional extensional context is supported by [USGS Ruby Mountains research](https://www.usgs.gov/publications/rapid-middle-miocene-extension-and-unroofing-southern-ruby-mountains-nevada); two complete range/basin cycles inside this exact window remain to be demonstrated. The custom-coordinate catalogue query returned HTTP 504. A single bounded change to the previously used WGS84-envelope query also returned 504. Both failed receipts are retained; neither reached the height request. No numeric payload or successful source acquisition is claimed. No further automatic request to that failing endpoint is queued.

The next useful work is to qualify the already retained Western Cascades, Flat Tops and Canterbury roles with dated imagery and explicit exclusions, and locate bounded numeric access for D06 and D13. Napf recovery should use the complete catalogue and preserve the original sparse sample, rather than reinterpret missing tiles as excluded terrain. The old 52 km catalogue does not prove coverage of every part of the new 65 km context. A whole-window Napf recovery must be costed from the observed 574 reads in 555.766 seconds; the existing balance does not authorize an unlimited recovery batch. No new terrain or review-layout allowance is granted by roster approval. Prepare concrete review content before requesting any additional layout allocation.

The full LP plate remains held until all required banks qualify. This round changes neither the failed inland terrain nor its 121,671 interior sinks, producer pins, scientific holds, authored geography, marine resolutions or resource ceilings.

## Closed resource checkpoint

All eight owners are closed, including four retained failures. Exact spend: 334.224200800 owned seconds; **489.77 seconds remain**. Conservatively inventoried new/changed payload: 5,137,988 bytes; **4,025,548,253 bytes remain**. No resource increase was requested or inferred. No new layout or terrain attempt was used. The prior 40-layout overrun remains explicit. The GitHub PR/CI record supplies subsequent publication status; local validation is complete.
