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


## SI-15: explicit bank-plate approval, then superseding width/depth direction

The author first wrote **"Looks good continue"**, explicitly accepting the v2 bank-confirmation plate including the 135 km central steep core. Approval v2 records this independently of the previous approval-with-amendment. The next continuation was interrupted after read-only navigation, before any source migration or carving.

Before final carving, the author requested widths from 1.5 km to broad 8 km patches, with 15-20 m average depth and 40-50 m central depth in the broad patches, and deeper/faster narrow reaches. The actual historical main width range was 1.640172-3.315729 km, not a 5 km maximum. Direction v1 preserves the exact request. Candidate v1 was built successfully and a review-only reader created; it had not been independently verified, shown or adopted when the author corrected the request: **"The update range to 1.6-6km instead of 8"**. Direction v2 supersedes both old bounds with 1.6-6 km. The earlier depth ranges are retained at the revised broadest 6 km patches, as stated to the author. This is an interpretation of the width-only correction, not a separate new author depth statement.

Candidate v1, its bounded receipt, profile and snapshots are retained as superseded, not failed or approved. Candidate v2 reads explicit width limits from its profile and rescales its mean/central-depth design relations to the new 6 km broad reference. Every completed job ended with zero owned processes. No production or historical source array was changed.

## SI-16: separate average and central depths; retained bank shapes

The old wet section had a flat central 38% and linear flanks, giving mean depth 0.69 times its central depth. Reusing that shape with a 40-50 m central channel would make the broad mean 27.6-34.5 m, violating the new 15-20 m instruction. The candidate therefore uses shallow broad flanks and a much narrower central floor. For normalized transverse radius q, central flat half-width fraction f=0.04, central depth D and requested mean M: depth is D inside f, then D*((1-q)/(1-f))**p, with p=(1-f)/(M/D-f)-1. This has analytic width-average depth M. New narrow depths are explicitly proposed, not derived from a solved discharge.

Four 6 km broad cores are proposed near the approved plains openings: B1 135-165 km, B2 650-690, B3 1015-1045 and B4 1430-1470, with smooth end transitions of 40/50/40/50 km. Two 1.6 km narrow cores sit in the steep reaches: N1 820-890 km, N2 1608-1647, with 35/25 km transitions. Between them, widths vary smoothly. The main course, chainage, reference water profile and original endpoint centre beds remain exact. Thirty-kilometre mouth blends join the old centre depths. These endpoint ties do not certify the wider lake-mouth footprint.

All approved shore-relative dry-bank distances, heights and variation weights remain exact in the candidate reader. The new shores shift laterally by up to 2.165779 km relative to the historical width design. Consequently old absolute-bank ownership, coarse-plain endpoint matches, lake-mouth apron and confluence proofs do not transfer automatically. The approved opening extents and 135 km steep-core extent remain in force; the candidate broad/narrow placement and narrow depths are the new review scope.

## SI-17: revised geometry checks and dependency invalidation

Independent verification v1 passes 44 checks. Width extrema are exactly 1.6 and 6 km. Numerical quadrature checks the means of all 2,600 mathematical sections, with maximum error 0.000111 m. Actual normal-crossing samples at all six displayed stations agree closely with the target means; broad sample means remain within 15-20 m. Proposed narrow-core means range 39.095756-41.636466 m and central depths 90.615566-108.296591 m. Narrow cross-sectional areas are 62,553-66,618 m2, below every full-width broad-core area (102,098-111,000 m2). At the same discharge this implies faster average flow in the narrows, but neither discharge nor velocity is assigned; tributary inflows and the eventual water surface must be solved separately.

The conservative nonlocal arc screen found no candidate pairs within the maximum width plus segment-bound allowance at along-course separation greater than 18 km. The screen therefore passes by its bounding exclusion; it is not a global swept-shore or attached-bed continuity certificate. Nearby bends within 18 km remain outside that screen. The native-centre wet-footprint survey identifies 2,235 new main-water cells outside existing accepted waters: 1,857 source-plain cells and 378 historical channel cells, with no mapped generated-feature hits, 605 protection flags and no missing source coverage. Three sampled cells belong to existing lake/northern water. These results do not certify all moved dry banks or subcell feature contacts.

Eleven primary tributary centre-bed ties now differ from the old main bed and are listed explicitly in the candidate and proof. Keep approved courses/interior sections; refit the junction beds after review rather than silently retaining mismatched ties or multiplying all tributary widths. The new main bed has 393 locally rising saved segments beneath the still-descending reference water surface. These are transitions out of deeper narrows/pools and into shallow broad reaches. The old monotonically descending-bed gate is superseded for this candidate; it is not claimed to pass, and reference-surface feasibility awaits hydraulics. All old lake-mouth, bank and tributary integration receipts remain valid records for their original dimensions only.

## SI-18: full broad-patch mean depths and presentation check

A separate bounded audit measures the candidate broad cores in two dimensions on 250 m and 125 m local spherical azimuthal-equidistant midpoint grids. Area weights include sin(r/R)/(r/R); core membership uses actual candidate-reader nearest-arc chainage and submerged water. All 16 checks pass. At 125 m, area-average depths are B1 18.151824 m, B2 17.277890 m, B3 18.368381 m and B4 18.482892 m. Broad-core sampled areas are approximately 180, 240, 180 and 240 km2. Maximum refinement change in mean depth is 0.041360 m; in area, 0.199307%. Geometric water volumes are recorded, but are not discharge or hydraulic storage validation. Boundary pixels are midpoint-classified, not fractionally clipped; the 0.5 m depth / 2% area convergence screens are implementation diagnostics, not author rulings.

Review plate v1 was legible, but whole-metre range rounding displayed several different bounds as 18-18 m or 108-108 m. V2 prints one decimal place with units in the headers, preserving all numerical design inputs. The v2 map, table, width profile and six equal-scale submerged sections have been visually checked: no clipped text or label overlaps. Bank relief is intentionally omitted from the submerged-section panels and remains governed by the prior approval. The surrounding map is inherited context. The corrected-range plate awaits the new placement/narrow-depth decision; it does not reopen the author-specified 1.6-6 km bounds.

## Current next-work boundary after the width correction

Contract v42 is current. Pause for the new width/depth plate under the standing visual-review instruction. Final carving on either the historical 1.64-3.32 km geometry or superseded 8 km candidate is held. After acceptance, renew widened lake-mouth and tributary-confluence ties, dry-bank/outer-plain joins and full source ownership; then continue source migration, regional datum/mean fitting and the production terrain chain. All previously approved lake identities/levels/beds, Falls geography/islands, river courses and dry-bank character remain authoritative unless a later explicit correction changes them. No hydraulic results have been computed.


## SI-19: explicit broad-depth reduction and continuation

The author corrected the broad depths: **"Reduce broad reaches to average of 10-15m depth with deepest Points 35-40m"**, followed by **"Looks good continue"**. Direction v3 and amendment approval v1 preserve the replies. This continuation carries the existing 1.6-6 km arrangement and narrow sections forward with the explicit depth amendment; it does not claim that the subsequently rendered v3 confirmation plate was already reviewed. The old broad 15-20 / 40-50 m figures are superseded, not retained as a second current option.

Design v3 applies the reduction only through the existing broad-weight cores and smooth tapers. Core means use 12.5 + sin(s/72 + 0.35) m; central depths use 37.5 + 2 sin(s/83 + 0.8) m. These are implementation distributions inside the author limits. Every width and every field outside broad taper support, including both narrow reaches and their transitions, remains bit-exact to design v2. The 4% central floor fraction is retained; flank exponent is recomputed to meet the requested mean. All 52 independent section/geometry checks and 16 two-dimensional area/depth checks pass. Broad-core area means are B1 13.150275, B2 12.276624, B3 13.367002, B4 13.483423 m before new tributary overlap merges. Their deepest sampled points are 38.811338, 38.925388, 38.967418 and 36.835270 m. Narrow controls remain unchanged. All previous accepted bank extents and the 135 km steep core remain authoritative.

## SI-20: renewed lake-mouth and rebased-bank composition

Combined reader v6 uses the amended main reader through the existing approved-water-first composition and lake reconstruction. The inherited 2 km river-side lake aprons remain sufficient for the actual amended mouths; this was checked on physical 50 m grids, not inferred from unchanged endpoint coordinates. All 18 lake-composition checks pass: both actual mouth footprints connect, wet depths stay positive and near-face bed differences are below one micrometre at the Saral contact and about 3.1e-10 m at Carrand. Finite 50 m neighbour differences of 0.394 and 0.726 m are slopes over sampled distance, not discontinuity claims. The composed centre water descends; 427 locally rising bed segments remain under water and are not represented as passing the superseded monotone-bed rule.

All 32 renewed bank-composition checks pass. Every one of 1,296,128 accepted native lake samples, all ten fine island land grids and the sampled composed main-water fields retain the appropriate values. The four opening samples use the moved shore and accepted bank knots; all tested outer-edge roundtrip classifications agree. 164 obsolete enclosing minimum constraints are removed in those samples, with maximum old excess 212.275884 m. These are reader/source controls, not final terrain cuts. New whole-bank ownership, protected plain fitting, coarse outer datum matches and competing-segment continuity remain unproven. Historical volume proofs are not silently extended to the wider river.

## SI-21: limited primary tributary reties

Retie v1 modifies only the existing terminal 14% depth taper of each of eleven primary tributaries. It adds the smooth parent-depth correction, with the final endpoint set exactly to the amended parent depth and bed. The affected taper lengths are 6.710605-25.289910 km. Relative to the accepted old tributary endpoints, bed changes range from lowering 30.360702 m to raising 59.861142 m; this removes obsolete deep pools at the newly shallow broad reaches and deepens joins where the main river is now deeper. The recipe does not scale tributary widths or reshape courses.

All courses, widths, water surfaces, dry-bank fields and upstream 86% sections remain exact. All 66 secondary/headwater branches remain bit-exact. Every one of 77 parent centre-water/bed ties is exact. The producer has 232 checks; independent comparisons in the confluence study verify the retained fields and changed subset. Endpoint equality alone does not prove a physical confluence, so the next study measures the actual overlapping wet footprints.

## SI-22: physical confluences, a bed-shoulder defect and its repair

Paired study v1 used normalized shore-vanishing weights to average both water and depth inside main/tributary overlap. Its 71 initial checks passed, but design inspection found that depth averaging could raise a submerged shoulder across the entering tributary. Those checks did not cover that failure mode. V1 is preserved as a superseded study, not promoted merely because its check count was green.

Reader/study v2 keeps the reference-water blend but uses the lower incoming absolute bed throughout each wet overlap. Outside overlap each channel is exact; this removes the interpolation-induced raise. New gates explicitly prohibit raising the sampled approach above its incoming tributary bed or raising the main centre, and check the exact junction centre. All 93 checks pass across eleven paired 14 x 14 km patches sampled at 50 m, their last 30 km centre approaches and one-millimetre-either-side shore-crossing probes. Sampled parent-centre bed adjustment is zero at every checked station. All last-30-km approaches stay wet. The lower envelope can retain slope creases and local submerged bed rises: the curved saral.9 approach has a largest sampled rise of 0.474795 m per 30 m step. No claim of a globally monotone bed or complete bank continuity is made.

Reference-water blending has small local rises at five joins (saral.0, .4, .5, .6 and .9), maximum 0.009749 m per 30 m step at saral.9. These are recorded unresolved reference-surface diagnostics, not hydraulic feasibility or computed currents. No discharge, velocity, volume flux or perennial-flow status is assigned. The visual review covers bed geometry only; hydraulic stages must solve/check the water surface later.

A further 16 checks remeasure the main broad-core footprints with the proposed primary overlap beds. Area means are B1 13.150275, B2 12.276624, B3 13.716210 and B4 13.654134 m; all retain the 10-15 m mean and 35-40 m deepest-point limits. Exclusive tributary arms are excluded from these main-core averages. The measurement is 250/125 m midpoint quadrature with spherical area weights; whole-network volume and clipped exact shoreline area remain separate.

## SI-23: crop topology, presentation and bounded execution

The first 14 km square around saral.8 contained two water components, including 122 cells outside the junction component. The extra fragment touches the crop boundary. A separate 28 km square sampled at 100 m has one connected component: the fragment reconnects outside the smaller crop. No island or isolated pool was inferred from a crop artifact, and no geometry was edited to hide it.

The final confluence review shows actual north-up paired geometry, equal 14 km map frames, 2 km bars, depth contours and three equal-scale 7 km approach profiles: the approach to the narrow canyon, the worst curved approach, and a shallow broad reach. Land shading is footprint context, not completed bank relief. Review v1 let the illustrative water line exceed the profile frame's +5 m plotting ceiling in example A. V2 increases every profile ceiling to +10 m, retaining all geometry and values. Both versions are preserved; final v2 and the broad-depth confirmation v3 were visually inspected without clipping or label collisions. Coincident grey and brown profile segments are expected where the lower-envelope join leaves the incoming bed exact.

The first combined shell invocation for the v2 render produced no receipt or work directory. Their absence was checked before an explicit first bounded launch; no running attempt was retried or overwritten. All completed numerical/render jobs used the existing one-CPU, 256 MiB, 120 s, 8 MiB-output, one-attempt policy and ended with zero owned processes. Immutable source/config snapshots, receipts, superseded studies and binary assets remain preserved. No production source array or installed stage was modified.

## SI-24: contract pointer repair and current next-work boundary

Inspection found contract v42 still carried an obsolete pending bank-review object despite the recorded bank approval. Contract v43 preserves that stale object as historical and sets the actual pending decision to the new confluence-bed plate. It distinguishes accepted direction/continuation from separate review of an unseen successor, current amended-main composition from historical volume proofs, and paired junction study from a completed network reader. Final metadata review also restored the established carrand-system-input-contract-v1 schema label on the new v43 record; the generation number belongs in the filename, not an invented schema. All 12 completed receipts and recursive contract identities were checked before commit; peak reported job memory was 211.87 MiB and the longest job 10.67 s.

Pause for the new joined-bed plate under the author's explicit continuous-work instruction. After the answer, compose the accepted junction method across all 77 branches, verify all real crossings and confluence banks, resurvey the widened bank/source footprint, reconcile the traced old locator and protected plains, and complete source/datum/mean fitting and the real terrain pipeline. Estuary beds/tailwater, full preservation/recovery, current catchments/forcing and separate lake/system ledgers still follow. The terrain system is not finished and hydraulics remains uncomputed.


## SI-25: joined-bed plate explicitly accepted

The author: **"The plate you last handed is accepted continue from that."** Approval v1 binds the exact SARAL_CONFLUENCE_REVIEW_v2 plate, paired study v2 and lower-bed-envelope reader. The eleven primary joined-bed forms are accepted. This does not certify the illustrative reference-water surface or reopen previously accepted widths/depths. Proceed through the full network under the standing continuous-work direction, pausing only for a concrete new decision or substantive issue.

## SI-26: a real unintended headwater contact found by the full-tree audit

Network geometry audit v1 loads the main course and all 77 tributaries, totalling 5,835 spherical centreline segments. A midpoint/segment-cap screen retains 640 candidate segment pairs after excluding 19,959 nearby same-course pairs. Exact great-circle endpoint-to-arc and intersection candidates, with local linearly interpolated widths, locate all 77 expected parent/child contacts. They also identify five contacting segment pairs belonging to one unintended course pair: saral.main and terminal third-order headwater saral.11.1.1. The no-nonparent-contact gate fails; its failed receipt and output are preserved. The screen does not claim all local self-bank or continuously varying-width shoreline topology is proven.

The follow-up samples the actual continuous reader along the headwater: its head is inside main water near main chainage 1414.808086 km, and the overlap extends through the sample 1.249057 km from the head. Maximum encroachment into the main footprint is about 0.633778 km. The headwater reference water is 720.049302 m (head depth 1.593590 m), versus main water 688.268583 m, a 31.780719 m mismatch. It is not a permitted additional junction or a small rounding discrepancy. Applying main-water priority would silently delete the high headwater; taking the branch value would create incompatible overlapping water levels. Whole-network composition must await a local route correction, while the accepted primary mouths remain fixed.

## SI-27: two bounded alternatives, both checked without adoption

The affected branch is a leaf with no children. Its existing length is 30.526949 km. The correction study proposes a 2 km main-water separation as an implementation layout margin; this is not a user ruling, a final bank width or proof of a drainage divide.

- **A, shorten the headwater:** remove 4.446642 km from the beginning, place a new head on the original spherical arc with interpolated controls, and preserve the remaining original vertices/fields. Length becomes 26.080306 km with 28 vertices. Head water 718.972815 m, width 26.670781 m and depth 1.941781 m. Sampled edge-to-main-water gap is at least 2.022916 km.
- **B, move the head landward:** shift the head 3 km along the local outward main-bank direction, taper displacement to zero over the first 8 km of the old branch, and preserve downstream course vertices exactly. New length 29.937653 km with 29 vertices. Head water, width and depth remain 720.049302 m, 21.713178 m and 1.593590 m. Sampled edge-to-main-water gap is at least 2.366340 km. The study evaluates its declared 3/4/5/6/8 km displacement set and retains the smallest passing option; these are bounded internal design trials, not automatic process retries.

Both alternatives keep the original parent-mouth coordinate, water, bed, depth and width exact. The main course and all other 76 tributaries are unchanged. Complete-tree audit v2 tests A and v3 tests B: each retains all 77 intended parent contacts and has no nonparent contact detected by the same screen. Those passing alternatives do not erase the failed current-geometry audit or constitute author selection. The main 1.6-6 km widths and 10-15 m broad means / 35-40 m deepest-point limits are untouched.

Candidate-edge and centre samples at no more than 50 m along-course spacing have no missing ownership coverage and no generated-feature hits; all sampled source cells are plains. Counts are 1,569 for A and 1,800 for B. These are native ownership lookups at samples, not complete subcell feature-clearance proofs. Source-support audit v1 explicitly resamples the coarse datum at both alternative vertex sets so a moved geometry cannot inherit stale support by assumption. In this locally flat source field the refreshed values equal the prior metadata: head coarse support is 722.031006 m for both. The minimum support margin above reference water is 3.058191 m for A and 1.981704 m for B. Use the resampled support payload during adoption; these margins do not prove finished banks or the intervening land divide.

## SI-28: the complete shifted-main-bank contact survey

Bank-contact survey v3 uses amended main reader v6 and scans all 277,245 native centres in its conservative changed-bank envelope. It identifies 11,385 finite bank targets: 9,521 source-plain cells and 1,864 historical class-3 channel cells. Every class-3 target lies inside code 6 of the obsolete general Saral locator; none lies outside. There are zero mapped generated-feature hits, zero missing ownership cells and zero unlabelled transition cells. This updates the earlier old-width survey; its counts must not be substituted for the current ones.

There are 3,644 source-protection flags, of which 1,864 belong to those traced historical channel cells and 1,780 to source plains. The four plains-opening inner cores contain 223 / 273 / 240 / 452 samples, all source plain and no generated feature; one P2 sample carries a protection flag. These flags require source datum/mean reconciliation, not blanket removal. Target-to-coarse differences remain substantial, including about -255 m in P2 and +233 m in parts of P3. No final terrain has been painted over, and no old partition/protection array has been mutated. The survey covers the main banks, not all tributary banks or the yet-unfitted headwater divide.

## SI-29: review delivery, retained execution failures and current boundary

The three-panel headwater plate shows current geometry, A and B in equal north-up 20 km square frames with 5 km bars, a whole-course locator and the actual surface mismatch. Red/green route strokes are enlarged for visibility; the physical gully widths are 22-70 m. Main-water geometry is rendered from the accepted continuous reader. V2 was checked; v3 moves B's head label away from its displacement line and moves the Saral locator label inside the frame. Final v3 is visually checked with legible labels and no clipping. The recommended A makes the smaller course edit; B preserves more stream length. Neither is selected for the author.

Renderer v1 failed Python parsing before the bounded supervisor could start because an apostrophe broke a generated caption string. Its source/profile and an explicit prelaunch failure record are retained; there is no invented bounded receipt. V2 corrects the caption in a new version. An earlier read-only version-probe command used an interpreter path missing Local and failed before launching Python; the established interpreter was used for every actual job. All eight completed bounded jobs ended with zero active owned processes, unchanged one-CPU / 256 MiB / 120 s / 8 MiB-output / one-attempt limits. The current geometry audit deliberately remains a failed result; seven later survey/alternative/render jobs pass. Maximum reported job memory was 225.55 MiB and longest job 5.04 s. No retry overwrote evidence, no resource limit changed and no source array or installed production stage was modified.

Contract v44 records the confluence acceptance and makes the headwater choice the sole new visual decision. Pause for A or B under the standing instruction. On selection, write a new tributary control with the chosen arrays, correct branch length/vertex metadata and refreshed regional support; prove unchanged parent mouths/other branches, then continue the actual full-network reader, confluence banks, headwater divide and global source/terrain fitting. The previous primary junction plate is accepted and should not be presented for another approval. Production stages, estuary, catchments/forcing and separate system ledgers/hydraulics remain unfinished.


## SI-30: selected B course applied and current contact gate cleared

The author: **"move the head landward and taper"**. Headwater approval v1 binds the reviewed B option. Adoption v1 writes SARAL_TRIBUTARIES_v2 with the exact 3 km landward shift and 8 km course taper, refreshed support array and corrected metadata. The branch saral.11.1.1 is 29.937653 km long, retains 29 vertices and its parent mouth, and all other 76 branch arrays remain exact. All 234 adoption checks pass. Network geometry v4 reads that actual saved control, finds all 77 intended pairs and no unexpected pair under the retained screen. The old failed v1 contact gate is historical, not erased or relabelled.

## SI-31: full wet-network consumer, failed allocation and bounded repair

The first full-network consumer/test attempted a 14,641-point mouth patch. Certified nearest-arc expansion reached 128 candidates and NumPy refused a 42.9 MiB intermediate allocation. The failed receipt reports 276.32 MiB peak job memory despite the configured 256 MiB limit; it is not recorded as an under-limit success. No source input changed, no resource limit increased and no process survived. V2 bounds every per-course nearest-arc call to 512 points and likewise batches the paired oracle. This is a new explicit corrected generation, not an automatic retry or overwritten receipt.

Wet-network v2 composes all 78 courses with spherical course caps, accepts parent-child overlap only, and exposes unexpected/multiway contacts as invalid output. It carries the previously accepted lower incoming bed envelope and reference-water weighting. Full-network verification v2 passes **464 checks over 1,161,724 queries**, using 77 adaptive 121-square mouth patches and <=100 m whole-branch centreline samples. All 77 actual pairs occur; no sampled point has more than two wet courses. Paired behavior matches, exclusive water and the mouths remain correct, and every tested centreline stays open. Passing sampled tests and the earlier arc screen are not a continuum proof of every unsampled bank point.

The same five primary reference-water reversals remain: saral.0, .4, .5, .6 and .9. The larger <=100 m sampling has a maximum step increase of 0.031263 m at .9; this is not a change in model geometry or a new hydraulic solution. Earlier 30 m diagnostics retain their own spacing and maximum.

## SI-32: actual whole-system reader preserves lakes, islands and mouth aprons

Combined reader v7 adds the full tributary wet network to v6, preserving base lake/northern/Falls water and island land priority. Tributary IDs start at 1001 in the existing uint16 owner field, avoiding lake IDs 1-5, main ID 6 and island IDs 101-110. Main-only samples retain the accepted lake-mouth aprons. New wet samples remove conflicting dry-bank targets explicitly.

All **171 combined-reader checks** pass: all **1,296,128 native named-lake cells**, all **164,934 fine break-island land cells** across ten islands, all tributary centre vertices, stable IDs and sampled main-only/apron fields. This is an actual integrated wet reader, not yet integrated branch dry banks or the full production terrain pipeline.

## SI-33: rank-specific bank consumer and sampled source-contact survey

The former paired wet-only branch class inherits the main 18 m terrace implementation. That was harmless to its wet calculations, but unsuitable for dry-bank use. The new dry-bank consumer uses the accepted **12 / 8 / 4 m** terrace heights by tributary rank, retaining wet fields, varying rim heights and wall angles. No previously adopted terrain was altered by this correction.

The survey tests eight bank rays per <=250 m station. All 231 checks pass: 110,536 queries; 108,661 finite dry samples; 1,667 wet-priority exclusions; 1,227 competing-nearest-arc samples; no missing source ownership. Counts include 79,692 source-plain, 10,627 mapped generated-feature and 33,511 protected samples. These are samples, not unique cells, land areas or complete clearance proofs. Feature contacts occur on 11 tributaries in families .2, .4 and .6; source targets may not flatten their inherited upland relief. The selected moved leaf has 959 dry samples, all source plain and none protected or mapped as a generated feature. Source datum comparisons do not establish final relief or mean fitting.

## SI-34: joined-bank study and newly exposed local land-shape choice

A candidate joins dry-bank sections with inverse squared shore-distance weights and outer source transitions of 4 / 2 / 1 km for tributary ranks, plus the existing 15 km main source-join scale. It is a proposed local source-control fit, not installed production terrain. Three representative plain-source patches (main junction .9, smaller junction .0.0 and the moved head) pass twelve checks for finite surfaces, exact accepted wet fields, source coverage and dry-shore limits. They contain no mapped generated-feature dry samples; this does not resolve the eleven upland-contact branches.

Visual review of the first internal bank plate exposed a narrow raised ridge around the moved head: the original head rims are 40.221523 / 46.959239 m above water, although local regional source support is only about 1.98 m above the 720.049302 m head reference water. Keeping those rims with the nominal 1 km outer join creates that new raised landform. It requires a land-shape decision, independent of the already accepted B course. The internal renderer also used a local planar approximation for its gully locator; it is retained as diagnostic, not a final review artifact. The final options plate uses saved exact spherical azimuthal-equidistant path coordinates.

## SI-35: concrete head-land options; no selection inferred

Two candidate treatments keep the accepted moved course, water level, width and bed exact, retaining every other branch bank input:

- **Gentler head banks (recommended):** retain the 4 m terrace, ease both head rims to 6 m above water (about 726 m elevation), and blend back to the original rims over the first 8 km. The 1 km outer join remains. Along the displayed mainward transect, the intervening highest land is 726.044466 m.
- **Broader raised shoulder:** retain the original roughly 40-47 m rims, but widen the outer land join to 4 km at the head, returning to 1 km over 8 km. The displayed mainward transect reaches 760.167482 m. This intentionally creates the larger raised shoulder.

The options study passes six checks; independent verification passes twelve further locality/shoreline checks: exact wet/course controls, all other branches unchanged, original bank controls after 8 km, the 4 m terrace retained and shore-limit differences below 1 mm. The 6 m minimum and the broad 4 km support are new proposal parameters, not author rulings. The cross-section high points are local section measurements, not a verified global hydraulic divide.

SARAL_HEAD_LAND_REVIEW_v1.png is the final visually inspected decision plate: two equal north-up 12 km maps, common height coloring, 2 km bars, 10 m elevation bands, true registered path overlays, common cross-section axes and a whole-main-course locator. Narrow gully strokes are enlarged for visibility; fine terrain texture is absent. Neither land alternative nor the general bank-union proposal is approved or applied. The earlier head relocation and primary junction beds remain accepted.

## SI-36: retained execution evidence, current boundary and resume

All eleven completed bounded attempts are retained: ten pass and the first full-network allocation attempt fails. Every receipt ends with zero active owned processes and no changed bound source/config inputs. The serial one-CPU / 256 MiB / 120 s / 8 MiB output / one-attempt policy is unchanged. Among successful jobs, maximum reported memory is 211.72 MiB and longest execution 52.93 s. A default shell launch failed before execution because the sandbox helper could not refresh; scoped approved execution was then used. This was not an automatic approval rejection. No install, remote publication, source-array mutation or evidence deletion occurred.

Contract v45 records B as selected/applied, the current passing geometry gate and full wet integration, and makes the local head-land treatment the sole pending visual question. On selection, bind only the selected dry-bank overrides; continue full-bank union, upland/protection fitting and whole-area datum/mean reconciliation. The broader dry-bank candidate still requires terrain integration/review and is not silently approved by a head-only answer. Complete production stages, identity migration, resampling/preservation/recovery, estuary beds/tailwater, catchments/forcing and separate lake/system hydrologic ledgers remain. Pause now under the author's standing instruction for substantive questions and decision plates.


## SI-37: broader shoulder selected and applied exactly

The author: **"use the broader shoulder"**. Head-land approval v1 binds the exact prior options control, review and plate. The choice is **wide**, not the earlier recommended gentle treatment. Adoption v1 adds only the saved b62_outer_join_km array to SARAL_TRIBUTARIES_v3. Every original array and branch metadata row remains exact, including the earlier 3 km head relocation, wet geometry, bed/width/water values, 40.221523 / 46.959239 m head rims, 4 m terrace, other 76 branches and existing mouths. All 83 adoption checks pass. Current combined manifest v8 points to these controls using unchanged wet reader v7; the bank candidate v2 actually consumes the new per-vertex join field. Historical wet-network/preservation receipts are retained for unchanged wet data and code, not represented as new runs.

The nominal shoulder taper uses the reviewed smoothstep at existing control vertices. A newly measured representation detail: linear interpolation finishes returning to 1 km at the first baseline vertex, chainage **8.656960076675343 km**, rather than enforcing a new vertex at exactly 8 km. This is already present in the approved plate, not a new course change. The exact reviewed array is retained. The earlier landward geometry taper remains defined on the original course; the shoulder taper uses current branch chainage. Do not conflate them or claim exact continuous cutoff at 8 km.

## SI-38: exact review replay and expanded shoulder ownership

The independent adopted-shoulder check replays all 90,601 points of the reviewed map using SARAL_TRIBUTARIES_v3 directly, with no runtime override. Land/bed, wet mask, water, depth and regional source values are all exact; maximum solid-height difference is zero. Its conservative native envelope is y 2118-2132 and x 3072-3087 inclusive (240 centres). Twenty dry native centres lie in the expanded shoulder footprint; all are source plain, with no generated-feature or source-protection contact. The much denser whole displayed dry grid also has zero feature/protection contacts. Ten checks pass. These are exact preview replay and sampled/native source ownership evidence, not a global hydraulic divide or finished terrain proof.

## SI-39: complete native tributary outer-bank footprint and source reconciliation

Outer-bank survey v1 scans every native centre in conservative course envelopes for all 77 tributaries, including their proposed 4/2/1 km outer joins and the selected head exception. Across envelopes it scans 66,501 centres with repeats; the union has 6,568 distinct dry support centres, 603 bank-core centres and 200 excluded network-water centres. There are 383 overlapping dry-support centres; the maximum is three dry-bank contributors. All 78 coverage/water-priority checks pass. These are native-centre counts, not subcell area or continuous swept-footprint certification; the main river's changed banks have their separate prior survey.

The tributary footprint contains 4,927 source-plain centres, 637 mapped generated-feature centres and 1,004 historical class-3 channel centres. Feature contacts remain the same eleven branches: saral.2, .2.0, .2.0.1; .4, .4.0, .4.0.0, .4.0.1; .6, .6.0, .6.0.0, .6.0.1. Source protection covers 1,903 centres. The follow-up source-reconciliation audit passes three checks: every historical channel centre is inside code 6 of the obsolete Saral guide, zero lie outside; protected categories are exactly 1,004 old-guide cells plus 899 plains, with zero protected mapped-feature cells. Lack of a protection flag does not authorize removing mapped upland relief. None of the surveyed tributary footprint overlaps any genuine held lake-plain control for Carrand, Wuran, Osul or Saral. Whole-area means and the separate main footprint still require their own preservation.

These findings identify source actions without applying them: explicitly retire only traced obsolete-guide ownership; retain separate treatment of protected plains and mapped uplands; preserve relief while fitting local canyon joins. No original partition, protection or elevation array is mutated.

## SI-40: concrete general-bank review with the accepted head held fixed

Study v2 regenerates three representative source-plain patches using the adopted shoulder: main junction saral.9 (16 km square), smaller junction saral.0.0 (4 km square) and the accepted head (12 km square). Twelve local checks pass for finite surfaces, exact accepted wet fields, source coverage and dry-shore limits. The first two patches present the proposed general junction-bank union; the third is accepted context. General branch outer transitions remain 4 / 2 / 1 km by rank, with the existing 15 km main transition. Those general transitions are not silently approved by the head-only answer.

SARAL_BANK_JOIN_REVIEW_v2.png is visually checked: 3200 by 2600 pixels, north-up maps, individual labeled height ranges, physical bars, red section lines, actual cross sections and a whole-main/tributary locator. This successor fixes the internal v1 plate's approximate head-line locator by using exact saved spherical projection coordinates, and adds whole-system location context. The enlarged narrow-stream strokes are identified as locators. The maps show local source-datum fitting, not generated upland detail or final texture. Review scope is junction-bank form and transition scales in source plains. The eleven upland contacts still need explicit local relief-preserving fitting.

## SI-41: preservation and next execution boundary

All six bounded jobs in this continuation pass; all finish with zero active owned processes, unchanged bound source/config inputs and unchanged one-CPU / 256 MiB / 120 s / 8 MiB / one-attempt limits. Earlier failed and superseded generations remain intact. No numerical job failed in this continuation. Read-only path lookup misses were corrected before work on the referenced producers; they did not execute model code. No installs, remote publication, evidence deletion or original terrain mutations occurred. Successful jobs peak at 149.086 MiB reported memory and 15.488 seconds. A delivery-bookkeeping assertion initially failed because a helper decoded UTF-8 snapshot paths with the Windows default locale, producing a nonexistent mojibake path. The bounded jobs and original snapshots were correct. The helper was corrected to explicit UTF-8; inherited text copied into the uncommitted successor contract was restored from the correctly decoded v45 source before validation and commit. This did not rerun numerical jobs or rewrite their receipts.

Contract v46 resolves the head-land decision and stages only the general bank-join plate. On acceptance, connect the dry-bank source treatment to the combined source/terrain consumer, locally fit the eleven upland-contact branches and surrounding joins, handle traced old-guide ownership and protected plains, and prove full native/subcell bank continuity. Then continue fresh complete source fields and actual production stages, identity migration, resampling/preservation/recovery, estuary/tailwater and current catchments/forcing with separate lake/system hydrologic ledgers. Five 80-square source cores and the green geometry receipts do not complete that work. Pause for the displayed general-bank decision under the author's standing instruction; the broader shoulder and moved course remain settled.


## SI-42: general bank approval and explicit source ownership

The author: **"Accepted"**. Bank-join approval v1 binds SARAL_BANK_JOIN_REVIEW_v2 and its exact study. General junction-bank shapes and outer transitions of 4 / 2 / 1 km by tributary rank are now approved, retaining the 15 km main transition and the earlier selected broader head. The promotion to saral_bank_join_reader_v1 preserves the accepted numerical surface and adds source influence/core metadata. This approval does not cover a new cut through mapped mountain-margin relief.

Compact source ownership v1 distinguishes genuine plains, mapped generated relief and historical class-3 cells explicitly traced to locator code 6 of the retired Saral guide. Independent protection and held-mean bits remain present. Six construction/identity checks pass. Combined reader v8 (manifest v9) applies dry-bank source constraints after lake/northern/Falls/island/wet priority, removes conflicting obsolete land minima, and reports feature, mean and unknown-ownership gates. Mapped-feature targets and unresolved held-mean targets are deliberately NaN in the analytic reader. No original class, protection or elevation raster is edited.

