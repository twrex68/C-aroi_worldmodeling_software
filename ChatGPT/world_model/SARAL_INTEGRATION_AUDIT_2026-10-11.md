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

## SI-08: author bank-character correction and tributary acceptance

The author accepts the tributary profiles and requires at least three to four main-river openings into plains, with mostly canyon but shallow, steep and one-sided variation over the full route. Four openings are the implementation interpretation. The previous main-bank consumer always used an 18 m terrace before an enclosing rim; lowering a rim below 18 m would create a negative wall run. Do not reuse that formula for low open banks. A new candidate bank consumer will use explicit nonnegative lateral distances and separately variable terrace/rim heights while retaining every accepted wet profile value. Exact new positions and extents require a plate; the direction itself is approved.

## SI-09: bank proposal receipt serialization failure

Design v1 computed and saved its numerical bank payload, then failed while serializing a NumPy boolean in the control checks. Its failed receipt and orphan payload are retained and are not an adopted candidate. V2 converts every reported check to a Python bool before writing the control. This is an explicit new producer/evidence attempt under unchanged resource limits, with identical terrain formulas.

## SI-10: opening siting and surrounding-plain height mismatch

The v2 search restricted each opening to a preselected side. It found mapped plains at the four sites but left P1 with 15.4% protected samples; the other cores had none. Surrounding coarse support also varies substantially relative to river water (P1 about +162 m, P2 +254 m, P3 -24 m, P4 +40 m). Thus a low bank profile alone does not prove a complete connection to the existing regional datum. These are explicit source-fitting issues, not finished plains or permission to erase protected relief. V3 searches both banks, broadens the first search region and prioritizes avoidance of protected samples; bank-side alternation is an implementation preference, not an author requirement. The final source join and held plain means remain required before full terrain adoption.

SI-10 refinement: v3 relocates P1 to the right bank at 120-180 km and retains P2 right 630-710 km, P3 left 995-1065 km and P4 right 1410-1490 km. All 39 sampled core points at each opening are mapped class-12 plain, with zero sampled generated-feature/protected hits. These samples do not prove the whole footprint clear. V4 adds explicit broad outer transitions to the coarse plain target, limiting the designed smooth outer grade to 8 m/km; where coarse support is below the required dry opening, the target is raised and that difference is recorded. This source target does not override protected cells or certify held plain means.

## SI-11: bank preview verification, long joins and proof limits

Bank variation v4 and saral_bank_preview_v1.py pass 28 independent checks. Original course, chainage, water, bed, depth and width arrays remain bit-exact. Actual consumer wet fields match the accepted consumer at all 2,600 stations and three wet offsets (7,800 queries). Four opening cores each receive 78 actual spatial samples: all 312 are dry and within 40 m of local river water, with maxima P1 27.461306 m, P2 30.888206 m, P3 24.378519 m and P4 30.734317 m. No sampled enclosing wall or unsupported point remains. These are samples, not a complete footprint or topology proof.

Nominal flat cores total 290 km. The conservative station-span count fully at weight one is 287.524663 km; openings plus smooth end transitions occupy 611.846787 km, leaving 64.380397% outside all opening/taper zones. Two shallow cores are 350-430 and 1140-1220 km; two steeper cores are 785-850 and 1600-1655 km. Left/right is downstream-facing, not map left/right. P1/P2/P4 open right, P3 left; this source-informed siting supersedes the initial implementation preference for alternation, not any author rule.

Low banks reach about +3 m within roughly 0.8 km, then +24-32 m over 12-16 km. Outer plain transitions are explicit smoothstep profiles, up to 46.366502 km long, with a maximum designed grade of 8 m/km. P3 requires a source-target lift up to 63.984978 m over coarse support; this is not an applied elevation change. Outer-end protected flags occur at 30 left and 93 right full-open stations. Those contacts and held plain means must be reconciled before production, despite zero protected hits in the 39-point core siting samples.

Near bends, actual nearest-arc assignment shifts the sampled along-course position by up to 38.475961 km at P2 and 35.348898 km at P3. All sampled bank heights still pass. Continuity across the boundaries between competing nearest segments and nonlocal overlaps remain unproven; do not call this a globally seamless bank surface. The inherited nearest-arc geometry proof covers distance assignment, not continuity of all attached height controls.

The bank preview replaces old enclosing dry-bank controls in modified reaches; taking a maximum with the historical rim would restore the removed wall. It is a proposal consumer and has not been installed in production. Existing combined water/Falls/lake readers are unchanged. The v1 review plate was visually inspected: six physical sections, route locations, two bank-character strips, scales and connected-system context are legible without clipping or label collisions. Section crops deliberately omit the far ends of some long plain joins and state this.


## SI-12: accepted arrangement and author-requested steep-core extension

