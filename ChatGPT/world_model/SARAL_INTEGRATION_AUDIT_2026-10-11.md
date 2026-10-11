# Saral integration findings, issues and fixes

Author direction: "remember to note all findinggs, issues, and fixes."

## SI-01: accepted controls and unresolved geometry

Saral main sections v1 and review v2 are accepted by "that looks good". Exact approval is in profiles/saral_main_sections_approval_v1.json. Prior proof covered 2,600 route stations and three sections, not a continuous swept-bank surface. The former verifier's nearby comment saying continuous-segment was inaccurate; its actual check and saved result were station-based. No complete bank or topology claim is carried forward. This continuation will implement an actual continuous-segment consumer and record its tests.

## SI-02: regional support shortfall

The accepted water profile exceeds coarse regional support at 431 saved stations, up to 32.255243 m. This remains a land-fit requirement; it is not hydraulic failure or final-land evidence. Canyon rims need separate relief and regional blending. Accepted lake surfaces and beds stay fixed.


## SI-03: exact-shore floating-point classification

Continuous reader v1 preserved all 2,600 accepted centre controls within 4.55e-13 m and passed independent nearest-arc distance checks, but its strict wet-depth check failed at sampled exact banks: trigonometric roundoff put boundary points infinitesimally inside the ribbon while subtracting their depth rounded back to the same water height. The failed receipt and source are retained. V2 snaps radial distances within 1e-9 km (one micrometre) of the exact half-width to that boundary and classifies the edge as dry/shore at water height. This resolves representation ambiguity without changing approved dimensions. The same strict positive-depth check is rerun; no tolerance on wet depth is relaxed.


## SI-04: composed mouth steps and river-side fitting

Composition v1 passes all 14 stated checks, preserving all 1,296,128 lake cells and open mouth connectivity at 50 m sampling. These passes do not certify smooth interfaces. Recorded maximum adjacent water/bed jumps are Saral 0.175372 / 9.970400 m and Carrand 0.112549 / 145.403937 m. The latter occurs off-centre where the zero-depth river edge meets a deep accepted native lake cell; it is not a newly authored underwater cliff. A 2 km smooth river-side transition is being built to the exact lake-cell water/bed support; no approved lake value or river width is overwritten. Between-cell steps already inside the lake remain a separate subgrid issue and must not be hidden.

Composition also confirmed SI-03: four failing v1 bank samples differ from the exact half-width by at most 1.110223e-15 km; all four become shore in v2. Nine continuous-reader checks pass. The actual dry-bank source controls exceed coarse support at 914 of the sampled bank points, by up to 35.011237 m. These are source constraints awaiting ownership/plain-mean reconciliation, not an applied final land patch.


## SI-05: inherited within-lake sampling steps

Mouth composition v2 passes 20 checks: sampled one-sided face water/bed errors are below 4e-10 m, and lake native values remain exact. It refines centreline water/bed by at most 0.264709 / 0.313322 m inside the two local joins; beyond 6 km from the ends the approved profile is unchanged. Yet the 50 m Carrand diagnostic retains a 44.154053 m bed step where different native lake support cells meet. This is the old nearest-cell bed representation exposed by finer sampling, not a remaining jump across a single lake/river face. V3 tests normalized same-lake bilinear reconstruction at subcells and applies that same reconstruction to river-side contacts. Exact native centre values and lake identities remain constraints; subcell volume change must be measured, not described as exact conservation. V2 and its diagnostics remain retained.

## SI-05 resolution: continuous lake representation measured

Composition v3 passes 20 checks. Across 50 m mouth samples, maximum bed differences are now 0.394290 m at Saral and 0.730308 m at Carrand; these are finite-distance slopes, not zero-spacing discontinuities. Sampled opposite-side lake/river face limits differ by less than 0.000001 m. All 1,296,128 approved native centre values and identities remain exact. Two-kilometre river-side joins preserve widths and the main profile beyond 6 km from each end. Continuous v2 independently passes nine checks.

Spherical subcell audit v1 passes 24 checks, evaluating every accepted wet cell at both 2x2 and 4x4 subcell midpoints. Relative volume changes from native piecewise-constant integration are Carrand +0.000273916%, Wuran +0.000552187%, Osul +0.000367277%, Saral +0.000301252%. Mean depths become 700.001917, 500.002761, 500.001836 and 300.000904 m respectively. Maximum 2x2-to-4x4 volume difference is 0.000194049%. These pass explicitly labelled implementation screens (0.1% representation change; 0.01% quadrature difference); these screens are not author rulings. Every reconstructed depth is finite, positive and within its own lake's accepted range. This is not hydraulic storage validation or exact volume conservation.

Record wording: v3 manifest inherits a statement about preserving lake samples; exactness applies to native centres, not fractional samples, which intentionally change. The composition verifier's inherited generic scope string calls jumps unresolved diagnostics; its actual one-sided tests pass and the finite-distance differences are recorded above. Lake-to-dry-land shoreline grading and full source ownership still need integration. No source arrays, native masks or approved target values changed.

## SI-06: tributary section proposal and representation limits

The 77 accepted side courses are preserved exactly: 11 larger tributaries, 22 smaller branches and 44 headwater gullies; total side-course length 3,425.330588 km. Proposed widths narrow by hierarchy. Beds deepen near junctions to meet the receiving centre bed and reference water exactly. Independent verification v1 passes all stated checks; these prove centreline ties and explicit sections, not swept confluence surfaces or channel capacity. Reference water is a design datum, not an assertion of perennial flow. No discharge or flow permanence is assigned.

The branch reference water exceeds coarse support by up to 50.552913 m. Source terrain fitting, held plain means, protected-feature contacts, rim and headwater joins remain unresolved; no final land array is painted. The proposed physical sections remain unapproved until author review.

## SI-07: review-plate layout repair

Visual inspection of review v1 found the long-profile captions overlapped its distance ticks, and the Saral label crowded the scale bar. Review v2 moves those labels apart, adds a separate connected-system locator, and preserves all numerical controls. V1 remains retained as a rejected presentation layout. A guessed producer filename was absent during repository navigation; file discovery found the maintained design_saral_sections_v1.py, with no missing scientific input.

V2 visual check cleared the long-profile overlap but showed the Saral label still overlapping the scale text. Its new locator also stretched the native mask to a fixed aspect. V3 lifts the Saral label farther and gives the locator the same spherical metric-aspect convention as the context maps. These are presentation-only corrections; v1/v2 remain preserved.

Final review checkpoint: v3 image visually inspected; label collisions and locator aspect are corrected. Independent tributary checks total 393, with 598 branch stations above coarse support and maximum independently recomputed chainage difference 2.583e-12 km. Contract v38 records the pending author decision and exact review/control hashes. The main integration remains a verified local reader plus source constraints; production terrain is not yet complete.
