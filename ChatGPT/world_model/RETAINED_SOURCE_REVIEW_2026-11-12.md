# Retained-source qualification review, 12 November 2026

Author instruction: "Bump test cap to 300 seconds. Layouts approved. Proceed". This approves the two proposed layouts and raises the complete local test allocation from 140 to 300 seconds. The round uses existing time/storage: at most 300 seconds for retained-source checks, 100 for independent verification, 60 for the two layouts and 300 for the full suite, total 760 seconds, with 200 MB of outputs. Starting balance: 3,590.31 owned seconds and 5,410,983,087 output bytes. The layout ceiling becomes 122, with two available. Existing four-CPU, memory and free-disk safeguards stand. This is not a source-admission or terrain-generation decision.

Reuse the exact Southland DTM and verified 2023 imagery, Spanish source strips and image caches, original feature records, independent readback methods and house renderer. Preserve old arrays/masks, failed attempts and source identities. The reviews will separate district morphology, natural-neighbor context and observed human works, and assess the unincorporated retained Spanish strips. No new elevation acquisition or footprint move is needed for this round.

The generator reference law remains 7-15 distinct regional samples per district/subdistrict, each 1,000-5,000 km2, at least 10,000 km2 per bank and three continents where possible. Quality and geographic independence precede counting. The 7,774 km2 fitting basin remains historical engineering evidence. No exact Earth mosaics are a generation objective.

## Completed source review

All three landscapes now exceed the preliminary 1,000 km2 size screen after the stated holds. This establishes a reviewable size candidate, not automatic scientific qualification. No new elevation download, footprint move, elevation resampling, fitted terrain or distinct physical example was created.

| Landscape | Observed km2 | Candidate after holds km2 | Held km2 | Provisional rolling role km2 |
|---|---:|---:|---:|---:|
| Cordoba | 1,901.000000 | 1,240.659375 | 660.340625 | 857.116250 |
| Guadalete / Jerez | 2,302.000000 | 1,096.086250 | 1,205.913750 | 376.770625 |
| Southland | 2,500.000000 | 1,988.540625 | 511.459375 | 322.378750 |

These projected cell areas distinguish the candidate landscape from its district core and neighboring terrain. The user did not set a minimum core fraction, and none is invented here. Conversely, context is not relabeled A1 merely to make an area target. These three candidates total 4,325.286250 km2; this is not a qualified bank total or a claim about the other retained examples.

### Spanish retained context

[Spanish review layout](evidence/LP_R04_20261025/rsp12/out/review_retained_spain.png), SHA-256 `c6b2b0c79e89fdf4f47818fe66b8676fe72eeea2a8c2f02e3854defefe7c60c6`.

The earlier packages omitted acquired north/west/east strips. Exact integer-cell joins now recover them within the existing 50 by 50 km frames. Source gaps remain explicit. The original candidate and quality-hold cells are unchanged. Newly incorporated cells retain their saved conservative strip masks, including water, roads, works and ambiguous-ground cuts. This is deliberately conservative: no broad historical hold is relaxed here.

Cordoba adds 32.522500 km2 of candidate context from its western strip. Guadalete adds 183.521875 km2 from north (81.781875), east (78.815625) and west-middle (22.924375). Its previous 87.435625 km2 size deficit is therefore closed by retained evidence, leaving 96.086250 km2 above the minimum. The southern strips were already present and contribute no duplicate area. Recovered context is not another physical sample.

Both remain managed sedimentary campina landscapes with distinct local names and a shared Andalusian parent region and IGN provider. The regional interpretation and primary IAPH/PNOA references remain in [the preceding review](REFERENCE_ROLE_QUALIFICATION_2026-11-12.md). Their common parent region must remain visible in the diversity assessment. Provisional mixed-context roles, local absolute height accuracy, exact local datum realization and unrecorded small works remain limitations. Source lineage is ground-class LiDAR DTM delivered at 25 m with integer-metre heights. PNOA imagery dates are 2013 and 2016, respectively.

### Southland roles and known alterations

[Southland review layout](evidence/LP_R04_20261025/rsp12/out/review_retained_southland.png), SHA-256 `ac8e4cc0ac7c93f167a703a437d68e9db71c5c0514adbbec363fc0496196a24b`.

The unchanged 2,500 km2 DTM and verified January-April 2023 imagery now have separate provisional roles: rolling southern apron (322.378750 km2 after holds), lowland/transition context (716.896875) and structural hill context (949.265000). These broad polygons come from the observed relief/imagery. A retained 250 m uncertainty band marks their boundaries; the polygons are not surveyed geological contacts. In particular, the blue role includes transitions and does not claim every blue cell is an alluvial plain.