## SI-43: preservation, full native footprint and exact bank replay

The integrated bank reader passes all 171 preservation checks: every 1,296,128 native named-lake cell, every 164,934 fine land cell across ten break islands, all 77 tributary centre paths and stable IDs, and sampled main-only/mouth-apron fields. The native bank extractor scans 364,128 course-envelope centres with repeats; 32,957 unique possible centres resolve to 32,448 dry bank controls and 509 water/island-priority exclusions. No support falls outside the source extent. Eight extraction checks pass.

The complete main-plus-tributary footprint contains 26,154 plains, 637 mapped-feature cells and 5,657 traced old-guide cells. Protection covers 11,479 centres, and 557 centres belong to held lake-plain controls. The maximum is four bank contributors. These totals include the main river and must not be confused with the previous tributary-only totals or its zero mean-control overlap. They are native-centre counts, not area or subcell topology proofs.

A separate verifier replays every point of the three approved source-plain bank maps: 40,401 main-junction, 40,401 smaller-junction and 58,081 moved-head points (138,883 total). Solid, land, regional, wet, water, depth and contributor fields are bit-exact. Raising the independent source datum by 10 m at 2,876 dry probes confirms the new bank-influence coefficient, with maximum error 4.97e-13 m. The same verifier proves every old numerical field and measurement unchanged between feature studies v1 and v2; only 234 registered course-overlay arrays were added. All 29 checks pass.

## SI-44: held plain means reconciled; failed strict predicate retained

The accepted main banks intersect 412 Carrand and 145 Saral held genuine-plain controls. Diagnostics hold those exact bank targets and rescale each lake's remaining genuine plain rise about its existing local shore-margin baseline. Carrand's free factor is 0.9980076419667756 and maximum adjustment 0.14918233823641458 m; Saral's factor is 0.9893109971219389 and maximum adjustment 0.7586264079366174 m. Wuran and Osul remain bit-exact. The four means remain 679.5996153878111, 640.9407663302295, 585.0 and 1079.1856313242267 m. All 28 sampled true dry-shore constraints pass, with at least 10.24288332144215 m remaining margin. These probes are not a whole-shore proof.

Plain-fit v1 failed an inappropriate strict predicate requiring every free control to exceed its local baseline. All four lakes failed, including unchanged Wuran/Osul, because inherited numerical values already include small negative baseline rises: minima about -3.12e-5, -3.37e-5, -5.59e-5 and -6.08e-5 m. The source data and failed receipt are preserved. V2 instead checks that minimum baseline rise does not worsen (1e-6 m tolerance), every free control remains above its own water, fixed banks match exactly, four means match to 1e-8 m, and non-genuine feature/wet controls remain unchanged. All 17 checks pass. V2 also replaces stale min/max metadata and labels the old single rise_scale as prior_rise_scale, because the new control field no longer has one global scale.

Some Saral-owned river-side bank controls are below Saral's lake surface because the downstream river descends. They are not true lake-shore points; requiring every owned apron control to exceed the lake would erase that accepted descent. Native bank pack v2 resolves all 557 held-mean flags by binding the new calibration and passes 11 checks. Its 637 mapped-feature gates remain unresolved. The analytic reader still exposes mean flags; this separate native pack resolves them at native controls only. The older coarse-support and fresh-carry products remain historical inputs; consumers must migrate explicitly to the bank-aware calibration and keep approved bank targets fixed during full source assembly. Whole-stage and continuous/subcell means remain to be proven.

## SI-45: substantive mountain-margin proposal and its limits

All eleven mapped-feature branches remain in families saral.2, .4 and .6. These class-11 cells are mountain-circle margins/foothills/hinterland under R91, not unprotected plains. The existing bounded gap-field adapter excludes ordinary class 11; it cannot supply their final production source. That adapter limitation is a required next task, not evidence that these uplands have already been rebuilt.

The local fitting proposal uses accepted bank shape plus (1 - bank influence) times source relief, and exactly retains the source beyond bank support. At the native contacts, the carried input-reference relief implies cut/fill from -575.436309 to +2.435510 m. It comes from partition_20260924_v17d_lp/lp_elev_feathered.npy (sha256 3d55d4631f68a0e23b978ec4d480bcf9932f5513f23bac02e96d30570070b9c3), with the existing regional datum carry. This is the original input reference, not F80 or fresh generated/evolved terrain. Bilinear mapped ownership is used to avoid simply treating neighbouring plains as mountain relief in the preview.

Three 40 km square maps, centred on the largest native cut in each nearest-family assignment, show proposed local fitting at 250 m spacing. Assigned native feature contacts are 206 / 175 / 256. The displayed dry-source cuts reach 432.279316 / 195.903746 / 676.229888 m; the larger 676 m figure is a finer-query preview result, not a contradiction of the 575 m native-centre maximum. Twelve checks establish finite dry surfaces, exact source outside support, exact core bank form where influence reaches one and exact wet beds. Those checks do not prove final longitudinal drainage, global slopes, complete source seams or production morphology. Mapped relief is still not adopted or overwritten.

## SI-46: reviewed plate and presentation correction

SARAL_FEATURE_FIT_REVIEW_v1 is retained. Its 250 m water sampling made tributaries narrower than a pixel appear discontinuous. Study v2 adds exact spherical azimuthal-equidistant course overlays, with numerical terrain fields unchanged; renderer v2 draws continuous registered stream locators and explicitly labels their enlarged strokes. The final 3300 by 3240 plate has been visually inspected: six north-up maps, matched source/proposal scales within each column, 50 m contours, 10 km grids/bars, red W-E transects, source/proposal/water cross sections and a whole-network locator. Source-map water is explicitly a course-location overlay, not an already carved channel. Inherited broad/stepped relief remains visible and is not presented as finished terrain detail.

The sole new question is whether to accept these local mountain-margin cuts while retaining surrounding relief outside the accepted bank transitions. General banks, widths/depths, moved head, broader shoulder, named lakes, Falls and islands remain accepted. The pause follows the author's standing instruction to present substantive terrain decisions; the 676 m local cut is the new material land change.

## SI-47: execution evidence, contract correction and resume

Twelve bounded jobs are preserved: eleven pass, and the first plain-mean fit fails the strict baseline check described above. Every receipt ends with zero active owned processes, no changed bound inputs and unchanged one-CPU / 256 MiB / 120 s / 8 MiB-output / one-attempt limits. Maximum reported job memory is 220.586 MiB; longest run is 11.671 seconds. Read-only filename lookup misses were corrected before numerical execution. No automatic approval rejection, installation, remote publication, deletion or original raster mutation occurred.

Contract v47 binds bank approval, combined reader v8/manifest v9, native source pack v2, native mean calibration v2 and the new local-relief plate. It corrects two inherited bookkeeping defects: v46 still pointed supersedes to v44, and one blocker still asked for the already accepted head-bank choice. The successor points to v46 and makes only the mountain-margin proposal pending. Existing lake grade statistics are marked as pre-bank analytic references rather than falsely recomputed gradients.

After this local-relief decision, implement the accepted fitting in actual class-11 source equations, bind the new bank-aware native calibration in full source assembly, prove continuous/subcell bank and surrounding joins, then continue the actual fresh C26/D44/seam/glacial/F/interiors/integrity chain. Five 80-square fresh cores remain insufficient. Water-identity migration, resampling/recovery, separate protected/plain/old-guide ownership, estuary beds/tailwater, catchments/forcing and separate lake/system hydrologic ledgers are unfinished. The five sampled primary-junction reference-water rises remain a hydraulic concern. No terrain-completion or hydraulic-validation claim is made.


## SI-48: mountain-margin cuts accepted, broader grading directed

The author: **"cut as proposed then grade surrounding mountains and hills so they are part of the river valley system from the mountains"**. Feature-fit approval v1 binds the exact preceding SARAL_FEATURE_FIT_REVIEW_v2 plate and study. The local source-reference cuts are accepted. The additional instruction authorizes grading surrounding mountain/hill land into the tributary valleys; the cut-only proposal's outside-bank preservation is therefore not a ban on this broader treatment. Wet courses and inner canyon bank geometry remain fixed. Specific surrounding-grading strengths/distances are implementation proposals, not numerical author rulings.

The first native adoption failed because its feature Boolean mask aliased the array being cleared. Targets were written, but clearing that view also cleared the selection used for unaffected-field checks and feature-count/applied metadata. Its failed receipt and unusable SARAL_NATIVE_BANK_SOURCE_v3 are retained. Adoption v2 copies the mask before mutation and writes **source pack v4**: 637 accepted feature targets applied, all other fields/targets and 557 previously resolved mean intersections exact; all 19 checks pass. Only the successful v4 control is current.

## SI-49: promoted source reader and complete inherited-water preservation

Mapped-relief reader v1 reproduces the reviewed original-reference carry and bilinear feature ownership. Combined reader v9 consumes the approval and exposes the accepted local cut targets on dry mapped relief. It does not paint a final terrain raster. Analytic held-mean flags still require the native calibration during complete continuous source assembly. Manifest v10 was used for all 171 preservation checks: every 1,296,128 named-lake native cell, 164,934 fine island land cells across ten islands, all tributary centre paths/IDs and sampled main/apron wet fields are preserved. Manifest v11 corrects the successful native-pack metadata pointer to v4 and adds its exact identity; the actual reader and numerical/wet inputs are unchanged. Later native verification uses v11 directly.

The accepted three feature-cut maps are also replayed through the promoted relief interface in the later expanded study (all 77,763 original map queries), agreeing to 1e-8 m; water fields are exact. This is a source-cut implementation and explicit integration proof, not completed ordinary class-11 Stage C equations or a finished terrain stage.

## SI-50: complete grading context and map-centre correction

A domain survey assigns the full 637 native feature contacts to the same three closest tributary groups: 206 / 175 / 256. The first survey encountered the exact projection centre and evaluated angle / sin(angle) as 0 / 0, yielding NaN and an exception before a control could be delivered. V2 uses the analytic limiting value of one. Both attempts are preserved; the failed one supplies no usable domain control.

The measured separate contexts would be 160, 140 and 130 km squares and overlap substantially. The actual grading therefore uses **one shared 275 x 165 km azimuthal-equidistant field**, 551 by 331 points at 500 m, covering every native mapped bank contact plus 25 km additional context. It has 135,894 sampled mapped-feature points, including 633 source-protected feature points. Four source/context checks pass. This field is a physical design context, not a delineated whole-system hydrologic catchment. Shared sampling prevents independently processed patches from creating joins in the overlapping areas.

## SI-51: surrounding hillsides and dry valleys, with restrained transitions

The first grading recipe builds one low-spill routing forest rooted in accepted wet/inner-bank cells and the outer context boundary. Only branches of that forest reaching accepted banks can be graded. Approximate contributing plan area varies the lowering between broader shoulders and smaller dry ravines. A 20 km maximum parent-path reach, 3 km divide taper, 5 km context-edge taper and 1.5 km protected-boundary taper retain outer terrain and protected areas. The source-field correction is multiplied by the remaining bank-source influence, with wet cells and inner banks held exactly. These are design parameters, not rainfall, erosion time, discharge or validated watershed areas.

The initial result passes its ten construction checks but is retained as an internal precursor: it allows 290.734807 m additional lowering (mean 60.682799 m) and neighbour differences in the *added lowering field* as high as 440.775212 m/km where grading stops. This is a new artificial transition concern. V2 limits that extra field to 60 m/km along the eight grid-neighbour directions, alternating with the strict downhill constraint until convergence. This limit is not a cap on existing mountain or accepted canyon-wall slopes, nor a proof of the maximum derivative in every continuous direction. V3 adds an explicit accepted plain-bank reference floor, preventing extra grading from lowering source hills beneath the underlying valley-bank datum. Both refinements have separate retained controls and receipts.

The final **grade v3** changes 11,914 regional points; extra lowering averages **42.367363 m** and reaches **161.946709 m**. It converges in three limiter passes, with last change 2.27e-13 m. Every changed point has a strictly descending parent chain to a fixed bank, with minimum edge drop **0.25 m/km**. All final graded paths stay within 20 km; the first-pass maximum of about 19.97 km is a retained upper bound after later lowering is reduced. Wet geometry, inner bank heights, all 633 protected feature points, held means, nonfeatures and outer grid edges are exact. Fourteen construction checks pass.

The initial requested grading was refused at 1,299 points where its proposed parent path could not remain downhill; those requests remain unapplied. The inherited cut-source field has depressions requiring up to 50.589552 m spill fill in the routing diagnostic. No such diagnostic fill is applied, and those depressions are not called resolved hydrology. The final limiter's zero *new* blocked requests does not erase the first-stage refusals. Full fine terrain/drainage must still be generated and checked.

## SI-52: independent full-field proof and native source-precision discrepancy

Independent verification reconstructs downstream connectivity from saved final heights sorted upward, rather than trusting the grading producer's valid-path flags. All 11,914 changed points lead downhill through adjacent parents to fixed banks. It independently checks the 60 m/km added-field neighbour bound, exact protected/wet/mean/inner-bank/outer-edge values, no raising, no new plain-reference-floor violation and all 637 native cut targets against the accepted diagnostic controls.

Verification v1 passes those terrain checks but fails a 1e-8 m native-reader equality gate by **3.0517578125e-05 m (0.031 mm)**. The accepted visual study computes max(new32 - old32, 0) before promoting the result, while the native diagnostic promotes the new datum before subtraction. Verification v2 predicts the difference algebraically for all feature controls; unexplained residual is **2.52e-13 m**, below the 1e-8 m comparison threshold. The maximum error is inside the recorded source float32 spacing of **0.0001220703125 m**. All bank shapes/influences remain bit-exact, and all nineteen final independent checks pass. The first failed receipt is preserved. No terrain field is altered to conceal the representation difference, and no bit-exact claim is made between those two carry paths. This follows the precision policy's distinction between accounting/implementation errors and negligible declared representation effects.

## SI-53: continuous display interface and expanded review plate

The surrounding-grade reader reconstructs a continuous correction from the common 500 m lattice, normalized by mapped-feature weight and gated again by actual analytic bank influence. It preserves water and inner banks exactly and caps extra lowering at the plain-bank reference floor. Source protection, held means and zero mapped-feature weight remain excluded. This is a display/source candidate interface, not a certified fine routing surface or an installed final DEM.

Study v1 replays the accepted cut-only maps, then evaluates three expanded **80 km square** views at 333 m spacing and W-E sections. All fifteen checks pass. Additional lowering in those displayed views reaches **133.446662 / 57.030235 / 156.042829 m** for groups .2 / .4 / .6. These are view-specific samples of one common field; they are not separate grading patches. The complete-field maximum remains 161.946709 m.

SARAL_VALLEY_GRADE_REVIEW_v1 has been visually inspected: 3300 by 3240 pixels, accepted cuts above and broader grading below, matching map/color scales per column, 50 m contours, 20 km grids/bars, north arrows, true course locators, actual W-E cross-sections and a whole-river locator. The narrow course strokes are explicitly enlarged. Inherited stepped reference relief is visible and not presented as final mountain texture. The plate reviews the newly requested surrounding landform only; accepted canyon cuts, inner banks and river/lake/Falls/island geometry are not reopened.

## SI-54: retained execution evidence and next boundary

Thirteen bounded attempts are retained: ten pass; native adoption v1, domain survey v1 and independent verification v1 fail for the documented causes above. Every attempt ends with zero active owned processes and no changed bound inputs. Limits remain one CPU, 256 MiB, 120 s, 8 MiB output and one attempt. Maximum reported job memory is **222.25 MiB**; longest run **19.630 seconds**. Corrective versions and refinements use fresh paths; none overwrite failed evidence. Read-only filename lookup misses did not execute model code. No installation, automatic approval rejection, remote publication, deletion or original source-raster mutation occurred.

Contract v48 records accepted cuts, native source pack v4, reader v9/manifest v11 and the proposed surrounding grade v3. Pause for the new surrounding-valley plate under the standing visual-review instruction. After that decision, bind the accepted broader grade and prove fine/continuous topology and seams while implementing the actual ordinary class-11 source equations with complete range/family context. Existing source-gap windows explicitly exclude ordinary class 11. Current hills and mountains still come from the inherited reference; no fresh full C26/D44 terrain has been claimed.

Native bank-aware plain calibration, distinct old-guide/protected/mapped ownership, the complete source/evolution/seam/glacial/F/interiors/integrity chain, lake-identity migration, real resampling/recovery, estuary/tailwater, current catchments/forcing and separate lake/system hydrologic ledgers remain unfinished. The prior five 80-square fresh cores and the coarse grading-parent proof do not complete the terrain system or certify its hydraulics.


## SI-55: surrounding valley grading approved and integrated

The author's new reply, **"approved"**, accepts SARAL_VALLEY_GRADE_REVIEW_v1, the broader mountain/hill grading around the already accepted cuts. Approval v1 binds that exact plate, grade v3 and independent verification v2. The immutable candidate retains its historical proposed status; contract v49 records the later approval. No final terrain or hydrology approval is inferred, and no visual decision remains pending.

Reader v11 / manifest v14 exposes separate broader valley target/lowering/applied fields, retains analytic water and inner-bank priority, and updates affected mapped bank targets. Native valley source v2 contains 1,062 controls (mean extra lowering 40.752125 m, maximum 151.460254 m). Bank source v6 retains all 32,448 controls and applies this extra lowering to 540 of the existing mapped-bank controls. The 557 held lake-plain intersections and protection metadata are unchanged. These native statistics differ from the 500 m review grid because they sample different positions.

## SI-56: boundary-rounding failure and correction

Adoption v1 / reader v10 failed the requirement that only mapped native bank controls be graded. A spherical-to-native round trip produced fractional mapped-feature traces on four exact native plain centres, three within existing bank controls. The largest false lowering was 2.804393128913128e-11 m. Discrete source ownership is authoritative at exact native centres; reader v11 excludes nonfeature centres before calling the grading sampler. Genuine subcell feature mixtures remain available. The failed native valley v1 / bank v5 are preserved and not active. Corrected adoption v2 / valley v2 / bank v6 passes 19 checks. Native targets subtract the accepted extra lowering from the prior native cut, retaining the earlier documented float precision convention.

The independent integration verifier checks 174,243 positions from the actual accepted 80 km maps. Maximum height replay difference is 2.999286152771674e-9 m; all 17 checks pass, including fixed water/inner banks, all native controls, protection and means. The independent system test passes 171 checks covering every native named-lake cell, all fine island land cells, all 77 tributary centre paths and sampled main/lake-apron water. This establishes source integration and preservation, not full continuous routing or completed terrain stages.

## SI-57: actual ordinary mountain-margin source equations

The prior five-window source adapter excluded ordinary class 11. New guarded context [2086,2295,2514,2864] contains 16,008 ordinary margin cells, 21,627 range cells, 31,093 plains and 4,422 class-3 cells. Complete global hole classification is replayed; there are no enclosed gaps here. All ordinary-margin nearest ranges are certified against possible omitted support. Their donor is LP range 1 (458,219 cells globally, family 11, front bearing 296 degrees); complete global centroids, the frozen terrain district loader, original 25 km / 120 km family warp and full-native noise normalization are used.

The fresh source job evaluates the actual C26 ordinary-margin arithmetic extracted from the bound source, with certified noise supplied separately. All 16,008 are foothills under the inherited recipe. Seven fields (uplift shape, erodibility, initiation area, diffusion, family, start and ceiling) match a separately expressed verifier exactly. All 1,062 accepted native grade controls lie on these reconstructed class-11 margins. This resolves the missing ordinary-margin equations, not the whole Stage C field: the final 12 km Gaussian pass has a 23-native-cell radius, and 1,045 grade controls need neighbouring range/plain source fields. Only 17 have an entirely ordinary-margin neighbourhood. Missing neighbours must not be replaced with zero, crop reflection or inherited evolved terrain.

## SI-58: execution, serial guard and next work

The caller attempted to start noise v1 while the explicit integration verifier still owned the serial lock. The existing guard refused before a numerical worker started (WinError 32). Its start snapshots and a prelaunch refusal record are retained. The verifier then completed; explicit noise v2 ran successfully in a new work directory. This is an orchestration error caught by the guard, not a concurrent numerical run or an approval denial. Read-only filename lookup misses were corrected; no original data, accepted image or inherited producer was modified.

Continue the actual neighbouring source fields/final blend and current source carry, then the complete terrain stages and routing. Current native controls and the bank-aware mean calibration must survive those stages. All accepted forms remain fixed; production terrain, fine continuity, estuary beds/tailwater, forcing/catchments and separate hydrologic ledgers remain unfinished. Contract v49 and the delivery receipt record the checkpoint; no new visual approval is required for routine integration.


## SI-59: neighbouring source support and final blend completed

The 1,045 missing blend neighbourhoods recorded in SI-57 are resolved for a registered 81 × 222 core [2150,2231,2578,2800]. Complete global component metadata and guarded source context establish that regional, fjord, island, lone-cluster, canyon and pass modifiers are inactive in this support. LP-R01's complete 458,219-cell range is evaluated with the actual C26 equations, complete component base and normalization, original anisotropic noise, protection and ceiling rules. All 21,627 adjoining range cells are populated. No crop-normalized noise or inherited evolved terrain is substituted.

The actual final 12 km Gaussian blend uses the complete 64-cell guard and matches a separate 48-cell context exactly on the delivered core. Funnel and stamp-base donors are excluded by finite-support proofs. The 17,982-cell core contains 665 range, 11,931 ordinary-margin and 5,386 plain cells. This completes Stage C source equations for this core before current design carry, not the entire sheet or production terrain.

## SI-60: current banks, valleys and water carried into fresh source

Designed source core v2 applies the current manifest, native valley v2, native bank v6 and bank-aware plain calibration. Relative erosion fields and inherited protection/outlet metadata remain unchanged; absolute source start, ceiling and applicable elevation targets move together. Wet cells use current surfaces and retain distinct feature identities and separate beds. Fixed inner banks start at their exact accepted native targets. The control includes explicit native origin and current design masks for downstream consumers.

Independent verification passes 20 checks: all 2,711 native bank targets, all 1,062 grade controls (540 overlapping banks), 534 fixed inner-bank cells and 273 current wet cells. Reference-to-ceiling headroom error is 2.27e-13 m. The overlapping grade representation differs by at most 0.00003052 m under the established native float precision convention. There are zero genuine held lake-plain mean controls inside this core; binding their current calibration is not proof of full-system mean migration.

## SI-61: carry-radius correction and remaining driver work

Configuration review found that initial source-design v1 used an unrequested 8-cell residual radius instead of the existing 32-native-cell carry policy. Both numerical runs passed their checks; v2 explicitly binds the existing policy. Independent v1/v2 comparison finds zero physical difference in this core. The v1 source and receipt remain as superseded evidence. Six bounded jobs in this checkpoint pass, with no failed worker or parallel numerical execution.

The actual C44 driver still assumes full-sheet fields at origin zero and does not consume the new fixed-bank/current-water masks. Passing the cropped source directly would misregister native partition and geometry. Next work is explicit registered source consumption and holds through actual erosion, inverse resampling and downstream fits, followed by complete coverage/stages and hydrology. No new visual decision is pending; this is authorized implementation work. Original data, accepted images and inherited producers remain untouched.


## SI-62: actual driver holds and native registration

Optional candidate D45 consumes the current inner-bank/water mask before erosion, excludes those cells from evolution, treats current water surfaces as routing base levels and restores their exact native float32 source heights after inverse resampling. The full driver also excludes these cells from subsequent fit domains and restores them before final gates. Source beds and identities remain separate. The direct full-sheet entry refuses a registered cropped source, preventing origin-zero misregistration; the bounded tile adapter passes the certified native origin and full-sheet geometry explicitly.

Twenty-two checks exercise the actual _tile_job and _grow functions. The real 81 × 222 core uses a 1.727 resampling ratio and retains all 807 fixed cells (534 banks, 273 water). Small asymmetric controls exercise native, rows-up, columns-down, columns-up and rows-down branches; each retains the fixed values exactly. All five no-control paths match D44 bit for bit. These are actual erosion/resampling functions, not a surrogate. The complete main-stage fits were not executed.

## SI-63: converged raw growth and its limits

After the measured pilot, the inherited up-to-600-step clock and crest convergence rule complete the current core at step 220. All 807 fixed cells remain exact and no saved dry-shore minimum is violated. There are 11,798 movable cells. This result is raw growth before range-wide fitting and late design carry; the 1,025 movable graded cells change from their source by a median -12.943 m and a maximum +2,121.016 m. Source-only grading is therefore insufficient to retain the approved finished form. The result is evidence, not adopted terrain or a visual proposal. Do not derive a global range scale from the small cropped range fragment. Wider component statistics and accepted late-stage design carry remain required.

## SI-64: exact driver checkpoint recovery

Candidate D46 replaces growth-state handling only when current Saral controls are active. It saves the engine's float64 end-of-step state, original pit baseline, complete rounded crest history and canonical step diagnostics every 25 steps. It retains the inherited convergence rule; mismatched/incomplete checkpoints fail instead of silently restarting. The uninterrupted checkpointed result matches D45 bit for bit at step 220.

A separate bounded worker intentionally exits with code 86 after saving step 75. Its failed supervisor receipt is expected and retained, with no resource violation, native fault or live descendant. A fresh worker loads the hash-bound state and finishes at the same step 220. Fourteen resumed checks pass: delivered native terrain, internal float64 state, original pits, crest history, canonical diagnostics, signature and stopping state all match the reference exactly. This proves current D8 zero-denudation core evolution with actual resampling. It does not prove all later fits, D-infinity floor treatment, full-chain completion or wider source coverage.

## SI-65: next consumers and bookkeeping

Five bounded driver jobs comprise four passing runs and the planned interruption. No inherited producer or original array was overwritten; D45/D46 are opt-in candidates. Read-only lookup misses for guessed glacial/profile filenames were corrected with the file inventory; no numerical retry or approval rejection occurred. The known actual glacial-v10 floor clamp, control-profile domain and final-domain restoration issues remain next, together with protected contacts, source coverage, component-wide fitting, estuary and hydrology. Contract v51 supersedes the earlier claim that only fixed-step kernel recovery had been proven; complete production recovery remains unfinished.


## SI-66: glacial receiving-floor and admitted-domain repairs

The actual v10 control profiler clamps receiving floors below 1 m, profiles surrounding cells only through the original sculpt mask despite admitting extra mouth cells, and restores every cell outside that original mask at finalization. Its later basin fill can also undo receiving cuts. Optional candidate v11 retains explicit receiving-datum submerged floors, passes the admitted domain into the actual U-profile, preserves the receiving-only cut through basin filling, and uses the union domain for final restoration/gates. Unrelated protected cells and lone summits remain excluded. Twelve actual-statement/function tests pass, including bit-exact no-flag floor/profile/finalization paths and a -76 m diagnostic bed. This is an operator repair, not a full glacial stage run or adopted terrain.

## SI-67: full-width versus radius mismatch

R136-1 specifies physical mouth widths of 1–15 km; current profile and geometric overlap controls use full widths. The inherited carver inserts those station values directly as the U-profile radius, doubling the intended span. Candidate v12 adds an explicit full_width convention; the inherited legacy_radius default remains available and unchanged. Five checks pass using the actual interpolation and U-profile: a 10 km full-width control affects only the region inside +/-5 km and keeps both boundary banks unchanged. No source width station or primary geometry was edited. Current receiving packages must explicitly request full_width. Water-surface width versus total valley-wall width still requires final-section verification.

## SI-68: all 148 generated-link protection footprints surveyed

A conservative spherical survey includes the maximum full width, native-cell circumradius and half sample spacing. Every appended link and its complete support are included. Six links contact protected solid ground: LP_branch_o2178_s1, LP_branch_o2286_s1, LP_branch_o2388_s5, LP_branch_o2417, LP_branch_o2422_s2 and LP_branch_o2424_s4. The contact lists contain 69 entries (not asserted unique across overlapping links). A separate current-reader check shows all remain dry, all are class 12, and all carry exactly protection bit 1. The actual source constants and integrity contract identify this as the R12 lake seal ring, not a pass, cliff, Riftlands feature or other hard protection.

The survey is not a waiver: migrate the old seal locally with current receiving-channel geometry and preserve the remainder. The actual final-bed consumer must admit the appropriate below-water interface; the old integrity land-ring floor is not a submerged-channel bed. Twelve further links have conservative lone-stamp contacts; no summit-point conflict has yet been established. Original protected arrays remain untouched. Full 148-link raster junction and locality proof is still pending.

## SI-69: new estuary bed concept and retained failures

The next unresolved physical design is the estuary north of the accepted Falls. Proposal v3 places a smooth curving deeper channel inside the existing open-water corridor, with shallow margins and gradual seaward deepening. Its guide is 324.095 km long, with depths about 35.783–147.617 m; the map uses a 1 km concept grid, true local equal axes, approved Falls-front vectors, accepted island samples and a system locator. Mean sea zero is a reference, not a new solved water surface. Salinity, tides, discharge, final seabed joins and fine coast/bank treatment are not inferred.

The initial v1 guide was rejected before rendering because 278 samples crossed existing land. A separate diagnostic measured actual water bounds; the revised curving v2 guide stays inside the unchanged coastline. Artifact review then found that v2 cast saved depths to float32 after its in-memory preservation gate. Its image and layout were sound, but this did not retain accepted depth bits. V3 saves float64 depths; the image is byte-identical to v2. Both superseded producers, receipts and diagnostic are preserved. This is explicit revision after identified defects, not automatic numerical retry.

## SI-70: independent plate verification and author pause

The independent verifier reopens the saved payload, checks all accepted overview depth/island queries, tests every dense guide sample directly against native source topology, and confirms that proposed cells exclude all accepted fields and dry land. It verifies the depth range, northward order, unchanged v2 layout and byte-identical plate. All eleven checks pass. The small precision loss in the superseded artifact is measured in the verifier receipt; no accepted original data was modified.

Contract v52 queues the exact estuary v3 plate for author review under the standing instruction to pause at decision plates. This does not reopen the accepted Saral valley, Falls or islands, and does not approve any new seabed by implication. Resume by binding the reply, then complete source coverage, component-wide fits, local seal migration, final current-bed consumers, protected/raster joins and later terrain stages; hydrology follows the completed terrain and tailwater/catchment/forcing contracts. Read-only filename lookup misses were corrected through inventory; no approval rejection, install, deletion or remote publication occurred.


## SI-71: explicit preservation instruction and fresh integrity inventory

The author requests preservation of the data and arrays throughout construction. The standing retention profile records original-input immutability, distinct generation directories, failed/superseded evidence, numerical payloads plus registration, source/configuration identity, immutable future checkpoint history and prior-catalogue comparison before delivery. This strengthens an existing retention obligation; it does not authorize disk cleanup or moves.

The read-only streaming audit catalogues all 393 saved array/checkpoint/image assets under world_model/evidence: 267 NPY/NPZ containers, 63 BIN checkpoint blobs and 63 PNG plates, totaling 173,359,653 bytes. All 356 assets with existing hash references match at least one recorded identity. The other 37 receive an inventory hash, which alone does not prove their earlier integrity. Array headers are inspected without materializing arrays; full numerical semantics and ZIP payload CRC are not part of this audit. Two original estuary inputs (the native partition and reference elevation) match their recorded hashes. Older world archives and external libraries were not freshly scanned. This is local retention/integrity evidence, not an independent backup.

D46 currently replaces its latest checkpoint within a run. The separate interrupted step-75 and reference/resumed step-220 work directories remain saved; overwritten intermediate steps cannot be recovered by cataloguing. Before another long growth run, use an immutable checkpoint successor. No current array was edited, moved or deleted. Read-only filename lookup misses were corrected with inventory.

## SI-72: estuary channel design approved

The author replies "approved on channel design". Approval v1 binds the exact estuary review v3 image, control, float64 payload and independent verification. Contract v53 resolves the pending decision and resumes terrain integration. The accepted design is the displayed curved deeper channel, shallow shelves and gradual seaward deepening. It does not establish final joins, fine banks, a new flowing water surface, tides, salinity or hydraulic results. Earlier Falls/island/lake/Saral approvals remain in force. The immutable original proposal still correctly records its status at creation; the separate approval supplies the later decision.


## SI-73: measured estuary interface and missing-support classification

The first join diagnostic finds nineteen adjacent 1 km fixed-Falls/new-estuary sample pairs, with bed changes ranging from -1.424 to +9.395 m. Their fixed water surfaces are 0–0.0212 m. It also finds 98 water samples without supplied bed values. The initial description of those 98 as one terminal gap was too broad: later connected-component inspection separates four groups. Four southern samples adjoin 399.57–399.92 m water; one adjoins 250.16–250.34 m water; a 73-sample eastern strip adjoins 0.00387–0.22540 m terminal water and the approved estuary; a twenty-sample northern shore fragment adjoins the estuary only. The first five require their own upstream treatment, not sea-level bed inference.

## SI-74: retained transition failures and corrections

Transition v1 incorrectly included every unsupplied wet fragment in the terminal join. Its below-sea gate failed, exposing the 250/400 m upstream references. Its arrays, failed receipt and diagnostic plate are retained and were not presented as accepted geography. V2 restricted missing components to fixed surfaces within 0.05 m of sea, which was too strict for the actual 0.2254 m flowing reference. Its statistics then attempted a minimum on an empty selection and stopped with a normal Python error after writing its partial array. That evidence is retained. V3 handles the empty selection and passes the preservation checks, but leaves all 98 unsupplied cells separate; it is superseded as an incomplete joining treatment.

V4 uses a one-metre classification band to distinguish the measured terminal reference from 250/400 m water and admits the estuary-only northern fragment. This is an implementation classifier, not a new hydraulic ruling or tailwater limit. It fills 93 samples and leaves the five upstream ones unsupported. The gap is interpolated with surrounding bed values held, then a five-kilometre cardinal water-path band grades into the fixed Falls beds. Donor paths cannot cross dry land or islands. The 1 km lattice and cardinal metric are coarse design support; no fine physical bank or smooth subcell interface is claimed. No automated retry, native fault, resource escalation, deletion or source-array overwrite occurred. Read-only filename misses were corrected through file inventory.

## SI-75: local transition candidate and independent saved-payload checks

The v4 joining candidate changes 282 approved-estuary samples locally; 24,468 remain exact. Local bed changes range from -12.7058 to +1.2759 m, with median -3.3412 m. All 5,572 sampled accepted Falls beds and their water values remain exact, all sampled island land stays dry, and the wet/coast mask is unchanged. The largest of the original nineteen adjacent join steps falls from 9.3952 to 0.9771 m. Ninety-three formerly unsupplied estuary cells receive a bed; five upstream samples stay unsupported. These are sample counts on the 1 km concept grid, not a precisely integrated area.

Seventeen independent checks reopen the saved float64 payload and verify exact held values, the unchanged exterior channel, original wet/coast mask, excluded island/dry cells, submerged candidate beds, correct support counts, every donor's contiguous water path, bounded changes and no blend overshoot. The final v4 plate was visually inspected. The earlier v3 plate's footer overlap was corrected in the fresh v4 render. A coarser design join is now reviewable; direct fine-reader composition, native coastline queries, exact subcell continuity and tidal hydrology are still required.

