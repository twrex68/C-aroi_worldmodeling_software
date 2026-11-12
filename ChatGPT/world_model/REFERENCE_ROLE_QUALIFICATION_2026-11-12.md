# Representative landscape roles, 12 November 2026

The author's "Proceed" continues the retained-landscape qualification checkpoint, not Earth-patch composition. Reuse the four exact landscape packages, original imagery/features, existing ownership and transport tools, and the house renderer. Preserve historical masks and elevations. This round separates district morphology, neighboring terrain, human alteration, uncertainty and missing support. A source window is not automatically a qualified district sample.

Starting balances from reference_landscape_checkpoint_20261112: 3,844.06 owned seconds, 5,501,356,582 output bytes, two layouts (118/120), attempts 7/14. The remaining integration reservation is 140.625143 seconds. Bound this round to 200 seconds/100 MB for source metadata and targeted imagery evidence, 120 seconds/200 MB for role diagnostics, 60 seconds/20 MB for independent readback, 60 seconds/30 MB and at most two review layouts, and 140 seconds/50 MB for the required full suite. These are caps within existing allowances, not additional requests. Use owned jobs, at most four CPUs and 4 GiB, with the 64 GiB free-disk floor. Preserve failed requests and do not repeat unchanged failures. Current acquisitions are confined to the existing sample footprints and source-quality gaps.

No numerical district-core fraction, universal slope threshold, perfect-rectangle rule or new continental exception is introduced. Broad regional geology supports interpretation but does not automatically classify each cell. Modern land cover and source-vintage imagery have different roles; tree cover alone does not turn a bare-earth DTM into a DSM. Do not relax known source defects to meet area or example counts. No new terrain generation, applied DSM weights or source admission is released by this record.

## Results and review layouts

The two retained Spanish landscapes now include their full already-held southern strips. Each has 1,402 km2 of actual numeric support inside a 50 by 40 km bounding frame. The missing northern wings are explicit missing data, not terrain. Original elevation and image cells join exactly without elevation interpolation. This recovers context inside the existing acquisition scope; it neither moves a source centre nor creates another distinct example.

| Area in km2 | Cordoba | Guadalete / Jerez |
|---|---:|---:|
| Observed numeric terrain | 1,402.000000 | 1,402.000000 |
| Candidate landscape after quality holds | 1,208.136875 | 912.564375 |
| Held for quality review | 193.863125 | 489.435625 |
| Provisional rolling-terrain role within candidate | 857.116250 | 376.770625 |
| Lowland / valley context within candidate | 99.025000 | 318.664375 |
| Unresolved structural / steeper role within candidate | 53.050625 | 82.525625 |
| Mixed southern context within candidate | 198.945000 | 134.603750 |

Cordoba passes the preliminary 1,000 km2 landscape-size screen, but the unresolved roles and quality evidence prevent qualification. Guadalete remains 87.435625 km2 below the sample minimum after holds and is not counted. These are projected cell areas, not a claim that every candidate cell belongs to A1. No representative example or bank has newly qualified.

[Spanish role and quality review](evidence/LP_R04_20261025/rp12/out/review_spanish_roles.png) separates provisional morphology from quality holds. Gold is the rolling candidate, blue neighboring lowland/valley terrain, purple unresolved structural terrain, and green mixed southern context. Pale grey is held and dark grey missing. The independently checked packages and provisional boundary geometry are in `rr12/out`; the all-cell oracle is `rv12r2/out/REPORT.json`. Plate SHA-256: `c6d970e14bf53aa4426d57dc92440b02b31fa0dbaabad7904a7e479f79bee6f0`.

