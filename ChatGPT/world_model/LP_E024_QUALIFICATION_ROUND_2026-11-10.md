# LP-E024 eight-area qualification round, 10 November 2026

## Author instruction

Verbatim, 10 November 2026:

> Author decision, 10 Nov 2026: "go" on the LP-E024 per-source qualification and exclusion-mask round (replaces the 9 Nov "Not yet"). Codex runs it.
>
> Scope: the eight areas in hand: nebraska_loess, kansas_west, georgia_plain, iowa_till, nz_southland_downs, and the preserved anchors uruguay_lomadas, campina_cordoba, campina_guadalete. Poland (WCS zero artifact, confirmed in fec0c6033) and Japan (31 missing GSI cells) stay out. NSW, IGN France and England stay out as recorded gaps.
>
> Steps: per-source DSM/DTM qualification, imagery screening and the no-copy variety check; exclusion-cut masks following the 31 Oct eligibility and 5 Nov mask precedent; then the confirm plates to the author (R117 conventions; 8 layouts remain). No composition, sampling or fit before the plates are confirmed.
>
> Report back: admitted area per source and per provider, against the 7,774 km2 unit-1 basin under single use. Flag provider concentration (4 of 5 large grids are USGS 3DEP). Acquire more only if this shows a measured shortfall in area, count or variety; no further provider rounds before that.
>
> Also fix production_readiness.py:86 and the TESTING.md boundaries from 6-12 to the 7-15 law (audit TA-020). Push and open a PR for fec0c6033 first.
>
> Audit context: ChatGPT/terrain_progress_audit_20261110/REPORT.md

## Intake

Commit `fec0c603381f70fe87187bf745a288df06f39145` was already pushed and merged through PR #17, merge `a930d22a743243dff88f7fc043d7ac530ed6dae9`; all four push/PR Windows/Linux jobs passed. The proposed compressed-Poland continuation stopped at branch creation and metadata reading. No new owned execution or payload acquisition occurred before the author's redirection.

This instruction releases preparation and review of the eight source masks. It does not approve the resulting masks, admit every square kilometre of a downloaded grid, or release later terrain stages. Raw heights, accepted source identities and previous exclusions remain preserved. Any area figures before confirm-plate approval are proposed qualified capacity, with final admitted capacity stated separately.

The current implementation uses the retained 25 m grids, original source receipts and the established registered-imagery and exclusion-mask paths. A measured shortfall, if any, must distinguish source count, eligible area and variety. Provider concentration is reported; no numerical provider-share cap is invented.

## Result awaiting confirm plates

The proposed masks retain **6,920.20 km2**, compared with **7,774 km2** for unit-1. The measured shortfall under these proposed cuts is **853.80 km2 (10.98%)**, before connected-landform selection, edge support and adaptation losses. This is a cell-area ceiling, not demonstrated compositional capacity. These conservative cuts require author confirmation; the shortfall is not a claim that every excluded outer cell is intrinsically unusable.

No new area is admitted by this round yet. The preserved earlier approved dry masks total 3,026.925625 km2; they and their original heights remain unchanged on disk. The new proposals total 6,920.196875 km2 and supersede none of those approvals until confirmed. No composition, sampling, fit, new terrain-source acquisition or provider-discovery round occurred.

| Source | Provider | Proposed km2 |
|---|---|---:|
| nebraska_loess | USGS 3DEP | 1,486.68 |
| kansas_west | USGS 3DEP | 1,704.96 |
| georgia_plain | USGS 3DEP | 1,240.65 |
| iowa_till | USGS 3DEP | 1,983.90 |
| nz_southland_downs | Environment Southland / LINZ lineage | 180.00 |
| uruguay_lomadas | Uruguay IDE national MDT | 144.00 |
| campina_cordoba | Spain IGN/CNIG | 144.00 |
| campina_guadalete | Spain IGN/CNIG | 36.00 |

| Provider | Proposed km2 | Share |
|---|---:|---:|
| USGS 3DEP | 6,416.20 | 92.72% |
| Environment Southland / LINZ lineage | 180.00 | 2.60% |
| Uruguay IDE national MDT | 144.00 | 2.08% |
| Spain IGN/CNIG | 180.00 | 2.60% |