## SI-76: preservation recheck and local design pause

Preservation catalogue v2 compares against v1 and confirms that every one of the earlier 393 assets still exists with identical bytes. It now inventories 401 assets: 272 NPY/NPZ containers, 63 checkpoint blobs and 66 plates, totaling 176,691,939 bytes. All 400 assets with an existing hash binding match; the partial v2 transition array receives its first catalogue hash. Both original inputs are unchanged. All superseded/failed attempts remain in their generation directories. This proves local file integrity in the stated scope, not an independent backup or a fresh verification of older world archives.

Contract v54 retains the main channel approval and queues only the new short joining-bed treatment under the author's standing plate-review instruction. After the reply, bind that decision and carry the accepted bed through the actual consumer with fine island/shore priority; then address the five upstream support gaps, local seal migration, remaining source/component fits, full terrain stages, tailwater/catchments/forcing and hydraulic ledgers. Before further long growth, replace D46's rolling checkpoint writer with an independently verified immutable-history successor; the saved historical runs remain untouched.


Delivery bookkeeping correction: transition v1 finished its worker normally (exit 0) but failed numerical QA, so its supervisor correctly reports `passed: false`. The first delivery assertion incorrectly expected exit 1; it stopped before staging or publication. The corrected assertion distinguishes failed QA from v2's normal Python exception (exit 1). No numerical run was repeated for this bookkeeping fix.


## SI-77: local joining-bed approval and integration resume

The author replies "accepted proceed" to the transition v4 plate. Approval v1 binds its exact image, float64 payload, control and independent verification. Contract v55 resolves the pending review. Continue actual registered bed queries with exact fine Falls/island precedence and native coastline; inspect the five remaining upstream edge samples using their own datums. No original array, superseded evidence or prior approval is replaced.


## SI-78: native coastline and approved estuary consumer

The native support producer streams the original partition classification and lake IDs over the registered estuary bounds, applies only the already approved removed-barrier patch, and saves a separate immutable NPZ/control pair. Estuary reader v1 interpolates the accepted joined bed only over supported wet donors, gates queries by the original native wet mask, and snaps spherical round trips within 1e-8 of an authored grid node for exact replay. Combined reader v12 preserves prior lake/river/Falls/island and accepted land-control priority. The estuary receives separate feature ID 7 and a mean-sea-reference flag; zero remains a design datum, not a hydraulic/tidal solution.

The first 2,010-point pilot wrote its query array, then failed strict JSON publication because the five unsupported bed diagnostics were NaN. This was a normal Python ValueError/exit 1, not a resource or native fault. Its partial array and failed receipt remain. Verifier v2 writes JSON null for unsupported values and replaces two literal-true checks with actual feature/reference assertions; all six checks pass (574 estuary samples, 1,436 unchanged). Verifier v3 then queries all 86,411 nodes: 24,843 estuary samples and 61,568 unchanged prior results, with exact authored bed replay and actual native-wet gating. The five upstream points remain separate at this stage.

## SI-79: upstream source diagnosis and same-native-cell coast repair

Exhaustive coverage v1 preserves all 1,296,128 named-lake centres and 164,934 fine island land centres. It also saves source context around the five upstream points. Each is original native water, outside the northern profile's supplied field, and inside the Falls fine grid, but its nearest fine centre samples dry land. The Falls producer samples native coast at fine centres; arbitrary-point rounding can cross the native-cell edge. This is a sampling-support artifact, not a missing sea-level channel or an author geometry decision.

Edge reader v1 searches the 3 x 3 neighbouring fine centres only when an otherwise unclaimed point is original native water and inside the saved fine-grid footprint. It selects the nearest wet donor in the same original native cell, copies that donor's exact water/bed pair, and refuses accepted land-control overlap. Combined reader v13 / manifest v16 retains prior terrain and approved estuary precedence. Four corrected points retain their approximately 400 m upstream water and one retains approximately 250 m; all retain Falls feature ID 5. No source array, front, coastline or accepted bed value changes.

All eight edge checks pass: the other 86,406 design-grid results remain exact; the intended five points are repaired. Of 3,624 fine coastal corner probes, 1,127 exercise the extension, every donor belongs to the same original wet cell, and no dry native cell is flooded. Maximum donor distance is 0.1579987784 km and no native-wet probe remains unsupported. These are stated probe results, not a proof of every possible subcell interface. Coverage v2 repeats the exhaustive named-lake and fine-island checks after the code change; all fourteen checks pass with no estuary or edge claims on those accepted centres.

## SI-80: immutable growth checkpoint implementation and actual recovery

Opt-in driver D47 changes D46's growth-state adapter to v2 while preserving its scientific growth operations. The adapter publishes every bounded float64 state to the existing tested immutable CheckpointStore instead of replacing a latest NPZ. It binds input arrays/parameters, engine and adapter source hashes, chunk policy and relevant runtime versions. Records are contiguous, content-addressed and checked on recovery; changed signatures and legacy rolling state are refused. Historical D45/D46 sources and arrays remain unchanged. The candidate source was AST-checked before any bound execution.

The actual 81 x 222 Saral source core converges at step 220, exactly matching the earlier raw-growth delivery and all 807 fixed cells. Reference v1 retains nine readable, complete states at 25/50/75/100/125/150/175/200/220; every history is an exact prefix of the final numerical history. Interrupt v1 intentionally exits 86 after retaining 25/50/75. Resume v1 copies that journal into a new generation, preserves all three copied commits and blobs byte-for-byte, and produces identical native terrain, float64 state, original pits, history, numerical records, signature and stop state. Ten reference and nineteen resume checks pass. Differences between independent run envelopes can include timing metadata; their compressed-file bytes are not claimed identical. Reference took 10.597 s, intentional interruption 4.384 s, resume 7.148 s. This is actual core growth/resampling evidence, not complete component fitting or full-chain recovery.

## SI-81: preservation, delivery limits and continuation

Catalogue v3 stream-hashes all saved pilot assets and compares every v2 entry: all 401 prior files remain with identical bytes. It inventories 432 assets totaling 181,358,917 bytes: 282 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. All 429 pre-existing bindings match; three formerly unbound diagnostic/partial arrays receive catalogue identities. Both bound original inputs match. Failed and superseded generations are retained. Older world archives and independent backup are not newly verified. Git tracks the code, controls and evidence metadata; it does not back up these ignored binary arrays.

All numerical jobs are single-attempt serial runs under the unchanged one-CPU / 256 MiB / 120 s policy and have zero active processes on return. A normal-sandbox helper setup error prevented two read-only commands from starting; the scoped authorized read path succeeded. No numerical job was retried, no process tree remained active, and no source asset was overwritten, relocated or deleted.

Contract v56 records completed consumer integration, the five-point repair, exhaustive accepted-centre preservation and immutable core checkpoint recovery. No visual question remains. Next use reader v13 / manifest v16 to migrate the six obsolete seal-ring contacts only inside justified receiving corridors, verify the twelve potential lone-stamp contacts and 148 actual raster joins, then complete whole-component fits, late valley carry, dry-shore constraints, fine islands and later terrain stages. Subcell coastal/estuary interfaces, full-chain recovery and physical tailwater/catchment/forcing/ledger work remain open. Do not treat raw core growth as the final approved valley terrain.


## SI-82: actual native footprints for all 148 appended links

Resumed from commit 3c0ce36 after the user's rollout-readiness question. The bounded survey uses the actual registered LP metric and glacial v12 U-profile function, with unchanged width/depth stations and original polylines subdivided to at most 0.125 km. It saves a unit-height response solely as an operator-footprint probe, never as terrain. All 148 child footprints are bounded, connected under eight-neighbour adjacency and overlap their parent profiles. There are 67,946 local grid cells across the retained windows. The broad conservative contact list narrows to 26 unique old-seal cells across six links. Their conditional treatment changes structural route counts from 142 to 148. No other hard-protected solid cell is in the measured appended-link footprint.

Nine links actually cross lone-stamp cells, down from twelve conservative flags; excluding the entire stamps leaves only 139 structural routes. The nine need current summit/topography proof. The survey does not establish final bed gradients, cardinal navigation, full-feature corridor safety or physical hydrology. All original geometry and author controls remain unchanged.

## SI-83: exact source and current-terrain eligibility

An independent producer rereads the original partition, lake labels and protection bytes for all 26 cells. Every cell is class 12, original lake ID zero, and protection byte exactly 1. The current v13 terrain reader confirms no accepted water, island, bank union or valley-grade control at those coordinates. The release union exactly matches the actual footprint and does not include the surrounding seal. An immutable contract binds all indices and an exact six-feature control NPZ/JSON pack with original whole-feature geometry and stations retained. This is a scoped consumer pack, not the completed all-3941-feature production export.

## SI-84: source-to-consumer implementation with native protection retained

Opt-in source candidate C28 attaches a separate receiving-seal field and contract signature. It leaves every original source field, including protection, unchanged. Native erosion and native glaciation still hold those cells. Glacial candidate v14 admits them only to the bound receiving control profile, requires matching source provenance and control bytes, full-width/receiving-bed modes, and unchanged depth/width scale factors. It refuses extra source protection bits, water conflicts, changed control/signature, missing receiving geometry or a current summit conflict. Finalization uses only the receiving-profile result on the selected cells and retains the remaining protected ground exactly.

Verification v3 exercises the source helper and actual glacial admission, profile and finalization statements on six registered windows. Every window supplies the complete six-feature pack, including overlaps. All 26 unique cells pass; source originals and the flag-off numerical result are exact. The height probes are deliberately diagnostic surfaces above the current bound receiving floors. They are not rebuilt Stage D terrain. The whole-source C28 entry is parsed but not executed, and neither candidate is installed or declared full-stage complete.

## SI-85: retained admission failures and verified correction

Verification v1 stops with a normal Python ValueError: the first admission guard requires every released cell to be a trunk centre, excluding legitimate profile flank cells. A new helper v2 and C28/glacial v14 require the actual receiving-only nearest-trunk profile footprint instead. Verification v2 still stops at admission. A separate read-only diagnostic confirms the six individual profiles cover their own selected cells, exposing the second cause: two windows overlap another selected link, while the verifier supplies only one feature but the correctly registered source mask includes both. Verification v3 supplies the full exact control pack and counts the unique union instead of duplicated local occurrences; it passes. No release cell or authored geometry was added during these corrections. Failed receipts, sources and C27/glacial v13 candidates remain preserved. Six bounded runs (survey, binding, two failures, diagnostic and final verification) used the unchanged serial one-CPU / 256 MiB / 120 s policy and ended with zero active processes.

## SI-86: read-only preservation audit native fault

The subsequent Python preservation audit intended to write catalogue v4 exits silently before issuing that file. The shell returns 1. Windows Application Error 1000 and WER 1001 record python.exe / python313.dll 3.13.9150.1013, exception 0xc0000005 at offset 0x0000000000091280, report 48ee3375-39eb-4a08-89b8-2991c92a22e1, at 18:08:49-50 local on 11 October. The process is terminal and no Python process remains. This is an observed access violation, with no established root cause; no hardware attribution, runtime repair or valid v4 audit is claimed. The incident is saved as carrand_preservation_native_fault_v1.json. No numerical run is repeated after the fault.

## SI-87: independent preservation check and remaining work

PowerShell/.NET catalogue v5 independently streams SHA256 and file lengths, checks stability during each read, and compares all 432 prior retained assets: all are unchanged. It inventories 435 assets totaling 181,789,975 bytes: 285 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. All 435 prior/producer bindings match and both original input hashes match. This fallback verifies bytes and lengths; it does not newly inspect array headers or numerical semantics. Earlier header evidence still applies to unchanged files. The native-runtime cause remains unresolved, and independent backup or older world archives have not been newly verified.

Contract v57 records this proof scope and the runtime incident. Next complete a bounded read-only runtime diagnosis before further numerical launches; then source coverage, whole-component fitting and current summit checks, full receiving-network control export, and actual terrain-stage integration. Nine lone-stamp contacts and final real-elevation joins remain open. The 148 structural connections and diagnostic operator tests do not replace that proof. All accepted Carrand, Wuran, Osul and Saral levels, varying inland grades, Falls, islands, channels and estuary decisions remain fixed.

## SI-88: read-only native-fault context and local preservation commit

Commit 74324a6 preserves the verified receiving migration and incident evidence. The normal repository guard uses the pinned Python executable and passed for all 73 staged files; this bookkeeping success is not runtime stability or scientific-kernel evidence. A PowerShell/.NET inspection reads the exact WER archive named in SI-86 and saves selected diagnostic fields plus the source report hash in carrand_runtime_static_diagnosis_v1.json. The current executable matches the last successful bounded worker's recorded bytes and hash. Runtime DLL identities and installed distribution metadata are recorded without importing packages. No numerical generation or failed preservation audit is repeated.

The audit source imports standard-library modules only; the recorded loaded-module list contains no NumPy, SciPy, Numba or LLVM extension. This limits the observed crash context, not its cause. No resolved native stack or Python traceback is available in the inspected report, no dump is read, and the root cause remains unresolved. No binary, package, system or security setting changes. Next use one fresh bounded diagnostic with explicit stage/fault logging and a relevant small numerical kernel before resuming terrain computations. Preserve a failed diagnostic rather than automatically retrying it. Contract v57's unresolved runtime and unfinished full-terrain gates remain in force; no new author decision is required by this read-only inspection.


## SI-89: explicit bounded runtime probe and continued work

The previous goal turn made progress by preserving migration work and recording the static crash context. Runtime probe v1 is one new serial bounded job, not a retry of the failed preservation audit. It logs each import/phase and enables faulthandler. Python, NumPy, SciPy, Numba and llvmlite load; a compiled integer kernel matches its closed-form result; the actual glacial U-profile matches an independent formula on 357 diagnostic cells, with held cells unchanged. All four checks pass, zero active processes remain, and bounded work resumes. This does not identify the access-violation cause, repair the host or prove a long terrain run stable.

## SI-90: full receiving export and retained output-size refusal

Export v1 computes the complete 3,941-feature pack but refuses publication at its explicit size check: NPZ 10,560,646 bytes plus compact JSON 4,484,054 bytes. This exceeds the unchanged per-job 8 MiB output limit. The normal AssertionError/exit-1 receipt and source remain; no partial product is represented as complete and no native fault occurred. Successor v2 splits the same stable feature order into four jobs of 1,000/1,000/1,000/941. No coordinate, station, feature or sampling-density reduction is made. All four parts pass. Their NPZ files total 10,560,712 bytes; control JSON totals 4,485,626 bytes. The small differences are archive/part metadata.

Independent verification reopens every saved part: all 3,941 IDs appear exactly once in source order; 372,892 dense points reproduce the source polylines with zero coordinate error; every original vertex, station fraction, width, depth and receiving reference is retained. The exact six prior features also remain unchanged. The complete manifest binds each part, and seal contract v2 binds that manifest while preserving the same 26-cell vector. Complete export is now proven. Rebuilt terrain and hydrology are not inferred from this source proof.

## SI-91: complete-pack reader and window-context defect

Source inspection finds the inherited control loop rounds and clamps every centre to the processing-window boundary. Supplying the whole network to a small crop could therefore stamp distant features onto its edge. Filtering those points alone is also insufficient: the preceding terrain-dependent depth cap and downstream monotonicity need the full feature's terrain context. This is a newly recorded production-window limitation, not an author geography issue.

The opt-in C29/glacial15/helper3 candidates add an exact, immutable multi-part reader and seal binding. Original candidates remain untouched. The reader validates every part and unique feature key while retaining at most one open archive. The full-pack glacial path refuses an out-of-window rounded centre before legacy clipping. This prevents the false edge cut; it does not claim to implement tiled capping/monotonicity. Whole-feature terrain support must be supplied or explicitly carried before a complete windowed carve can proceed. Legacy pair input remains supported.

## SI-92: actual operators with the complete network

Full-network verification uses all 3,941 controls in the six registered diagnostic windows, exercising the actual candidate admission, U-profile and finalization. All 26 unique seal cells remain eligible, original source/protection fields remain unchanged, other protected cells remain held, and only the exact signed receiving pack may use the mask. Changed control/source signatures, hard bits, water and summit conflicts are refused. The actual candidate context guard accepts all native full-grid feature centres and rejects unsupported cropped context. All 18 checks pass. Heights remain explicitly diagnostic; full C29/glacial15 entry execution and final mountain/river terrain are still open.

The nine lone-contact windows intersect the bounds of only three original complete lone components: 100 (2,978 cells), 103 (5,621) and 108 (1,670). Saved bounds evidence narrows the next source/driver work. Bounding boxes do not prove actual component membership or current summit safety; verify those before clearing the contacts.

## SI-93: preservation and continuation

PowerShell/.NET catalogue v6 confirms all 435 prior assets unchanged and binds the five new arrays to their producer records. It inventories 440 assets totaling 192,362,275 bytes: 290 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. All 440 producer/prior bindings and the two original inputs match. This is local integrity evidence, not independent backup or a new numerical/header audit.

All eight bounded jobs in this continuation use the unchanged serial one-CPU / 256 MiB / 120 s policy: runtime probe, retained export-size refusal, four corrected parts, independent full-pack verification and full-network operator verification. Each returns zero active processes. The runtime cause remains unresolved; there is no new native fault, installation, overwrite or deletion. Contract v58 preserves every author decision and advances the queue to complete source/component terrain and supported window integration, then the remaining terrain/hydraulic/rollout proofs. No new plate decision is needed for this technical milestone.


## SI-94: complete original mountain membership and source domains

The immediately preceding goal turn answered the author's rollout-readiness question but did not change artifacts; it is a no-progress turn for the goal audit, with no blocking condition. This continuation revalidated the retained component work and executed the next source jobs. The earlier read-only filename misses (guessed fjord-lones files) were resolved through the actual file inventory; no data substitution followed.

Component v1 maps all nine actual appended-link contacts to complete original lone mountains 100, 103 and 108: 2,978 / 5,621 / 1,670 cells. There are 26 unique mountain-contact cells, all originally dry and unprotected under the real bitmask. These are a different set from the 26 obsolete-seal cells. Pixel counts, bounding boxes, coordinate sums and original height extrema match the whole-sheet component records. Three raw context packs are retained; this certifies identities, not current elevations or summit clearance.

Source support v1 streams the complete original partition and component identities. Mountains 100 and 108 belong to accepted lone-cluster 52, containing eight lones, so its full bounds are included in the western source domain [1209,1779,3535,4256]. The eastern source domain [1469,1681,4210,4444] contains complete mountain 103. All five previously recorded component families replay exactly; the earlier raw arrays remain exact inside these domains. Complete global extrema are available for neighbouring components even where the preparation boundary clips them. These are source-preparation domains, not proven independently draining driver tiles.

## SI-95: actual modifier ownership and full-native membership replay

Both domains contain active authored fjord terrain: 100,261 and 20,186 eligible cells. Neither intersects a bound rough-region support rectangle. The western domain also has 74 hill cells, 364 pass cells and several original lake-island bodies; their actual source passes still need evaluation. The eastern domain is on the main land body. Do not generalize older Saral absence proofs to these locations.

Membership v1 executes the existing whole-sheet strip algorithm for the new domains. Its current C29 lone-upland branch matches the previously verified source branch exactly; all global cluster records and normalization replay. Target mountains 100/108 map to accepted group 52, whose entire membership is retained. Mountain 103 maps to rejected single-lone candidate 61; it gains no lone-cluster upland. With fjord precedence applied, the remaining lone-upland eligibility is 9,750 cells in the western domain and zero in the eastern. Other accepted groups partly touch the western preparation boundary; no completed driver-group claim is made.

## SI-96: fresh fjord geometry, two preserved refusals and correction

Geometry v1 stops normally before computation: the new AST signature checker assumes FJ_MEAN and FJ_PEAK are separate assignment statements, but the original source uses one tuple assignment. V2 inspects tuple targets correctly and confirms the actual C29 fjord branch and target constants match the verified prior source. It then refuses the larger western domain because the earlier 128-cell water-search guarantee is insufficient under its conservative maximum-distance test. Both exit-1 receipts and immutable source snapshots remain; neither is a native fault or a terrain output.

V3 expands the search to 256 cells and proves each cell's selected nearest-water distance is strictly below its lower bound to every omitted source cell. Minimum proof margins are 94.1933662285 and 141.891355668 native pixels; maximum selected water distances are 166.652332717 and 115.108644332. It retains the original whole-region axis with matching input identities, replays full-native stamp-density normalization, and reproduces every earlier Osul geometry array exactly. All 17 checks pass. The two new packs retain profile coordinates, inland taper, receiving-water distance, normalized stamp density and fjord eligibility.

The initial fjord summit rule cannot raise these three original summit targets because all exceed its 2,500 m upper bound. That is not current summit approval: later stamp-base rise, separate lake datum carry, driver growth and fitting can change their targets and shape. No noise was locally renormalized, source input changed or channel geometry moved.

## SI-97: preservation and continuation

PowerShell/.NET catalogue v7 verifies all 440 prior retained assets unchanged and all nine new arrays against their producer bindings: 449 assets, 299 NPY/NPZ containers, 84 checkpoint blobs and 66 plates, totaling 197,106,822 bytes. All 449 bindings and the same two original inputs match. This is local integrity evidence, not a new numerical/header audit or independent backup.

The six retained bounded receipts covering the uncommitted component work and this continuation are terminal with zero active processes: four passes and two diagnosed normal refusals. The existing serial one-CPU / 256 MiB / 120 s / 8 MiB policy is unchanged. No new native fault, installation, deletion or terrain adoption occurred.

Contract v59 retains every author approval. Next build actual current source fields from these complete identities, globally normalized source texture and prepared fjord/lone geometry; evaluate islands, passes and enclosed gaps where present; apply source blending, base rise and individual lake/valley carry. Then close real driver groups, run growth and whole-component fits, and test current summit/bed clearance. Full-feature glacial context, downstream terrain survival, water accounting, recovery and other-plate proofs remain. No new visual decision is pending.


## SI-98: fresh source continuation and exact native texture sampling

The previous goal turn made progress, preserved in commit b4aeb15: complete component/support/membership/fjord geometry. This turn revalidated that state and continued into actual C29 source fields. A guessed read-only margin-field filename was absent; the file inventory resolved the actual helpers, with no source substitution or failed numerical generation.

The new sampler retains original full-native seeded lattices and verified global moments, holding one octave's coefficients at a time. It uses the prior globally aligned, full-width interpolation strips; no cropped seed or local normalization is introduced. The saved seed, fabric, fjord, fjord-k and lone-cluster windows replay with exactly zero error, as do overlapping samples in the new domains. All five texture fields are preserved in four new NPZ packs. This extends sampling to larger source domains while retaining the existing 256 MiB limit; it does not change the terrain recipe.

## SI-99: actual family fields, enclosed gaps and fjord elevations

Family v1 recomputes both original whole-native warp axes, reproducing global statistics and every earlier saved warp window exactly. Frozen terrain-district loading is enforced. Both domains have complete 400 km ruled-range context, unwarped mountain-family lookups, warped background families, glacial flags and coherence. The two complete family/warp packs are retained.

The full-native hole scan reproduces every prior component, accepted label and count. The western domain has 31 enclosed-gap cells; the eastern has none. All 31 lie in the later fjord assignment mask, and neither source domain has range or class-11 cells. The original margin branch can therefore only write those local holes, all of whose affected fields are overwritten by the actual fjord branch. Its separate hole/lem-extra ownership is retained. This is a checked specialization for these domains, not a general margin bypass.

Fresh source fields execute the actual C29 stamp-uplift, globally seeded low-start, fabric/protection and fjord assignment statements with complete global component reductions. All 13 encountered lone components have original summits above the initial fjord profile's 2,500 m upper bound. The 100,261 / 20,186 fjord cells receive actual source mean and peak targets; original protected heights and process fields remain held. These are pre-carry source levels, not final lake-relative terrain. Both source stages and all input textures remain saved independently.

## SI-100: complete neighbouring lone support and actual upland fields

The lone-context job streams all native lone components again and matches their complete original statistics. The finite 60 km maximum/20 km Gaussian summit envelope agrees under two sufficient halos. Nearest-lone distances for the 9,750 eligible cells are at most 35.8468966579 pixels, below the 145-pixel omitted-source lower bound. Their source lones are 114, 115, 121 and 124; this support would be lost by considering only the three target mountains or cluster 52. The prior Wuran context replays exactly, including its nearest family and coordinates. Context classes/labels and the new sampled fields are retained.

The actual C29 lone assignments apply to those 9,750 western cells and zero eastern cells using the whole-native membership maximum and the original 18 km texture. They preserve all other fields, fjord cells, protected cells and lone summit targets exactly. The new before-island source packs retain all intermediate fields. Original island/pass rules, final family blending, stamp-base rise and current separate lake/valley datum carry remain required before driver use.

## SI-101: independent saved-field verification

A separate worker reopens the retained before-island fields and passes 51 checks. It verifies shapes/registration, exact protection, all protected start heights and process values, finite fields, no water-upland claims, target/ceiling order and exact fjord/lone precedence. Independent whole-component lone-uplift and low-start equations have zero error; every source lone ceiling/target uses its complete original summit. All fields agree exactly across the two saved domains' 9,752-cell overlap. No enclosed gap is left without an upland treatment.

This verifies the actual source prefix over 410,970 and 49,608 stored cells (overlap counted in each). It does not complete source island/pass/base-rise/datum stages, actual driver-group closure, terrain growth or fitting, present-day summit clearance, full glacial carving or physical hydrology. Lower old source-water values are intentionally not treated as the approved current lake surfaces.

## SI-102: preservation and next work

PowerShell/.NET catalogue v8 verifies all 449 prior assets unchanged and binds 13 new arrays: 462 assets, 312 NPY/NPZ containers, 84 checkpoint blobs and 66 plates, totaling 215,829,476 bytes. All 462 producer/prior bindings and the same two original inputs match. Independent backup and new numerical/header inspection are not claimed by this hash audit.

All eight new bounded jobs pass, with zero active processes and the unchanged serial one-CPU / 256 MiB / 120 s / 8 MiB policy. There is no failed numerical attempt, new native fault, installation, deletion or author-design change in this continuation. Contract v60 queues the original island/pass treatments and complete source finishing, followed by current terrain growth/fitting, receiving-network carving and the remaining system/rollout proofs. The goal remains active; no new plate decision is pending.


## SI-103: resumption and complete native island/pass ownership

The preceding goal turn answered the author's hydrology rollout question without changing artifacts: no progress for the goal audit, with no blocking condition. This continuation revalidated contract v60 and commit e947c1b, leaving unrelated untracked files untouched. The complete inventory has 265 land components; every nonmain body matches its original inventory row directly. Spherical-area lower/upper bounds independently prove the same main body. All six encountered lake islands retain complete native identities and water-ring support. Bodies 90/91 are one-cell islets below the legacy recipe threshold; bodies 92/100/106/109 remain in the contract and are excluded from the plain-share draw because they are lake islands. The original keep-fjord/protection rules leave zero contract cells on 92/100; 106 and 109 have 831 and 4,038 cells. These are inherited lake islands, distinct from the approved Falls break islands.

A whole-native class scan retains original pass component 31, all 364 cells, with 85 cells of surrounding context. Its nearest upland donor is at most nine native pixels away. Original whole-component release is used; no cropped pass identity or partial pass is adopted.

## SI-104: actual island and pass source assignments

The bounded worker compiles and executes the actual C29 island loop, including the inherited chain's 8 km support taper bounded by the island core-width guard, original seed keys, spherical areas and centroid metric. Bodies 106/109 receive their original plateau fields; fjord/protected cells remain exact. The actual pass-release equations copy the complete pass's nearest upland fields, retain local seeded starts and release its source protection. All 4,869 island cells and 364 pass cells are saved in new before-blend fields; source arrays and earlier outputs are unchanged.

## SI-105: retained finishing refusals and corrected context

Source-core v1 refuses because its crop alone cannot certify every mountain-base smoothing donor. A diagnostic using both saved domains still finds 34 uncertified support cells affecting 19/25 target cells on neighbouring lones 73/74, not the three tributary-contact mountains. The output footprint is retained. Expanded support reads another 64 native cells of original classes, lake IDs and protection. Unknown cells stay possible donors unless original source eligibility excludes them; existing field overlaps must match exactly. With those raw exclusions and both known domains, every required donor is certified: minimum margins 4.7381868929 and 101.3894432803 km. No unknown elevation is supplied. The v1 receipt and source snapshot are preserved. A guessed stderr filename was absent during read-only inspection; the worker JSON supplied the diagnosis, with no file mutation.

Core v2 passes all context checks but refuses an overbroad newly added start-below-ceiling assertion. Diagnosis finds exactly 38 released-pass cells, already present before blending/base rise, up to 603.8208618164 m above their copied neighbour ceilings. C29 deliberately copies a neighbour's ceiling while retaining the local reference start; D47 explicitly reconciles finite transient-upland ceilings after pre-raise. Core v3 keeps the exact source equations and every nonpass ordering check, records these source dependencies and preserves all original starts/targets. This is not a final pass-shape or hydraulic clearance waiver. Actual full driver preparation, growth and fits must still demonstrate the finished pass profile.

## SI-106: completed source interiors and independent operator proof

Pre-carry source v3 retains cores [1232,1756,3558,4233] and [1492,1658,4233,4421], 353,700 and 31,208 cells. The exact 23-cell Gaussian support is used; the cores meet without a two-column gap. Target lones 100, 103 and 108 remain complete. R135 raises 8,241/1,327 stamp cells, by maxima 2,212.422663/1,523.369718 m, with zero planetary-cap binds. These are source base/ceiling fields at old datums, not completed terrain.

Independent verifier v1 reaches the actual source base-rise expression but hits the existing 256 MiB limit with a normal NumPy allocation refusal (4.52 MiB request); no native fault or output verification is claimed. V2 frees completed input arrays before that expression, preserving the same footprint, operators and limits. All 37 checks pass: actual C29 blend/base-rise expressions reproduce saved fields exactly; each active island reproduces in a tighter surrounding crop; brute local distance checks validate pass donors; protected values and water ownership stay exact; all three target mountains remain whole. An isolated execution of D47's actual domain and ceiling guard confirms the 38 source exceptions' intended reconciliation. This is not a full driver execution or proof of final passes/summits.

## SI-107: preservation and continuation

Catalogue v9 verifies all 462 prior assets unchanged and binds eight new arrays: 470 retained assets, 320 NPY/NPZ containers, 84 checkpoint blobs and 66 plates, totaling 224,040,426 bytes. Every asset's prior/producer binding and both original input identities match. Independent backup and a new header audit are not claimed.

Ten serial bounded jobs are terminal: seven pass and three normal, diagnosed refusals are retained. All have zero active processes under the unchanged one-CPU / 256 MiB / 120 s / 8 MiB policy. No installation, native fault, deletion or author-geography change occurred. Contract v61 advances to current separate lake-ID/datum carry and complete driver groups/growth/fits; the source pass dependency stays explicit. Real receiving-network carving, downstream survival, water accounting, full recovery and other-plate proofs remain. The goal stays active; no plate decision is pending.


## SI-108: current identity namespace and exact water export

This continuation follows aa5ca43 and contract v61. The author asked what remains to prove carving for other plates; the answer distinguishes complete terrain-chain survival, physical connectivity and water budgets, processing/recovery proof, and representative transfer pilots with visual review. Work continues under the standing serial limits. A read-only lookup for a guessed masks-approval filename found no file; the current contract supplied the actual binding. No substitute data was used.

The whole original LP lake-ID raster has five positive IDs. The old ID 1 combines Carrand (991,658 cells), Wuran (141,028), Osul (110,529) and their connecting mask (60,049). Saral is old ID 3 (52,913). Reserve new IDs 6/7/8/9 for the four named lakes and 10/11/12/13 for C1/C2/C3/C5. Flowing C4 and other reaches retain separate water-body codes and lake ID zero. Historical mask code 6 is not the present Saral river. The reservation covers the full namespace; it does not migrate the complete production raster or its consumers.

The current reader v13 with terrain manifest v16 exports water at every native centre in the two saved source cores. Core 1 contains 94,224 Wuran, 101,256 Osul and 13,992 northern flowing cells. Core 2 contains 1,770 Osul and 7,870 northern flowing cells. No fine Falls break island, Saral bank or valley-grade control intersects these cores. The inherited lake islands keep their original source treatment; they are not the ten Falls break islands. Physical water levels and submerged beds are stored separately at float64 precision.

## SI-109: current source datum carry and independent validation

The support producer uses the exact latest bank-aware native plain calibration, the saved regional datum and the existing finite 32-cell residual/raise transitions. Current northern levels v2 supply their dry-bank floors; the older basin-partition floor is not substituted. Named-lake shore minima remain exact. Original land ownership and current water are exclusive. The identity helper refuses an old replaced-lake cell with no supported current water/island interpretation; unrelated legacy IDs remain untouched.

Two serial jobs execute the actual C29 source-boundary carry. Across 384,908 native cells they retain 219,112 water cells, 22,913 genuine plain cells and 142,883 feature cells. All 5,334 dry-shore minima survive. Source absolute feature targets move together; the relative process fields and protection remain unchanged. Realized feature rises are 45.6481–467.8633 m in core 1 and 297.5562–517.1969 m in core 2, with zero planetary-cap binds. Original reference arrays and merged IDs remain alongside their current counterparts. The current field is not a finished terrain surface.

Seventy-five independent reopened-array checks pass. They check exact current water/bed values and named-lake levels, distinct IDs and flowing-reach semantics, all 48,815 native controls within the cores, and 17,177 full-weight genuine plain controls landing exactly at their saved float32 targets. Absolute target increments agree within 0.000244140625 m; no source feature is flattened into a plain. All three complete mountain footprints (100/103/108) remain. Separate fixtures exercise all four named lakes, four pools, C4, other flowing reaches, unrelated IDs, an island and refusal of unsupported migration. Those fixture results are not whole-system production migration. The 38 released-pass start/ceiling dependencies remain unchanged and still need full driver preparation and final pass validation.

## SI-110: actual initial driver groups require more context

The actual D47 initial domain and make_tiles operator run read-only over the union of known carried source cores. Their 142,883 domain cells form seven local groups and three local tiles. Mountains 100/108 share a 98,730-cell local group reaching the north and west support edges; mountain 103 lies in a 19,985-cell local group reaching its support edges. Both have minimum distance one cell to unknown support, below the nine-cell possible-connectivity guard and 24-cell held buffer. The locally bucketed tile containing 103 also crosses 48,880 unknown cells. Its tile is a diagnostic result of local bucketing, not a production tile plan.

These are lower bounds on growth groups, before actual pass preparation. Whole upland fitting groups also remain unclosed: IDs 80–88 and 10052 appear with 100/108; 87–89 with 103. No unknown cell is promoted to held terrain, no crop edge becomes a final outlet and no growth tile is launched. Next gather/produce complete context for the real groups and fit statistics, use current lake identities in downstream consumers, then run preparation, growth, fits and receiving-network carving. Merely having each named mountain's original stamp complete is insufficient.

## SI-111: retained data and continuation status

Catalogue v10 verifies all 470 previous assets unchanged and adds six bound arrays: two water exports, two carry-support packs and two carried source packs. It covers 476 assets, including 326 NPY/NPZ containers, 84 checkpoint blobs and 66 plates, totaling 237,109,977 bytes. Every prior/producer binding and both original inputs match. This is local integrity evidence, not an independent backup or new whole-catalogue header audit.

