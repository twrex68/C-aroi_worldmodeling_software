# Source and reference integrity delta — 1 November 2026

This companion records access and provenance changes, not a new worldwide literature review. The fixed cutoff is 2026-11-01 20:57:58 UTC. The standing source register remains binding subject to later explicit author revisions, including retirement of ETOPO as a required seed or acceptance comparator.

## Preserved register and inherited access

The [standing annex snapshot](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/terrain_progress_audit_20261101/standing_source_annex_snapshot.md>) preserves U01–U22, S01–S36 and D001–D103, all ten donor URLs, the original requirements and appended investigation notes. Its SHA256 is `2041ad518566d8d31da94ee30e83abf439b339bc0b36f5be373c863156c0da68`. All 22 U, 36 S and 103 D identifiers are present. Appended notes are evidence of what their authors reported; they are not fresh verification or automatic credit inside this cutoff.

The [31 October source ledger](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/consulting - claude/2026-10-31_earth_reference_audit/SOURCES.md>) remains the record of that audit's access. Its READ/PARTIAL claims are inherited, not re-certified here. In particular:

- U19: earlier HTTP 429, then two HTTP 403 failures. Not retried here.
- U22: unreadable JavaScript shell. Not retried; no claim to have read the catalogue.
- S03: original 502, then TLS mismatch. No monographs newly read.
- S04: full paper retrieval failed, then Wiley 403. Its equations have not been newly verified or adopted by this audit.
- S07 and S14: the preceding audit could not decode the PDFs. Earlier prompt excerpt/guide claims remain separate from that later failure; neither is upgraded here.
- The prior ledger explicitly did not reread S01, S05–S06, S08–S12, S16, S20–S36 or D001–D103. This audit also did not reread those entries. There is no blanket claim that all bibliography entries were consulted.

## Primary pages actually opened in this audit

