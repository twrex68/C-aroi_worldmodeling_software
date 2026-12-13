# Polar and feature preparation source evidence

Date: 30 November 2026. Phase A, root direct source review. The gated
`au122/featurecode_r1` source reader exited zero. No target producer was
imported or run and no world cells were decoded. Fifteen retained source
files in eight families have their executable baseline and every adjacent
operation delta read. Exact source identities and exposed text are under
`F:/LP-terrain/ChatGPT/world_model/evidence/au122/featurecode_r1/out/`.

## Polnaria, three distinct operations

`l3_polnaria_orogeny.py` samples mountain darkness from older artwork onto
a 481 by 1,024 world field. It builds coast-distance base heights,
density-power relief and Gaussian noise, then clamps to a 3,200 m ceiling.
It directly rewrites the old high/low global elevation NPYs and writes
separate Polnaria arrays. Its hardcoded upload source and old artificial
ceiling belong to that historical operation, not the current native polar
or summit rules. Source SHA256 is
`2bb03f4be5ab7642a9501e48d872f2d2c3d9463701a00a60d5bd801ff75fd753`.

`l3_polnaria_extract_v1.py` instead classifies the native authored
`Polnaria V2 with hills.png`. It separates ocean, khaki base and coastline
stroke, removes annotation groups and retains whole mountain-ink components
using snow-seed and minimum-area tests. Brown hill components exclude
mountain support. It writes masks, source hash, polar-disc geometry and
review overlays. The report explicitly calls the segmentation a proposal
requiring visual review. It extracts controls; it does not build erosion.
SHA256 is `0e8f33322bfba541dac734f44c82690a010ecc2a256fb6aac3cfce18a7629ab7`.

`l3_polnaria_elev_v1.py` consumes those masks and constructs native
coast-distance plains, density/thickness range crests, size-dependent lone
peaks and smoothed hill supports under the nominal 8,424 m cap. It then
multiplies the entire land elevation by 0.8, retaining pre/post arrays.
That is the documented Polnaria-specific reduction, not a dynamic ice
erosion simulation. The report explicitly lists absent incision, dissection,
diffusion, cliffs and passes, and says the ice cap must emerge later.
Its native disc includes the off-global-grid polar cap in separate metadata.
SHA256 is `092a7e255a6f93032049aa2a9d6ac64faec3c2b5ce644bce5e08cf340c08d041`.

The three files are not interchangeable generations. No source existence
or output instruction establishes successful execution or author acceptance.

## Fjord upland region controls, v1-v5

V1 selects fjord-class district ground or a supplied zone, optionally closes
gaps and perturbs the outline with noise. Nearby ground is grouped with
distance/area thresholds. A PCA or cardinal axis supplies a normalized
along-region coordinate; a land-distance taper supplies uplift weight.
These fields support the ruled centre-to-ends upland profile. They do not
carve fjord branches or constitute the approved F3 construction.

V2 adds a named rough-region extension after checking its recomputed
province ledger and partition. It selects the nearest fjord region, assigns
the extension that end's coordinate and a geodesic taper, and warns that
contact fields are not blended into original cells. V3 gives the extension
its own label and adds a lake-shore taper. V4 supports exact tracked
fjord-district labels, preventing the default region merge/closing from
replacing those selected outlines. Without the `--districts` flag, the
older grouping route remains.

V5 offers a spine axis. It smooths and skeletonizes a coarsened mask,
retains a connected skeleton, uses two breadth-first searches for a long
path, then maps cells to nearest path arclength. This is a geometric
regional coordinate, not an ice-flow result. The selected flags, district
carrier and resulting profile must remain part of any run attribution.
The latest source SHA256 is
`041e2bda02b5c7a898e6a0ce062c197380e1939cf37b5e1f0f6050fe526c9991`.

## Clip-coast splice, v1-v2

These are assembly helpers. They load a base elevation/integrity set,
replacement labels and completed window records; selected removed cells
become sea, while island/zone cells receive window values. They refuse
missing windows, missing per-window green flags and changes outside all
island labels. A base height hash is recorded. The reported whole-sheet
`after` field is explicitly inherited from the base, not a newly measured
post-splice whole sheet.

V2 also measures window changes outside its replacement zone and can
refuse them with `--strict-zone`. That condition is optional, so callers
must be read. Merely preserving cells outside the stitched islands does
not prove the retained island terrain has complete updated drainage.
Latest SHA256 is
`1457e7e4a90f3ca65687fac13a98aaa25ccf9fa8f69c430f408d4b603cd23a07`.

## Rift canyon boundary and glyph interpretation

`c1_rift_canyon_v1.py` converts two source masks to a distance-ratio
coordinate and sets the hard-canyon boundary one third of the way from
core to full basin. It writes packed masks and source hashes, leaving the
full partition rift class unchanged. It is a ruled-boundary fitter, not
an incised canyon DEM. Its core-containment assertion ends with `or True`,
so that statement cannot enforce containment. The report separately
counts outside-core pixels. Source SHA256 is
`2bbdc08c8d784945def9b299281bc59dc3b104b60aae762efd635a983fe35e45`.

`modeling/cearoi_model/scripts/l3_glyphs_v13.py` samples old registered
artwork onto `g9_land_v11b`, extracts low-greenness stamp ink, calculates
latitude-scaled density and spherical distance width, and thresholds
range/rough/pass categories. Passes arise from morphological closing of
range gaps in this old classifier; that is not an identity-complete
verification of every later named strategic pass. The density/width
interpretation can preserve useful source-reading intent without making
this pre-current mask an authorized final terrain field. SHA256 is
`07f74b595cad68ebacd63c855ee92e55019cf375c7edbea7c62ba8c4df8b262c`.

## Native geometry interface, v1-v3

V1 provides affine and south-polar azimuthal-equidistant cell vectors,
lengths, areas and kernel parameters. It accounts for radial/tangential
polar metric variation. V2 imports those classes and adds lat/lon island
frames, selecting explicit frames first, then known polar/native transforms,
then discovered frame files. Its fallback searches frame directories in
reverse filename order; exact selected frame identity is still necessary
for reproducibility. V3 wraps the interface with forward/inverse mapping,
inside checks and cell-footprint vectors, considering longitude wraps for
affine sheets. It uses a fixed 8,192 by 8,192 source shape for the polar
wrapper. These are registration and metric operations, not added relief.
Latest SHA256 is
`7c83f99f3fa407919934a91bafad93a11b19c2428bd950f765f306793308bc32`.

## Evidence limits

The reviewed bodies establish data paths and operations. Their historical
parameter choices, exact executions and accepted geography must be joined
to receipts and source rulings. No old cap, geometric inferred pass,
noise-generated boundary or report status is promoted to current authority
by this review. Numerical reproduction and new geography measurements
remain outside this source-only job.