Seven serial bounded jobs pass with zero active processes under the unchanged one-CPU / 256 MiB / 120 s / 8 MiB / one-attempt policy. No numerical refusal, native fault, installation, deletion or author-geography change occurred in this continuation. Contract v62 preserves all prior author decisions, leaves solve_ready false and keeps the visual queue empty. Full driver groups, source pass preparation, current summits/receiving clearance, downstream stage survival, hydrology and transfer pilots remain. The goal stays active.


## SI-112: full-native source support instead of artificial crop outlets

The previous goal turn was progress: f0b255f recorded current separate water identities and source datum carry, 75 independent checks and the initial driver-edge diagnosis. This continuation revalidated that commit and contract v62; unrelated untracked files remain untouched. The task is active with no repeated blocking condition or pending author decision.

A streamed conservative screen covers the entire 7,572-by-8,192 native LP grid. It includes original stamp/margin classes, the authored fjord district, accepted lone-cluster and regional bounds, nonmain island bounds, accepted hole bounds and every possible nonwater pass class. It covers all actual domain cells in the saved current source cores. Rectangular supersets initially put all three contact mountains in one 8,652,651-cell dilated group, bbox [124,5158,84,4825]. This is an upper bound, never a terrain run or proof that the southern connection is real. Its packed native mask is retained.

## SI-113: exact global memberships and the remaining complete regions

The existing verified lone-membership strip kernel now exposes its provisional labels through a retention-only hook. Both whole-native provisional labels and the final accepted mask/remap are saved. All historical component statistics match: 152 candidates, 66 accepted clusters, 1,923,671 accepted support cells. Both earlier contact-domain masks match exactly. No crop renormalization or changed noise key is used.

The whole inventory-land scan also retains provisional labels and the exact nonmain mask/remap. All 265 components match their original geometry. Mainland component 8 has 24,755,053 cells; all other bodies total 1,770,404. Both contact-domain ownership masks match. This identifies actual island land, rather than treating every land cell in an island's rectangular extent as that island. It does not assume every island is eligible for a plateau.

LP-2, LP-4 and LP-6 are evaluated through the existing bounded complete-region producer, preserving original full extent, province identities, geodesic support and noise keys. All eight LP regions now have complete saved memberships. These three runs pass their finite/range/water/unreachable-support checks; the earlier original-source LP-3 and full synthetic oracle remain the adapter evidence. No new independent original-equation replay on these three regions is claimed. One read-only lookup used the guessed name carrand_regions_verified_v1.json for a profile; that path is absent. The existing verifier identifies carrand_regions_verification_v1.json. No substitute file was used or changed.

## SI-114: refined support and independent whole-group check

Replacing the rectangles with exact accepted lone membership, all eight actual regional memberships and exact nonmain land removes 3,769,954 false possible-source cells from the full-native screen. Every refined bit is a subset of the original envelope, and every actual current source-domain cell remains covered in both cores. The three target mountains remain together in conservative initial group 4, now 2,535,413 cells after the actual four-pixel grouping dilation, containing 2,383,913 possible source cells. Its bbox is [124,1710,84,4808]; a 24-cell surrounding rectangle is [100,1734,60,4832], 7,797,448 cells. The apparent link into the southern interior was a bounding-rectangle artifact and is absent from the refined envelope; no actual terrain was edited to remove it.

Twelve independent checks pass. A monolithic read of the complete saved northern mask reconstructs the disk dilation by integer horizontal intervals rather than the producer's binary-dilation call, reproducing the target component bounds and count exactly. All three seeds share that component and it is closed inside the known mask. Independent 47-row reads reproduce every global lone/island membership bit from its retained component remap, and reproduce the whole-native refinement subset and cell totals.

The remaining envelope is intentionally conservative: zero-uplift margins, island recipe eligibility, enclosed-hole rectangles and pass classes may still enlarge it. Actual driver absorbed pass pockets and final pass preparation are not covered by this source screen. Whole upland fitting groups must be determined separately because they can cross growth groups. Neither the initial group nor its buffered rectangle is driver-ready. Continue exact domain/fitting closure and expanded source construction under the serial policy, carrying current water IDs/datums and all original source dependencies. No artificial border outlet or borrowed terrain height is introduced.

## SI-115: preservation and execution record

Eight numerical jobs ran serially and passed with zero active processes under the unchanged one-CPU / 256 MiB / 120 s / 8 MiB / one-attempt policy. The global lone scan completed in about 32.4 seconds with sampled private commitment about 208.7 MiB; no numerical refusal or native fault occurred. The global screen and refinement each completed in about ten seconds. Source/config snapshots and all intermediate label arrays remain.

The first documentation-writer invocation was refused by the PowerShell parser: a typographic apostrophe closed a single-quoted status string. Parsing failed before any statement ran, so no contract or maintained document was partly written. Rephrasing the status removed that quote; the corrected writer then ran. This was a documentation-script syntax error, not a numerical job failure or data mutation.

Catalogue v11 verifies all 476 prior assets unchanged and binds nine new arrays: two global support envelopes, the provisional/final lone pair, the provisional/final land pair and three region products. It now covers 485 assets (335 NPY/NPZ containers, 84 checkpoint blobs, 66 plates), totaling 242,374,856 bytes. All producer/prior bindings and both original inputs match. Independent backup and a new whole-catalogue header audit are not claimed. Contract v63 preserves earlier author decisions, solve_ready remains false, and no visual decision is pending. The persistent goal remains active.


## SI-116: complete source-pass decisions and northern driver exclusion

The preceding goal turn answered the author question about transfer readiness but changed no model state: classify it as no progress. This continuation revalidated contract v63 and the clean tracked worktree, then took the next available source-support action. No blocking condition recurred. The two unrelated untracked documentation files remain untouched.

The C29 source releases whole class-7 pass components if any part lies within six pixels of a raised upland. Guaranteed fjord/lone/region membership forms a lower bound; allowing every eligible-class nonmain island cell forms an upper bound. All 51 whole-native class-7 components have the same decision under both: 47 released (10,029 cells), four unreleased, zero ambiguous. Raw provisional labels, remaps, classifications and both packed bounds are retained. No pass is decided from a clipped fragment.

Applying D47's held candidate equation after that release yields 22 complexes, 10,430 cells. The entire possible edit extent of every complex, including its 36-pixel padding for absorbed pockets and approach/rim/spur effects, lies outside the northern contact envelope. The closest padded bounding box is at least 306 native Chebyshev pixels away. It therefore cannot affect the target or connect through its four-pixel grouping dilation/24-pixel buffer. This excludes held-pass preparation for this northern group; it does not prove final saddle elevations elsewhere or the 38 source start/ceiling dependencies already recorded.

Fifteen independent checks pass: the unmodified C29 component-selection equations reproduce every bound decision in complete local component windows; every native held-candidate bit and component count match; both saved current C29 cores match source release and lie inside the upland bounds; complete inventory/legacy main-body identities agree; all possible held-pass effects are outside the grouping/buffer reach.

## SI-117: positive island membership resolved without substituting heights

Whole legacy land components (where class-3 channels connect land) are now retained with provisional labels and their final remap. Every original component geometry matches the earlier complete source context. Inventory bodies match directly, and every inventory body belongs to one legacy component. The exact source island thresholds, fjord/region precedence, authored special-geology exclusions and three-cell gate determine positive upland membership. The kept-plain recipe changes height/texture, but its eligible cases have the same positive mask; the possible exception where a gazetteer exclusion intervenes is explicitly checked and absent.

Of 160 eligible inventory bodies, 101 supply contract positive memberships. Nine small legacy components add support; two eligible-size legacy bodies remain excluded by the authored special-geology matcher. The complete pre-pass positive upland mask contains 7,244,973 cells: 857,280 island cells added to the guaranteed lower bound, 132,376 cells removed from the possible upper bound. This is a membership product, not execution of numeric island heights, selected texture draws or final upland fitting groups.

Eleven independent checks replay the original C29 island cell predicates over every native row with a different strip length, recompute component-wide eligibility counts and thresholds, verify every legacy land bit, and compare both actual saved C29 cores exactly. The later refinement removes 123,994 cells from the initial growth upper bound globally, leaving 11,010,899 possible source cells and 490 dilated groups. The northern target remains 2,535,413 dilated cells / 2,383,913 possible source cells, bbox [124,1710,84,4808], buffered rectangle [100,1734,60,4832]. Twelve independent monolithic topology/retention checks reproduce that result. Keeping the same target extent is evidence that the eligibility refinement does not truncate its required support.

Remaining domain uncertainty is numeric positive uplift on raw stamps/margins and rectangular enclosed-hole overcoverage. Complete fitting groups and expanded current source fields remain next. There was no growth, terrain carving, terrain adoption or hydraulic solve in this milestone.

## SI-118: provenance gap found and corrected by a retained replay

Before recording the milestone, inspection found that the island worker's geometry adapter loads LP candidate_transform.json dynamically. V1 bound the helper source but omitted that JSON as a direct input. Its numerical/predicate checks passed, but its direct dependency record was incomplete. V2 explicitly binds the historic transform hash c1a587a3...ecf7d before and after use and runs the same equations once. Every uncompressed NPY member across all three outputs and every classification record matches v1 exactly; 13 replay checks pass. V1 and the corrected v2 remain retained. Existing downstream support uses byte-identical membership; no terrain result was changed to hide the omission.

Two read-only inspection errors are also retained in this audit: a guessed profile name carrand_contact_source_prefix_v1.json did not exist, and PowerShell's ordinary JSON conversion rejected case-distinct keys in the authored gazetteer. Reading that same file with -AsHashtable resolved the latter. Neither error mutated inputs or launched a numerical job. The default sandbox process-launch failure persisted; scoped approved commands worked, with no automatic-approval rejection.

## SI-119: execution, preservation and continuation

Eight numerical jobs completed serially under the unchanged one CPU / 256 MiB / 120 seconds / 8 MiB / one-attempt policy, with zero active processes and no numerical failures or native faults. The initial island job took about 10.9 seconds and sampled 146.8 MiB private commitment. The corrected replay took about 11.6 seconds. No resource limit or pinned runtime changed.

Catalogue v12 preserved all 485 starting assets and added ten support arrays. After the provenance repair, v13 preserved all 495 v12 assets and added three replay arrays: 498 assets, 245,099,743 bytes, comprising 348 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. All producer/prior bindings and both original inputs match. These are integrity checks, not an independent backup. Contract v64 binds current evidence, preserves author decisions and keeps solve_ready false with no pending visual decision. The goal remains active; proceed to numeric source/domain and whole fitting support, then growth and the complete receiving carve.

## SI-120: work in progress and remaining carving proof

The author asked: "After this what is left to prove the hydrology carving for use on the remaining plates?" This clarifies the acceptance scope; it does not change approved geography or authorize weaker gates. The current source-support work is a prerequisite for the complete terrain run. Local consumer, profile, source and erosion checks already exist, but the current expanded source/driver/receiving-network chain has not yet passed as a complete final terrain product.

Three new bounded producer receipts pass: carrand_global_holes_v1, carrand_island_recipes_v1 and carrand_global_upland_groups_v1. The last job was polled to successful completion (about 10.25 seconds, zero active processes). Exact enclosed-hole membership, the original kept-plain island choices and whole-native pre-pass upland type/group arrays are retained. These are provisional work products pending their independent checks, updated preservation catalogue and contract binding. In particular, pre-pass group ownership does not close final fitting support, numeric uplift fields or source-pass donor inheritance. Contract v64 remains authoritative; no growth or final carving is claimed from these exports.

The remaining acceptance sequence is:

1. Finish complete numeric source and fitting support, then run actual terrain growth and the complete receiving carve. Prove final mountain/valley, bank, confluence and outlet joins against current terrain, including protected-feature locality and separate lake/water/bed identities. Cropped context must not invent outlets or substitute distant terrain.
2. Carry that result through all later terrain stages and final assembly. Recheck that smoothing, resampling, height fits, glacial/interior/plain processing and drainage repair do not refill channels, close the removed barrier, merge separate lakes or damage the approved Falls/islands. Check physical connectivity at fine/coarse and plate interfaces.
3. Complete current catchments, compatible forcing and independent lake/system water ledgers, then hydraulic checks for widths, depths, levels, discharge and downstream tailwater. Geometric connectivity and approved design depths are distinct from a validated hydraulic solution. Record sensitivity and numerical convergence separately; no new physical thresholds are selected by this clarification.
4. Prove clean rerun and saved-state recovery for the complete participating chain, including rejected stale/partial outputs, preserved arrays and bounded measured resource use. Existing small-kernel recovery remains component evidence. Local hashes do not constitute an independently verified backup.
5. Reuse the same interfaces on representative remaining-plate cases: Ela Tarem district/interior/outlet terrain, Kal Torith small-cell fjords, mixed islands, Polnaria/polar geometry and a quiet control area. Include boundary/junction and locality checks, compare final morphology at equal physical scale, and retain Carrand regressions. These are bounded transfer pilots, not a requirement to finish every other plate before reuse.
6. Present final Carrand and transfer-review plates with the measured gates, remaining exceptions, exact source/configuration package and rollout cost. Author visual acceptance and the existing rollout rules still apply. A successful carve proof alone must not be described as completed seasonal hydrology or full arbitrary-world portability; the broader second-world fixture remains a separate stage-3 requirement.

Two earlier read-only filename guesses in this in-progress batch were absent: build_carrand_fjord_geometry_v2.py and build_carrand_contact_stamp_fields_v1.py. Existing files were located before use; neither lookup changed model state. No geography decision, new numerical threshold, installation, deletion, resource increase or wider rollout was made in answering the question.


## SI-121: exact holes and original island recipe choices

The preceding turn completed observation of the live source-group job and recorded the remaining-proof clarification in SI-120; classify it as progress. This continuation revalidated the uncommitted products and contract v64, then independently checked and extended them. No repeated blocking condition or author decision is pending. The two unrelated documentation files remain untouched.

The verified global source-hole classifier now retains all provisional labels and the exact accepted mask/remap. All 609 component records match the original; 257 accepted components cover 11,756 cells. Independent 47-row raw-class/protection/lake checks reproduce every candidate bit, component size, bad-neighbour decision and accepted bit. Every accepted hole is also one complete component under a monolithic label check. Initial-support v4 consumes the exact mask. This removes the remaining rectangular assumption, but in this data it changes zero possible-domain cells: the earlier class filter already excluded non-hole land within those small boxes. Raw stamp/margin numeric uplift zeros remain unresolved.

All 160 eligible inventory bodies have their complete two-pixel external shores measured. Of 87 bodies allowed into the original plain-selection pool, the source seeded stratification selects 36 for the gentler legacy recipe; 124 retain contract selection (some lack enough eligible cells to build, as already recorded). An independent per-island original binary-dilation calculation reproduces every shore/lake-ring count. Integer quota apportionment reproduces all seeded choices and retained recipe flags. The hole/island verifier passes 16 checks. These selections determine source recipes, not finished island heights.

## SI-122: complete source group ownership and nearest pass donors

Pre-pass type/group arrays cover all 7,244,973 positive native upland cells, retaining exact source precedence among fjords, lone clusters, legacy islands, bound regions and contract islands. The source region order is LP-1, LP-3, LP-4, LP-5, LP-6, LP-2, LP-7, LP-8; sorting names numerically would silently change group identities and ties. Independent stacked-argmax/priority reconstruction checks every native assignment, all group sizes/bounds and both original C29 source cores outside released passes. Ten checks pass.

All 47 released source-pass components have exact nearest-positive-upland donors retained for 10,029 cells. The farthest donor is 36.2215406 native pixels away; every omitted candidate is at least 92.7784594 pixels farther than the chosen donor under the conservative crop-distance certificate. The source uses index-space Euclidean distance, preserved here. Post-pass maps contain 179 groups and 7,255,002 positive cells. No numeric source value is invented from the group ID.

Twelve independent checks verify all donor distances by a KD-tree, reproduce every original EDT donor/tie with a larger context, check every changed/unchanged native type/group cell, and match the previously saved C29 donor coordinates and assignments in both cores. Exact donor coordinates will carry all required numeric fields during expanded source construction. The known 38 pass-start/ceiling dependencies remain for the actual driver guard and final pass proof.

## SI-123: fitting dependencies extend beyond the initial growth area

The independent complete-mask reconstruction still places all three contact mountains in the same northern upper growth group: 2,535,413 dilated cells and 2,383,913 possible source cells, bbox [124,1710,84,4808], buffered rectangle [100,1734,60,4832]. Whole-native raw source equations reproduce initial-support v4 exactly. This remains an upper domain until actual raw stamp/margin uplift is constructed.

That northern area intersects 28 source fitting groups. Their complete source memberships already cover 3,379,218 cells, so fitting only the locally grown portion would use wrong statistics. The actual D47 15 km scale spread has sigma 7.336... native pixels at step 2.0445827496 km and a finite Gaussian radius of 29 cells. An exact whole-source-group adjacency scan finds that repeated spread can connect the direct groups to 51 groups, covering 5,069,775 cells in bbox [62,3054,88,7463]. Seven graph expansions add the remote groups. The full membership mask, exact neighbour graph, group records and component statistics are saved.

The support survey passes nine equation/topology/retention checks. A separate verifier uses chessboard-distance transforms instead of maximum filtering for every one of the 179 groups, independently recomputes graph components, and checks every saved selected-membership bit; six checks pass. This closes the source-identity dependency graph of that finite spread, not actual prepared driver exclusions, growth groups, other post-fit operations or final terrain. Complete numeric source context is the next task. No crop is treated as an independently draining terrain domain and no broader resource allowance is assumed.

## SI-124: preservation, execution and next work

Ten bounded jobs are terminal and passing, all under the unchanged one CPU / 256 MiB / 120 seconds / 8 MiB / one-attempt policy. There were no numerical failures, native faults, automatic retries or active processes left in this batch. The largest reported job-memory peak was about 197.5 MiB. Forty-four external independent checks pass, in addition to the support survey. The two prior read-only filename lookup errors are recorded in SI-120; no substitute data was used.

Catalogue v14 independently verifies all 498 prior assets unchanged and binds 11 new arrays. It covers 509 assets, 247,853,749 bytes: 359 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. All producer/prior bindings and both original inputs match. This remains local integrity evidence, not an independently verified backup. Contract v65 retains every prior author decision, keeps solve_ready false and has no pending visual decision. Expanded numeric source fields, actual growth/fitting, the complete receiving carve, later terrain survival, hydrology and transfer pilots remain. The goal stays active.

## SI-125: tool interruption and author-directed resume, 12 October

After commit 06161a6, three consecutive goal turns could not launch the next work. Default sandbox reads failed before execution with helper_unknown_error / setup refresh had errors. Automatic approval review of narrowly scoped read-only commands and a direct filesystem-read alternative did not finish before its deadline; the allowed retry also failed. An attempted audit append was rejected for the same reason and was not saved. No numerical job launched, no arrays changed, and no runtime, installation or policy was changed. The goal was marked blocked after the third recurrence.

The author then said "resume". Default sandbox file access has recovered. Git confirms commit 06161a6 and no tracked changes at resumption; the two unrelated untracked documentation files remain untouched. This entry is the first saved interruption record. A read initially used the wrong tools directory (world_model/tools); repository search located the files under model_update_review_20261009/tools before use. No substitute source was used.

Inspection confirms that the existing contact source adapter deliberately rejects range/margin cells, assumes its holes receive fjord overrides and assumes no regional overlap. Those guards must not simply be removed when expanding the domain. The wider build must execute the original range, ordinary-margin, enclosed-hole, regional and island equations with their complete support, followed by the already certified source-pass donor inheritance. Complete group ownership alone is insufficient to infer numeric fields or positive uplift. Contract v65 remains authoritative until the next verified delivery.


## SI-126: complete range geometry and component bases

The original C29 range branches are now evaluated across all 11 LP ownership ranges, covering 2,075,984 class-4 cells. Whole-range reductions use the original nine-cell grey closing, whose two operations require eight source cells of support. Full native projection, complete dome/edge normalization and accepted enclosed-hole membership are preserved. Each edge-distance crop has a strict omitted-support distance certificate. All raw range uplift values are positive; there are no owner-zero or under-20-cell ranges in this input. This resolves raw range zeros only, not ordinary-margin or final prepared-domain uncertainty.

Independent geometry verification checks all cells with separately composed maximum/minimum filters, wider crops, KD-tree boundary distances and separately expressed family equations: 56 checks pass exactly. Range ownership differs from connected class-4 stamps: 21 whole components supply starting bases for the 11 ranges. Their global labels, minima and sparse range-cell assignments are retained. A separate monolithic-component verifier passes 33 checks, including every saved base assignment. No range-ID minimum substitutes for a connected stamp's base.

## SI-127: numeric range source prefixes and independent replay

Six serial source partitions retain original directional erodibility over each complete range rectangle, globally normalized seed/fabric noise, family/carving fields, protected terms, component-based starts, the low-land floor and latitude-tapered source ceilings. Original AST arithmetic is retained where practical; global noise moments and all earlier seed/fabric windows are replayed. Prefix arrays are sparse by native index and include every range cell. All six controls describe C29 immediately before ordinary margins and enclosed-hole smoothing. They are not final source fields: hole/funnel smoothing, stamp-base rise and current datum carry remain.

Two independent numeric verifier partitions pass 68 checks (including their two gates on the separate base proof). Every saved field is checked; starts, uplift, ceilings and directional erodibility match exactly. Directional noise coordinates are independently evaluated in row strips with the original full-rectangle normalization. Together with geometry and base verification, 157 reported checks pass. No growth, final terrain carve or hydraulic result is inferred from this source prefix.

## SI-128: retained runtime fault and verifier memory correction

Default file reads worked on resume, but the pinned Python executable was denied by the default sandbox before launch. Scoped approved launches retained the unchanged bounded runner. After range prefix parts 1-4 passed, the parent invocation for part 5 exited with -1073741819 before creating its .work folder; part 6 was not started. Windows events 1000/1001 identify python313.dll 3.13.9150.1013, exception 0xc0000005, offset 0x306ca, report 6f2af059-4c44-45c8-8330-063d65fcefcc. No Python process remained. The event record is preserved as carrand_range_prefix_native_fault_v1.json. The cause is unresolved; the differently located prior fault is not a diagnosed explanation. An incidental event query also returned queued older blue-screen reports, which were not attributed to this run.

One fresh bounded runtime diagnostic v2 passed four import/JIT/profile checks. Explicit continuation uses range prefix producer v2 with earlier faulthandler activation and a new part-5 profile/report. Numerical equations are unchanged. Part 5 v2 and previously unstarted part 6 v1 passed. This is a diagnosed-and-versioned continuation, not an automatic retry or a claimed runtime repair. No interpreter, package, OS/security setting or job limit changed.

Independent prefix verifier 1 v1 then refused a 120 MiB noise-coefficient allocation while component membership and saved fields were still resident. Its normal Python allocation-error receipt is retained; source outputs were unchanged. The fix separates complete-component verification into its own job, then samples noise before loading all saved fields. Both fresh verifier v2 partitions pass under the same 256 MiB cap. The failed job's OS-reported peak includes the refused allocation and is not evidence of a successful run above the cap. The largest successful reported peak is about 251.99 MiB; future jobs must keep or reduce scope, not extrapolate larger memory allowances. A read-only guessed geometry-helper path was absent; the actual helper under modeling/scripts was used and bound in the job snapshots.

## SI-129: preservation and current continuation

Nineteen bounded jobs passed, one verifier allocation refusal is retained, and one pre-run native crash has its separate incident record. Every started bounded job is terminal with zero active processes. All use the unchanged one CPU / 256 MiB / 120 seconds / 8 MiB / one-attempt policy. The successful arrays and immutable source/configuration records remain. No automatic retry, installation, deletion or remote publication occurred.

Catalogue v15 verifies all 509 prior assets unchanged and binds 33 new arrays: 11 range-geometry, 11 component-base and 11 source-prefix containers. It covers 542 assets / 292,347,700 bytes, including 392 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. Both original input hashes match. This is local preservation/integrity evidence, not an independent backup.

Contract v66 preserves all approved geography and earlier source-support findings. Continue ordinary margins, enclosed-hole smoothing and the remaining complete numeric source passes, then actual prepared-domain/growth/fitting closure and the full receiving carve. The larger 51-group fitting support still applies. No new visual decision is pending, solve_ready remains false, and the continuous-work goal remains active.

## SI-130: complete margin support and exact nearest-range donors

The source margin predicate is now evaluated over the entire native LP grid, using the original protection bits, class and lake masks plus the exact accepted holes. It contains 686,820 ordinary-margin cells and 11,756 enclosed-hole cells: 698,576 total. The global range boundary contains 49,905 cells. Sparse native indices preserve the original membership; computational 128-cell tiles do not redefine source regions.

Nearest-range donors preserve the original whole-sheet metric and tie order. The 935 ambiguous nearest cases use the original EDT on rectangles whose omitted boundary is strictly farther away. Independent verification compares 693,262 cells with original raw-range EDT crops (minimum omitted-distance clearance 5.52898 km), then exhaustively compares the remaining 5,314 remote cells against every range boundary cell. Every ambiguous case is inside the EDT proof; all remote minima are unique. Every copied donor field is checked against the complete range prefix. Ten independent checks pass.

The maximum original donor distance is 4,146.870623 km, occurring in remote enclosed-gap source assignments. It is retained as inherited source behavior, not interpreted as a physical mountain connection. Later upland precedence remains authoritative. No local nearest replacement or new outlet is introduced.

## SI-131: complete margin textures and numeric fields

Five sparse arrays retain the original seed noise, margin modulation, start noise and both family-warp axes for all 698,576 source cells. They use the original whole-sheet random stream, coefficients and global normalization. Independent direct-coordinate interpolation checks every noise sample within 2e-6 absolute tolerance; independent original rectangular warp sampling checks every warp value and its global moments exactly. Twelve independent texture checks pass. A read-only reference to the absent margin-noise v1 control was corrected to the retained v2 control; no source or prior data changed.

Two bounded numeric partitions then evaluate the original C29 margin arithmetic with certified global donors, whole-range centroids, the frozen terrain district gate and the verified textures. An independently expressed all-cell calculation passes 11 checks. Every saved field matches exactly, as do all prior Saral ordinary-margin fields. There are 123,892 hinterland cells and 14,820 ordinary-margin cells with zero initial uplift. The latter must be reconciled with later positive-upland/source-pass precedence before closing the initial erosion domain; they are not automatically missing terrain.

## SI-132: enclosed-gap fill and nearby range smoothing

The actual C29 enclosed-hole arithmetic is evaluated with 64 cells of source context: the 40-cell smoothing radius plus the 24-cell hole-distance influence. Only four nearest-donor array expressions are redirected to their certified global values, allowing distant donors without allocating their full rectangles. All 11,756 accepted holes receive finite positive uplift. The adjacent range influence contains 162,694 cells; 102,875 uplift-shape values change, and all changes are raises. The maximum increase is 0.7858924866 in dimensionless u_shape, not metres. Only the original write masks are retained in the sparse patch.

Independent verification rebuilds every range-zone membership bit directly from raw classes and packed holes in 47-row strips. It re-expresses the arithmetic with separable Gaussian filters and a larger 80-cell context. Every saved range value and all five changed hole fields match exactly; 11 checks pass. Starts and family assignments retain their previous prefix values. Later upland/source-pass overrides, final blending, stamp-base rise and approved datum carry remain separate work.

## SI-133: preserved checkpoint and next source-domain proof

All 18 bounded jobs passed, with zero active processes and no native fault or allocation refusal in this milestone. They retain the unchanged one CPU / 256 MiB / 120 seconds / 8 MiB / one-attempt policy. The independent checks total 44. Earlier runtime incidents and failed evidence remain untouched; their root cause is still unknown. Read-only helper-path lookups that found no file were resolved through the actual import/file inventory; no missing helper was synthesized.

Catalogue v16 verifies all 542 previous assets unchanged and binds ten new arrays: margin membership, donors, five textures, two numeric margin partitions and the hole/range patch. It covers 552 assets / 320,562,153 bytes, including 402 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. Both original input hashes match. This is local preservation and integrity verification, not independent backup.

Source-tail inspection confirms that family blending changes acc/dm/k/starts and stamp-base rise changes absolute heights, but neither changes u_shape. The current datum-carry adapter likewise leaves u_shape, protect and lem_extra unchanged; the receiving-seal adapter adds its separate receiving-only mask and provenance without releasing native erosion protection. These are inspected code properties, not a completed expanded carry execution. They permit the next proof to combine actual margin positivity with the exact upland/pass membership instead of retaining every margin as possibly positive.

Contract v67 preserves all previously approved geography and source findings. Next close initial source positivity, complete the remaining expanded numeric source passes and actual driver preparation/growth/fitting, then integrate the receiving carve and verify downstream terrain and hydraulics. No review plate or author decision is needed at this source milestone. solve_ready remains false and the continuous-work goal remains active.

## SI-134: exact initial source membership and retained predicate failure

The previous goal turn made concrete progress: commit d6f26e9 retained verified complete margins/gaps and catalogue v16. This continuation reconciles the 14,820 measured zero-u ordinary margins with exact later uplands. Of those cells, 240 receive later positive upland assignments and 14,580 remain outside the initial source domain. The complete initial domain contains 10,996,319 cells in 490 groups after the original four-cell grouping dilation. This combines verified numeric range/margin/hole fields, original positive raw lone/hill formulas with finite height inputs, and exact later upland/pass membership. It does not replace construction/finiteness validation of the remaining numeric source fields.

The first builder failed its full-mask reconciliation assertion. Diagnosis: accepted enclosed holes include 8,381 class-11 margin cells as well as 3,375 class-12 plain cells. The draft correctly omitted holes from ordinary-margin data, but then restored only class-12 holes. Source C29 restores uplift in both classes; class 11 is already a driver domain class, whereas only class 12 needs lem_extra. Explicit builder v2 restores the missing class-11 case. Every changed bit is checked against that exact omission: 8,281 cells are repaired; the other 100 class-11 hole cells were already covered by later uplands. The failed v1 mask and receipt are retained, with no source-data mutation.

Independent verification compares every native bit with a separately expressed reconciliation of the prior complete domain and the saved zero-cell ledger. The builder separately compares every bit inside both existing complete contact-source cores. The three target mountains still share the same initial group: 2,383,913 source cells, 2,535,413 dilated cells, bbox [124,1710,84,4808], with the complete 24-cell source buffer [100,1734,60,4832]. Thirteen independent checks pass, including closed target topology reconstructed with the original driver distance threshold.

## SI-135: verifier allocation correction without widening limits

Independent verifier v1 reached the original distance transform over the 1,634 by 4,772 context, then its float64 two-coordinate workspace requested 119 MiB beyond remaining private commitment. The normal allocation-error receipt is retained. The OS-reported peak includes the refused request; it is not evidence of a completed above-limit computation. No native access violation occurred.

Verifier v2 evaluates the same distance threshold in 80-row strips with four cells of complete source support, then labels the whole context in one call. A source beyond the four-cell context cannot satisfy the driver's <=4-pixel distance threshold. This avoids the full coordinate workspace while preserving the group equation. All 13 checks pass at about 106 MiB reported peak. This is an explicit implementation correction with a new profile/report, not an automatic retry. All jobs retain one CPU / 256 MiB / 120 seconds / 8 MiB / one attempt. Read-only path lookups and a PowerShell display-pipeline syntax error were corrected without altering inputs.

## SI-136: four approved northern-water cells excluded from growth

Inspection of D47 confirms that the serialized current-water/inner-bank mask augments protection before domain construction and is reapplied immediately before grouping. A full current-reader scan covered all 3,017,783 initial source cells inside the northern group's complete context, not just the previously built contact cores. It found four current-water intersections, no island intersections, and no native bank controls in that context. The four are at native row 1545, columns 4564 through 4567. They belong to the approved northern channel (feature 5); they were land in the inherited source. Their water levels are 407.2541812461, 407.0420170920, 406.8398799096 and 406.6485040118 m; all four have depth 9.68179210918 m in the retained physical representation. Exact float64 levels, submerged beds and indices are preserved.

Excluding those four cells leaves the target mountains connected with unchanged bbox: 2,383,909 growth cells and 2,535,406 dilated cells. The retained packed arrays include the exact target group, its movable domain and the complete context after exclusions. The earlier whole-native pass proof still excludes every possible held-saddle effect from this target and its grouping/buffer reach. No invented crop outlet is introduced.

A separate verifier reads the four levels/beds directly from the approved northern arrays and original open-water patch, then reconstructs every saved group bit with integer-disk interval dilation and monolithic labeling, independently of the producer's EDT. All 11 checks pass. The result closes target membership only. The eventual source assembler must still serialize these four water targets and the current fixed mask for the real driver; no claim is made that the full source assembler, numeric preparation, growth or carving has run.

## SI-137: preservation and continuation after membership closure

Five bounded jobs passed and two normal Python failures are retained; all seven are terminal with zero active processes. No new native fault, installation, deletion, resource expansion or automatic retry occurred. The independent check total is 24. Approved lakes, grades, banks, courses, Falls and islands are unchanged.

Catalogue v17 verifies all 552 prior assets unchanged and binds five new arrays, including the failed membership mask, the corrected mask and zero-margin ledger, the fixed-intersection table and the current northern group. It covers 557 assets / 321,242,910 bytes: 407 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. Both original input hashes match. This is local integrity/preservation evidence; no independent backup is certified.

Contract v68 retains the larger 51-group source fitting dependencies and all earlier source findings. Continue complete numeric raw lone/hill and expanded fjord/lone-upland/region/island fields, source-pass donors, final source blending/base/datum carry and the four required fixed-water controls. Then complete actual D47 preparation, growth and whole-group fitting, receiving carving and downstream terrain/hydraulic gates. No visual decision is pending, solve_ready remains false, and the goal remains active.

## SI-138: complete raw mountain and hill components

The earlier source-context registry contains whole-source totals but filtered feature records (158 of 252 lone stamps, 1,023 of 2,223 hill stamps). Those filtered records must not become a global numerical source table. A new streamed export retains every class-5/6 cell and all 2,475 complete component records, without changing the original eight-neighbour labeling order or statistics. Totals are 862,505 lone cells and 486,943 hill cells. Protection retains 50 and 2,080 cells respectively. Every previously saved regional record matches exactly.

Independent verification separately streams original class/lake/protection inputs and compares every saved cell and flag. Every full component is then labeled monolithically within its original bounding box plus a one-cell halo containing all same-class neighbours. This proves connectedness and excludes a truncated or split neighbour. Original z13/reference arrays independently reproduce every extrema, bbox, first-cell ordering and coordinate sum. All 14 component checks pass. Maximum proof rectangles are 42,924 cells for lones and 13,000 for hills.

## SI-139: original range-family inheritance over all raw stamps

All 1,349,448 raw cells now have their original family and structural coherence. A complete global range-boundary search identifies nearest donors; 139 near ties are resolved by the original EDT rule. 448,140 cells inherit a range family within 400 km; 901,308 use the original unwarped frozen-district fallback. The terrain district loader agrees with its frozen source. Both previous contact-family windows match exactly at all raw stamp cells.

