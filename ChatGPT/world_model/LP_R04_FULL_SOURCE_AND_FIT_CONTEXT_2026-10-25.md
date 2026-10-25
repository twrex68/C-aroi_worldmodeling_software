# LP-R04 full-source binding and next fit context — 25 October 2026 MDT

**Status:** read-only source audit complete; LP-R04 front and further terrain launches remain held. The author chose the southern Himalayan ETOPO slice and answered **“Hold and assess source and fit (Recommended)”** against the west-front plates. This record uses the installed `VerifiedNativeSource` reader and retained R04/Carrand controls; it changes no source, terrain, model, code, hydrology or GIS data. The [west-front assessment](LP_R04_WEST_FRONT_SOURCE_FIT_ASSESSMENT_2026-10-25.md) describes the saved 128×352 Stage D window and its 0.443 crop-local range fit.

## Verified complete R04 source

The authored R04 polygon has **340,671 cells** across native y2830–3843, x3833–4754. The [22-tile readback](evidence/LP_R04_20261025/r04_exact_carry_22tile_source_binding_v1.json), SHA-256 `62e2820aae14e863444fc3f368a902c919da6c1b7ce9ac90168d0d4c8ed4a310`, read every tile that intersects it through the installed hash-checking source reader. It checked the rollout, group verifier/control and payload identities, and counted each R04 cell once. There are **zero active Carrand source-support markers on the R04 polygon**. All **340,671** current source classes match the saved partition; their makeup is:

| Source class | R04 cells | Current start heights different from older Stage C base | Reading |
|---|---:|---:|---|
| 4 range | 261,551 | **112** | The mountain cores are nearly unchanged relative to that older base. |
| 11 margin | 72,441 | **72,441** | Most of the apparent R04 source difference is margin terrain. |
| 8 / 12 context | 3,392 | **3,392** | Surrounding ground also differs. |
| 6 / 7 / 9 | 3,287 | **0** | Other source classes in the polygon. |

The total changed start-height count is **75,945**. Its largest range-cell difference is **30.14 m**, versus **492.46 m** in margins and **656.15 m** in class 8. Thus the previous polygon-wide figure must not be read as 75,945 changed mountain-core cells. The current source's range `z_start` median is **1,765 m** and its finite ceiling median is **6,960 m**; `source_reference_m` median is **4,532 m**, but that reference is not Stage D's direct R04 fit target. The 4,995 R04 cells with a nonfinite ceiling are classes 8/9/12, all with zero positive uplift. No positive-growth R04 cell lacks a finite ceiling. These are source-input statements, not fitted landform acceptance.

The retained R04 C29 prefix is explicitly **before ordinary margins and enclosed-hole smoothing**. It contains **271,729 class-4 cells**, including **261,551 inside** the authored R04 polygon and 10,178 adjacent cells. Only **112 R04 cells on that prefix** differ from the older baseline; **75,833 changed R04 cells are outside it**. This provenance supports an interpretation of current margin/source lineage rather than a lake-bed change to the R04 mountain cores. It does not prove every individual margin shape is geographically correct. The [scope evidence](evidence/LP_R04_20261025/r04_source_fit_scope_v2.json), SHA-256 `c00f25009cda9a80054b372236f360650dccf4f49248f69c25c383edc128c9d6`, records the class and fit-support checks.

The class-4 source is **two separate connected fit components** when labelled with the driver's 8-neighbor rule. Their full source bounds and sizes are:

| Component | All connected class-4 cells | Within R04 polygon | Native bounds `ymin–ymax, xmin–xmax` |
|---|---:|---:|---|
| Northeast | 131,745 | 126,881 | 2825–3420, 4397–4741 |
| Southwest | 139,984 | 134,670 | 3300–3810, 3852–4434 |

Neither touches the generously padded source test frame. The saved west-front terrain crop grows **22,939 class-4 cells**, a local part of the southwest component. Its rescale statistic cannot stand in for either full component's p99 and baseline. This is a concrete reason to keep the local relief verdict and full-R04 fit readiness separate.