Regional interpretation is supported by the official IAPH descriptions of [Campina de Cordoba](https://www.iaph.es/export/sites/default/galerias/conoce-el-patrimonio/documentos/paisaje_campina_cordoba.pdf) and [Campina de Jerez](https://www.iaph.es/export/sites/default/galerias/conoce-el-patrimonio/documentos/paisaje_campina_jerez.pdf), alongside the retained DTM and PNOA imagery. These describe rolling sedimentary countryside with valley/alluvial and more structural terrain. The broad role polygons are an interpretation, not surveyed geological boundaries. A separate 150 m boundary-uncertainty band is retained. Cordoba and Jerez are distinct local regions within the shared Andalusian sedimentary-campina parent region and share a provider; they do not add continental diversity or establish independent process histories by themselves.

The [PNOA product documentation](https://pnoa.ign.es/web/portal/pnoa-lidar/productos-a-descarga) supports ground-class LiDAR DTM lineage and the product-level coordinate/height conventions. Exact local acquisition epoch, vertical-datum binding and absolute accuracy remain qualifications to resolve for these retained deliveries. Their 25 m cells and integer-metre heights are recorded; finer source lineage does not make the delivered grid finer.

Quality holds use positive official standing-water/wetland records and nonpositive terrain with 150 m buffers, plus positive road records and manually identified works with 100 m buffers. These are conservative review choices, not calibrated physical widths. The road catalogue is incomplete, so absence of a road feature proves nothing. Missing imagery is held. Managed agriculture is retained as observed morphology/context, not evidence of pristine erosion rates. Broad historical fitting exclusions remain intact; separating their terrain roles does not silently revise accepted masks or admit their surroundings.

## Southland: dated imagery gap closed

The [Environment Southland imagery service](https://maps.es.govt.nz/image/rest/services/Imagery/ImageCache2023/MapServer) supplies rural imagery and dated footprints for the existing 50 by 50 km source frame. The complete query returned 345 intersecting footprints with captures between 19 January and 30 April 2023. Footprint coverage and opaque imagery cover all 2,500 km2. Only the rural 2023 layer was used. Its native 0.25 m product was delivered as a 13.1875 m mosaic and registered onto the unchanged 25 m terrain frame; these three spacings are distinct.

[Southland 2023 context review](evidence/LP_R04_20261025/rp12/out/review_southland_2023.png) shows the unchanged DTM, modern imagery, the historical fitting patch and matched detail. Hokonui hills, lowlands, the rolling apron, forest, pasture and worked ground still need separate role/quality decisions. Improved imagery dates do not establish local height accuracy or turn the complete mixed landscape into qualified A1 support. Plate SHA-256: `ef8d4b49a8fa9b948e0d7a28b0b3fe3a9749a8835a2ff14015000e572c8613f6`.

The final registered image, `rd12/out/southland_direct_25m.npz`, has SHA-256 `0d6e81fa03d41841614ebd4824fde0aa935886c6552d7d12b4d11638c2027236`. An independent coordinate-lookup method checked all 4,000,000 pixels against the saved service image. The DTM remains the separately pinned council LiDAR delivery. Old WELD 2000 imagery remains historical evidence.

## Failures and limits retained

- Two IAPH PDF transfers timed out after partial responses. Web-readable official descriptions support the regional interpretation; the saved partial files are not complete local source documents.
- The first Southland image request returned a blank custom-CRS export with inconsistent extent/CRS metadata despite process success. It is rejected, retained and charged. The native EPSG:2193 export succeeded.
- The first independent verifier failed on binary floating-point equality of summed decimal areas. Its successor compares exact cell counts using decimal arithmetic. The failed receipt remains charged.
- The first generic Southland image warp differed from direct nearest-source lookup at 140,951 pixels, within one delivered source pixel. That sampling ambiguity was corrected by a direct-registration successor with independent all-pixel verification. The old warp remains retained and is superseded for this review. No elevation was changed.

Both final layouts were opened and visually inspected. Their context, legends, scale bars, north-up frames, shared relief lighting, source credits and limitations are legible. Full local software verification passed 318 tests with zero skips. Source preservation and registration checks establish custody, not scientific acceptance.

## Next bounded work and the decision needed

Continue quality and role qualification inside retained footprints: Southland's rolling apron versus structural hills/valleys and human works; Cordoba's unresolved role boundaries and source limitations; and Guadalete's already-held east/west context, without weakening quality holds to erase its measured shortfall. Uruguay remains at the preceding checkpoint with its explicit gaps. Review geographic independence before counting either Spanish sample. No new elevation acquisition is justified by these provisional areas alone.

The two layouts used here exhaust the existing 120-layout allowance. The concrete next proposal is **two additional layouts**: one Southland role/quality plate and one Spanish retained-context/qualification plate. Reserve up to 300 owned seconds for retained-source checks, 100 for independent verification, 60 for rendering and 140 for the complete local suite, with 200 MB of outputs, all from the existing total time/storage balance. The 140-second test allocation replaces the nearly exhausted staged integration reservation within that existing balance. No additional CPU-time or storage allowance is requested. Layout approval is required before rendering; source qualification and confirmation remain separate from permission to prepare a review.

The numerical layout cap is recorded in root `AGENTS.md` and `repair25_approved_cycle_20261101.json`. Its current allowance was eight layouts to 120 cumulative; the two inspected pages in this round use the last two. This is the reason for the next layout request. Existing compute and disk resources still allow further retained-source analysis. No composition, fitting or copied Earth mosaic is proposed.

## Verification and resource closure

**12 November - representative terrain roles and dated imagery reviewed.** Retained Spanish context now has 1,402 km2 observed per landscape. After quality holds, Cordoba has a provisional 1,208.136875 km2 candidate and Guadalete 912.564375 km2, below the 1,000 km2 sample minimum. Core morphology and neighboring context remain separate; neither sample is newly qualified. Southland has complete January-April 2023 imagery for its existing 2,500 km2 frame, with all 4,000,000 registered pixels independently checked. No terrain heights or historical masks changed. All nine owners closed, including the retained verifier failure and rejected image export; 3590.31 owned seconds remain. Full local suite: 318 tests, zero skips. Two inspected layouts charged, 120/120, zero remain; attempts 7/14. Record, review plates and concrete proposal for two further layouts: ChatGPT/world_model/REFERENCE_ROLE_QUALIFICATION_2026-11-12.md. Proposed next checks and a 140-second test allocation use existing total compute/storage, subject to the stated allocation decision; no additional time/storage is requested. Source admission, fitting and generation remain unreleased.

Git retains the recipes, small reports, hashes and failure receipts. Large terrain, image and review files remain local with exact identities in the reports. Software CI and exact readback do not constitute source or terrain acceptance.

Wall-clock spent: see nine owned start/result receipts; editing, visual inspection and Git/CI are separate.
Compute and disk consumed: 253.752663 owned seconds; 90,373,495 new bytes. Remaining: 3590.31 seconds and 5,410,983,087 bytes. Staged integration reservation remaining: 29.148024 seconds.
Files added/accounted: 96 paths or versions; two layouts, zero terrain attempts.
Product value: source-preserving role/context packages, modern Southland imagery, independent verification and explicit qualification gaps.