The independent verifier reconstructs the actual raw class-4 family raster from original class and range-owner streams, then runs original EDTs with a complete 400 km halo. Every donor, distance, family and fallback matches, including all ties. This uses whole range cells independently of the producer's boundary/KD-tree search. Membership, component labels, protection and coherence also match. Eight checks pass.

## SI-140: complete raw numerical fields and ceiling diagnostics

Original seed and fabric values are sampled over the entire raw stamp membership using the existing native coordinates, seed keys and verified global moments. Every prior texture witness is replayed. Separate direct-coordinate interpolation independently checks all 1,349,448 samples in each field; six checks pass at the pre-existing 2e-6 comparison tolerance (fabric maximum difference 5.960464477539063e-08). No crop normalization or reseeding is introduced.

Four bounded batches evaluate the actual C29 stamp, fabric, protection and start equations, with original whole-component extrema, family parameters and ceilings. The original extrema reductions are float32, confirmed at runtime. The independent field verifier recomputes complete-component extrema directly from original height/reference arrays and reconstructs the formulas separately. Every saved uplift-shape, erodibility multiplier, initiation-area threshold, diffusion multiplier, starting height and ceiling matches bit-for-bit; all metadata matches. All 31 field checks pass. Across this milestone, 59 independent checks pass.

The global raw diagnostic finds 290 unprotected starting heights above raw ceilings, including two unprotected negative raw ceilings. These reproduce the inherited source exactly. They are not a claim that 290 final Carrand cells are defective, because regional/upland overrides and datum carry have not yet run over this expanded support. Retain these raw arrays; trace surviving cases after later source operations and preserve the actual D47 guard max(ceiling,z_start+1). Do not lower starting elevations to their raw ceilings. The earlier 38 source-pass dependencies remain separate.

## SI-141: retained configuration failure and explicit repair

An inline PowerShell profile constructor wrote four null draft profiles after an array-comma/multiplication precedence error (System.Object[] has no op_Multiply). The first v1 worker failed with NoneType not subscriptable while reading the null configuration, before any numerical payload was produced. The serial sequence stopped; v1 parts 2-4 were never launched. All four null profiles, the source/config snapshot and the first failed receipt are retained.

The explicit new constructor configure_carrand_raw_stamp_prefix_v2.ps1 uses separate scalar start/stop calculations, terminating PowerShell errors, and profile shape/input-count checks. Four new v2 profiles ran successfully with the same numerical source and unchanged limits. No automatic retry, source equation alteration or array overwrite occurred. A read-only attempt to inspect the installed SciPy source was denied by the sandbox; the bounded producer instead established the actual reduction dtype through the installed API. This caused no input change or incomplete verification.

## SI-142: preservation and continuation after complete raw stamps

Thirteen numerical jobs passed and one configuration failure is preserved. All fourteen have zero active processes; maximum successful reported private commitment is about 221.03 MiB under the unchanged 256 MiB bound. Each job retained the one-CPU, 120-second, 8 MiB-output, single-attempt policy. There was no native fault in this milestone. The two older native faults remain undiagnosed.

Catalogue v18 verifies all 557 previous assets unchanged and binds nine new arrays: two complete component/member tables, one family table, two global texture fields and four raw numerical batches. It covers 566 assets / 354,814,810 bytes (416 NPY/NPZ containers, 84 checkpoint blobs and 66 plates), with both original input hashes unchanged. This proves local integrity, not an independent backup.

Contract v69 keeps all earlier approvals and evidence. Complete raw class-4, class-5/6 and margin/hole source fields are now retained. Continue expanded fjord/lone-upland/region/island numerical fields, exact pass-donor inheritance, final family blending/base rise/current datum carry, and serialization of the four approved northern water controls. Then complete D47 numerical preparation and all 51 whole fitting groups, actual growth, receiving carving, final joins and hydraulic prerequisites. No visual decision is pending; terrain adoption and solve_ready remain false; the goal is active.

## SI-143: complete fjord source support

The whole 7,572 by 8,192 source grid is scanned into exact packed water, outside-district land, region and initial eligible-fjord masks. It retains 35,480,240 water cells, 21,984,307 outside-district land cells, 4,565,277 region cells and 4,167,292 eligible source cells (4,019,433 class 12; 147,859 class 6). The initial eligible bbox is [62,1724,88,7463]. The complete 242,746-cell water boundary is retained for global nearest-water queries. Later island/regional precedence is deliberately not folded into this earlier stage.

Eight independent checks reproduce all packed bits from the original class/protection/region inputs and reconstruct the eight-neighbour water boundary with a different streaming seam. The previously verified whole-region axis and original global density/noise references retain exact input hashes; no window-local axis or normalization is introduced.

## SI-144: complete numerical fjord fields

Twelve serial batches cover all 4,167,292 eligible cells, with the last 317,292 cells and the preceding eleven 350,000 each. Original C29 equations produce source shape, erodibility, starting height, group, mean and peak. Explicit constants preserve family 8, type 1, initiation area 10 km2, diffusion multiplier 1 and no source protection; ceiling aliases the saved peak. Consumers must reconstruct these constants and alias. The fjord unit-noise clip is 2.5; the raw stamp fabric helper's 2.0 clip is not reusable here.

The producer uses the whole native water boundary and resolves 170,678 nearest-water ties with the original EDT rule. The largest native water distance is 298 pixels. Complete finite contexts reproduce the original physical 150 km district taper, row-dependent water distance, 15 km Gaussian density with its global maximum, and source-axis profiles. The independent verifier uses original full-water EDT in every proof tile, raw class-5/6 density with full Gaussian support, rectangular axis evaluation, direct map_coordinates noise and separate equations. All 108 checks pass. Every measured difference in all six numerical fields is zero; all prior contact witnesses match exactly. This verifies source fields, not evolved terrain or final fjord carving.

## SI-145: whole-mountain fjord summit rule

All 252 raw lone components / 862,505 cells are retained. Of these, 110 components have 357,952 cells within the fjord district. Original C29 takes the maximum of each original whole-component summit and the local tapered fjord peak, then assigns the result across the whole component, including cells outside the district. The new target table retains both inputs and all component IDs. No component requires raising: every existing reference summit already meets this rule. Later stamp-base rise and current datum carry remain separate.

Eight independent checks recompute original peaks from the reference array, full component contact membership, rectangular axis and physical taper, local maxima and resulting targets. All pass exactly. Before this verifier's first worker launch, an invocation omitted the required --report argument and stopped at parser validation; no work folder or array was created. Supplying its fresh report path allowed the unchanged verifier's first bounded worker to pass. The invocation correction is separately recorded. Total independent terrain checks in this milestone: 124; runtime diagnostics add six separately.

## SI-146: native parent startup fault and explicit continuation

After numerical batches 1-9 and independent checks 1-8, the part-9 verifier parent crashed in python313.dll, exception 0xc0000005, offset 0x2d7d7. Faulthandler located the failure at verify_carrand_fjord_numeric_v1.py line 93 in AST dependency discovery, before run(), work-folder creation or worker launch. Windows report f6a876d0-5979-4fdf-a814-1ac380542330 and exact event records, source/profile hashes and previous passing receipts are preserved in carrand_fjord_native_fault_v1.json. The sequence stopped; process inspection found no remaining Carrand Python process. A sandbox-denied process inspection was repeated through an authorized read-only scoped call. No source array was lost or overwritten.

A fresh bounded diagnostic separately passed imports/JIT, the earlier 357-cell actual-profile oracle and one fault-logged parse/walk over 45 frozen source files / 71,662 AST nodes. Six checks pass. This does not establish the crash cause or certify host stability. The explicit new launcher uses dependency lists frozen from passing build 9 and verifier 8; it validates every source hash before invoking the unchanged numerical workers. Versioned verification 9 and build/verification 10-12 passed. The original failed-launch profile and unstarted original build profiles 10-12 remain. No installed runtime, numerical equation, resource bound or retry policy changed. Three native incidents remain undiagnosed; retain fault logging and stop/preserve on recurrence.

## SI-147: preservation and next source stage

All 29 bounded jobs, including the runtime diagnostic, are terminal and passing; maximum reported private commitment was 202.03515625 MiB. The unchanged limits remain one CPU, 256 MiB, 120 seconds, 8 MiB work output and one attempt. The native incident was a parent startup failure with no bounded-worker receipt, not a thirtieth completed job.

Catalogue v19 verifies all 566 previous assets unchanged and binds 18 new arrays: five support arrays, twelve numerical batches and one complete summit table. It retains 584 assets / 433,025,140 bytes: 434 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. Both original input hashes remain unchanged. The source and configuration snapshots remain immutable. This verifies local integrity, not an independent backup.

Contract v70 preserves all prior approvals and fields. Continue expanded lone-upland, regional and island numerical passes, then exact source-pass donor inheritance, family blending, stamp-base rise and current datum carry. Serialize the four approved northern fixed-water cells into the actual source assembler. Then complete D47 numerical preparation, all 51 whole fitting groups, actual growth, receiving carving, final joins and hydrological prerequisites. Keep the earlier raw/pass ceiling findings through the actual driver guard. No visual decision is pending; terrain adoption and solve_ready remain false, and the goal is active.

## SI-148: complete lone-upland numerical source fields

The original 66 accepted global clusters contain 1,923,671 cells. Applying the actual source eligibility after fjord assignment leaves 671,854 lone-upland cells: 58,999 class 6 and 612,855 class 12. One sparse support array retains every native cell and original global candidate ID. Three numerical parts (250,000, 250,000 and 171,854 cells) retain all ten varying fields, including source shape/erodibility/start, group/mean/peak, family, membership, original summit envelope and nearest-lone donor. Constant initiation area is 12 km2, diffusion multiplier 1, upland type 2; ceiling aliases peak. Source lc_k is 3.

The actual C29 equations run with the retained 45 km membership smoothing, original 80 km range bridges, 60 km maximum-filter summit support and 20 km envelope smoothing. The topmap uses original whole-component reference peaks: the earlier fjord target assignment does not mutate lone_top9. Source ordering is preserved. The complete eligible global membership maximum is independently recovered exactly: 0.9481112957000732. The farthest nearest-lone query is 57.55866572463264 native pixels, with every context proven complete. Prior contact fields replay exactly.

Independent verification scans the original whole class/lake/protection/district grids, reconstructs every eligible cell and original group, derives whole-component peaks from the original reference array, and evaluates geometry on differently sized 96-cell tiles using packed original class planes. Every nearest-lone donor/family, membership value and summit envelope matches exactly. Separately written equations and direct-coordinate native noise reproduce every numerical field with zero measured error. All 45 checks pass across the three parts; the minimum independent omitted-context clearance is 87.43810853718503 pixels. Seven serial bounded jobs pass without any worker failure or new native incident.

## SI-149: diagnostic precision correction

An inspection of the numerical geometry exposed a reporting-only bug in the v70 PowerShell summary and its matching delivery reduction. An integer-zero accumulator made Math.Max select integer arithmetic, rounding the reported maximum fjord water distance to 298 pixels. The original immutable batch records hold the true maximum, 298.37727795527593 pixels. The numerical producer, proof contexts and independent verifier used those original floating-point values and are unchanged.

Contract v71 corrects only that current diagnostic field; v70 and the original summary code/receipt remain historical evidence. New reductions explicitly cast both arguments to double, and the delivery independently checks the fractional result. A draft console-only lone summary was caught for the same reason before being saved; its correct global maximum and distance are reported in SI-148. A console-only job-list inspection also caught an inline string/array precedence error; it created no files or jobs, and separate scalar strings corrected it. No numerical output, approved geography, solver parameter or source equation changed.

## SI-150: lone-upland checkpoint and continuation

All seven bounded jobs are terminal, passing and retain the one-CPU/256 MiB/120-second/8 MiB/one-attempt policy. Maximum reported private commitment is 208.578125 MiB. No runtime installation or resource limit changed. The three earlier native faults remain unresolved, with their preserved recovery evidence and stop-on-fault policy.

Catalogue v20 confirms all 584 previous assets unchanged and four new arrays (one support and three numerical parts): 588 assets / 451,485,617 bytes, comprising 438 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. Both original input hashes and immutable source/configuration snapshots remain intact. This is local integrity verification, not a verified independent backup.

Contract v71 retains all prior rulings and evidence except the explicit one-field diagnostic correction above. Next complete original regional and island numerical passes, exact source-pass inheritance, final family blend, stamp-base rise and current datum/fixed-water carry. Actual D47 numerical preparation, 51-group fitting, terrain growth/carving, final joins and hydrology remain. No visual decision is pending; terrain adoption and solve_ready remain false, and the goal remains active.

## SI-151: regional support packing correction

The first support export refused a two-cell-aligned region bbox because it assumed eight-cell alignment for packed bits. No arrays were written. The failed v1 receipt, source and configuration remain retained. Export v2 pads the left/right bits before packing without moving any cell or altering the region. An independent full-width strip merge reconstructs the original maximum-membership winner and source eligibility, verifying all 1,903,615 cells and complete smoothing-support bits. Five support checks pass.

## SI-152: complete regional numerical source fields

All eight regions are retained in original source order, with groups 40001 through 40008. Ten numerical parts contain the complete region membership, original summit envelope, nearest-lone donor/family, prior lone-upland overlap, source shape/erodibility/start and group/mean/peak. The actual C29 target equations and original convex overlap blend run with whole reference component peaks and globally normalized noise. Constant initiation area is 12 km2, diffusion multiplier 1, upland type 2; ceiling aliases peak. Later island fields preserve regional precedence.

Independent verification recomputes original whole-component peaks, maximum-winning regional parameters, complete envelope contexts on differently sized tiles, original full-class nearest-lone EDT for every donor including ties, native-coordinate noise and separately written equations. All 160 checks pass. The largest source-shape difference is 7.450580596923828e-9 in part 7, below the original 1e-6 tolerance; all other measured fields match exactly. Prior contact witnesses remain exact. Producer tie contexts enclose each query and all equally nearest sites; the independent full-radius EDT verifies the original tie choice rather than accepting an arbitrary tree winner.

## SI-153: complete regional mountain-prominence rule

The actual original C29 loop evaluates every complete lone component against its full three-cell regional ring and the blended regional peak targets. All 252 mountain targets remain retained. Eighty-one touch regions; only component 148 needs a raise: its 30 cells receive 1,753.6484375 m instead of 314.1735534667969 m. The regional ring p90 is 1,653.6484375 m; the source's existing 100 m prominence floor exceeds this component's 1.677459716796875 m reference relief. This is the standing R100-5 source rule, not a new terrain decision or final summit height after base rise/growth.

Fourteen independent checks reconstruct bounds from actual component membership, the ring with a seven-cell maximum filter, the edge with explicit four-neighbour comparisons and the original reference-height formula. Every saved target and diagnostic matches exactly. Noncontact ring diagnostics are deliberately NaN; all target heights are finite. Final island peak overrides, base rise and datum carry still remain.

## SI-154: fourth runtime incident and explicit recovery

The sixth independent verifier aborted in its parent during SciPy import before bounded run()/worker creation. Python reported _PyEval_EvalFrameDefault: Executing a cache; Windows recorded ucrtbase.dll exception 0xc0000409, report 710991f1-5f1a-4e3f-b64c-50dc4ae4b36a. Exact Windows events and trace excerpts, original profile and already completed source batch are preserved. There was no job receipt/work folder for the aborted parent, and the serial sequence stopped. This is the fourth native/fatal incident, not a fourth access violation. Cause remains unresolved.

A fresh bounded diagnostic passed seven checks, including the fault-site documentation parser, existing JIT/physical-profile checks and cache isolation. The new v3 launcher imports numerical libraries only inside the owned bounded worker. Each worker reads source through a new empty pycache prefix with bytecode writes disabled; existing caches and installed runtime are untouched. Frozen source manifests and early worker logs remain. The unchanged numerical verifier completed parts 6-10 under explicit v2 profiles; both mountain jobs also used v3. This is an execution mitigation with observed successful runs, not proof of cache corruption, a hardware diagnosis or a runtime repair.

## SI-155: regional preservation and continuation

The first summary recorder stopped before writing any contract or documentation because it incorrectly assumed every field difference was zero. The retained v1 script records that assumption; v2 retains the actual part-7 source-shape error and the verifier's already-established tolerance. No numerical array, verifier or tolerance changed. Early commentary claiming zero differences was premature and is corrected by this record.

All 25 successful serial bounded jobs are terminal under the unchanged one-CPU/256 MiB/120-second/8 MiB/one-attempt policy. The ordinary failed packing attempt and parent runtime abort remain recorded separately. All 179 independent terrain checks and seven runtime checks pass. Catalogue v21 verifies all 588 prior assets unchanged and 13 new arrays: 601 assets / 500,897,843 bytes, comprising 451 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. Original input hashes and immutable source/config snapshots remain preserved; independent backup remains unverified.

Contract v72 keeps every prior terrain ruling and evidence field intact. Next finish original island numerical passes, source-pass inheritance, final family blend, stamp-base rise and current datum/four fixed-water controls. Actual D47 preparation, 51 whole fitting groups, growth/carving, final joins and hydrology remain. No visual decision is pending; terrain adoption and solve_ready remain false. The goal remains active.

## SI-156: complete island source support

One sparse array retains all 1,583,813 complete-body cells required by the 45 selected legacy components and 124 selected plateau-contract bodies. It binds original class/protection/free predicates, inventory and legacy IDs, final prepass ownership and prior lone-cluster membership. The original 36 plain-kept choices remain intact. All complete body counts/bboxes and 194,270 legacy / 663,130 contract source-cell totals agree with prior whole-grid ownership. Eleven independent checks use a different 31-row native scan, alternate predicate formulation and reverse sparse lone join; every value matches.

## SI-157: legacy island numerical fields

The actual C29 legacy-island numerical body runs on all 45 complete components, preserving original global bbox seed keys, whole-bbox noise normalization, original size/stamp peak caps, covariance ridge, coastal grading and seeded highland centres. All 194,270 source cells retain shape, start, group and peak; constants and the ceiling/peak alias are explicit. This original pass does not assign upl_mean or source_protect: the source assembler must retain their earlier values rather than overwrite them with zero. Nine independent checks reconstruct every field and all character/peak decisions with separately written formulas. Every measured difference is zero.

## SI-158: complete plateau-contract numerical fields

All 124 selected bodies are processed as complete islands. Sixty-five receive the original plateau recipe over 663,130 cells; 59 have fewer than three eligible contract cells because their source ownership remains with existing regions/fjords/stamps/protection. They are explicitly recorded as skipped, never silently dropped or built as another recipe. The largest complete padded bbox is 344,240 cells. It was run first under the existing limit, then the remaining source-order batches: 196,474 / 198,293 / 203,460 / 64,903 output cells. Global centroid metrics, true cell areas, seeded block centres/levels, whole-body noise normalization, core area/speck restoration, guarded 8 km taper, variable rim/coast/lowland and regional/fjord precedence remain as in the original source.

Four independent verifiers use separately written geometry and field equations, direct native seeded starts, independent area/metric access and a maximum-filter ring for core restoration. They reproduce every seeded centre, level, removed speck count, taper and saved field. All 60 checks pass with zero measured error. Shared original noise/RNG primitives and immutable constants are disclosed; the producer AST numerical loop is not reused by verification.

A console-only batch summary initially printed zero cells because a PowerShell hashtable lookup used Int32 keys against stored Int64 keys. The batch generator itself used the original label type, and its profile body lists were correct. String-normalized keys yielded the actual counts above before the remaining jobs launched. No profile, array or numerical job was changed. A draft support exporter also had its prior-lone payload key corrected to candidate_component before its first execution; no failed numerical attempt resulted.

## SI-159: island checkpoint and source-assembly boundary

All 12 serial bounded jobs passed with no new runtime fault or worker failure. Eighty independent checks pass. Catalogue v22 verifies all 601 previous assets unchanged and six new arrays: 607 assets / 515,508,969 bytes, comprising 457 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. Both original input identities and all source/config snapshots are retained. The fourth runtime incident remains undiagnosed; v3 worker-only imports and isolated cache lookup continue under the same limits. Integrity verification is not an independent backup.

Contract v73 preserves all prior rulings and evidence. All major original source-assignment families are now retained, but their final assembly is still required: exact pass donors, final family blend, whole-component base rise and current lake/flowing-body datum carry including the four physical fixed-water cells. Actual D47 preparation, 51 whole fitting groups, growth/carving, final joins, hydrology and cross-plate transfer proof remain. Do not treat these source arrays as final terrain or hydraulic certification. No visual decision is pending; the goal remains active.

## SI-160: complete background family lookup

The original native family warp is streamed over all 62,029,824 LP cells with the original padded Y-then-X random order, Gaussian context and previously verified whole-native normalization. Only the compact byte family lookup is retained; glacial blocks stay unwarped. All 698,576 saved margin witnesses match both displacement axes exactly. Whole-native moments agree within 2e-15. Eight independent checks reconstruct block lookup from earlier warp arrays, compare five full saved windows, scan every output byte with a different strip height and confirm that the corrected run's payload is byte-identical to the retained first attempt. This supplies fixed background context as well as active source areas.

## SI-161: source assembly and all exact pass donors

The reusable prefix reader applies 50 saved assignments in original C29 order, including complete mountain-target tables. It retains upl_mean through the legacy island pass, reconstructs the full merged regional m/id control outside source-eligible cells and preserves original native-edge outlet semantics. Fifty-family-layer samples, global distributed/boundary queries, five complete 128-by-128 windows and two contact samples total 148,585 unique native points. All 17 comparable earlier fields agree exactly in each window/contact sample.

All 47 released passes / 10,029 cells and their exact prepass donors are included and saved separately. Thirty-four independent checks resolve each field backwards from its last source assignment, independently scan native inputs and sample pass starts through map_coordinates instead of the producer's affine strips. All fields agree exactly. Across the complete set, 856 pass starts exceed their copied source ceiling; the earlier 38 count covered only contact domains. This is inherited source behavior, not a reason to clamp source starts. Preserve actual D47 max(ceiling,z_start+1) after its overrides; driver preparation remains unrun.

## SI-162: reusable final blend and mountain-base reader

The final reader resolves bounded native rectangles through 12 km family blending and the original 10 km-near / 5 km-smooth stamp-base rise. A 34-cell context follows a triangle-inequality bound on every needed nearest donor, with explicit measured clearance against omitted sources. Only real native edges reflect; query edges never become outlets. The rise is added to start and ceiling together, with the sole 8,424 m planetary cap and lone_target updated from the resulting ceiling.

Seven saved 80-by-80 cores (44,800 cells) reproduce every comparable field from the earlier certified source cores exactly. Another 224 checks reconstruct each result with a 47-cell context, separable float64 filters and independently written rise/cap equations. Every saved field matches exactly and no crop-created outlet appears. The pre-blend reader is deliberately reused as already verified input access, not presented as an independent source generator. These are source-reader/core proofs; current datum carry and full driver/fitting-domain serialization remain.

## SI-163: retained implementation issues and fixes

The first background job completed all numerical checks and wrote its payload, then failed JSON serialization of a NumPy boolean/count. Explicit v2 casts reporting scalars to native Python types; numerical bytes are identical. The failed receipt and payload are retained. Sandbox execution initially denied starting Python before any worker existed; the scoped authorized bounded launch succeeded. No resource limit changed.

A drafted independent verifier inadvertently reused the old verify_carrand_source_prefix_v1.py name, and its launch was refused because the 11 October receipt already existed. No new worker or evidence overwrite occurred. The new draft was preserved as verify_carrand_assembled_prefix_v1.py; the old used script was restored byte-for-byte from its immutable source-store copy (sha256 2668cc67b2962bfcc83d4638de01f07e989e7d842720bea3093aefa3456254af) before the fresh verification launch. The attempted profile text and correction are retained in carrand_assembly_name_collision_v1.json. The unused colliding profile now explicitly records the refusal and binds the distinct source. Subsequent tools/profiles were checked for existing names before creation. The first summary recorder also stopped before any contract/document write because an empty property collection returned null rather than numeric zero; v2 counts an explicit array and leaves numerical checks unchanged. Two inspection-only PowerShell commands encountered a null-property index and a nonexistent guessed script filename; corrected reads recovered the intended metadata without numerical changes.

## SI-164: assembly preservation and next boundary

Six successful serial bounded jobs and one retained ordinary reporting failure ran under the unchanged one-CPU / 256 MiB / 120-second / 8 MiB / one-attempt policy; the name collision was refused before job creation. No new native/fatal incident occurred. All 266 independent checks pass with zero measured field differences. Catalogue v23 verifies all 607 previous assets unchanged plus 11 new arrays: 618 assets / 518,193,235 bytes, comprising 468 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. Both original inputs and source/configuration snapshots remain intact. Integrity verification is not an independent backup.

Contract v74 preserves all prior geography and evidence. Next carry the current separate lakes/flowing waters and four northern physical fixed-water cells through this assembled source, serialize complete needed driver/fitting support, and run actual D47 preparation, 51 whole fitting groups, growth/carving and later-stage joins. Catchments, forcing, system water ledgers, hydraulics and transfer proof on another plate remain downstream. No visual decision is pending; terrain_adopted and solve_ready remain false and the goal stays active.

## SI-165: complete registered raise support

The earlier regional crop [1120,3424,2100,4860] truncated the original registered mask [1150,3424,2088,4885], omitting 856 left-edge and 6,575 right-edge raised cells. The crop also could not supply the whole existing 32-cell exterior taper. The original inventory registration, mask and current calibrated controls remain authoritative; no new geography is inferred.

The registered datum reader queries the entire original mask with a complete finite halo, returning zero beyond its support. It retains the earlier nearest-edge bilinear coarse interpolation and exact native control residuals. Both contact domains' target, baseline and blend arrays remain bit-exact. The saved support spans [1118,3456,2056,4917]: 3,424,585 original raised cells, 274,879 transition cells and 2,989,554 zero cells. All 6,689,018 cells independently match direct KD-tree distances to the original mask perimeter exactly. This is datum support; land/water eligibility remains separate.

## SI-166: actual fixed-water source preparation

All four current wet intersections of the complete northern source domain are serialized at row 1545, columns 4564 through 4567. Their original float64 surfaces (407.254181 through 406.648504 m), beds (397.572389 through 396.966712 m) and reader depths (9.681792 m) remain separate. Source/reference starts use their normal float32 precision. Production lake ID is zero; flowing body code 2014 is retained.

The actual saral_driver_controls adapter removes all four from ownership, makes uplift zero, retains their routing base levels and physical outlet/trunk semantics, and restores fixed heights exactly. The source's relative terrain fields remain unchanged. These sparse physical controls join the complete movable source; this preparation does not stand in for full D47 preparation or terrain growth. The water export's legacy check label depths_exact uses an explicitly coded 1e-12 m arithmetic tolerance for surface-minus-bed; direct reader depth values themselves are preserved exactly.

## SI-167: bounded source allocation repaired with saved passes

The first complete-source pilot hit the existing memory cap while allocating the 120 MiB finest pass-noise coefficient lattice. NumPy raised an ordinary allocation exception, the job exited cleanly after saving its first source tile. This is not a new native/fatal incident. The requested resource limits remain unchanged. The partial tile is byte-identical to the corresponding completed v2 tile; both are retained. Catalogue v24 initially recorded this extra file without a producer binding. Its explicit counterpart binding and a complete v25 re-audit close that catalogue gap.

All 10,029 exact pass starts were already retained and independently reconstructed in v74. Prefix reader v2 consumes those saved values, with the same global pass indices and donors, instead of regenerating the noise lattice. Final source reader v2 changes only that input reader. Every field of all 148,585 prefix witnesses and all seven finished cores (44,800 cells) matches v1 exactly. The revised first export passed at 155.84375 MiB. Its 19 follow-on parts ran serially, stopping on any failure, without automatic retry.

The first complete-blend verifier separately failed because it called a NumPy private header helper unavailable in this runtime. Version 2 uses the public v1 header reader and passed; both versions and receipts are retained. Inspection-only missing-file lookups changed no evidence. No dependency install, cache repair, limit increase or original input edit occurred.

## SI-168: complete northern movable-source arrays

The current physical reader was evaluated at every one of the group's 2,383,909 movable source cells. None intersects current water, break islands, Saral bank/valley priority or a finite reader floor. Registered scaffold/northern shore floors are still applied separately during carry. The four removed water cells remain in their separate fixed source pack.

Twenty bounded exports retain all movable source fields in 96 registered native tiles, including datum-adjusted absolute targets, references, unchanged relative process/ownership fields, explicit native indices and shore minima. The whole-group verifier reloads every tile, proves exact membership with no omissions/duplicates, checks every relative-field byte hash against its pre-carry source, and verifies saved heights/floors and the four fixed controls. No tile boundary is made into an outlet and no local terrain evolution is represented as whole-group growth.

## SI-169: preservation and continuation boundary

Contract v75 records this complete movable-source milestone. Twenty-eight serial jobs pass under unchanged one-CPU / 256 MiB / 120-second / 8 MiB limits; the two ordinary failed jobs are retained, and no new native fault occurred. Catalogue v25 verifies all 618 previous assets unchanged and retains 101 new arrays, for 719 total assets. Source/configuration snapshots, original inputs and failed attempts remain intact; independent backup remains unverified.

Next reuse these source arrays and cached-pass readers for complete driver background/boundary fields and the remaining whole fitting support. Actual D47 preparation, all 51 whole fitting groups, growth/carving and later joins remain. Complete the other system areas' source priorities, catchments, forcing, water ledgers, hydraulics and transfer proof. No visual decision is pending; terrain_adopted and solve_ready remain false. The user's continuous-work direction remains in force.

## SI-170: actual full-group driver resource boundary

V75 made concrete progress: all 2,383,909 movable source cells, their current datums and four fixed-water cells are preserved. The next inspection derives the actual D47 tile from complete membership and the driver's 24-cell held buffer: [104,1730,64,4828], shape 1,626 by 4,764, 7,746,264 cells. This connected group must not be replaced by independent crop solves, which would introduce different drainage boundaries.

The actual geom_from_affine body from erosion v4 was executed on two tiny grids, tracing distinct live NumPy storage at its return. Both show 24 bytes per cell in returned geometry and 72 live bytes per cell during construction. The mandatory driver job inputs add at least 23 bytes per cell. Thus mandatory inputs plus returned geometry alone require 347.208 MiB; geometry construction plus those inputs requires at least 701.804 MiB. Both exclude Python/NumPy/Numba, fixed/prepared arrays, expression temporaries, resampling, the erosion engine, fits and compression. This is a proved lower bound, not a measured full-job peak. No full-tile allocation or growth was attempted.

A read-only GlobalMemoryStatusEx observation reports roughly 63.7 GiB physical RAM, 41.0 GiB available, and 35% memory load. An earlier sandbox CIM inventory read was denied; the bounded Windows memory-status call succeeded. Host availability is a momentary observation and does not diagnose the four earlier native/fatal incidents.

The proposed policy allows at most 4 GiB private commitment and 128 MiB output for measured northern full-group pilots, retaining one CPU, serial jobs, 120-second deadlines, one attempt, stop-on-failure and preservation. It starts with real full-tile geometry, then one actual growth step only after complete preparation, and recovery/constraint checks before further chunks. The proposed ceiling is not a claim that the solver has been measured to fit. The 128 MiB output proposal accommodates full native height checkpoints (29.55 MiB each before compression); the old 8 MiB limit cannot be assumed sufficient.

The original operating policy remains unchanged. A concrete author choice is pending between this scoped larger pilot and retaining current limits with a new globally coupled streamed implementation. No larger job, install or geography change is authorized by the preflight. All v75 source arrays remain valid. The task is unfinished, and no completion or blocked status is claimed on this first resource decision.

## SI-171: scoped policy approved; original full geometry measured

The author replied "Approved" to the exact pending 4 GiB memory / 128 MiB output proposal. Approval v1 and scoped policy v1 preserve one CPU, serial jobs, 120-second deadlines, one attempt and stop-on-failure. The ordinary 256 MiB / 8 MiB policy is byte-identical. Launcher v2 and bounded runner v3 validate the exact proposal/approval and use the same exclusive host lock and worker-only numerical imports.

Two pre-job setup errors were found and corrected without a numerical launch: the runner patch assumed CRLF while its source uses LF; then source snapshots rejected JSON approval/configuration files. Setup v2 fixes the line-ending anchor; runner v3 separates Python source and JSON configuration snapshots. All attempted sources and the empty first work folder remain. A sandbox Python launch was denied before execution; the scoped escalated launch was approved. No native fault occurred.

The actual original geom_from_affine body on [104,1730,64,4828] (1,626 x 4,764; 7,746,264 cells) passed in 2.288 seconds, with a reported peak job commitment of 622.051 MiB. A separate ordinary-budget verifier reconstructed every byte of all five geometry fields in analytic strips and checked policy rejection cases. This measures geometry alone, not input/preparation/solver memory. Actual cell lengths are 2.246174 km north-south and median 0.756616 km east-west; fiso=2.968708. The inherited fine-mode driver therefore resamples to 4,827 x 4,764 (22,995,828 cells). Geometry was transient and fingerprinted as explicitly proposed; no terrain array was overwritten.

## SI-172: full background inventory exposed fixed break-island cells

The full actual tile contains 5,362,355 background cells in addition to the preserved 2,383,909 movable cells. Sampling every tile cell found 276,483 current water cells and 155 accepted island cells, with no Saral bank/valley-control overlap and no physical controls in the movable mask. The initial inventory's no-islands assumption failed; its complete physical-control payload and failed receipt remain.

Plan v2 independently replayed all 155 island controls and specified their source integration: retain the accepted solid elevation as source/reference, assign dry class 12 and lake ID zero, protect the cells and keep them outside the movable solve. The existing dry-fixed-land driver flag carries these islands; its technical name saral_fixed_bank does not make them Saral banks. The inherited class/IDs/reference remain in legacy fields. Current water surfaces stay separate from float64 bed/depth fields; flowing reaches do not acquire lake IDs. No coast, island terrain, water surface or bed design was changed.

## SI-173: every native source cell preserved and checked

All 42 background exports passed under the original limits, taking 292.277 seconds in total; the maximum per-job peak was 206.992 MiB. The 168 new background tiles cover 5,362,355 cells and reuse all 96 prior movable tiles. Complete source payloads total 147,453,689 bytes. The background includes 158,972 current plain cells, 48,678 datum-shifted feature cells and 5,975 finite shore-floor cells.

Independent verification passes 2,024 checks: exact complement membership and no duplicates/gaps over the entire 7,746,264-cell tile; registration and finite starts/references; every fixed water/island source and physical value; dry island classification/protection; every production lake ID; held flags; all shore floors. Catalogue v26 verifies all 719 prior assets unchanged and 169 new NPZ containers (one inventory control plus 168 background tiles): 888 retained assets, 671,137,757 bytes, all producer-bound. Both original inputs remain exact. Independent backup is still unverified.

This completes native source serialization for this northern connected tile. It does not complete D47's pre-growth transforms, globally normalized noise, whole-group statistics/fits, fine resampling, growth, physical carving or hydrology. Reuse these arrays, rather than repeat source reconstruction.

## SI-174: actual fine-grid allocation boundary and checkpoint mismatch