The author: **"Let's make one of the steep double canyon sections longer otherwise looks good"**. Amendment v1 preserves that exact reply and its reviewed v4 basis. The arrangement is accepted with one longer steep two-sided canyon. The implementer selected the central reach, extending its core from 785-850 km (65 km) to 785-920 km (135 km). Both ends retain 30 km transitions: support 755-950 km, with 5 km separation from P2/P3 opening tapers. These precise dimensions are implementation choices within the requested amendment, not a claim that the author separately specified 135 km or reviewed the new plate.

Design v5 passes seven producer checks; verification v2 passes 38 checks. Only 133 saved stations change, from 850.453942 to 949.549672 km. Every array outside the amendment support, all four opening records/weights, shallow weights, the later steep section and the six accepted wet-geometry arrays remain exact. Central core wall angles are left 47.000409-62.440475 degrees and right 47.000011-62.969946 degrees; above-water rim relief remains about 160-220 m. Confirmation plate v2 is visually checked: the longer reach is shown on the map, distance strip and explicit extent label. Six section examples remain legible. Approval v1 records acceptance with amendment and distinguishes it from a separate new-plate response. Full terrain is not adopted.

## SI-13: real composed-bank replacement and coordinate-roundtrip fixes

The historical composed reader adds its own rim-to-land join after evaluating the main channel. Merely swapping in a low-bank evaluator would allow that old join to restore an enclosing wall. Combined reader v4 instead preserves the accepted water/lake/island composition and replaces dry-bank constraints after the old evaluation. It exposes explicit bank_target_m and bank_override fields: a lower bound or maximum with old terrain is insufficient when the approved bank must be lower. A conservative spherical query envelope covers all saved outer endpoints, including the long P2 join.

Composition verifier v1 failed four bank-equality checks while every water/lake/island check passed. It compared original XYZ inputs with native-coordinate roundtrips using bit equality. V2 compares identical native inputs exactly and separately measures roundtrip error: maximum finite difference 1.512035e-10 m. However, one P4 outer endpoint changed finite/unsupported classification at numerical roundoff. V2's 28 checks passed but explicitly reported that gap; it is not treated as a fully fixed boundary. Preview v2 snaps distances within 1e-9 km of the outer support edge, matching the existing one-micrometre shore convention. Combined reader v5 consumes it; verifier v3 adds explicit zero-classification-difference checks at all four openings. All 32 pass. V1 failure and v2 diagnostics are preserved; no automatic retry or limit increase occurred.

The final proof retains all 1,296,128 native lake centres and all ten fine island land grids exactly, plus 7,800 main-river wet comparisons. It checks 416 physical opening/outer-join samples. Among these, 240 historical finite minima exceed the new target, by up to 212.483149 m; those obsolete constraints are removed. This is a reader/source-control correction, not terrain cut/fill or permission to remove protected features. Actual full production, land continuity and tributary confluences remain unproven.

## SI-14: complete native bank-contact survey and obsolete guide provenance

Contact survey v1 scans all 275,728 native centres in the conservative changed-bank envelope. It identifies 11,518 finite changed-bank targets, no existing approved wet/island overlaps, and no targets outside available source ownership. Four opening inner cores contain respectively 230, 290, 250 and 432 cells: all are class-12 plain, with no generated-feature hits. Across the full changed-bank footprint, source classes are only 12 and 3. The actual partition producer l3_partition_v1.py defines class 3 as channel (drawn drain), not a mountain, hill or generic protected feature. Survey v1 left 23 positive-weight edge cells unlabelled because station interpolation extends an end ramp by less than one station interval.

Survey v2 explicitly accounts for that station-interval support and tests the preserved historical mask: all 11,518 targets are classified. There are 9,707 source-plain cells and 1,811 class-3 channel cells. Every class-3 contact lies in code 6 of the superseded broad Saral locator; zero lie outside it. No mapped authored or generated mountain/hill feature is intersected. There are also 1,765 protected class-12 plain cells. These findings refine the earlier generic protection warning: the nonplain contacts are the former channel guide, while protected plain controls still require datum/mean reconciliation. The approved new route replaces the general guide, but no original partition/protection array has been mutated and no broad protection release is authorized by this diagnostic.

All source-target differences remain relative to coarse support, not finished ground. For example P2 inner-core targets are about 217-255 m below that coarse datum; P3 inner-core targets about 17-58 m above it. This requires a real source rebuild and continuous regional fitting, not painting over final elevations. Survey JSON/NPZ and exact input hashes are retained. Full subcell feature clearance, competing-arc surface continuity, far outer joins and held per-lake plain means remain required.

## Current next-work boundary

Contract v41 and the updated plate capture the requested longer canyon. Resume source migration and land fitting without reopening the four-opening approval. Numerical controls/readers are local integration products, not finished terrain. Resolve the old guide only within traced replacement scope, preserve unrelated protection and all authored feature relief, reconcile protected plain datums/means, and verify whole-bank continuity before production. Approved tributary confluences and the remaining Carrand/estuary terrain stages still follow; hydraulics remains uncomputed.