## Adjacent LP-8 source scope

The inherited LP-8 region-ID-8 footprint has **312,470 cells**, bounds y3259–4759, x2892–4043 and spans **27 verified native tiles**. Current Carry region membership matches the older locator mask on every one of those selected tiles. Within that footprint, **57,279** start heights differ from the older base and **19,143** source-support markers are active; unlike R04, LP-8 intersects the carried source-support mask. This verifies the selected LP-8 source scope, not its plateau silhouette or the purpose of every marked cell. It also does not exclude a newly added region-8 cell in an unselected tile. The cropped LP-8 shelf's 20 km exterior collar still reaches its saved terrain boundary, so its physical form remains unresolved.

## Context and resource screen before a new field

The installed Stage D fits each connected class-4 component. For a complete target-component diagnostic, a proposed crop includes its bounding box, **24 native cells of code-context halo**, and the complete authored P5 hull with the same halo. A 24-cell halo is a planning bound, not proof that all drainage catchments or geological context fit. Every source tile in the **45-tile combined rectangle** was hash-checked read-only. The two split selections are subsets of it:

| Context | Crop `(y,x,h,w)` | Target class-4 coverage | Other component in crop | P5 class-9 cells | Verified tiles | Crude C34 output screen |
|---|---|---:|---:|---:|---:|---:|
| Northeast | `(2801,4332,688,434)` | 131,745 / 131,745 | 11,535 / 139,984 | 1,603 | 20 | 261.15 MB |
| Southwest | `(3224,3828,611,707)` | 139,984 / 139,984 | 15,953 / 131,745 | 1,603 | 21 | 261.79 MB |
| Both | `(2801,3828,1034,938)` | Both complete | — | 1,603 | 45 | 277.07 MB |

The exact C34 fields previously saved **250,327,473 bytes for three tiles in 88.367 s** and **252,237,528 bytes for six tiles in 76.142 s**, under the existing **268,435,456-byte (256 MiB)** cap. Their difference gives a crude **636,685 bytes per added tile**, but geography and compression differ. Extrapolated split fields leave only **7.28 MB and 6.65 MB** below the cap; the combined field exceeds it by **8.63 MB**. These figures are **screens, not size, RAM or runtime bounds**. The non-monotonic measured times forbid a reliable tile-time slope. The selected source payloads total **17.30 MB** (northeast), **19.66 MB** (southwest), or **37.25 MB** (combined); the producer's large full-grid field copy remains the fixed cost. No field was built, cap changed, or terrain run started in this audit.

**Recommended next proof:** a separately authorized, source-only Stage C build of one split context under the existing cap, with a ten-minute stop and independent 50-field/source-ownership readback, followed by a separately gated Stage D diagnostic. Review only the component complete in that crop; the other component is intentionally partial and must not receive a full-component verdict. First qualify the crop's P5 source hull, grown-domain ownership and catchment support, and select which component to test first. If the cap-risk screen cannot be made acceptable, assess same-line field representation/resource repair **before** any build; do not raise the author-set cap or change terrain math mid-run. A successful pair of split diagnostics would still need whole-LP integration and H1–H13 science/visual gates. The full continent build and GIS layers remain later stages.

**REUSE CHECK:** reused `l3_source_support_v13.VerifiedNativeSource`, `carrand_full_native_tile_plan_v1`, `lp_verified_native_source_contract_v1`, saved C34 field sizes, the R04 prefix and the current decision ledger. No new importer, producer, runner, harness or diagnostic module was installed.

**§7 wall-clock spent:** roughly 15 minutes of read-only source, topology and cost analysis; exact start not captured.
**§7 compute and disk consumed:** seconds of tile/array reads and JSON checks; two small evidence JSONs, no new field, solver, terrain or GIS output.
**§7 files added:** this record and two evidence JSONs; the decision ledger and prior assessment receive cross-links.
**§7 product value:** the complete R04 source now has verified tile and fit-component boundaries, and the next terrain proof has explicit coverage and cap risks before compute.