Two tiny synthetic allocation witnesses execute the original _tile_job, exact-growth state and D8 engine Python bodies; Numba decorators are removed only for these tiny witnesses. Execution stops immediately before sediment routing. Recursive array-root deduplication over the tile, growth-state and engine frames gives the same 56 bytes per native cell plus 200 bytes per model cell in both sizes. The source-bound lower limit for the actual tile is 4.687305897 GiB before runtime/JIT, outer preparation arrays, one-dimensional resampling arrays, kernel-internal buffers, sediment/diffusion temporaries or checkpoint compression. No full fine-grid solve was launched. This is a live-array lower bound, not a measured solver peak; the synthetic values are not terrain products.

The exact model float64 checkpoint is 183,966,624 bytes (175.444 MiB) before compression. The current growth helper also hardcodes an 8 MiB blob cap, regardless of the launcher output budget. Both require explicit treatment before growth. The scoped 4 GiB authorization remains valid but cannot accommodate this unchanged solve. A new, inactive proposal requests 8 GiB memory / 256 MiB output for measured preparation/resampling and single-step/recovery pilots, with every other operating bound unchanged. The alternative keeps 4 GiB / 128 MiB and repairs memory lifetimes/serialization, with equivalence proof. Neither option changes connected drainage, resolution or approved geography. Eight GiB is not a guarantee of solver peak or completion within 120 seconds.

Before growth: finish numerical D47 preparation and global/whole-group statistics; version the journal's blob limit; measure resampling; then one actual whole-group step and independent fixed-cell/floor/signature/recovery checks. Continue preservation of all attempts. The new resource choice is pending; no 8 GiB job, terrain adoption or hydrology result is claimed.

Delivery audit correction: v1 incorrectly required exit code 1 for the failed background inventory. That worker completed normally with exit code 0 while explicitly reporting passed=false; its parent launcher returned failure. Delivery v2 checks both recorded layers correctly. The original failed inventory is unchanged and remains failed; this was a metadata-audit assumption, not a numerical or native failure.


## SI-175: four-core / 12 GB resource direction enforced

The author: "Max memory allocation can be as high as 4 cores and 12 gb mem". Approval v2 and scoped policy v2 bind this exact direction, conservatively interpreting GB as 12,000,000,000 bytes (about 11.176 GiB). The worker's OS affinity has four slots. Jobs stay serial; numerical library threads remain one for deterministic arithmetic; the 120-second deadline, one attempt, no automatic retry, stop-on-failure and previously approved 128 MiB output ceiling remain. The ordinary 256 MiB / 8 MiB policy is byte-identical. The old inactive 8 GiB / 256 MiB proposal is historical; the current CPU/RAM question is resolved and must not be asked again.

Launcher v3 validates exact authorization and named prerequisite receipts bound to their actual controls. It rejects wrong scope, unknown phases and premature growth. Source inventory cannot masquerade as completed numerical driver preparation; actual growth requires preparation, full resampling and checkpoint-recovery evidence. Applied memory/affinity limits, peak usage and terminal zero-process accounting are checked again at delivery. This is resource authorization, not new geography or world rollout approval.

## SI-176: explicit checkpoint size and exact fresh-process recovery

Growth-state helper v3 permits an explicit blob ceiling up to 126 MiB, reserving 2 MiB within the existing output cap. Its default 8 MiB path delegates to untouched helper v2. Actual tiny erosion-engine witnesses retain exactly the original terrain and signature on that default path; the extended path preserves the same terrain. After deliberate exit at step one, a fresh bounded process copies the immutable journal to a fresh continuation root, resumes to step two and matches uninterrupted reference terrain exactly. The original interrupted attempt remains unchanged. A separately saved approximately 9 MiB random float64 state proves the larger blob path and bit-exact fresh-process decoding; the old reader still rejects it at its own old cap. This synthetic state is checkpoint evidence, not terrain.

The full northern fine-grid state is still 175.444 MiB before compression. These proofs do not promise that its evolved checkpoint or multiple retained commits fit the output ceiling. Measure actual compressed size and cumulative output before extending growth. The per-job output supervisor remains active. No deletion, rolling replacement or silent float32 checkpoint substitution is introduced.

## SI-177: original connected-group ownership and preparation inventory

The complete 7,746,264-cell preserved source reassembles successfully. The first inventory incorrectly compared all eligible domain cells inside the buffered rectangle with the selected group's ownership. Its assertion failed normally; the worker error, receipt and produced mask remain. v2 applies the original four-pixel distance dilation and eight-connected grouping: the group containing saved ownership has exactly 2,383,909 cells; another 629,200 eligible cells in the tile belong to unrelated groups and remain held by this tile's solve. No source membership was enlarged or discarded.

v3 also corrects an optional diagnostic that incorrectly limited family roughness to class 4. The original driver mask includes 2,405 family-5 cells in the selected group, requiring its 12/6/3 km start-relief noise. v2's ownership proof remains valid; its zero family-5 diagnostic is superseded. The source preserves all 276,638 fixed water/island cells and 1,555 movable dry-floor cells. Numerical preparation must still use current physical-water membership (including the removed barrier), dry island priority, complete smoothing/nearest-donor context and whole-group/stamp statistics. Source floor compliance is not a proof of floor-aware actual erosion.

## SI-178: original globally normalized driver fields preserved

Eight actual original cearoi_noise_v1.value_noise fields were evaluated on the complete 7,572 x 8,192 LP grid, each with its inherited keys, octave count and full-sheet mean-cell scale. The original driver's second float32 mean/std normalization uses the entire returned field. Saved exact float32 support is [0,1826,0,4924], containing the northern tile and surrounding preparation context. Fields: fjord plateau 25/8 km, broad fjord warp 60 km, type-2 upland 12/4 km, family relief 12/6/3 km. Full-sheet temporary fingerprints, global normalization values, source identities, all retained support arrays and exact serialization readback are recorded. This removes local-normalization substitution for these driver fields; no new seed or design is chosen.

The first dependency setup command encountered PowerShell comma/concatenation precedence, combining three filenames. No worker launched. Setup v2 parenthesizes each path; the attempted script remains. Each numerical field job passed once, well within the 120-second / 12 GB / 128 MiB limits. These fields are pre-growth inputs, not finished terrain. Source neighborhoods, whole reductions, dry-floor-aware resampling/evolution, whole fits, subsequent terrain stages and hydrology remain. Catalogue v27 verifies every prior asset plus all new successful and failed arrays/checkpoint blobs; an independent backup is still not verified.

## SI-179: physical-water and island routing precedence

The saved source correctly held accepted bed/island elevations but retained 155 legacy sea-outlet flags on the raised islands. The removed barrier contributes another 143 physical-water cells absent from the old class-only water mask. The nonmutating driver adapter uses (legacy water OR current physical water) AND NOT island; protection adds current water/islands and fixed source cells; outlets add current water and exclude islands. All 298 routing/class-priority corrections are saved. Earlier source arrays remain byte-identical. Islands remain land and the approved channel stays open.

## SI-180: complete preparation context and nearest-water repair

Seven serial jobs save 52 additional source tiles / 1,244,960 cells around the original 7,746,264-cell driver rectangle. Support [0,1826,0,4924] reaches true top/left sheet edges and supplies the full 59+20-pixel Gaussian dependency reach. Whole lone/hill components and required upland-clock donors are complete. Every held pass's conservative effect rectangle lies outside the entire support. Needed type-3 islands' full global membership lies within it, preserving their maximum-uplift reduction. None of this expands ownership.

The first nearest-water proof failed for 10,857 required cells: a fixed 96-cell source halo is insufficient for a nonlocal nearest-water operation. That failed geometry result is retained. A water-only search extends to [0,2210,0,5308], sampling 2,739,456 additional cells and finding 132,039 additional physical-water cells. Every needed donor then has strict clearance from unknown exterior cells; minimum 12.8549342 pixels. The original full-sheet-normalized stamp-density field and eight original noise inputs remain unchanged.

## SI-181: original numerical driver preparation completed and replayed

The adapter executes D47's actual transient-upland preparation statements, with certified global noise/density/donor operands. It retains plateau hill bases and lifted ceilings, lone cones, clocks, regional settings, family relief and widened hill headroom. Unrelated eligible buffer cells are prepared as held context; selected ownership stays exactly 2,383,909. All fixed water/island native heights and 1,555 movable dry-floor constraints are preserved. Six primary arrays reproduced bit-for-bit in a fresh process; the remaining prepared fields, masks and fit references are saved separately. Independent verification accepts both immutable halves.

Four failed attempts are retained: v1 expected a byte-count key absent from a historical hash-only partition binding; v2 extracted a path constant requiring PROJECT outside the numerical block; v3 completed numerics but incorrectly gated pre-growth heights against final-fitting ceilings; v4 attempted to hash a noncontiguous mask view. Successive source versions repair the binding, extraction, gate standing and serialization respectively. No original source or computed primary height was patched.

The v3 diagnostic found 124,570 pre-growth class-5 cells above local target ceilings (99,248 owned). D47's component cone uses a component maximum against locally varying targets. The original _grow passes no ceiling to the erosion engine; these ceilings apply during the later fit. Therefore this is recorded as a mandatory final-fit check, not silently clamped before erosion and not claimed resolved. The v3 numerical payload is retained and accepted only through the subsequent exact replay and independent verification.

## SI-182: full fine grid and return-safe shoreline bounds

The original fine path yields 4,827 x 4,764 = 22,995,828 model cells, 7,076,948 owned. Its complete geometry is computed and independently reproduced by the original geometry function in strips. K/D/U/area-threshold interpolation is independently checked for every cell. The 99.795% upland tile follows the inherited 300-step schedule, doubles only upland-clock coefficients, and disables early convergence stopping. The first combined coefficient bundle failed its pre-write 124 MiB guard; it wrote no array. Four separate serial jobs preserve the exact arrays under the unchanged 128 MiB output limit.

All 1,555 native shore minimums already survive the initial round trip, with at least 42.5447 m slack. The floor adapter distributes each cell's permitted removal through the positive Gaussian/linear return weights, including held-cell contributions. Taking the strongest overlapping bound gives 9,412 constrained model cells; no starting height is raised. The actual SciPy return from the simultaneous limiting surface, including final float32 conversion, passes every native bound. These bounds must be enforced within incision and conservative diffusion. A post-hoc native height clamp is not the implementation.

## SI-183: compiled conservative erosion and active-floor recovery

Serial compiled incision and face-volume diffusion match the earlier Python/NumPy floor oracle; the active-floor engine's float32 result is exact on the witness. Multiple outgoing faces share each donor's available material; equal opposite face volumes conserve mass, protection holds, and limiting is exercised. The no-floor path delegates to the inherited engine and is bit-exact. There is no fastmath, parallel reduction or new installation.

Growth-state v4 binds the floor into the exact signature while retaining the previous no-floor default path. A fresh bounded process copies only the preserved step-one journal record and its blob, continues the actual active-floor engine, and matches uninterrupted float64 state, initial pit baseline and crest history exactly. Original journals remain unchanged. This is a small witness, not yet full northern recovery. Full-size continuation must also respect the 128 MiB per-job output ceiling without deleting previous states.

## SI-184: first actual whole-group step reached the wall limit

All named prerequisite gates passed before dispatch: complete native source, full numerical preparation, full fine resampling and exact active-floor recovery. The actual full 23-million-cell input was loaded; its geometry hashes match; the inherited stability calculation schedules 486 diffusion substeps (minimum model step 0.377553 km, maximum D 0.69). The one-step attempt reached the retained 120-second wall limit. Supervisor receipt: exit 124 / Wall limit, 120.3772 seconds, peak private commitment 6,568,112,128 bytes, zero active processes, no changed inputs. No completed erosion checkpoint was published. The last completed phase record is preflight; the interrupted operator is not instrumented, so no exact diffusion progress is claimed.

All outputs and source snapshots are retained. No automatic retry or larger runtime was launched. The inactive proposal requests only 120 -> 600 seconds per scoped job; four cores, 12 decimal GB, serial execution, 128 MiB output, one attempt and stop-on-failure remain. The concrete next job measures one full step and its float64 checkpoint, followed by full-size fresh recovery before extended growth. If the author keeps 120 seconds, an exact internal-phase checkpoint adapter needs separate implementation and proof. Ten minutes is a measurement ceiling, not a predicted completion time.

## SI-185: complete preservation and current handoff

Catalogue v28 independently verifies 979 producer-bound assets / 1,225,180,393 bytes: 813 array containers, 100 checkpoint blobs and 66 images. All 910 prior assets and both original inputs are unchanged. This includes failed computations and small recovery journals; the refused oversized bundle produced no numerical file. No live job or new native fault remains. Independent backup is not verified.

Contract v79 is the current standing. Completed: full native preparation, fine-grid data/geometry and conservative floor/recovery witnesses. Pending: wall-time choice, first full step and full-size recovery, remaining evolution, whole connected fits and final local ceilings, subsequent terrain/carving stages, author plates and hydrology. No new geography or plate has been accepted by these numerical gates.
Delivery validation note: the first delivery script incorrectly assumed every failed numerical gate has a nonzero worker exit. The bounded wrapper correctly reports semantic failure even when a worker returns normally with passed=false. Delivery v2 accepts and records that distinction, while still rejecting unexpected exits, live workers, mutated inputs and resource violations. Final validation: 20 passing jobs, six ordinary semantic/setup failures and one full-grid timeout; 16,428 references checked and 101 prior contract fields unchanged.


## SI-186: author approves the ten-minute limit and earlier output proposal

The delayed answer 'Approve 8 GiB / 256 MiB pilots (Recommended)' resolves the old output proposal. The separately stated ceiling of four cores and 12 decimal GB remains. The subsequent 'update time limit' answers the concrete 600-second proposal. Approval/policy v3 preserve both replies and their provenance; the original proposals remain unchanged historical records. Launcher v4 validates exact approvals, prerequisites and limits. The first fresh profile differs only in its policy binding, retaining the exact worker, numerical signature and inputs. Ordinary policy is unchanged. An initial sandbox Python syntax launch was denied before execution; the approved bounded launches used escalation. No automatic approval review rejected them.

## SI-187: first full northern step and fresh-process recovery pass

The 22,995,828-cell step completed in 244.006221200001 seconds, with peak 6567895040 bytes. Its exact float64 checkpoint is 75,189,190 bytes; nine checks pass, including all held cells and all 1,555 native shore limits after original return filtering. Minimum native margin is 37.3781128 m. Internal limiting was exercised at 61 incision cells and 13 diffusion faces. The rounded sediment balance is zero and diffusion volume residual is 1.52587890625e-5 m km2. The ledger records 7,009 new pits; raw growth is not final drainage integrity or hydraulic certification.

Fresh recovery passes 23 checks in 8.95585299999948 seconds. It executes the original signed state adapter through entry to the next erosion call and compares every float64 cell, original pit baseline, retained history and all numerical operands. It does not itself execute a second step; the following actual continuation supplies that separate evidence. No original array or checkpoint is modified.

## SI-188: bounded journal continuation and retained metadata failure

Copying an ever-growing journal would eventually exceed per-job output limits and the old 256-entry journal limit. Each fresh segment instead seeds the exact parent blob, retains its global step, original pits, full history, ledger and signature, and records a hash-bound link to the untouched parent commit. Local sequence numbers restart at one; no previous state is deleted. Every commit reserves space for existing output, temporary/published hardlink names and metadata before publication. The original numerical engine and state adapter are unchanged.

The first small segmentation proof failed on a duplicate parent-sidecar filename at the second segment. Helper v2 puts the sidecar inside its own segment directory. Failed v1 journals remain intact. Corrected v2 matches three uninterrupted reference steps bit-for-bit in float64, original pits, crest history, ledgers, signature and final output. This is a bookkeeping fix, not a numerical change.

The actual full-size second step completed in 242.279577900001 seconds with peak 6565654528 bytes and 150513055 bytes of final output. It explicitly hashes the recovered state at the real next-step engine call, advances exactly one inherited step, and retains the complete previous histories. All 15 checks pass, including native shore margin 23.6854248046875 m and conservation. Its checkpoint is 75198939 bytes. Completed raw steps: 2 of 300; whole fits and final local ceilings remain mandatory.

## SI-189: preservation and finite serial continuation

Catalogue v29 verifies 997 producer-bound assets / 1450851475 bytes. All 979 prior assets and both original inputs are unchanged; failed witness journals and all full-size checkpoint copies are included. Independent backup remains unverified. Source/configuration snapshots and receipts preserve all attempts; no new native fault occurred.

The pinned controller runs only inherited raw steps 3 through 300, serially, using one fresh bounded attempt per step. Each passing receipt and checkpoint is checked before the next dispatch. It reserves the maximum permitted output for all remaining jobs (plus disk floor), checks pinned sources, and stops on any failed execution, semantic or integrity gate. There is no automatic retry or world rollout. At the first measured cold-step rate, the remaining raw growth is roughly 20 hours; this is an extrapolation, not a completion promise. Raw-growth completion still requires whole-component fits, final ceiling/shore validation, later terrain/carving stages, author plates and hydrology. Live progress is in evidence/carrand_northern_growth_chain_v1; the static contract records the verified two-step starting point.

## SI-190: original native-return precision sequence recovered

Source inspection of D47 _tile_job lines 1288–1291 found that _grow returns float32 before the Gaussian promotes it back to float64. Previous fine-floor and full-step checks filtered the exact float64 checkpoint directly. Those checks therefore prove a slightly different return operator. The actual raw evolution and immutable float64 checkpoints remain valid and unchanged. No native terrain has yet been published from the 300-step solve.

Candidate native-return v1 executes the original six AST statements with the original float32 delivery boundary. A queued limiting-surface verifier checks every positive-weight movable contributor, both float32 boundaries and every native shore floor. Full raw-return producer and independent column-strip verifier are also prepared; both refuse incomplete 300-step growth. Source syntax and the six-statement source binding pass. Numerical verification has not run while the serial growth controller owns the numerical slot. Do not describe the precision issue as numerically resolved yet.

## SI-191: whole-fit scope must extend beyond the current tile

The existing full-fit support manifest contains 51 transitive source groups / 5,069,775 source cells over [62,3054,88,7463]. Only 14 group bounding boxes fit inside the current [104,1730,64,4828] tile; 37 extend beyond it. This is a metadata containment result, not a claim that the 14 are fully owned, grown or ready to fit. The earlier manifest itself explicitly excludes completed preparation/growth and other post-fit operator supports.

The next native-return output is raw terrain only. Actual full prepared-domain membership, neighbouring growth and finite/nonlocal fitting supports must be proven before whole means, percentiles, 15 km factor spreading, plateau-stamp carries, local hill scaling or lone prominence fits. Held context must not substitute for grown external group cells. Later fitting must recheck native shore constraints and final local ceilings at the actual affected scope; no final height patch is authorized as a substitute.

## SI-192: verified live continuation and preservation snapshot

Controller PID 51192 was observed live at 2026-10-12T23:33:42.0089562Z. All committed controller results through step 4 were terminal/passing and their receipt, control, commit, parent link and checkpoint bytes verified. All 997 assets from catalogue v29 and both original inputs were rehashed unchanged. The active work directory is intentionally not certified as a complete new catalogue while it is changing; the chain independently binds each completed result. No source or policy pinned by the active controller changed. Contract v81 records the exact-return finding, prepared consumers and remaining whole-system requirements. No new terrain decision or approval is pending.

## SI-193: original native-return floor proof passed

The queued return-rounding proof completed in 2.458 seconds, peak 836,259,840 bytes, with all seven checks passing. It executes D47's original return AST after the engine-delivery float32 boundary and independently evaluates every positive Gaussian/linear contribution. All 1,555 native shore floors are preserved on the simultaneous limiting surface of 9,412 model-floor cells; minimum clearance is 0.00994873046875 m. The earlier float64-direct check differs by at most 0.0001220703125 m. SI-190's proof omission is resolved without changing any growth input, raw state, floor or physical terrain choice. Full native raw return after all 300 steps has not yet run.

## SI-194: actual prepared fit membership quantified

The prepared-tile inventory passes all seven checks. Of 2,383,909 owned cells, 2,120,107 belong to 28 upland groups and 263,802 are non-upland. Twenty-three of the 51 required source groups have no owned members in this tile. Only groups 64, 65, 66, 10050 and 10052 match their complete source-plan counts. Matching counts alone are not complete prepared-domain/growth proof. For example, group 67's source bounding box fits in the tile, but 21,797 of its eligible cells are held context, not owned growth. This confirms why bounding-box containment must not admit whole means, percentiles or final fits. The saved membership payload retains every owned native index, source group/type, class and prepared clock for future joins. All whole-fit admissions remain closed.

## SI-195: safe controller boundary, timestamp guard fix and preservation

The first controller-hold helper rejected an ISO-string versus auto-parsed DateTime comparison before calling any OS process-control function. Its source is preserved. The v2 helper compares exact UTC ticks, verifies PID/start identity, and suspends only the orchestration shell. The active numerical step eight completed normally under its unchanged deadline. Both short proofs and catalogue v30 ran while the numerical slot was free. The same controller was resumed, its resume marker saved, and step nine started. No numerical worker was interrupted or retried; no active source/policy changed.

Catalogue v30 verifies 1,011 assets / 2,357,218,686 bytes: 815 array containers, 130 checkpoint blobs and 66 images, plus both original inputs. All 997 earlier assets match; all 1,011 have matching producer or prior-catalogue bindings. Audit v25 includes completed chain jobs even when their metadata was committed before the previous asset catalogue, and rejects an asset without a binding. Later live outputs are outside this stable snapshot and are verified at each chain boundary. Preservation is not an independent backup. Contract v82 records these results and the observed continued growth through step 8; final terrain and hydrology are unfinished.

## SI-196: complete source-fit growth dependencies mapped and independently checked

The producer reproduces all original full-native source-region labels, bounds, counts and first cells against the preserved streaming topology. All 5,069,775 required source fit cells are mapped to complete initial erosion regions; 2,120,107 are in the current ownership and 2,949,668 are outside it. The independent verifier reconstructs the entire missing-index set from global source groups and current ownership, then uses separate per-component Euclidean distance transforms to verify every missing member's region. Both pass all eight checks.

The 67 required initial regions contain 7,064,744 source-domain cells. Eighteen held-saddle controls touch two regions (121 and 143); their conservative contact closure adds no further initial region. Actual fixed-control exclusions and D47 saddle preparation can change final ownership/topology, so this is a source dependency inventory, not an admission to erosion. Source region 12 is the next prepared source-plan target: 1,547,312 source cells, 1,503,462 required fit cells, a conservative 4,240,800-cell buffer and no held-saddle contacts. Its queued planner has syntax/source checks only and has not run. Complete numeric context, actual driver grouping, geometry and measured solve resources remain required.

## SI-197: four apparent missing fit members are approved Falls water

Every one of the 2,949,668 missing source fit cells was sampled through the bound current terrain reader. All nine checks pass: exactly four are approved Falls water, zero are islands, and none of the remaining cells intersects a bank, valley-grade or finite reader-floor control. The four native indices equal the previously preserved northern fixed exclusions exactly. They are not missing land and must never be added to erosion or dry group statistics. No current northern land is missing; 2,949,664 nonfixed source-fit cells remain in 66 other initial regions. Registered datum and scaffold floors are separate source-assembly inputs and must still be applied; the zero reader-floor count is not a claim that those other controls are absent.

## SI-198: serial boundary, stable retention and continuing growth

The controller shell was held while step eleven's numerical worker completed normally. The dependency producer, independent verifier and approved-control classifier then ran serially under unchanged scoped bounds. Catalogue v31 verifies 1,019 assets / 2,817,735,263 bytes (817 array containers, 136 checkpoint blobs, 66 images), all with matching prior/producer bindings, plus both unchanged original inputs. The same controller resumed and step twelve started; all its pinned sources remain unchanged. Latest completed result at this documentation snapshot is step 12. Later active outputs are verified by the chain and are outside this stable catalogue. No terrain worker was interrupted, no automatic retry occurred and no geography decision changed. Contract v83 preserves this progress and the region-12 preparation queue. Full terrain and hydrology remain unfinished.

## SI-199: complete numeric source for the next fit dependency

The region-12 source plan reproduces its complete initial component and checks every source-owned point against current physical controls. All seven checks pass; none of the 1,547,312 source-owned cells requires fixed-water/island exclusion or bank/valley priority. The 4,240,800-cell conservative source buffer is exported in 96 tiles / 12 serial batches through the unchanged, previously verified final-source/current-datum reader. The measured first batch passed in 14.275 seconds at 329,105,408 bytes; all exports passed in 154.125 seconds combined, maximum 343,867,392 bytes. No erosion was launched for this dependency.

The complete-source verifier passes 1351 checks. It covers every buffer cell exactly once, matches actual numeric source ownership to the planned complete component, independently samples every physical control and checks separate lake IDs. All twenty retained source fields match throughout 611,322 cells shared with the original northern source. The full buffer holds 24,223 fixed water cells and 155 fixed islands; all remain held. It also contains 370,263 eligible source cells from unrelated components, which are not added to this region's ownership. The assembled source NPZ (50,885,419 bytes) and all original tile exports are preserved. Unshared numerical source values inherit the unchanged bound reader and its existing proofs; this is not a new independent replay of the entire original C29 CLI.

## SI-200: actual native tile and remaining preparation context

The original four-cell grouping and 24-cell buffer give native bbox [268,1748,4415,7257], shape 1480 by 2842. All eight support-inventory checks pass. The owned source contains 1,503,462 type-1 upland cells and 43,850 other source cells; the three family-rough cases have no owned cells. The proposed context [172,1844,4319,7353] is clear of all held-pass effects. Reusing the complete source buffer leaves an 832,048-cell outer ring, scheduled in 40 tiles / five prepared profiles. Those profiles have not executed.

The 96-cell ring is a finite-support starting extent, not proof of every nonlocal dependency. The reported stamp contacts are diagnostics, not complete global stamp membership or reduction evidence. Whole stamp/group supports, nearest water/upland donors, stamp-density normalization and global noise normalization still require exact checks before the original D47 pre-growth transforms. Actual working-grid geometry, resampling, resources and growth follow that preparation. No partial group fit or extra background erosion is admitted.

## SI-201: original growth resumed; source and state arrays retained

Step thirteen completed normally in 250.130 seconds while only its orchestration shell was held. The source plan, 12 exports, complete-source verifier and preparation inventory ran serially under the existing policy. Catalogue v32 verifies 1,122 assets / 3,255,806,772 bytes (916 array containers, 140 checkpoint blobs, 66 images), all with matching bindings, plus both unchanged original inputs. The same northern controller resumed and step fourteen started; its pinned sources remain unchanged. Latest complete step at this record is 13. Later live outputs are outside the stable catalogue and remain separately bound by the controller. No worker was interrupted, no failed numerical attempt or automatic retry occurred, and no author geography decision changed. Contract v84 records complete source serialization and the still-required driver/terrain/hydrology work.

## SI-202: complete region-12 context; nearest-water gap and repair

Five serial exports saved the 832,048-cell outer context ring in 40 tiles. Combined with the earlier source, the native context holds 5,072,848 cells. Coverage, ownership, current water/island flags, finite Gaussian support, stamp-clock donors, whole footprints for 28 lones and 284 hills, and the original global stamp-density normalization all pass. The original water-donor check failed for 10,389 relevant cells; its minimum clearance was -64.485 native pixels. That failed control and its geometry payload remain unchanged.

The correction extends physical-water search only to [0,2228,3935,7737], independently querying 3,398,008 additional cells with the approved terrain reader. Existing context water flags remain exact. Every interior edge is checked; true sheet edges are excluded from omitted-cell distance. All 1,841,948 required upland/halo donor queries are now certified, minimum clearance 199.655 native pixels, zero unproven. The original source/context terrain is not re-exported or modified. Seven repair checks pass.

The first repair worker stopped ordinarily on KeyError: bytes: an inherited partition reference supplies SHA256 but not size. Version 2 explicitly validates that inherited SHA256. Preserve v1 code and its terminal failure; no native fault or retry of the same job occurred.

## SI-203: original full-sheet noise and actual native driver preparation

All eight original noise fields were evaluated over 62,029,824 native LP cells and saved on this context. Each complete raw field hash, global normalization, and every shared unit-noise cell matches the preserved northern proof exactly. The original D47 pre-growth arithmetic then runs on certified operands; physical water/island precedence and held-pass exclusion are checked before preparation. Both saved halves retain the actual 1480 by 2842 tile: 4,206,160 cells, with exactly 1,547,312 selected source-owned cells. Unrelated buffer cells are not added to growth ownership.

A separate process reproduces all six primary arrays exactly; independent verification passes 32 checks. It preserves 23,977 fixed water cells, 155 fixed islands, source reference heights, original ownership and all retained field hashes. The native prepared upland share is 0.999922446151778, giving the inherited 300-step recipe and factor two. No ceiling clamp is invented before erosion; later fitting remains mandatory. Both NPZs are retained (29,407,421 and 20,545,151 bytes). No erosion or finer-grid resampling has run for region 12.

The first profile-setup command failed before creating a profile or numerical job because PowerShell concatenation combined two extra-source paths. Helper v2 parenthesizes each path; helper v1 is preserved. This is a setup error, separate from the two bounded failed jobs.

## SI-204: native minimum-height constraints must survive resampling

The accepted regional source contains 27 finite source-owned minimum-height constraints, all preserved by the native preparation. Earlier absence of direct bank/valley controls in the dependency map does not imply absence of source/datum constraints. The next region-12 step must derive actual model geometry, conservative model-cell bounds, and the original native return with its intermediate float32 rounding; then measure full-grid resources and exact checkpoint recovery. No permission to skip these constraints or use partial whole-group statistics follows from native preparation passing.

## SI-205: all arrays retained; original growth resumed

Nineteen bounded jobs ran in this preparation slot: seventeen successful and two preserved ordinary failures. The original northern step fifteen finished normally in 206.287 seconds while only its orchestration shell was held. Catalogue v33 verifies 1178 assets / 3774463261 bytes: 968 array containers, 144 checkpoint blobs and 66 images, all producer-bound; all 1,122 prior assets and both original inputs remain exact. No independent backup is asserted. The same controller resumed and step sixteen started; its source bindings remain unchanged. Later live outputs are outside this stable catalogue and separately bound by the chain. Contract v85 adopts native preparation only; complete terrain and hydrology remain unfinished. No new author design decision is needed at this checkpoint.

## SI-206: actual region-12 fine geometry and original-driver replay

The 1480 by 2842 native tile has aspect 2.81531123669911, giving the original rows-up model shape 4167 by 2842: 11,842,614 cells, 4,356,677 selected. All five original native geometry arrays match an independent analytic strip reconstruction byte-for-byte. The inherited pre-sediment allocation witness gives a 2,604,067,760-byte lower bound, explicitly not a peak estimate. The actual geometry and resampling retain every selected source cell and fixed physical control.

Four coefficient arrays and the model start are serialized separately. The independent verifier executes the actual original D47 AST statements through the fine-grid preparation boundary, then evaluates the original four erosion argument expressions; all saved heights, ownership, outlets, geometry and coefficients match exactly. All 21 replay checks pass. The original float32-delivery / float64 Gaussian / float64 interpolation / native float32 return also passes: 200 model-cell bounds protect all 27 native constraints on the simultaneous limiting surface, minimum native clearance 0.009979248046875 m. No height is raised or patched to pass this proof.

## SI-207: real regional growth and fresh exact recovery

The complete regional grid advanced its first original erosion step in 72.636 seconds, peak job memory 3436367872 bytes, under unchanged scoped limits. Its exact float64 checkpoint is 37,348,246 bytes. Eleven growth checks pass, including held cells, internal floor enforcement, sediment balance, diffusion conservation and the fully rounded native return.

Fresh-process recovery reaches the actual next erosion-call boundary and checks every recovered state cell and input, the original pit baseline, history and journal signature; all 23 checks pass and the original journal is unchanged. The contiguous second step then runs from that exact parent: 80.823 seconds, peak 3439390720 bytes, 15 passing checks. Previous ledger and crest history remain exact, the numerical signature is unchanged, and current conservation/shore-floor checks pass. Both steps and the copied parent state remain retained. Region 12 has two of 300 raw steps; no fitting or completed terrain is claimed.

## SI-208: stable retention and original northern continuation

All eleven numerical jobs in this slot passed; no numerical failure, native fault or automatic retry occurred. The first documentation-helper invocation had a parse error from a typographic apostrophe in a single-quoted PowerShell string. No helper statement ran; the failed source is retained verbatim as record_carrand_region12_fine_progress_v1_parser_failure.ps1.txt and the working helper removes that punctuation. Northern step seventeen completed normally in 259.501 seconds while only the orchestration shell was held. Catalogue v34 verifies 1191 bound assets / 4283729005 bytes, all 1178 previous assets and both original inputs unchanged. It includes native/fine arrays, rounded-return witnesses and regional checkpoint history through step two, plus northern data through step seventeen. No independent backup is asserted. The same northern controller resumed and step eighteen started with unchanged pinned sources. Later live outputs are excluded from the stable catalogue and separately bound by the controller.

## SI-209: execution readiness and remaining connected-system work

Region-12 step three is prepared but unexecuted, bound to its exact second-step parent and passing recovery/segmentation proofs. It may execute only in a free serial slot; do not duplicate or overlap the original northern chain. Preserve the original 300-step recipe and all source ownership, fixed controls and native floor bounds. The other 65 initial fit-dependency regions remain; regions 121 and 143 require their full held-saddle effects. Whole fits require complete grown memberships. Raw growth still precedes final joins, relief/shore checks, author plates and hydrology. Contract v86 retains all preceding contract fields and these limits; no new author geography decision is needed for the current numerical work.

## SI-210: complete region-143 source, with held-saddle work explicitly pending

The v1 regional source planner refused held-pass dependencies. Its preserved v2 successor admits them only with exact inventory bindings and complete padded support inside the source buffer; it does not apply saddle effects or assert final erosion ownership. The complete region-143 buffer is [1715,3174,4425,6567], 3,125,178 cells, including 1,396,881 initial source-owned cells. Seventy-two tiles exported in nine serial parts using the unchanged previously verified complete-context source reader. The measured first part passed before the remainder ran. All twelve numerical jobs in this slot passed without retry.

The independent source verifier passes all 695 checks: complete nonoverlapping coverage, exact initial source component, separate lake IDs, all current fixed controls, routing semantics and all twenty fields on every one of the 6,045 shared prior-source cells. The complete buffer contains 84,107 fixed water cells and zero break-island cells; none belong to the initial movable component. Other inherited fields depend on the already verified bound reader; no fresh whole C29 command replay is claimed. The dense source archive is 40890893 bytes. Source verification used 14.407 seconds and peak 937984000 bytes. Source masks remain explicitly before D47 saddle release and crest holding.

## SI-211: original pass geometry, finite support and inherited skips

The original D47 pass_geometry function and supporting constants/functions are executed on the complete source buffer and again on the alternate enclosure [2123,2494,5394,5914]. Every component retains its exact global identity, complete 36-cell padded frame and all geometry values in both contexts; external pass effects are disjoint. All 46 checks pass. All 118 arrays are retained, including candidate/approach/crest/rim/spur masks, distances and control heights, and saved bytes are reloaded and checked. Original source fields remain unchanged.

