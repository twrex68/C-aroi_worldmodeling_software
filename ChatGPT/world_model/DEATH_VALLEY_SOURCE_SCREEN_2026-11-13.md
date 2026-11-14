# Death Valley D11 source and provenance screen

Author continuation: **“continue.”** This pass uses the existing 360.02 owned seconds and 3,623,731,976 output bytes, reserving 350 seconds (including the 300-second local-test cap) and 30 MB. It adds no allowance, elevation data, terrain attempt or styled layout. The approved 50 km study and 65 km context remain centred at 36.2° N, 116.95° W.

## Decision and project value

**Keep Death Valley as a strong D11 acquisition candidate. Its nominal study footprint is attributed to modern lidar, not the legacy sources elsewhere in the same degree tiles.** All 1,000,000 nominal 50 m study-cell centres map to `CA_FEMAR9Southeast_D24`, project 300137, with no uncovered or overlapping source assignments. The spatial sidecars give the project collection range as 6 April 2024–6 September 2025. This is provenance for a roughly 2,500 km² proposed landscape, not verified elevation pixels, eligible area, exact local flight dates or a qualified bank example.

The complete readback covers all 41 spatial-metadata features and 109,559 vertices from four degree tiles. An independent geodesic projection and scanline rasterizer reproduce all 13 source-group masks across all one million cells. Their coordinate difference is below 0.001 m. The selected NAD83-to-WGS84 operation declares 4 m accuracy; that is not total registration uncertainty or a numerical source-error weight. [Verification](evidence/dv13/verify_r1/out/VERIFY.json).

The official [NOAA project record](https://www.fisheries.noaa.gov/inport/item/79867/full-list) describes a 0.5 m bare-earth original product and QL1 acquisition specification. It also records low-confidence areas, temporal changes, snow and open-water limitations. Work-unit 301013 is the geographic lead for most of this study, but its rectangle is not exact attribution. Intersect the actual work-unit and quality polygons before admitting terrain. Neither project specifications nor published checkpoint results can automatically become local 10 m/30 m error bounds.

## Exact elevation routes and unresolved metadata

Both Current catalogue queries return four dated 10 June 2026 products: n36w117, n36w118, n37w117 and n37w118. Their catalogue rectangles cover the entire 65 km context bounding rectangle. The four 10 m-class files total **1,743,996,938 listed bytes**; the four 30 m-class files total **212,693,983 listed bytes**. These are catalogue sizes, not transfers or inspected raster coverage. Exact IDs, URLs, XML hashes, datums, date ranges and sizes are preserved in the [reconciled report](evidence/dv13/reconcile_r1/out/REPORT.json).

The 30 m route meets the project's spacing goal and is the economical next candidate, conditional on its own spatial-lineage and raster checks. The 10 m spatial sidecars do not automatically qualify the 30 m derivative. Preserve native 30 m pixels if acquired; record 50 m comparison support separately. The original 0.5 m product remains available for a later targeted uncertainty check; downloading its whole footprint is unnecessary for this pass.

All eight XML records declare NAD83 geographic coordinates, NAVD88 metre heights and the expected angular spacing. The 10 m XML time ranges omit the newer project dates that appear in the matching spatial sidecars; n37w117 also includes legacy dates reaching 1959. Preserve that conflict rather than assuming a tile-wide date. The 30 m XML ranges extend to September 2025 but still require local source attribution. Unknown local absolute error remains unknown: no confidence weights, absolute-height fusion or erosion-rate calibration.

The Current catalogue returns files under `/historical/` storage paths. A first worker incorrectly asserted that Current membership forbids that path and stopped. The successor reused the saved replies, checked all eight identities, and retained the discrepancy without rewriting URLs or refetching the 10 m XML. This diagnosed worker failure remains charged and retained. All provider requests completed; no HTTP failure is hidden.

## Geological support and remaining qualification

[USGS SIM 3013](https://pubs.usgs.gov/sim/3013/) is a 1:100,000 surficial compilation with fan and neighboring-deposit roles. Its stated extent intersects **1,391.437625 km²** of the approved geodesic study; **1,108.558126 km²** lies outside that map. This is map coverage, not fan area or eligibility. Bedrock is undifferentiated; apex/toe geometry and works still need finer evidence. Its metadata specify NAD27/UTM 11 and caution against use at larger scales. Retain the metadata's 2008 date beside the publication/readme's 2009 date; do not confuse the map datum with the DEM datum. The map database and elevation rasters have not been downloaded.

Continue with bounded 30 m lineage/pixel checks, regional geology plus dated imagery, source-quality/works/water exclusions, fan apex-to-toe sectors, complete measurement support and no-copy/diversity checks. Keep bedrock supply and the salt floor separate from fan-core statistics. Death Valley adds neither a new continent nor a new provider; Great Basin regional reuse remains explicit. No sample or bank is newly qualified, manifest v6 is unchanged, and the full 50 m Lishan/Palantine plate stays held.

## Closed local validation and resources

All ten owners are closed, including the retained Current-path assumption failure. The fresh complete local run passes 395 tests, zero skips. The [attestation](attestations/20261113_dv13_local.json) binds all 10,934 pre/post input identities. No hosted CI is used. **241.57 owned seconds and 3,610,235,380 output bytes remain.** No allowance was added for this completed pass. The next 620-second pass requests +400 seconds and one conditional review layout, with 500 MB from existing storage; those permissions are pending and uncredited. The [next-pass plan](evidence/dv13/NEXT_ROUND_PLAN.json) binds the four candidate 30 m products, unchanged footprint, limits and qualification gates.

Wall-clock since reservation: 668.743 seconds through this checkpoint.
Compute and disk consumed: 118.446014500 owned seconds; 13,496,596 conservatively inventoried bytes; no pre-owner charge.
Files added: 182 retained round files plus work record and attestation; shared metadata edits are inventoried.
Product value: modern lidar provenance and an economical source route are pinned while terrain eligibility remains separate.