The regional distinction is consistent with the official [Southland physiographic description](https://www.es.govt.nz/repository/libraries/id:26gi9ayo517q9stt81sd/hierarchy/community/farming/physiographics-of-southland/physiographics-and-farm-management/Lignite%20Marine%20Terraces%20zone%20web.pdf): parts of the southern hill margin include low-relief sedimentary terrain with drainage modifications. This supports interpretation, not automatic per-cell classification. The council's larger landscape PDF could not be opened through the web tool because of its size; no complete local copy or detailed map read is claimed.

Queries to the [Environment Southland public feature service](https://maps.es.govt.nz/server/rest/services/Public/General/MapServer) were bounded to the existing source frame. Independent comparison with returned object IDs verifies all returned catalogue members for roads (1,137), highways (30), river polygons (5), drainage-network features (55), flood-protection features (75) and towns (23). Query completeness is not a claim that the catalogue records every small human alteration. The major-lake response has zero features and null IDs, retained as unresolved completeness rather than evidence that no ponds exist.

Conservative quality holds are 100 m around known roads/highways, mapped drains/flood works and manually observed works; 150 m around mapped river polygons; and a 500 m screen around town points. The town screen is not a surveyed urban boundary. These review buffers do not calibrate physical widths, erosion rates or vertical error. Minor farm ponds, tracks, drainage and worked ground can remain. Forest is recorded as cover over ground-class DTM, not automatically treated as a DSM canopy error.

Source datum and licence remain the separately pinned Environment Southland LiDAR delivery and its metadata, NZVD2016 and CC BY 4.0, with Environment Southland/Aerial Surveys Ltd and LINZ lineage. The provider's reported height-accuracy specification remains distinct from measured local error. The later LINZ catalogue is not silently substituted for this delivery. See [the original source qualification](LP_E024_QUALIFICATION_ROUND_2026-11-10.md).

## Verification and preserved evidence

The source producer is `rs12/out/REPORT.json`; the separate verifier is `rsv12/out/REPORT.json`. The verifier imports no producer code. It maps output cell centres independently into every original raster, checking 3,859,200 Cordoba and 4,505,600 Guadalete source-cell visits, including overlaps. It checks image priority, candidate masks, old holds and exact integer-cell area counts. Southland's four million mask cells match an independent discrete disk-convolution construction rather than the producer's distance transform. Feature query identities are independently reread. These checks verify custody and the stated numerical operations, not geological truth.

Both final PNGs were opened and inspected. Scale, orientation, image dates, context, colour meanings, holds and source limitations are legible; no layout replacement was required. Large arrays/images remain local with hashes. Small reproducible recipes, approval, reports and owner receipts are published.

One pre-owner launch was refused because its executable path was relative. The corrected launch used an absolute executable. No worker ran on the refusal; one second is conservatively charged and the failure record is retained. All owned execution and payloads, including this refusal, are reconciled below.

## Review gate and continuation

The two authorized layouts are complete. Author review now concerns the **three representative study windows, their separate terrain roles and exact quality holds**, with the limitations above. Confirmation would accept these interpretations for subsequent bank evidence integration; it would not establish complete district-bank qualification, approve generated terrain, or waive local source uncertainties.

After review, bind these exact masks and roles into the district reference records and reconcile all eight A1 regional examples against the 7-15 count, per-example area, 10,000 km2 bank total and continental-variety requirements. Uruguay's retained gaps and the other district banks remain explicit. Do not restart the historical 7,774 km2 fitting-gap chase or acquire additional sources based solely on that test. No additional resources are requested at this checkpoint.

## Closed resource record

**12 November - approved retained-source reviews complete.** Two inspected layouts show candidate landscapes after exact quality holds: Cordoba 1,240.659375 km2, Guadalete 1,096.086250 km2, Southland 1,988.540625 km2. Guadalete closes its preliminary size shortfall using existing strips; no prior exclusion was weakened. Southland roles separate 322.378750 km2 rolling apron from lowland/transition and structural-hill context, with mapped works screened. No new sample/bank qualification or source admission. All five owners closed; one pre-owner refusal charged at one second. 3427.39 owned seconds remain. Full local suite: 318 tests, zero skips, under the approved 300-second wall cap. Two layouts charged, 122/122, zero remain; attempts 7/14. Exact approval, results, limitations and author review gate: ChatGPT/world_model/RETAINED_SOURCE_REVIEW_2026-11-12.md. Next: author review of the three study windows/roles/holds, then all-bank evidence integration and diversity checks. No additional resources requested; no fitting or generation released.

Wall-clock spent: five owned start/result receipts, plus the one-second pre-owner refusal; editing, review and Git/CI are separate.
Compute and disk consumed: 162.915325 charged seconds; 38,376,424 new bytes. Remaining: 3427.39 seconds and 5,372,606,663 bytes.
Files added/accounted: 93 paths or versions; two layouts, zero terrain attempts.
Product value: recovered representative context, explicit Southland roles and known-work screens, exact preservation evidence and two author-review layouts.