Thirteen held candidates include four shaped layouts (global labels 2, 3, 4 and 14). Eight are smaller than the original 20-cell threshold, and label 12 has no suitable flank under the original routine. These are inherited skip rules, not repaired geography or a reason to invent approaches. All skipped metadata and masks are retained. Geometry used 2.603 seconds and peak 350466048 bytes; its archive is 329527 bytes. This proves geometry only: seeded saddle heights, nearest-range coefficient donors, released approaches, held crests/spurs/rims and resulting actual growth ownership are still unapplied.

## SI-212: preservation and continued northern growth

Northern step nineteen finished normally in 248.299 seconds while only its orchestration shell was held. Catalogue v35 verifies all 1270 bound assets / 4703500626 bytes, including all 1191 preceding assets and both original inputs unchanged. It contains 1,049 array containers, 155 checkpoint blobs and 66 review images, through northern step nineteen and region-12 step two, plus the new regional source and geometry. No independent backup is asserted. The same controller PID/start resumed with unchanged pinned sources and advanced to step twenty. Later live output is outside this stable catalogue and is separately bound by the controller. The approved 600-second / four-core / 12-decimal-GB / 256-MiB policy remains in force; serial execution, one attempt and no automatic retries remain enforced.

## SI-213: next preparation boundary and remaining work

The next region-143 boundary requires original globally seeded pass-start and pass-rim fields, exact nearest-range coefficient donors, original saddle application before transient upland preparation, and fresh post-saddle ownership/support checks. Region 121 also has held-pass dependencies and remains unexported. Region 12 remains at two actual steps with step three prepared but unexecuted. Do not substitute pre-saddle masks or partial group statistics for complete evolved membership. Whole fits, final joins, shore/relief checks, author plates and hydrology remain. Contract v87 preserves all previous contract fields and records no new author geography approval.

## SI-214: original seeded saddle operands and complete range donors

The four original LP pass-noise calls were evaluated over all 62,029,824 cells. Pass starts retain the original float32 cast before normalization at 12, 6 and 3 km; the 6 km rim uses the original float64 cast and moments. Raw float32 and cast-correct normalized support are saved, with whole-field hashes, exact moments, seeds and source bindings. The first measured call used 9.598 seconds, peak 2159632384 bytes; all remaining calls ran serially after it passed. No cropped normalization or new seed was introduced.

Every one of the 2,500 released-approach cells has a certified original range donor. Local range-source existence proves the global fallback is inactive. An independent KD-tree agrees on every nearest distance, and EDT reproduces every chosen donor and tie in the alternate enclosure. Minimum omitted-donor separation is 438.583592135001 pixels on the full source buffer and 23.1339312526815 pixels on the smaller enclosure. All donor coordinates and original K, diffusion, accumulation and family values are retained.

## SI-215: actual saddle heights, held ridges and approach grading

The original D47 saddle block executes with its arithmetic statements unmodified. The noise adapter changes storage extent only: it supplies exact raw saved values and the original whole-sheet mean/std at the original cast boundary. Original pass geometry and nearest-range lookup run on complete certified support. The resulting 27 arrays retain start heights, ceilings, uplift and erosion coefficients, source family, protection/outlet fields, pass masks, approach weights, selected component and each shaped start surface.

All 30 application checks pass. There are 2,500 released approach cells, 295 held crest cells, 209 held spur/rim cells and 5,168 margin cells with faded uplift. The affected component remains one fully enclosed region: 1,396,881 initial source-owned cells plus 2,500 released cells minus 209 held spur/rim cells gives 1,399,172 selected cells. Original fixed physical values, water routing and all existing native shore constraints remain exact or above their floor. Application used 6.451 seconds and peak 615825408 bytes; the retained output archive is 27078072 bytes. No fitting, erosion or new geography approval is implied.

## SI-216: independent replay and post-saddle closure

Fresh verification runs the unedited original saddle block in the previously proven alternate enclosure and matches all fifteen output fields exactly. Separately, retained normalized texture operands reproduce each pass start formula, and every held crest equals its recorded control height. A Euclidean radius-four disk dilation independently reconstructs the selected connected component; every newly selected cell is a released approach and every removed source cell is a held spur/rim. All 54 checks pass. The packed independent membership witness is retained. Verification used 4.929 seconds and peak 623861760 bytes. Full driver preparation and final erosion ownership remain explicitly false: the later transient preparation and fine-grid conversion must consume these actual saddle fields first.

## SI-217: preservation, continuation and next terrain boundary

All seven numerical jobs passed without failure or retry. Northern step twenty-one finished normally in 182.201 seconds while only the orchestration shell was held. Catalogue v36 verifies 1281 assets / 5132773726 bytes, all 1270 prior assets and both original inputs unchanged. It includes 1,056 array containers, 159 checkpoint blobs and 66 review images, through northern step twenty-one, region-12 step two and the new saddle fields. This is integrity preservation, not a verified independent backup. The same northern controller resumed and started step twenty-two with unchanged pinned sources.

A delivery-helper patch initially expected old helper names after the copied file was renamed; the patch refused without changes. Correcting its context resolved the setup issue before helper execution. No numerical job or saved result was affected.

Carry the applied saddle fields and masks into the subsequent transient preparation, including changed upland donors, complete Gaussian support and any affected global group maxima. Preserve pass masks for later fits, ramp and route proofs. Region 121 and other fit dependencies remain; Region 12 still has 298 raw steps remaining. Whole fits require complete grown memberships. Contract v88 retains all previous contract fields; remaining joins, terrain review and hydrology stay open. No author question is required for this existing numerical recipe.

## SI-218: Region 143 post-saddle preparation support

The new plan carries the applied saddle fields before selection and context measurement. It retains 1,399,172 selected movable cells, a 3,125,178-cell source buffer and 696,440 outer-context cells in 38 tiles / five parts. Owned uplands comprise 679,973 type-0 and 719,199 type-2 cells; 7,319 non-upland family-3 cells require the original additional K-noise operands. No full transient preparation or final growth ownership is claimed. The initial profile omitted the held-pass inventory and failed after saving a 33,218-byte partial NPZ. A fresh explicit profile adds that input; all nine support checks pass. Both attempts and the partial payload remain.

## SI-219: profile-setup native fault and explicit recovery

PowerShell profile construction aborted with 0xC0000005 in DynamicMethod.CreateDelegate / expression compilation. The retained incident records the trace excerpt, empty dependency manifest and copied unexecuted runner. No runnable context profile or worker had been created. An initial mixed-format listing obscured the empty file; the recovery guard refused that assumption before writing anything. Fresh inspection found it and the corrected incident binds its exact zero bytes. No root cause is established. One explicit owned diagnostic exercised the installed PowerShell runtime and JSON/expression fixture: six checks pass, zero active children. This does not prove host stability. No runtime or host configuration changed. A versioned standard-library Python builder now prepares profiles; the numerical sources remain unchanged. The native-fault record and both recovery helpers are retained.

## SI-220: strict water migration found a missing Carrand pocket

Context exports 1 and 2 passed; part 3 failed the existing lake-identity guard before publishing an array. Parts 4 and 5 remain unexecuted, with no automatic retry. The first diagnostic hit a historical SHA-only binding lacking the newer bytes field; its successor verifies SHA and verifies bytes where supplied. The successful scan checks every outer tile and locates exactly one unsupported original-water cell at native (2090,4333). Current kind/feature are zero and the northern level and depth are non-finite. Projection round-trip error is only 9.094947017729282e-13 cells, ruling out the proposed integer-rounding explanation.

The earlier reaches-v3 record explicitly assigns six bookkeeping-cut bay cells (2090,4328..4333), still original mask code 5, to Carrand and its individual surface. The named-lake bed builder uses mask==1, while northern physical fields omit this side pocket. The located assignment explains the missing carry. A source repair and exact-preservation proof remain; neither an arbitrary depth nor a land replacement is approved or implemented. The identity guard stays strict and all diagnostic coordinates/fields are saved. This is an integration omission, not an author request to redraw the lake.

## SI-221: explicit 30-minute limit and exact checkpoint continuation

The prior instruction had already approved 600 seconds; an unnecessary clarification was corrected in conversation. The author then explicitly answered “30 minutes (1,800 seconds)” to question call_2fa5ab099bbd405dbc56912f800e5ff8. Approval v4 and policy v4 bind that answer. Only wall_seconds changes: four cores, 12,000,000,000 bytes RAM, 268,435,456 output bytes, serial execution, one attempt, two job processes and no automatic retry remain. Launcher v5 validates the previous policy chain and requires exact equality of every other policy field. Historical policy/approval/receipts remain unchanged.

Northern step 24 passed in 179.044 seconds under the new cap with 15 passing checks. The worker, algorithm signature and non-parent numerical inputs are identical. Actual erosion received the exact float64 parent state; previous history, ledgers and pit baseline remain exact, with fixed cells, native shore floors and conservation checks passing. No timeout is induced to demonstrate a longer budget.

The held orchestration shell's first retirement guard refused its console host before any mutation. Read-only inspection identified only conhost.exe PID 41328, created with the original controller, with no descendants. A fresh helper accepts only that exact console identity. It verifies steps 23/24 and acquires the exclusive serial lock before retiring controller PID 51192; no worker/launcher was interrupted. The old chain lacked its step-23 RESULT because its shell was held, but the independently completed step-23 receipt/control/checkpoint are bound in the handoff. New controller v2 PID 28784 continues steps 25-300 from step 24 with cooperative boundary holds, pinned sources, disk reservation and stop-on-first-failure. It does not rerun completed steps.

## SI-222: retained data and continuation

Catalogue v37 passes all 1,306 asset bindings / 5,594,996,516 bytes, including all 1,281 previously catalogued assets, 1,075 array containers, 165 checkpoint blobs and 66 review images. Both original inputs remain unchanged. This snapshot includes northern step 24, Region 12 step 2, partial/failed preparation output, the two context exports and the gap witness. Later controller outputs are outside this stable snapshot until separately verified. This is integrity preservation, not an independent backup.

Sandbox process-start denial required approved host execution of the existing interpreter; neither denied invocation ran. Read-only navigation also encountered a nonexistent repository README and literal rg glob paths, corrected without mutations. All failed helpers and attempts are retained. Contract v89 preserves earlier scientific decisions, updates current resource/retention pointers and records the unresolved six-cell carry repair. Repair and prove that omission, then complete post-saddle context and preparation before further regional growth, whole fits, final joins, review and hydrology. No new geography, depth choice or terrain adoption is claimed.

## SI-223: pocket completion, remaining context checks and status estimate

The six already-assigned Carrand pocket cells now have physical support from a local harmonic interpolation between the approved adjacent lake bed and the existing dry edges. Reader v14 / terrain manifest v17 fill only this omitted support. All 20 independent checks pass: all existing native fields across the four named lakes remain exact, all six cells migrate to Carrand's individual identity, and doubling interpolation resolution changes their centre depths by at most 0.0088452 m. No whole-lake bed renormalization or new geography approval is claimed. The repair, survey and verification arrays remain saved.

Region 143's five context parts now export successfully (parts 1/2 v2, parts 3/4/5 v3). The first combined verifier passes 13 of 15 gates but refuses certification of nonlocal fjord-water donors and stamp-clock donors. This ordinary failed attempt and its geometry payload remain retained. Complete those dependencies before transient preparation, regional growth and whole fits; do not relax the gates. Contract v89 is the last consolidated contract; these records are newer evidence pending its next revision.

Northern controller v2 completed step 29 and acknowledged a cooperative boundary hold before step 30. Region 12 remains at two raw steps. The status estimate is 50-60% of full pilot work remaining, approximately 14 northern compute hours plus 6-8 Region 12 compute hours, with other regional jobs and later stages not yet benchmarked. Overall 4-10 further days is a low-confidence planning estimate excluding author review waits, not a measured completion promise.

Preservation v38 found one missing catalogue binding: the committed step-25 initial checkpoint was newer than v37, while audit v25's committed-job discovery only matched v1 names. The original journal supplies its existing identity. Audit v26 extends discovery to all versioned northern segments; fresh catalogue v39 passes all 1,342 assets / 6,358,188,396 bytes, including all 1,306 previous assets. Both the failed audit and its passing successor remain. No terrain or checkpoint bytes were changed. The status evidence binds these records and the exact cooperative hold; the controller is released to continue from step 30 under policy v4, with no retry or parallel numerical job.

## SI-224: six-cell repair preserved without refitting approved beds

SI-223's harmonic completion preserves all existing reader fields at 1,296,128 named-lake native centres and every tested existing subcell. It adds physical support only for the six already-assigned Carrand cells, an existing-water footprint of 16.993030286 km2. New native-centre depths are [29.110752046140252, 58.303556285518006, 67.26989061227721, 64.44427328256647, 51.42899033569847, 24.099505477159607]; the individual surface remains 644.5996153878111 m. Native quadrature adds 0.834519130330 km3 to accounting; including those cells changes the expanded native mean by -0.003392419236 m. Original accepted beds are not renormalized. Subcell volume is a separate quantity. No new geography or author depth choice is claimed. Terrain reader v14 / manifest v17 is the current physical carry; previous manifests remain.

## SI-225: both nonlocal dependencies independently closed

The original combined context verifier's failed geometry payload is retained. Water-only support expands by 3,638,016 explicitly sampled current-physical cells. All 3,582 actual fjord pre-raise/background-halo queries have certified nearest water, with 296.850678 pixels minimum clearance to omitted edges. Source terrain was not re-exported. For clocks, the original component-touch predicate selects 107,591 core cells; all current donors lie strictly closer than any of 6,455,894 possible positive-upland cells outside the context. The minimum integer squared-distance margin is 8,810. The 759 still-uncertified cells under the earlier all-stamps test do not use the inherited upland clock.

A separate verifier uses whole-sheet EDT for the outside-upland superset, whole-sheet stamp components plus possible outside touches, differently batched physical-water replay, and a KD-tree for water distances. All ten checks pass. This proves the actual original dependency set without weakening the strict identity guard or assuming arbitrary outside elevations.

## SI-226: actual Region 143 native preparation and geometry verified

Eleven original full-LP noise operands are saved with global float32 moments and raw values. The eight previously measured fields match original full-sheet hashes/moments. The three family-K operands at 16/8/4 km remain unclipped individually; the original driver combines them before clipping. The new adapter keeps the original normalization arithmetic, applies the verified saved saddle fields and retains post-saddle domain membership.

Both preparation halves passed, with exact six-primary-array replay. Independent verification passes 48 checks and retains all five saddle fields, post-saddle domain, original ownership and fixed water. The tile has 3,096,434 native cells, 1,399,172 owned cells, 82,685 fixed water cells and zero movable native-floor constraints. Its upland share is 0.585802174429, so the inherited schedule is 600 steps and coefficient scale 1. Geometry is independently byte-replayed: the fine grid is 2,330 x 2,134 = 4,972,220 cells; its allocation lower bound is 1,167,844,304 bytes and a float64 state is 39,777,760 bytes. These are not measured solver peaks.

Next, adapt the fine-input helpers' empty floor reductions and preserve actual post-saddle ownership (the pre-saddle source reader's saved_own is no longer authoritative). Then prove original fine resampling, actual growth and checkpoint recovery. No Region 143 erosion step has run, and no whole fitting or final terrain is claimed.

## SI-227: preservation, continuation and audit boundaries

The preceding status turn made concrete progress by fixing catalogue discovery, verifying saved data and resuming the existing northern controller. This turn completed donor closure, original noise preparation, actual native preparation and geometry. Northern step 30 passed before its acknowledged cooperative hold. All jobs remained serial and terminal; no new native fault occurred.

Catalogue v40 verifies 1,358 assets / 6,866,064,049 bytes: all 1,342 prior assets plus 16 new saved payloads/checkpoints, comprising 1,115 array containers, 177 checkpoint blobs and 66 images. Earlier failed context and catalogue attempts remain retained. Sources/configurations and receipts are preserved in Git; numerical assets remain managed outside Git. This is not independent backup. Contract v90 changes only current status, reader, retention and continuation pointers; all prior author geography and resource decisions remain intact. Release the existing controller for step 31 after the stable delivery; continue fine preparation without another author prompt.


Delivery check note: the default Git whitespace check treated preserved CRLF carriage returns as trailing whitespace. The repository explicitly preserves original file bytes. Rechecking with the per-command core.whitespace=cr-at-eol setting passed with zero diagnostics; no source, receipt, array or line-ending bytes were rewritten to satisfy the check.


## SI-228: exact fine grid with post-saddle ownership and empty bounds

Fine helpers v2 use the verified preparation's post-saddle owned mask, preserving released passes and excluded crests/spurs. An empty native floor set produces empty sparse constraints and null minima; no artificial floor is inserted. The original driver's resampling statements and argument expressions reproduce all saved starts, ownership, outlets, five geometry arrays and four parameters exactly. All 23 checks pass on 4,972,220 model cells, including 2,246,742 owned cells. The original mixed-tile schedule remains 600 steps with coefficient scale 1.

The first profile setup copied an existing geometry prerequisite and appended another. The strict unique-stage check refused it before a profile or numerical worker was created. The dependency manifest and stopped v2 chain are preserved. Fresh builder v3 uses unique actual regional prerequisites and records future setup failures. Its seven bounded jobs all passed.

## SI-229: actual erosion and exact continuation

First step: 11.841931 seconds, 1,094,688,768 bytes peak job memory. Second step: 12.273194 seconds, 1,097,486,336 bytes. The full model advances through the original no-floor v7 delegate; the actual delegation is observed once per step. Eroded sediment equals deposition plus export/trapping under the inherited ledger check; every protected model cell stays exact. Active-floor diffusion residuals are absent on this inherited branch, and are explicitly unreported rather than fabricated or claimed proven.

The fresh-process recovery proof passes 24 checks at the actual next-engine-call boundary, including every float64 state cell, geometry, parameter, uplift, outlet, ownership, floor and original step duration. It does not itself advance erosion. The second real step passes 15 checks, receives the exact parent float64 state, and retains prior crest history, ledgers and initial pit baseline. All previous journals remain immutable. Two of 600 regional raw steps are complete; this is not a whole fit or final terrain.

## SI-230: active-floor compatibility and preservation

The new fine-start and rounded-return helpers replay the complete existing Region 12 case. All 28 checks pass: every saved field, dtype and geometry fingerprint remains exact, including 27 native and 200 model floor constraints. Region 12's existing growth inputs and checkpoints are unchanged.

Catalogue v41 verifies 1,371 assets / 7,161,709,845 bytes, including all 1,358 prior assets. It contains 1,123 array containers, 182 checkpoint blobs and 66 images. The failed setup, successful numerical receipts, source/configuration snapshots, current arrays and two regional checkpoints are preserved. No new native fault occurred. Prior goal turn was concrete progress; this turn advances actual fine-grid growth and recovery.

## SI-231: serial regional completion followed by northern continuation

Regional controller 4500 (start 2026-10-13T03:09:12.6766463Z) is launched hidden and initially waits for a hash-bound RUN_RELEASE after this stable delivery. It starts from exact regional step 2 and runs fresh bounded steps 3-600, preserving every checkpoint and stopping on the first failure. Its sources and inputs are pinned; each step verifies its parent, the live northern process creation identity, the exact unreleased northern hold, and enough disk for all remaining maximum-budget outputs. No concurrent numerical job or automatic retry is enabled.

The northern controller 28784 remains alive, cooperatively held after step 31. Only after verified Region 143 step 600 does the regional controller release that exact northern hold so northern step 32 continues. On failure it retains the hold and STOPPED evidence. To perform intervening numerical work, use the same HOLD/ACK/RELEASE protocol against the regional controller, leaving the northern hold intact. Completing this raw regional run still leaves other dependencies, whole fits, final terrain, review and hydrology. Do not mark the terrain complete on the chain's raw-growth COMPLETE record.


## SI-232: Region 121 source admission correctly rejects missing Saral land priority

The previous goal turn made concrete progress: v91 was committed, its controller was released and Region 143 advanced to 13/600. Both existing controllers are live and cooperatively held, with the regional ACK requesting step 14 and the northern ACK requesting step 32. No worker was interrupted or restarted.

The first complete Region 121 source plan reproduced its component but failed the explicit no-unintegrated-bank/valley gate. This ordinary failed numerical attempt and its payload are retained. It intersects 35 current wet cells in the old source ownership. The old plain-region exporter is insufficient here; the gate was not bypassed and no incompatible source was exported.

## SI-233: complete physical inventory and exact approved native source priority

All 3,321,162 buffer cells were sampled. The 12-check inventory retains 72,622 physical contacts: 54,296 wet cells, 17,804 bank cells and 1,062 valley controls, with 540 bank/valley overlaps. All native contacts have their existing approved target. The analytic reader still reports 145 mean gates, but its exact native bank pack already contains the reconciled calibration values; no new mean is inferred. None is unclassified. Of the initial owned cells, 608 intersect bank targets, 1,025 intersect valley targets and 49 are fixed inner banks.

NativeLandPriority v1 applies the saved valley controls, then the saved bank targets with their established overlap priority. It shifts absolute start/ceiling/feature targets about the current reference while leaving relative erosion and source classification fields unchanged. Only approved inner banks are fixed. Absolute fields use float64 consistently across export parts; unchanged values stay exact. The full previously verified 17,982-cell Saral core passes 37 checks against all 2,711 old bank controls, all 1,062 valley controls, the old fixed-bank mask, original fresh source and absolute-headroom algebra.

## SI-234: complete Region 121 source migration and independent verification

The new plan excludes 35 wet and 49 inner-bank cells from the original 1,048,914 source members, leaving 1,048,830 movable pre-saddle cells. All eleven export parts pass under unchanged resource limits. The new exporter carries native land priority after regional datum carry, marks inner banks protected and excludes them from water and outlet masks. It retains original source protect/outlet fields separately from effective driver routing.

The independent full-buffer verifier passes 2927 checks. It reconstructs original complete-context source fields and existing datum carry, replays absolute target equations without calling the new priority helper, checks every relative field, all physical water/bed values and separate lake IDs, the 6,875 fixed inner-bank cells and complete source ownership. All twenty prior fields match in the entire 230,850-cell northern overlap. Every source tile and complete payload are retained, including explicit bank/valley targets, masks and source shifts. No terrain is yet grown in Region 121.

## SI-235: retained evidence and next integration boundary

Catalogue v42 preserves 1,483 assets / 7,773,438,321 bytes and verifies all prior v41 assets unchanged. The failed plan, inventory, prototype, amended plan, eleven source exports, verification and regional steps 3-13 retain receipts and original source/configuration snapshots. No new native fault occurred. Read-only navigation encountered unsupported literal rg globs and a nonexistent legacy helper/log path; navigation was corrected without changing source or arrays.

After this stable delivery, release the exact regional hold so the same Region 143 controller resumes step 14. Northern remains held until the regional chain completes 600 steps. Region 121 still requires its five held-pass effects, post-saddle ownership and fixed-bank protection proofs, complete numerical operands and geometry before erosion. Whole fitting membership must respect physical fixed exclusions; no partial means or percentiles are admitted. Final terrain joins, review and hydrology remain open. No author decision is needed for this implementation of already approved controls.


## SI-236: sixth contextual pass requires a complete source enclosure

The previous goal turn made concrete progress: v92 preserved complete native land priority and resumed regional growth. Region 143 has now reached 22/600. Both existing controllers are cooperatively held; no numerical worker was interrupted. The first Region 121 saddle-geometry job correctly failed an ordinary assertion: the five passes touching original ownership omitted context pass 20. Its padded effect extended beyond the old right edge. All six passes (1, 15, 16, 17, 18, 20) must be calculated from complete context, even when one does not belong to the selected growth region.

## SI-237: expanded native land controls and exact source extension

The first four-column source extension failed the bank-mask guard: the finite old inventory did not cover 120 additional bank cells and seven water cells. No guard was bypassed. The corrected full-context inventory passes 16 checks, including all previous controls unchanged. The 3,329,794-cell buffer carries 17,924 bank cells, all 1,062 valley cells, 54,303 wet cells and 6,926 fixed inner banks. The 145 analytic mean flags remain covered by the already reconciled native pack. The extra 8,632 cells are context only; initial source ownership stays 1,048,830.

All prior source values and dtypes survive the extension exactly. Independent verification passes 63 checks, including all twenty fields across the entire enlarged 231,450-cell northern overlap, resampled physical contacts, native targets and fixed routing. It found four inherited summary totals in the immutable extension record: source-domain cells 1,361,565 -> 1,366,317; unrelated source cells 312,735 -> 317,487; shared prior source cells 230,850 -> 231,450; source-tile bytes 84,528,033 -> 84,754,107. The verified companion explicitly supersedes those totals. Payloads and downstream saddle results are unchanged and remain valid; never silently rewrite the original record.

## SI-238: original held-pass arithmetic, noise and donors proven

All six held-pass geometries pass 25 checks against original global identities and a second complete enclosure. Four original full-sheet-normalized noise fields are retained with their original working precision. Donors pass 8 independent checks, including exact alternate-context ties and strictly farther omitted support. The original D47 saddle block is applied unedited; all original masks, relief and coefficients are retained.

The original block casts working start heights to float32. The corrected verifier tests that exact representation and separately retains authoritative float64 targets, instead of demanding impossible float64 equality after the original cast. Largest fixed-height rounding is 6.10303143276e-05 m (about 0.061 mm), with no change beyond the original float32 rounding. All fixed water/bank controls and shore minima pass.

## SI-239: select only the connected Region 121 domain

The context includes a sixth pass associated with a different region. Seeding all released pass cells would incorrectly add that unrelated component. Selection now seeds surviving original Region 121 members, using the unchanged original post-saddle domain; all context pass effects remain saved. Of 3,956 released cells, 3,184 join Region 121 and 772 remain unrelated context. Removing 245 held cells leaves exactly 1,051,769 selected cells in one connected component. Application passes 32 checks; independent replay passes 63, including alternative enclosure, original equations, independent disk connectivity and fixed routing. Region 121 erosion has not yet begun.

The preparation-support inventory passes 9 checks. Six outer-context parts must add 705,472 cells around the preserved source; their proposed box is [1488, 3830, 1247, 2970]. Extend native bank/valley priority to any new contacts rather than applying the finite inventory outside its bounds. Full-context nonlocal operands, native/fine geometry and growth remain next.

## SI-240: preservation, continuation and provisional completion estimate

Catalogue v43 preserves 1,514 assets / 8,348,599,912 bytes and verifies all previous v42 assets unchanged. Both ordinary failed attempts, corrected exports, inventories, noise/donor fields, saddle payload/replay and regional steps 14-22 retain their source/configuration snapshots and receipts. No new native fault occurred. Release only the exact regional saddle hold after stable delivery; keep northern held until regional growth completes. All jobs remain serial with the approved 1800-second limit, four-core affinity, 12 decimal GB memory and 256 MiB output.

At the author's status request, the planning estimate remains 50-60% of the full Carrand pilot work left, including hydrology and representative reuse proof. Three already measured growth sequences alone need roughly 23-30 further serial hours. Region 121 and downstream fitting/integration/hydrology are not yet fully timed. Provisionally allow 4-10 days of continued work plus review pauses; this excludes whole-world rollout and is not a measured overall completion percentage. Final stages still include full terrain fitting/carving/joins, independent terrain and checkpoint proof, author visual review, estuary/tailwater, current catchments/forcing, separate lake/system ledgers and other-plate checks.


## SI-241: complete native targets and fixed-bank context routing

The previous goal turn was progress: v93 committed all held-pass proofs and successfully resumed the existing regional controller. It advanced to 41/600 before acknowledging this turn's cooperative hold at 42. Northern remains held at 31/300; Region 12 remains 2/300. No worker was interrupted.

Code inspection found the older context assembler recomputed routing from water and islands only, losing fixed inner-bank flags in a newly added context ring. New land-context v1 and post-saddle reader v3 preserve explicit saved routing, fixed-bank masks and exact native targets. NativeLandPriority v2 takes the complete approved bank/valley packs and reuses the verified absolute-carry arithmetic. All six context exports pass. Their 44 tiles add exactly 705,472 cells; the complete buffer is 4,035,266 cells. No approved target or original source array was overwritten.

## SI-242: preserved reference-metadata failures and independent full context check

Verification v1 stopped before array reads because two inherited native-control references omitted byte counts required by strict binding. Profile v2 adds checked sizes but then finds the inherited partition is also a hash-only reference. Verification v3 uses the existing partition's recorded SHA256 before cropping and retains both previous failed receipts/source snapshots. No numerical source was regenerated and no guard was bypassed. Read-only navigation also found several guessed historical helper/log names absent; subsequent navigation used the actual file inventory.

The completed context check passes 1,168 of 1,170 gates. All land, source and routing checks pass: 21,781 bank targets, 1,062 valley targets, 8,571 fixed inner banks, original absolute source equations, relative fields, distinct lake IDs, full stamp components and unchanged saddle data. The ring adds 3,857 bank targets, 1,645 inner banks and 283 wet cells. Maximum original float32 working-height rounding remains 0.061 mm; authoritative float64 targets remain exact. The two remaining gates concern nonlocal water and stamp clocks, not terrain geometry or approval.

## SI-243: exact expanded nonlocal support closes both outstanding gates

The donor pass samples 3,711,744 additional surrounding cells, finding 18,129 current water cells. The search box is [1104, 4214, 863, 3354]. Every actual dry inner bank and island is excluded from the water mask. All 369 needed water donors are strictly inside complete support, with at least 262.614 pixels clearance from possible omitted water. All 88,276 actual clock queries have proven internal nearest upland donors; the minimum squared-distance advantage over any possible outside donor is 9,209 pixels squared. All 132,045 tested stamp cells also have complete nearest support.

The independent whole-sheet proof passes 10 checks: separately computed external distances, complete stamp-component touch predicates, actual clock masks, differently batched physical-water replay and independently measured nearest water distances. Both missing counts are zero. The context's failed receipt stays failed; its two specific outstanding dependencies are resolved by these new, explicitly bound passing records.

## SI-244: original noise operands and complete native driver preparation

Eleven original full-sheet noise operands are preserved with original float32 global moments and the original family-K clipping order. The native driver calls five in this context: fjord25, fjord8, fjord60, upland12, upland4. Inspection identified an inherited verifier assumption requiring all eleven calls regardless of the actual source masks. Before executing the new preparation verifier, its expectation was changed to derive calls from the original bound constants, inherited flags and eligible cell masks. Unused fields remain preserved; no roughness is added where the original recipe skips it.

Both native preparation halves pass the original D47 arithmetic on certified complete support. The second independently replays all six primary fields exactly. Extra secondary arrays retain native bank/valley masks, float64 targets/reference and inner-bank mask for downstream geometry. The fresh preparation verifier passes 63 checks, including exact values and routing on all 6,826 core inner banks. The actual core is 2150 by 1531 (3,291,650 cells), with 1,051,769 movable cells and 54,291 fixed wet cells. Original step selection requires 600 raw growth steps. This completes native preparation, not fine-grid resampling, erosion or whole fits.

## SI-245: preservation and runtime accounting

Catalogue v44 retains 1,611 assets / 9,589,772,629 bytes and verifies every previous v43 asset unchanged. All exports, failed attempts, corrected verification, nonlocal search arrays, noise fields, both prepared payloads and regional checkpoints 23-41 retain receipts and immutable configuration/source identities. No new native fault or automatic retry occurred; all jobs were serial under the unchanged four-core / 12 decimal GB / 256 MiB / 1,800-second policy. Independent backup is not verified.

## SI-246: continuation at the actual working-grid boundary

After delivery release only the exact regional context hold, so existing controller 4500 resumes at 42. Do not release northern directly. Region 121 next needs original actual fine-grid geometry and resampling with its explicit fixed native banks, native/fine floor and routing proof, bounded full-region growth/checkpoint recovery, all 600 inherited steps and whole fitting. Preserve the new bank/valley arrays through that path; do not return to the old water/island-only context assembler. Final terrain stages/joins, author plates and hydrology remain incomplete. No new author decision is required here.


Delivery diagnostic: the first metadata-validation invocation reported a JSON parse error at line 557, column 18 without naming its file. A complete untracked-JSON scan then found no invalid files, and the full delivery revalidation passed after adding path-aware error reporting. No JSON or array was edited to resolve the diagnostic; its cause is unverified. The incident is retained in carrand_region121_delivery_diagnostic_v1.json. No numerical job was retried.


## SI-247: actual Region 121 fine geometry and dry-bank boundary defect

The previous milestone delivered complete native preparation. Regional erosion advanced to 52/600, then acknowledged a cooperative hold before 53; northern remains31/300 and Region12 2/300. Actual geometry is2150 by1531 native cells, resampled by the original rows-up factor1.5191174507184786 to3266 by1531 (5,000,246 cells). The inherited pre-sediment memory lower bound is1,184,381,600 bytes; this is not a measured growth peak.

The first full fine-start attempt correctly failed two explicit bank gates: inherited native-edge seeding turned12 fixed dry-bank cells into outlets, becoming18 on the model grid. All other checks passed, including approved heights. The failed receipt and payload remain immutable. This was an inherited boundary-rule defect, not approval to change bank geometry.

## SI-248: source correction and exact five-branch proof

Version48 and controls helper v2 exclude fixed dry controls after native and each model-edge seeding. Wet controls remain outlets. Jobs with dry controls receive a distinct checkpoint signature. Existing v47 sources and live controllers remain untouched. A bounded probe runs the actual old/new tile function across native, rows-up, columns-down, columns-up and rows-down branches; 37 checks pass. The no-control path and every non-outlet growth operand remain exact, original native preparation is unchanged, fixed targets restore exactly and signatures differ as intended. Twenty case payloads are retained. The growth function in this probe only returns its input: this is a zero-step driver proof, not erosion.

## SI-249: corrected full grid, metadata refusal and independent replay

Builder v2 was refused before worker launch because prerequisite labels used source/preparation rather than native_source/driver_preparation. Its source and partial dependency manifest are retained. Builder v3 fixes only those labels and uses a fresh generation. No failed numerical job was automatically retried and no native fault occurred.

Corrected start, four growth parameters, dtype return and independent verification pass. All 50 full-grid checks are green. Actual v48 driver statements reproduce every saved start/membership/outlet/geometry field and all four growth arguments. Comparison with the failed attempt proves only18 outlet flags changed; all other NPZ fields, including authoritative float64 bank targets, are exact. All6,826 native banks and10,358 model banks remain held and nonoutlets. Region121 has no movable native-floor constraints; none were invented. Original schedule remains600 steps. Growth/recovery has not yet run.

## SI-250: preservation, completion estimate and continuation

Catalogue v45 preserves 1,660 assets / 10,141,820,989 bytes. All1,611 v44 assets and both original inputs match. Regional checkpoints42-52, failed and corrected starts, all proof arrays and provenance are retained. This is integrity verification, not independent backup.

At the author's status request, estimate50-60% of the complete Carrand terrain/hydrology pilot remains, including representative other-plate transfer proof. Three benchmarked growth sequences alone require approximately23-30 further serial compute hours. Provisionally allow4-10 more days of continued work plus author review waits; Region121 growth and downstream stages are not fully benchmarked, so confidence is low. Whole-world rollout is excluded. Remaining work includes erosion and whole fits, river/lake/tributary/falls/island integration, banks and mountain joins, visual review, catchments and forcing, separate lake/system balances, hydraulic capacities and downstream water levels, and reuse proof.