| Source | Scope read and supported use | What it does not establish |
|---|---|---|
| [S17: AWS Copernicus DEM registry](https://registry.opendata.aws/copernicus-dem/) | Product description, distribution and licence context. GLO-30/90 are DSM products containing vegetation, buildings and infrastructure; the distributed COG release is identified. | Bare-earth fidelity, current donor land cover or a qualified plains bank. |
| [USGS: about 3DEP products and services](https://www.usgs.gov/3d-elevation-program/about-3dep-products-services) | Product distinctions, bare-earth DEM/source context and public access without use restrictions. | Survey date, accuracy and surface quality of each exported sample. Those require its metadata. |
| [Clarabel: Python getting started](https://clarabel.org/stable/python/getting_started_py/) | Convex quadratic objective, matrix/constraint representation and solution API context. | Geomorphological validity, physical erosion, correctness of this implementation's assembled field or terrain acceptance. |

Other implementation-source claims in the standing annex were read as inherited investigation records, not independently re-opened literature. No new scientific dataset was downloaded.

## Ten discovery donor records

The retained archive is `C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/LP_R04_20261025/earth_plains_discovery_20261031/earth_reference_raw.zip` (413,618,430 bytes). All ten uncompressed TIFF members were rehashed in this audit and agree with the acquisition manifest. Exact hashes and URLs are retained in [saved-array verification](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/terrain_progress_audit_20261101/saved_array_verification.json>).

The following are provisional assignments, not scientific certifications. Bounds are the manifest's one-degree nominal geographic tile bounds, listed south/west/north/east. Header interpretations (point registration, EPSG:4326, shape, no nodata) are inherited from the saved qualification; hash identity was freshly verified, but TIFF headers were not newly decoded. Horizontal angular resolution and latitude-dependent columns must not be replaced by an assumed uniform physical 30 m pixel.

| Donor | Nominal bounds S/W/N/E | Array shape | Provisional subclasses | Exact acquisition URL | SHA256 |
|---|---|---|---|---|---|
| kansas_east | 38/-97/39/-96 | 3600 × 3600 | plains/humid_dissected, hills_roughlands/rounded_dendritic | [TIFF](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N38_00_W097_00_DEM/Copernicus_DSM_COG_10_N38_00_W097_00_DEM.tif) | `d63c75b657ede294dd05879d49a6f8af7c5ca2a458908f634a3d43354f21e3a5` |
| kansas_west | 39/-101/40/-100 | 3600 × 3600 | plains/dry_dissected | [TIFF](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N39_00_W101_00_DEM/Copernicus_DSM_COG_10_N39_00_W101_00_DEM.tif) | `9d452e3b3c6a208dc19b0e8041ce8aac0c31f08fcc3eafbb9adf7c1bb7f54023` |
| georgia_plain | 32/-83/33/-82 | 3600 × 3600 | plains/humid_dissected, plains/coastal | [TIFF](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N32_00_W083_00_DEM/Copernicus_DSM_COG_10_N32_00_W083_00_DEM.tif) | `9aeea31f71d9d4d2b68edffbf149adea4e89ef34c38cfb77cb2d997102abef49` |
| pampa_ondulada | -34/-61/-33/-60 | 3600 × 3600 | plains/rolling_loess, plains/alluvial | [TIFF](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S34_00_W061_00_DEM/Copernicus_DSM_COG_10_S34_00_W061_00_DEM.tif) | `23b05d9809768507f900c8aa8ed7c3f81141b37fff51212edeee3749b70ee0ed` |
| brazil_interior | -21/-50/-20/-49 | 3600 × 3600 | plains/humid_dissected, hills_roughlands/rounded_dendritic | [TIFF](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S21_00_W050_00_DEM/Copernicus_DSM_COG_10_S21_00_W050_00_DEM.tif) | `7a0b3dd0edc12967462a06e7eb3a0942df860014a1662a499f0c0edb94f2f9b7` |
| paris_basin | 48/2/49/3 | 3600 × 3600 | plains/humid_dissected, plateaus/sedimentary_dissected | [TIFF](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N48_00_E002_00_DEM/Copernicus_DSM_COG_10_N48_00_E002_00_DEM.tif) | `1a79b2992645954ac7d7a5ab5e0b0ee5c53a124a74e13b5dcdf01f41b96fe25a` |
| polish_lowland | 52/19/53/20 | 3600 × 2400 | plains/till_plain, plains/alluvial | [TIFF](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N52_00_E019_00_DEM/Copernicus_DSM_COG_10_N52_00_E019_00_DEM.tif) | `c2ad0ffe4be741e9c32f45aab952656a2ecc74053fe6c2daa129cde6314558da` |
| ganges_plain | 26/80/27/81 | 3600 × 3600 | plains/alluvial | [TIFF](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N26_00_E080_00_DEM/Copernicus_DSM_COG_10_N26_00_E080_00_DEM.tif) | `bc1332a8679e7e27ddf2dcc10b4ef05de38994662b6f795635775c5548a602b9` |
| loess_tableland | 35/108/36/109 | 3600 × 3600 | plains/rolling_loess, hills_roughlands/loess_gullies | [TIFF](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N35_00_E108_00_DEM/Copernicus_DSM_COG_10_N35_00_E108_00_DEM.tif) | `5d493d430f20497ae430627734e8e325f8ebcaa9f750697baaaba10b03641680` |
| highveld | -27/27/-26/28 | 3600 × 3600 | plains/humid_dissected, hills_roughlands/rounded_dendritic | [TIFF](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S27_00_E027_00_DEM/Copernicus_DSM_COG_10_S27_00_E027_00_DEM.tif) | `b29e01f6695cf036ba88eb6c669332c3cebc8b24d0667bb47ea7fb0c1edf4a36` |

These cover the five requested continents at discovery level. They are one Copernicus processing lineage. They did not become six-to-twelve independent qualified examples for every candidate subclass. The present fine candidate instead uses the six numerical selections below; the Copernicus tiles remain discovery/comparison history, not its operative numerical seeds.

## Operative six-member method bank

The frozen `all_rows_profile_20261101/contract.json`, sampled source members and actual F58 input bindings were inspected; all 64 frozen code/input bindings were independently rehashed successfully. The three provider lineages are USGS 3DEP, Uruguay national terrain data and Spanish national terrain data. Six geographic areas are not six independent provider lineages.

| Selection | Recorded native/export spacing | Recorded vertical reference | Current numerical use and limitations |
|---|---:|---|---|
| Nebraska loess | 9.790390 m | NAVD88 | Source branches and sampled gradients at 75 m; service spacing is not survey accuracy. |
| Kansas west | 9.789825 m | NAVD88 | Same provider lineage as Nebraska; land cover and cultivated/minor works require interpretation. |
| Georgia plain | 9.786019 m | NAVD88 | Third US example; source-context eligibility does not prove a complete catchment. |
| Uruguay lomadas | 2.500931 m | EGM2008 programme datum | National DTM; delivery quality remains pending. |
| Campiña Córdoba | 5.000174 m | EGM2008-REDNAP | National DTM; delivery accuracy not certified in this investigation. |
| Campiña Guadalete | 4.997295 m | EGM2008-REDNAP | Second Spanish selection, same processing lineage. |

All feed retained 75 m area means, with recorded coordinate mappings and eligibility masks. Native/export spacing must be distinguished from independent effective survey support. The audited implementation adapts relief and gradients; it does not splice absolute Earth elevations into Cëaroi, so an Earth datum name alone is neither proof of compatibility nor proof of an actual Cëaroi datum error. Units, source vertical behavior and the fixed target receiving datum still require explicit qualification. The adversarial gate admits a meaningless datum string, which shows that metadata admission cannot perform this scientific review.

Scientific imagery is recorded separately: NASA GIBS Landsat WELD annual 2000 imagery for US/Uruguay and Spanish orthophoto catalogue context. Epoch mismatch, cultivation, minor artificial works, source edges and partial geomorphic support remain limitations. These data support a bounded static morphology demonstration, not a claim to simulate sediment flux, lithology, erosion history or geological time.

The existing novelty diagnostic tests 201 disjoint same-source aligned pairs, finds no exact duplicates and a maximum correlation near 0.395, and excludes 207 overlapping footprints. This is useful sampled evidence. It is not exhaustive world-scale reuse control, and transform identifiers do not establish distinct landscape organization. The earlier repeated-valley failure remains preserved.

## Author-supplied imagery actually inspected

Five existing images were visually inspected under `C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/Review/3rd party Reference images/topography and bathymetry`:

- `kansas-topographic-map-476027560.jpg`
- `pennsylvania-topographic-map-1035363651.jpg`
- `shaded-relief-map-of-europe.jpg`
- `south_america_satellite_map-22278725.jpg`
- `bathymetry and topo global.jpg`

They provide author-selected scale, organization and art-direction context. They are not numerically georeferenced DEM members. The global image visibly labels ETOPO1; that is historical reference imagery, not authority to restore an ETOPO requirement. No unverified publisher or image date is assigned here.

## Integrity decision

Real Earth source structure is now consumed by the bounded fine shaper. Appropriate organization is not yet retained in an accepted saved result. Keep the six selected references and their limitations visible while fixing the demonstrated consumer; do not substitute broad harvesting or expanded bibliography for that test. All-family, five-continent comparative coverage, complete support, accurate source qualification and cross-region reuse controls remain outstanding production requirements.