USGS 3DEP supplies four of the five large acquired grids, four of eight candidate areas, and 92.72% of proposed usable area. Four distinct provider lineages are represented. No numerical provider-share cap is approved or imposed. The three small preserved anchors contribute 324 km2 combined. Southland contributes 180 km2 after excluding the dominant folded/scarped hills and broad alluvial context.

## DTM/DSM qualification and imagery

All eight retained inputs are **DTM products**, with bare-earth product lineage. No DSM canopy-height correction or numerical vegetation-confidence weighting is applied. Woodland in an image does not establish canopy contamination of a ground model. Product lineage, datum, registration, source support and finite saved coverage are evidenced; footprint-wide absolute accuracy, remaining ground-classification errors and sub-image-scale engineered features are not independently certified. Those limitations stay explicit instead of assigning invented confidence weights.

- The four US grids use USGS 3DEP terrain, nominal 1/3 arc-second coverage, NAVD88, and the retained 13.18359375 m service exports averaged to 25 m. Source collection dates and local vertical accuracy are heterogeneous. The official [3DEP collection metadata](https://data.usgs.gov/datacatalog/data/USGS%3A3a81321b-c153-416f-98b7-cc8e5f0e17c3) identifies the product and public-domain licence. The retained widened/Iowa readbacks bind the actual deliveries, not merely the catalogue.

- Southland uses Environment Southland ground-elevation LiDAR, nominal 1 m, NZVD2016, delivered through locked 3 m overviews and 8 m exports before 25 m averaging. Its service claims 0.2 m height accuracy at 95% confidence; that is a provider specification, not a whole-footprint measurement here. The retained native comparison covers only one small location. The retained service/item metadata at `linz_source_close_20261110/provider_metadata/` record CC BY 4.0; attribution remains Environment Southland and Aerial Surveys Ltd with LINZ distribution. The service version is not silently equated with the later LINZ catalogue version.

- Uruguay retains the national photogrammetric MDT, nominal 2.5 m, EGM2008, on the saved 25 m grid. The [official national dataset](https://catalogodatos.gub.uy/dataset/ide-ortoimagen-mdt-de-cobertura-nacional) identifies the 2017-2018 aerial campaign, 2.5 m MDT and Uruguay open-government-data licence. Surface filtering and local accuracy are not independently certified. Only the previously accepted 144 km2 anchor counts.

- Both Spanish anchors retain IGN/CNIG MDT05 first-coverage terrain, nominal 5 m, EGM2008-REDNAP as recorded in the source qualification, mosaicked and averaged to 25 m. The [official MDT05 product](https://centrodedescargas.cnig.es/CentroDescargas/modelo-digital-terreno-mdt05-primera-cobertura) carries the CC BY 4.0-compatible attribution terms. PNOA2013 and PNOA2016 imagery remain the respective historical context. Their source delivery accuracy is not newly certified.

The imagery screening uses registered, hash-checked historical images: NASA GIBS Landsat WELD 2000 for the four US areas, Southland and Uruguay, and the retained PNOA epochs for Spain. The [NASA annual global WELD product](https://data.nasa.gov/dataset/nasa-global-web-enabled-landsat-data-annual-global-30-m-v031-37b9c) has 30 m source support; a finer service export does not improve that native support. Existing images were reused; only the missing full-footprint Iowa/Southland screening images were fetched. Every proposed cell has opaque registered imagery. This verifies coverage, not cloud-free truth by alpha alone: the rendered views were also inspected for landform visibility, obvious missing regions, dominant land cover and conspicuous engineered/urban areas. No dominant opaque cloud obstruction was observed in the selected masks. Current small ponds, roads, drains and minor works remain unresolved by these historical images.

## Exclusion rationale and variety review

The masks follow the earlier physical-coordinate box precedent, adding a separately recorded proposed river corridor in Iowa. The 1 km Iowa corridor half-width is a local conservative visual cut, not a new global buffer law. Settlement boxes are conservative screening cuts, not surveyed urban boundaries. All mapped water uses all-touched rasterization; the accepted 6 November water field is retained in union with the newly fetched wider US water inventory, even where a newer feature inventory differs. Source-water geometry does not certify a current 25 m shoreline. All three small anchors remain bit-identical in eligibility, including Guadalete's scarp exclusion.

- **nebraska_loess:** Widen the rolling loess apron south and sideways; retain the prior northern context exclusion. Cut visible settlement clusters and mapped water. Cultivated loess hills, branching shallow valleys, grass/crop cover. Local accuracy and present-day small works are not certified. Natural-border context: Rolling uplands, alluvial valleys and low plains.
- **kansas_west:** Retain the southwest broad-floor exclusion; widen the branching uplands north/east. Cut visible settlement clusters and mapped water. Drier dissected High Plains with broad interfluves and incised tributaries; extensive cultivation and irrigation. Natural-border context: Higher plains, dissected uplands and alluvial valley floors.
- **georgia_plain:** Retain the eastern settlement-context cut and southern limit. Add connected western/northern dissection; cut mapped water and visible settlement clusters. Low coastal-plain dissection in mixed woodland and cultivation; dense ponds and wet valley corridors require avoidance. Natural-border context: Low coastal plains, alluvial floodplains and wetlands.
- **iowa_till:** Keep the dissected till uplands; omit the broad main river corridor, reservoirs, mapped ponds and visible settlement clusters. Leave 1.5 km outer context. Humid dissected till plain with denser tributaries than Kansas; cultivation, reservoirs and engineered drainage remain limitations. Natural-border context: Till uplands, alluvial valleys and low plains; reservoirs are human features.
- **nz_southland_downs:** Retain only the southern rolling downland apron. Exclude the central Hokonui folded/scarped hills, forested steep core and broad surrounding alluvial plains. Pasture and small wooded patches on southern downlands; inherited fold structure is not assigned to the target district. Natural-border context: Folded/scarped hills, rolling foothills and alluvial plains.
- **uruguay_lomadas:** Preserve the approved 144 km2 anchor unchanged; do not count its unscreened outer square as additional capacity. Low-relief grassland lomadas with cultivated patches and tree-lined drainage; historical imagery, minor works unresolved. Natural-border context: Rolling grassland, low hills and alluvial drainage floors.
- **campina_cordoba:** Preserve the approved 144 km2 cultivated rolling-terrain anchor unchanged. Mediterranean cultivated rolling hills and branching gullies; PNOA2013 image is historical. Agriculture is not a target feature. Natural-border context: Rolling agricultural hills, gullied slopes and alluvial valleys.
- **campina_guadalete:** Preserve the approved 36 km2 southeast anchor and existing scarp exclusion unchanged. Gentle cultivated terrain beside sharper scarp terrain and broad valley flats. PNOA2016 image is historical. Natural-border context: Low rolling hills, alluvial plains and scarped hills outside the anchor.

The smaller Southland cut is supported by the actual relief/imagery and the [Department of Conservation ecological-district description](https://www.doc.govt.nz/globalassets/documents/science-and-technical/Ecoregions4.pdf), which describes Hokonui folded/scarped hills, lower loess downlands and modified vegetation. The exact rectangular selection is our proposal, not a boundary published by that source. Natural-border descriptions are Earth observations/interpretations for future module metadata, not Cëaroi feature assignments or activated adjacency rules.

The eight sources have distinct hashes and all 28 pairs have disjoint full-footprint enclosing circles on Earth. They span the United States, New Zealand, Uruguay and Spain: North America, Oceania, South America and Europe. Africa and Asia remain explicit gaps; the excluded Poland/Japan/NSW/France/England candidates contribute zero area and zero source count. The count of eight is within the 7-15 law, subject to confirm-plate admission. Morphological variety includes dry broad interfluves, loess dissection, humid till drainage, low coastal-plain dissection, southern downlands and the three lower-relief/steeper Mediterranean and South American anchors. Provider concentration and large-area dominance remain weaknesses; eight names alone do not prove sufficient variety.

This verifies bank identity, geographical non-overlap and observed source variety. A recognizable-copy/repetition test against a composed Cëaroi surface is **pending**, because no such surface was generated. Single use within unit-1 remains required; later cross-unit reuse needs gradient adaptation.

## Confirm plates and reproducibility

The four saved confirm plates were opened and visually inspected after generation. Each carries matched DTM/imagery footprints, centre latitude/longitude, Earth coordinate locator, physical scale, legend, fixed light and one review question. Magenta includes the boundaries around excluded water holes; those densely marked areas should be reviewed together with the unmarked screening contact. Inspection crops are views of the same screening contact, not additional comparison renders.

- [Confirm plate 1](evidence/LP_R04_20261025/qualification_masks_20261110/out/confirm_1.png)
- [Confirm plate 2](evidence/LP_R04_20261025/qualification_masks_20261110/out/confirm_2.png)
- [Confirm plate 3](evidence/LP_R04_20261025/qualification_masks_20261110/out/confirm_3.png)
- [Confirm plate 4](evidence/LP_R04_20261025/qualification_masks_20261110/out/confirm_4.png)

The original source heights are unchanged. The opt-in inspector v64/v65 extends the existing v63 path through a small dispatch; patchers and null proofs preserve the historical default byte-for-byte. `qualification_masks_20261110.contract.json` binds every proposed cut. `qualification_masks_20261110/out/READBACK.json` records counts, areas, source/cache identities, source statistics and plate hashes; the saved mask reload is exact. `qualification_verify_20261110/out/READBACK.json` independently checks cell accounting, input identities, anchor equality, accepted/fresh water exclusions and plate hashes.

One screening contact plus four confirm plates used **5 layouts**, leaving **3 of 101** in the current allowance. Zero terrain attempts or physical shaping steps. The ancillary imagery and US water inventory are evidence for the existing eight sources; no terrain-provider round was reopened. The measured deficit is now recorded, but a further acquisition plan should use the confirmed masks and allow for selection losses instead of treating 853.80 km2 as a sufficient gross purchase/download target.

## TA-020 repair

`production_readiness.py` now enforces 7-15 examples per district category. Boundary tests reject 0, 6 and 16 and accept 7 and 15. Frozen v1/v2 manifests retain their six-source historical banks and fail the current rule; the current v3 manifest carries the actual eight candidates and keeps all scientific gates unresolved. CI and active coverage/binding tests now use v3. The defect was reproduced before repair; a first full run exposed two old-manifest coverage fixtures, which were corrected. The next full run passed 285 tests, zero skips; manifest local-asset verification passed with production_ready false. The original failing logs are retained.


Publication note: executed inspector v64/v65 copies remain immutable local evidence. Their patchers preserve the v63 default path exactly. The published v66 uses the same qualification helper and changes one inherited legacy caption to a plain hyphen to comply with the style law; its proof checks that all other historical-path statements and numerical functions are unchanged. No masks or layouts were regenerated for that caption-only publication repair.

Resource execution: five successful owned jobs, 69.553982 s charged, peak job memory 942145536 bytes, all children closed. Final full local suite: 285 tests, zero skips, 50.063852 s. Byte accounting and before-close snapshots: `evidence/LP_R04_20261025/qualification_session_close_20261110/RETENTION.json`. The replacement allowance's `close_20261109` block is the current resource pointer; older root counters are historical.

## Author confirmation, 10 November

**10 November author confirmation - all four LP-E024 exclusion plates accepted.** In reply to "Do you confirm all four plates?", the author said "proceed". This confirms the exact masks and four plate hashes in `ChatGPT/world_model/evidence/LP_R04_20261025/qualification_confirmation_20261110/APPROVAL.json`: 6,920.196875 km2 admitted to the source bank, eight sources. The 853.803125 km2 deficit before selection losses now releases the previously conditional acquisition work within standing scope. Preserve the confirmed masks; new additions still need qualification and confirm plates. Poland, Japan, NSW, IGN France and England remain out. This is source-mask acceptance, not final terrain acceptance or a waiver of production readiness gates. PR #18 is merged with all four CI jobs green.