After stable delivery release only the exact regional fine-grid hold to resume53; never release northern directly. Region121 next needs a full-region v48 growth step and exact checkpoint recovery, then its full schedule and fitting. No new terrain decision is needed at this numerical milestone.


## SI-251: full Region 121 erosion with explicit fixed-bank gates

The previous goal turn made progress: v95 delivered the complete fine-grid proof and resumed regional erosion. This continuation observed both parent processes alive with their recorded creation identities. Region 143 reached57/600, then acknowledged a cooperative boundary hold before58; no worker was interrupted. Northern remains31/300.

New versioned growth/recovery/segment workers preserve the existing numerical loader and engine path while adding explicit bank registration, nonownership, nonoutlet and exact-height gates. The first full5,000,246-cell erosion step passed 15 checks in 10.643 seconds, with OS-reported peak job memory 1,100,402,688 bytes. All10,358 fixed model banks and all other held cells stayed exact; the sediment ledger balanced. This region has no movable floor constraints, so the original v7 delegate was actually used. Its absent diffusion-volume diagnostic is not invented or claimed measured.

## SI-252: fresh-process recovery and actual second step

The read-only recovery verifier passed 28 checks. Every float64 state cell, geometry, parameter, ownership, outlet, floor, initial pit and signed history was exact at entry to the next erosion call; the original journal remained unchanged. This probe did not itself execute erosion. A separate second-step job then actually resumed from that exact parent, passing 19 checks in 12.586 seconds at 1,100,505,088 peak bytes. Previous crest history, ledgers and pit baseline survived exactly, all protected banks remained fixed/nonoutlets, and the next checkpoint was preserved. A full-size uninterrupted-versus-resumed comparison is not claimed; the separate prior segmentation proof remains bound.

## SI-253: serial child continuation and exact parent release

Controller40604, launched hidden at2026-10-13T04:50:03.1906880Z, is initially held for a hash-bound RUN_RELEASE after delivery. It runs only the remaining original Region121 steps3–600, one fresh bounded attempt per step. Each result must pass all numerical and fixed-bank gates; parent checkpoint, commit and source identities are checked. The existing Region143 process must still be alive with FILETIME134363345526766463 and held for58. Disk reservation covers every remaining maximum-budget output. No concurrent numerical worker or automatic retry is authorized.

After successful step600 the child releases only HOLD_carrand_region121_growth_v1 for Region143. Region143 then resumes58 and alone releases northern32 when it completes. Failure leaves both parent holds intact and creates STOPPED evidence. Existing pinned controllers/sources are unchanged. The measured two-step Region121 rate suggests roughly1.8–2.1 further compute hours before overhead; this extrapolation covers raw growth only, not terrain completion.

## SI-254: retained milestone and next required work

Catalogue v46 independently verifies 1,673 assets / 10,420,904,503 bytes, all1,660 prior assets unchanged and both original inputs intact. Region121 first/second float64 checkpoints and exact-recovery evidence plus regional steps53–57 are retained. No new fault or numerical refusal occurred. Integrity retention is not a verified independent backup.

After stable delivery release the child's RUN_RELEASE only. The next independent work remains other full fitting dependencies, whole fitted terrain, native return and source lake-ID migration, complete-context receiving carve, later terrain joins and recovery, visual plates, catchments/forcing, lake/system ledgers and hydrology. No new author decision is needed for this numerical continuation. The goal remains active.


## SI-255: every remaining fit dependency planned with separate ownership

The previous goal turn made progress: v96 proved full Region 121 growth and recovery and released its serial controller. It advanced to 23/600 before acknowledging this turn's checkpoint-boundary hold at 24. All three controller process identities were rechecked; no worker was interrupted. Guessed historical builder and log filenames were absent during read-only navigation; subsequent inspection used the actual inventories.

The current dependency inventory has 63 remaining regions after the four already prepared large regions. All 687,724 source cells remain owned: none meets a fixed physical control. Their 2,249,341 buffer cells include overlaps and remain separate per region. None touches a held pass, and their complete native-control packs contain no bank/valley targets in these buffers. The planner schedules 115 complete source tiles in 15 bounded exports. It preserves each ownership mask and all source-floor constraints separately.

## SI-256: independent ownership and physical-control proof

The independent planner verifier passes 887 checks. Integer-disk dilation reproduces the original distance-based grouping; every original component, ownership cell, exclusion, native registration and floor value matches. Physical queries use a different batch size, and original native control packs independently confirm bank/valley/inner-bank membership. All owned regions are disjoint and every buffer cell is scheduled exactly once within its own region. Shared export batches are bookkeeping, not merged geographical masks.

## SI-257: complete source exports and independent arithmetic replay

All 15 source exports pass using the already verified final source reader, registered datum carry, current physical reader and complete native-priority packs. Export geometry does not replace the original Gaussian/nearest-source context. The new verification batch checks every region independently with the established source equations: relative processes, absolute height/reference carry, current physical values, fixed routing, distinct lake identities, positive source-domain membership, tile coverage and all actual overlaps with the preserved northern source. Disjoint buffers do not require an artificial overlap. The prior source is cached read-only across checks.

There are 5,621 passing regional source checks. Each region now has its own complete serialized source container; the combined new container size is 20,736,184 bytes. Every one of the 687,724 owned cells and 2,249,341 buffer cells is accounted for. This completes source assembly, not actual driver preparation, nonlocal support, resampling, erosion or terrain fitting.

## SI-258: retained progress and continuation

Catalogue v47 independently verifies 1,956 assets / 11,309,434,101 bytes, with all 1,673 prior assets and both original inputs unchanged. It preserves all 63 ownership masks, 115 exported source tiles, 63 complete source containers, independent evidence and Region 121 checkpoints 3–23. No new numerical failure, native fault or automatic retry occurred. Integrity verification is not a verified independent backup.

After delivery release only the exact remaining-sources hold for controller 40604 to resume 24. Do not release its regional or northern parents. Next inspect the original driver support requirements for each of the 63 complete sources, then prepare complete context/nonlocal operands, working geometry and full original growth. The 51 whole fitting groups, later terrain/carving/joins, author plates and hydrology remain open. No new author decision is needed for this source milestone.


## SI-259: complete driver context for all remaining source regions

The previous user-facing turn answered a status question and did not change authoritative terrain state. This continuation revalidated the 12 successful export receipts and the actual live held controllers before running the independent survey. Region121 had advanced to41/600 before its checkpoint-boundary hold; no numerical worker was interrupted. Read-only navigation encountered two absent guessed historical preparation filenames; actual file inventories resolved the paths and no data was changed by those misses.

The actual original grouping and 24-cell tile buffers require 5,876,049 additional context cells across the63 regions. All370 ring tiles were exported with the unchanged complete physical/source reader. Rebatching changed only the schedule from47 groups of at most8 tiles to12 groups of at most32: tile IDs, order, bounds, cell counts and source equations were checked unchanged. It reduces repeated source loading while retaining streaming export and the approved limits.

## SI-260: independent context arithmetic and nonlocal closure

The survey replays every ring's source arithmetic, registered datum and exact native bank/valley controls. It checks saved routing, distinct lake identities, ownership, finite Gaussian support, nearest water/clock support and complete intersecting stamp components. Whole-sheet stamp density is evaluated from the original classes and normalized by its original global maximum; the cached field is reused read-only across regions.

There are 11,129 passing checks of 11,132; all context closure gates passed = False. Explicit unresolved regions: [{"initial_region": 104, "failed_checks": ["all_needed_fjord_water_donors_inside_complete_context"]}, {"initial_region": 106, "failed_checks": ["all_needed_fjord_water_donors_inside_complete_context"]}, {"initial_region": 115, "failed_checks": ["all_needed_fjord_water_donors_inside_complete_context"]}]. Survey success does not relabel failed nonlocal gates: each region keeps its exact result and any failure blocks actual preparation.

The three failures are regions104/106/115, solely their nearest-water support. Each receives the established384-cell water-only extension, sampling current physical water and preserving dry islands and inner banks. Independent replay changes the batching, checks every external cell, uses a KD-tree to verify nearest distances, and additionally reproduces EDT coordinates including ties. All 27 independent water checks pass. The composite manifest passes 191 checks and binds every resolved dependency for all63 regions. It retains the original failed local proofs rather than overwriting them.

The first water-extension attempt is retained as failed:104/106 passed, while115 had222 unproven conservative queries and minimum clearance -15.002cells. The diagnosed v2 correction increases only115's search from384 to448cells; the other two searches are reused unchanged. Both the builder and independent checker preserve this distinction. This is an explicit support repair after inspection, not an automatic retry or altered terrain recipe.

## SI-261: original preparation requirements measured

The follow-up inventory measures local transient-upland presence, original noise-call predicates and complete type3 island groups needed for their global uplift maxima. These are actual full-context/core predicates. All measured preparation requirements satisfied = False; unresolved: [{"initial_region": 104, "failed_checks": ["context_closure_verified"]}, {"initial_region": 106, "failed_checks": ["context_closure_verified"]}, {"initial_region": 115, "failed_checks": ["context_closure_verified"]}]. A locally empty transient domain or missing island maximum cannot silently be treated as a valid cropped version of the global recipe.

The original inventory's only unmet requirements were those same three water checks; its transient and island-group requirements pass in every region. The independent water repairs and composite manifest close these dependencies. All63 regions are now admitted to original native preparation; that numerical stage has not yet run.

## SI-262: all original noise operands preserved by region

Eleven bounded serial jobs evaluate the original full-sheet seeded noise fields once each. Every full-field hash and float32 mean/standard deviation equals the earlier preserved original calculation. Each job saves raw and normalized arrays for each of the63 contexts, checks every actual overlap against Region143's retained arrays, and reads the saved arrays back exactly. Family-K inputs remain unclipped until their original weighted combination in the driver. All693 new per-region containers total 660,321,378 bytes. These are preparation operands, not grown terrain or completed fitting.

## SI-263: preservation and continuation

Catalogue v48 verifies 3,185 assets / 12,759,858,819 bytes, with all1,956 prior assets and both original inputs unchanged. It includes all new context/geometry/noise arrays and Region121 checkpoints24–41. No new native fault or automatic retry occurred. Integrity verification is not an independent backup. After committed delivery release only the exact remaining-context hold to resume Region121 at42. Its two parent holds remain in place. Continue original driver preparation and growth, then51 whole fitting groups, later carving/stages/joins, visual review and hydrology. No new author decision is required for this milestone.


## SI-264: actual native preparation for all 63 remaining regions

The original driver preparation now runs against all63 complete regional contexts and saved whole-sheet noise operands. Ownership remains separate: 687,724 owned cells across 2,088,645 native buffered cells. The original globally active saddle branch casts working inputs even where no held pass intersects locally. The new context adapter reproduces those casts and neutral saddle fields only after proving no held-pass bounding box intersects the complete context. Original source arrays remain unchanged.

The first profile omitted the actual held_passes binding and failed with KeyError before numerical preparation. Its receipt and partial profile are retained. Fresh version2 adds that binding to the batch and each child; the numerical modules are unchanged. Part1 and part2 pass. The second part exactly replays all six primary arrays, then saves the original secondary fields and ownership/control masks. A fresh independent verifier passes 3,918 checks. Each region retains the inherited300 steps and uplift scale2. This proves native preparation, not working-grid resampling or erosion.

## SI-265: actual registered geometry and four shore constraints

All63 original native geometry fields are independently replayed and byte-checked. The actual original fine-mode planner selects rows-up for every region, totaling 7,724,800 working cells. All 1,260 geometry checks pass. No working arrays or erosion were generated by this geometry measurement; memory estimates are lower bounds only.

Region66 carries four movable shore-floor cells. The earlier generalization that the remaining regions contain no owned floor constraints must not be used. Resampling, floating-point return and erosion must preserve these four constraints. The other62 regions have none. This is a measured integration obligation, not new geography or permission to change levels.

## SI-266: preservation parser incident and retained repair

Preservation auditv26 failed in PowerShell ConvertFrom-Json with a managed synchronization exception before writing cataloguev49. The exact input at failure was not reported. The incident record preserves that limitation; no native process crash or terrain mutation was observed. New auditorv27 uses dictionary JSON objects and dictionary traversal while preserving every binding, hash, length and missing-file gate. A passing audit does not prove the underlying runtime defect resolved. One read-only rg command also used a literal wildcard Windows path; a filename-filter search corrected that navigation miss without changing data.

Cataloguev49 passes: 3,377 assets, 14,090,000,397 bytes, all3,185 prior assets and both original inputs unchanged. It includes native preparation arrays and Region121 checkpoints42–74. Integrity retention is not a verified independent backup. Failed attempts, scripts, controls and snapshots remain preserved.

## SI-267: checkpoint-boundary continuation

Region121 reached74/600 before acknowledging HOLD_carrand_remaining_preparation_v1 for step75; no numerical worker was interrupted. Its exact process identity and both held parents were rechecked. After committed delivery release only this child hold. Successful child completion600 releases Region143 at58; regional completion600 releases northern at32. Source pins remain unchanged; no automatic retry or simultaneous numerical jobs are introduced.

## SI-268: remaining-work estimate and scope

The status estimate remains50–60% work remaining for the Carrand terrain/hydrology pilot and representative reuse proof, not the world rollout. Identifiable serial compute is approximately25–35hours; broader continued implementation and verification approximately4–10days, excluding author review waits. These are low-confidence engineering estimates, not an equal-weight checklist percentage or guaranteed finish date.

Remaining work: working-grid preparation and original erosion for the63 regions and the unfinished larger domains;51 whole fitting groups and native return; source lake-ID migration; actual receiving carve of3,941 features and26 seals; complete glacial/seam/interior/integrity stages and land/island/river joins; review plates; catchments, compatible forcing and separate lake/system ledgers; downstream tailwater/coast and hydraulics; representative reuse proof on other terrain. The goal remains active. No new author decision is needed for this milestone.

## SI-269: delivery metadata parse discrepancy

The v99 delivery helper v1 failed with JSONDecodeError at line478 column15 (char20710) before writing its manifest. The first traceback did not identify the file; no malformed input is inferred as proven. Separate PowerShell dictionary and Python standard-parser scans each checked all1,337 fresh JSON files and found none invalid. The underlying cause is unresolved. The failed attempt is retained as carrand_delivery_parser_incident_v1.json. Version2 keeps every delivery gate and adds exact path/byte identity diagnostics plus an unchanged-file check around parsing; no numerical recipe or array changes and no automatic numerical retry occur. This follows the separately recorded PowerShell managed-parser incident; neither incident is certified resolved by a later successful check.
Delivery diagnostic follow-up: version2 repeated the parse refusal, this time naming carrand_fit_region_121_segment_070_v1.json (38,418bytes, SHA2567fbc4e526e4b64e25b66fb35c5640ad17595f924f5cd94645fd7a461a447703d). Independent PowerShell parsing accepts the exact file and its hash agrees; the reported text location is valid JSON. Cause remains unverified, with an earlier similar incident already recorded for Region121. Version3 changes only the full metadata-validation parser to Python's standard-library pure-Python scanner/string parser, additionally hashing the actual parsed buffer and retaining unchanged-file checks. Both failed helpers and incident records remain. No file is excluded or rewritten to pass.

## SI-270: complete original working grids for all smaller regions

All63 regions now have saved original rows-up start fields, distinct ownership/outlets, registered geometry fingerprints and all four erosion parameter arrays. The inherited300-step schedule and uplift scale2 are unchanged. Independent original-driver AST replay passes 1,827 checks over all7,724,800 working cells. Region121 advanced through93 before acknowledging the boundary hold for94; no active worker was interrupted.

Region66's four movable native shore-floor constraints produce28 working-cell bounds. The actual original dtype/positive-return operation preserves them on the simultaneous limiting surface, with minimum native float32 margin 0.010009765625m. No starting terrain was raised. The other62 regions have no movable floor bounds. Every dry-bank/nonoutlet, parameter and ownership check remains; only Region121's inapplicable18-outlet-repair comparison was removed from the general verifier. Parameter batch receipts bind the actual per-region controls, rather than pretending each is a separate process receipt.

## SI-271: full300-step erosion and exact whole-schedule comparison

Region66 completed its original300-step erosion schedule with the active floor-aware engine and six immutable50-step checkpoints. All histories, pit baselines and numerical ledgers are retained. A fresh independent run executes all300 steps uninterrupted. The comparison passes 28 checks: maximum final float64 terrain difference0m, original pits and crest histories exact, every numerical per-step ledger field identical. Only elapsed seconds are excluded. This is an actual whole-region whole-schedule comparison, not a zero-step or input-only proof.

The largest small region,7, also completed300 steps over 856,863 model cells with 208 diffusion substeps. Its bounded job took 746.978s with reported peak memory 277,618,688bytes. It has no movable floor and uses the original no-floor engine delegate. Six full float64 checkpoints, complete histories and all sediment ledger checks pass. Whole-group fitting and final native terrain are still pending.

## SI-272: scoped profile refusal and correction

The first full-schedule profile was refused by the unchanged execution-policy validator because the required preceding-stage names were missing. No runnable profile or numerical worker was produced; its dependency file and refusal record remain. Builderv2 explicitly binds the actual completed native-source, native-preparation, resampling and checkpoint proofs under the required names. No stage gate, resource bound, numerical source or author terrain choice was relaxed. One read-only navigation miss used an abbreviated nonexistent fine-verifier filename and was corrected from the file inventory.

## SI-273: full smaller-region continuation and parent release

New controller40240 is initially held for RUN_RELEASE after delivery. It runs the remaining61 regions largest first, one fresh bounded300-step job each, with unchanged50-step immutable journals. The measured largest pilot fits the existing30-minute limit. Before every job it checks pinned sources, the actual Region121 parent process/creation time, exact parent hold and disk reservation for all remaining maximum-budget outputs. Any preparation, numerical or verification failure creates STOPPED and leaves all parent holds intact; no automatic retry.

After all63 regions are complete, the child publishes a complete manifest and atomically releases only Region121's exact remaining-fine hold for94. Region121 completion600 releases Region143 at58, whose completion600 releases northern at32. The child accepts cooperative holds between complete region jobs. Neither completed growth nor controller success implies whole fits, completed terrain, visual approval or hydrology.

## SI-274: preservation and outstanding integration

Cataloguev50 independently verifies 3,806 assets / 14,915,756,662 bytes. All3,377 previous assets and both original inputs remain exact. It covers all working-grid/parameter/rounding arrays, Region66's two complete runs, Region7's complete run and Region121 checkpoints75–93. The prior parser incidents remain recorded; successful integrity checks do not establish their root cause or an independent backup.

Next: finish remaining raw growth and51 whole fitting groups, native return and source lake-ID migration; actual receiving carve with complete-context controls; glacial/seam/interior/integrity stages and land/river/island joins; final review plates; catchments, forcing, separate lake/system ledgers and hydraulic/tailwater validation; representative reuse proof. The full author-approved geography remains authoritative and the goal active.

## SI-275: native delivery fault; continuation remains held

After all numerical jobs and independent preservation cataloguev50 passed, the direct metadata delivery helper crashed with a Windows access violation in Python313/Lib/json/decoder.py line347, called from record_carrand_small_growth_progress_v1.py line165. This time the failure is a native fault, not an ordinary JSON exception. The exact input was not reported. No delivery manifest was written and no RUN_RELEASE was issued. A targeted Application-log query returned no matching event; the faulthandler trace is retained in carrand_small_delivery_native_fault_v1.json. No root cause is established.

Controller40240 was confirmed alive with FILETIME134363472110596369 and remains initially held. The explicit HOLD_carrand_delivery_native_fault_v1 further blocks it; Region121/143/northern remain at93/57/31. The completed terrain jobs and all3,806 assets remain retained. Contractv101 overrides the preceding release-after-delivery instruction: first conduct a fresh bounded runtime diagnosis, then complete a stable metadata delivery before any numerical continuation. No automatic retry, resource increase, installation or host change occurred. The goal remains active; the next available work is runtime diagnosis, not another terrain run. The metadata helper ran directly with -B, whereas numerical workers use the bounded import/runtime policy; this difference is an investigation lead, not a verified cause.
## SI-276: fresh bounded metadata runtime diagnostic

The prior goal turn made numerical progress and preserved a new native delivery fault. Current live process checks confirm all four controller identities and that the new child has no RUN_RELEASE. One explicit new policy-check diagnostic ran in the existing owned worker, with process affinity mask15, unchanged resource limits, fresh heavy-import cache prefix and bytecode writes disabled. It passed in19.0450026000035s, checking all3,806 saved assets and both original inputs against their exact identities. Both standard and pure-Python JSON parsers agreed across1763 JSON files; 19 Python sources parsed; all1820 inventoried metadata files retained exact bytes before/after verification. A flushed before-operation log identifies every hash/read/parse target for future fault localization.

The probe uses the same installed runtime. JSON modules were already imported by the launcher before its fresh heavy-import prefix: their cache bypass is not claimed. No cache corruption, bad hardware, interpreter bug or native-fault root cause was established. The passing numerical runs are retained, not repeated. This is evidence for the bounded execution route, not certification of general host stability.

## SI-277: bounded delivery route and conditional continuation

Final milestone publication is moved from the direct unbounded helper to publish_carrand_small_growth_v2 inside the owned worker. It retains all source/asset/metadata gates, independently rechecks the current corpus and exact parent holds, and records the diagnostic. Contractv102 preserves every earlier terrain choice and conditionally admits release only after a passing terminal delivery receipt, stable local commit and exact hold identities. Controller40240 then finishes61 regions before releasing Region12194. No controller or numerical source was edited; no new resource allocation, installation, host configuration or automatic retry is authorized. The native-fault record and direct failed helper remain retained.
## SI-278: complete actual prepared fitting membership

The previous status turn was a verified wait on live controller 40240. Region 5 then completed 300/300 steps in 592.210 s, retaining six checkpoints, with 223,084,544 bytes reported peak job memory and 11,047,627 output bytes. The child acknowledged the new hold at the Region 16 boundary without interrupting a numerical job. Parent holds and every pinned numerical source remain unchanged.

The new bounded inventory reads all 67 actual prepared ownership masks and their registered source group/type fields. It accounts for 7,069,886 owned growth cells; the 51 selected fitting groups contain 5,069,771 actual prepared cells, versus 5,069,775 in the historical source plan. No owned overlaps or added selected-group cells occur. The four exclusions belong to group 89, native indices 12661204 through 12661207. Independent verification reproduces exact sorted sets and per-region/group counts from prepared masks and full-sheet group/type arrays. Direct physical-control reads identify all four as approved water (historical class 12), protected and unowned in both covering preparations, Regions 4 and 12. All 11 independent checks pass in 3.312 s; the inventory passed in 18.114 s. No terrain, mask, shore, water level or numerical recipe changed.

Complete prepared membership is now proven. It does not prove finished raw growth, native return, complete spatial operands for smoothing/fitting, whole fits, terrain joins or hydrology. Those remain next. The sparse native membership array and exact region dependencies are retained for the real fitting stage.

## SI-279: setup refusal, preservation and continuation

Profile builder v1 was refused before launching any worker because it omitted the preparation policy's required native_source and geometry stage names. Its source and partial dependency file are retained. Builder v2 adds actual passed source and geometry receipt bindings; no gate was removed. Both subsequent numerical jobs passed with zero active workers and unchanged sources. Preservation catalogue v51 verifies all 3,813 assets (14,934,479,472 bytes), including all 3,806 prior assets, 496 checkpoint blobs, the new membership array and both original inputs; no independent backup is claimed.

Contract v103 preserves all prior author decisions and records membership completion, three completed small regions and 60 remaining. Final metadata verification stays inside the owned bounded worker. Commit the stable milestone and release only HOLD_carrand_prepared_membership_v1 at Region 16. Existing controllers handle later parent releases after their full schedules. Do not edit their pinned sources, release parents early or retry numerical/native failures automatically. The earlier metadata native-fault cause remains unverified.
## SI-280: actual completed erosion returned to native terrain cells

Region16 completed300/300 steps in347.349s, retaining six checkpoints, with217,382,912 bytes peak job memory and10,067,286 bytes output. Controller40240 acknowledged HOLD_carrand_native_return_v1 at Region38 with no interrupted job. Regions66,7,5,16 were then returned from complete immutable float64 journals through the original driver AST return: engine float32 delivery, Gaussian float64 filtering, native linear sampling and final float32. The original SARAL.restore function reinstates fixed physical targets, followed by the driver's ownership-only assembly into prepared native start heights. Filtered, restored and assembled arrays are all retained separately. No erosion is repeated; no floor clamp or new smoothing recipe is introduced.

The returned regions cover189,194 native owned cells and160,835 of the exact selected fitting members. All four Region66 native shore constraints survive with minimum margin288.763977m. Smoothing changes309 held-water samples in Region66 before restore; the original restoration and ownership merge leave all9,622 water samples exact. These four regions have zero island and inner-bank cells: their corresponding empty checks do not establish a nonempty preservation proof, which remains required when later regions return.

The producer passes in2.510s. Fresh-process verification recomputes every native output array from the complete terminal checkpoint and original source/prepared masks, with64 regional checks plus five batch checks passing in1.749s. Additional explicit positive-stencil samples include all shore constraints and agree within final float32 rounding. Native owned indices are unique across the four regions and exact fitting membership is preserved. The arrays are raw pre-fit terrain; whole assembly, spatial fitting operands and final terrain remain incomplete.

## SI-281: preserved native-return milestone and continuation

Cataloguev52 checks all3823 assets (14946890930bytes), all3813 previous assets, the new native-return arrays, Region16's six checkpoints and both original inputs. No missing or changed assets; no independent backup claimed. Contractv104 preserves all prior decisions, records these completed native returns and leaves59 small erosion regions. Complete bounded metadata verification and commit before releasing only the native-return hold at Region38. Existing controllers own subsequent parent releases. All pinned sources, serial resource limits and stop-on-failure rules remain unchanged; the earlier metadata native fault has no proven root cause.
## SI-282: held-controller interruption, preserved numerical state

The prior turn made progress: Region16 and four actual native returns finished,64 regional native-return checks passed and cataloguev52 preserved3823 assets. Its final commit tool call was interrupted before execution. On resumption at19:08UTC, an escalated CIM inventory confirmed no Carrand Python controller or worker remained. All four old controllers last acknowledged holds between jobs; their stderr logs were empty and no STOPPED record was present. No numerical worker failure is observed, and the cause of controller loss is not established. The exact old START/hold/ACK identities and last completed positions are retained in carrand_controller_interruption_v1. The native milestone and interruption evidence were committed as b8668d0a1c2dceefac90228c7dac4cdc39647c23.

## SI-283: complete serial continuation queue and fresh preflight

One fresh controller replaces the exited parent/child orchestration. It starts with59 unfinished smaller regions (first38), then continues Region121 at94 through600, Region143 at58 through600, northern at32 through300 and Region12 at3 through300:1676 bounded jobs in order. Finished Regions66,7,5,16 are omitted. Existing numerical workers and their signatures are unchanged. Region12 receives a new profile builder carrying only the already authorized policyv4 wall limit; its original worker, fields and numerical signature remain. Every job requires fresh output/profile paths, checks source pins and preceding terminal state, reserves disk for remaining maximum outputs, and stops on any setup/numerical error without retry.

The bounded preflight passed in21.211s, rehashing all3823 assets and both original inputs, validating the complete retained source closure and parsing its Python syntax, then verifying eight complete float64 journals, exact signatures, retained histories and step positions. No erosion was run. The replacement launched hidden as PID10996 (FILETIME134363925197715539), initially waiting for exact START-bound RUN_RELEASE. Old holds are immutable historical evidence; they are not released or rebound to the new process. Cooperative holds now identify next_task rather than a parent stage. Final metadata verification and local commit precede numerical release. No final terrain or hydrology completion is claimed.
## SI-284: observed reboot and damaged unpublished setup

Region38 completed all300 steps in218.966s, retaining six checkpoints, with194,756,608 bytes reported peak memory and9,525,764 output bytes. The next status request was interrupted. At19:45UTC both CIM and exact PID checks found no Python controller or worker. Windows System events41 and6008 report an unexpected reboot; Kernel-General12 records boot at19:40:50.500UTC. Event6008's reported prior shutdown time predates the observed Region38 run, so it is not used to timestamp that interruption. The underlying reboot cause is not established.

JOB_0002_START.json (370 bytes) and Region42 v2 profile/dependencies (8,306 and39,842 bytes) consist entirely of zero bytes. Their exact identities are recorded in carrand_controller_interruption_v2; the files are retained locally as forensic assets outside Git. Region42's work directory is empty: no attempt record, journal or published numerical state survived. No earlier checkpoint is substituted, and no successful Region42 computation is claimed. The exact mechanism producing the zero-filled setup remains unproven.

## SI-285: verified recovery without repeating completed growth

The owned bounded recovery preflight passes in20.587s. It revalidates all3,823 prior assets and both originals, frozen source closure and nine complete growth states, including Region38's full six-entry journal, float64 state and300-step history. The fresh small-job builder is compared against v2: only fresh generation names, source provenance and metadata publication differ. The numerical worker, engine, schedule and numerical signature remain unchanged. Cataloguev53 independently verifies3,829 assets totaling14,956,223,947 bytes, including508 checkpoint blobs; all prior bytes and all six new Region38 checkpoints match. No independent backup is claimed.

New metadata publication writes a fresh pending file, flushes and fsyncs its bytes, renames without replacing a Windows destination, and checks readback. The controller flushes newly built profiles/dependencies before numerical launch. This addresses an unflushed-write window; it is not proof of whole-machine power-loss durability or host stability. The fresh serial controller21780 is initially held before58 small regions (first42, v3 paths), followed by unchanged Region12194–600, Region14358–600, northern32–300 and Region12 3–300. Sources, resource limits and stop-on-failure behavior remain enforced; old malformed files are never overwritten or interpreted as valid configuration.

The updated completion estimate remains50–60% work remaining,25–35h identifiable serial compute and4–10days continued work excluding author review waits. This is an uncertain engineering estimate for Carrand terrain, hydrology validation and representative reuse, excluding world rollout. Remaining stages are full growth, native return/51 whole-group fits, distinct lake-ID integration, receiving-channel carving and all later terrain joins, review, catchment/water-balance/hydraulic validation and reuse proof. Host interruptions increase uncertainty. All author geography and elevations remain unchanged.
## SI-286: actual fitting spread operand and complete finite support

The prior goal turn made progress: observed reboot recovery preserved all3,829 assets and nine growth states, and restarted the actual Region42 worker in fresh paths. Regions42 and17 now finish300/300 steps in155.4303005s and197.5527551s respectively, retaining six checkpoints each. Controller21780 acknowledged the cooperative hold before Region29 with no interrupted numerical job.

The fitting producer executes the original D48 AST sigma/denominator/spread equations on the full7,572-by8,192 native grid. Its actual51-group membership is the independently proven5,069,771 prepared cells, excluding exactly the four protected water cells. A radius29 square-support scan proves no other source group can influence any selected cell; external source membership is a conservative upper bound. It saves the actual float32 denominator and two distinct scale/signed-offset probe results, plus complete native-coordinate crop bounds. Probe values are operator tests, not physical terrain or fitted coefficients.

The fresh independent verifier reconstructs each of the51 crops from the global source group map and exact protected exclusions. An independent chessboard-distance test checks external group separation; every denominator, scale probe and signed-offset probe is bit-identical to the original full-grid calculation on all5,069,771 cells (255 group checks). Native-edge reflection is retained and artificial crop boundaries sit outside each output stencil. Producer time16.1659192999998s; verification time13.7856919999999s. The actual15-km spread operand is ready for whole fitting; static fit fields, complete raw growth and other post-fit operators are still required. No whole fit, channel carve, terrain approval or hydrology completion is claimed.

Cataloguev54 verifies3842 assets totaling15007843458 bytes, including all3,829 previous assets and the new checkpoints/spread operand. No changed/missing assets and no independent backup claim. Contractv107 preserves every author decision. After bounded delivery and commit, release only HOLD_prepared_spread_v1 and continue serial growth at Region29. No runtime fault or scientific source change occurred in this milestone.
## SI-287: complete raw core fitting fields

The prior goal turn made progress: Regions42/17 finished, complete prepared15-km spread support passed, and Region29 resumed. Regions29 and3 now finish300/300 steps in113.8287558s and393.9624157s, retaining six checkpoints each. Controller21780 acknowledges the next boundary before Region27.

All5,069,771 members of the51 complete prepared fitting groups now have their unmodified native inputs saved: source group/type/class, prepared start and ceiling, fitting reference, ruled mean/peak, transient flag and hill-headroom exclusion. Original source arrays and per-region dtypes are retained; assembled vectors use lossless safe type promotion where sources differ. Raw mean/peak fields await the original fitting block's ordered compensation and margin rules. Every contributing preparation has the transient field present; an absent headroom-exclusion array maps to the original driver's explicit false fallback. Prepared start and fitting reference differ at5050183 cells; this difference is preserved, not silently flattened.

Fresh-process verification compares every field sample and recorded source dtype to its original prepared/source arrays, including exact round-trip through each promoted vector type. Northern sparse data are independently gathered by native-index search rather than the producer's dense reconstruction. All51 summaries and670 regional field checks pass. Build15.9771326s; verification18.3074225999999s. These are core fitting operands; global branch setup, stamp contacts, plateau followers, canyon and other post-fit operators, complete growth and actual fitting remain incomplete.

## SI-288: incremental native terrain returns and preservation

Only newly completed Regions38,42,17,29,3 are returned through the unchanged original float32-delivery/Gaussian/native-linear operator, fixed physical-control restoration and ownership-only assembly. Their complete300-step journals are retained. Fresh independent verification checks every output cell plus direct-stencil samples and proves no owned overlap with the earlier four-region return batch. New owned cells:193322; combined owned:382516; new selected fitting cells:168135. The new batch's physical constraint counts are shore:0, water:0, islands:0, inner banks:0. A zero count never establishes a nonempty preservation proof; later large-region returns must exercise those controls.

The v1 verifier contained a batch-specific requirement for exactly four shore constraints. V2 retains every per-cell floor/bank/water check, checks the full present-constraint count, reports counts explicitly and adds disjointness from the previously verified batch. No threshold on an existing physical constraint was relaxed. A PowerShell source-generation command initially had an invalid quote escape; parsing refused it before any file or worker was created. Removing the unnecessary no-op replacement corrected setup. Exportv1 was rejected by its uniform-dtype assertion for Region121 source_upland_mean_m before any output array was written. The diagnosed cause is mixed source precision: the corrected v2 export safely promotes each common vector without changing any value, records every original per-region dtype, and independently checks exact round-trip. The failed v1 receipt/source remain retained. Verifierv2 then stopped on a metadata KeyError: group/type arrays use the shared membership dtype record rather than the per-region numeric-field dtype record. V3 reads the correct explicitly named record and retains all value, safe-promotion and round-trip checks. The passing export array was not regenerated. Both rejected receipts are retained. No native runtime failure or erosion retry occurred.

Cataloguev55 verifies3860 assets totaling15119738238 bytes, including all3,842 prior assets, new checkpoints, core fitting arrays and native returns. No missing/changed assets; no independent backup is claimed. Contractv108 preserves all author decisions. After bounded delivery/commit, release only HOLD_core_fit_fields_v1 and continue54 small regions plus the four large schedules at Region27. Whole-system native assembly, fitted terrain and hydrology remain incomplete.