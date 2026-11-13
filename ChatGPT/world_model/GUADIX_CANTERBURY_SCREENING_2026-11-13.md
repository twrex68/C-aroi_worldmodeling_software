# Guadix and Canterbury: source-use screening continuation

The author's instruction to continue the retained Guadix/Canterbury qualification funds this pass from the existing 438.76 seconds and 3,656,508,911 output bytes. The [control](evidence/gs13/CONTROL.json) reserves 430 seconds, including the 300-second complete local-test cap, and 100 MB. Four CPUs, 4 GiB jobs and the 64 GiB disk floor remain. No new resource allowance, elevation acquisition, terrain attempt or styled layout is used.

**This pass closes product-lineage and ancillary-coverage checks, not full source admission.** The eight A1 examples and manifest v6 remain unchanged. The full 50 m Lishan/Palantine plate remains held by the existing class-bank and terrain gates.

## Guadix

The retained [official MDT05 metadata](https://www.idee.es/csw-codsi-idee/srv/api/records/spaignMDT05) identifies the first-coverage product as a ground model interpolated from classified PNOA LiDAR, with photogrammetric exceptions outside this study. It supplies the attribution `MDT05-cob1 2008-2015 CC-BY 4.0 scne.es`. Water interpolation is explicitly unreliable. The generic 0–50 cm vertical-accuracy range and 0.001 m height quantization are provider statements, not measured local error, usable sigma, or terrain detail. The retained source is still the original 25 m WCS average of that product.

The coverage description carries `W.m-2.Sr-1`, a radiance unit, contradicting the elevation-product identity. This metadata defect is retained explicitly. It does not establish that the raster contains radiance; neither its existence nor generic product quality supports absolute-height fusion, calibrated weights or physical erosion rates. Qualified numerical descriptor use is not released by this pass.

Seven smaller PNOA requests complete the 39 km frame at 10 m display spacing: **15,210,000 image pixels**, inspected in their raw form. Four near-corner metadata queries report July 2022 and 0.25 m native imagery, agreeing with the earlier centre query. These five points do not prove every pixel's capture date. Source terrain dates remain the product range rather than a verified local flight date.

The official SIOSE population requests timed out. Bounded native crops of the project's existing [ESA WorldCover 2021 v200 source](https://esa-worldcover.org/en/data-access) supply 22,396,784 classification pixels instead. Its classification is an ancillary screen, not local ground truth. Each 50 m cell is screened against every native class within its transformed corner envelope plus one native pixel guard; that guard is operational conservatism, not a measured positional-error band. Cropland is recorded separately because cultivation alone does not prove leveling.

| Retained role after the strict partial screen | Area km² | Registered complete 1 km windows | Complete 4 km windows |
|---|---:|---:|---:|
| Landscape/context | 699.6675 | 433 | 0 |
| Explicit mapped-fan candidates | 23.0575 | 2 | 0 |
| Glacis context, kept separate | 68.0350 | 23 | 0 |

These are provisional screening areas, not admitted or fully eligible areas. All earlier exclusions remain. Four fan details and both surviving 1 km opportunities show cultivation, tracks/roads, settlement or woody margins. Their mathematical completeness does not qualify their natural fan morphology. Missing broad windows limits particular descriptors; it does not create a new minimum core area or reject all D11 evidence.

**The 699.67 km² strict-screen result does not yet justify more elevation acquisition.** Tree-only uncertainty accounts for 545.62 km²; before that hold, 1,245.2875 km² of potential context remains. A classified-ground DTM must not be treated automatically as a canopy-height DSM. Conversely, visible forest tracks/contour modification and unknown local filtering performance cannot be waved away. Both masks are retained: the larger one is a sensitivity bound, not a relaxed or admitted mask. Determine actual works and filtering limitations before declaring a final sample-area deficit. The old 900 km² study remains undersized; the 1,521 km² retained frame lies inside the accepted roster proposal but is not automatically a qualified sample.

## Canterbury

Two bounded 4 m raw image details use eight verified 2024 LINZ imagery tiles. All **444,881 output pixels** are independently reconstructed from the retained tile arrays; all 4,320,000 retained source-tile pixels are hash-bound.

The two windows crossing the approximate anticline in component 232 show rounded, dissected grassy spurs with woody gullies and track/field context. This is the better next lead for an older structural-spur interpretation. It still needs an exact core, works mask, uncertainty boundary and evidence for D02 front versus hinterland.

The five windows crossing the approximate inverted anticline in component 277 show substantial bare rock and scree/apron terrain. Keep this as mixed context while resolving structural and glacial influence. A mapped fold crossing is insufficient to classify an entire measurement window. The prior separate hold on 43 windows intersecting Hinds River dacite remains. No Canterbury source mask or bank admission changes.

## Verification and shortest next step

The [independent verifier](evidence/gs13/verify_r1/out/VERIFY.json) checks all 608,400 Guadix cells by explicit enumeration of 50,040,299 native classification contributions, rather than the producer's integral-image arithmetic. A separate minimum-filter method checks every complete-window mask. All raw images, crops, Canterbury output pixels, input identities and source-use restrictions are checked. The [inspection](evidence/gs13/INSPECTION.json) records the scientific observations separately from numerical agreement.

Five failed HTTP requests remain retained and charged: the large initial image, the catalogue page, two SIOSE requests and the first southeast image. Smaller requests recovered the imagery coverage; no failure is hidden. No general-purpose terrain code, production profile or calibrated target was changed.

The shortest next work is local qualification of the retained evidence: adjudicate Guadix tree/works uncertainty and the explicitly mapped fan sectors; bind Canterbury component 232 to regional structural evidence and exact natural-core exclusions. Keep component 277's scree/glacial ambiguity separate. No additional Earth elevation dataset, terrain attempt or review layout is indicated by this pass. Any later acquisition must follow a measured final area/count/variety shortfall, not the conservative-screen sensitivity alone.

## Closed local validation and resources

All nine owners are closed successfully. The fresh complete local run passes 395 tests, zero skips. The [attestation](attestations/20261113_gs13_local.json) verifies all 10,934 recorded inputs before and after the run. No hosted CI is used. **267.35 owned seconds and 3,630,439,177 output bytes remain.** The [next prepared pass](evidence/gs13/NEXT_ROUND_PLAN.json) requests **200 additional seconds**, 50 MB from existing storage, no layout and no terrain attempt. This new increase is pending and has not been credited. The 300-second local-test reservation leaves insufficient time for that next 430-second pass.

Wall-clock since reservation: 900.080 seconds through this checkpoint.
Compute and disk consumed: 171.407661600 owned seconds; 26,069,734 conservatively inventoried bytes; no pre-owner charge.
Files added: 183 retained round files plus work record and attestation; shared metadata edits are inventoried.
Product value: completed source/imagery custody and identified specific natural-core and works uncertainties before they bias the 50 m terrain carvers.
