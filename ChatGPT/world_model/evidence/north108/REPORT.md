# Northern drainage transfers and protected flat routing

16 December 2026 · north108 · Engineering diagnostics only

## Transfer audit

Traced all 10,330 repeated starting cells that changed from a northern lake to marine contact between the widest shift105 solve and join106. The three earlier receiving classes were Carrand (3,965), Wuran (1,994) and Osul (4,371). All retain the marine endpoint class in open107 after withdrawal of the P2 protection. All were direct water contacts on both sides. None ends by following a shortcut through the new channel registry.

All new receiving points are blue on the current LP drawing, classed marine in both net82 partitions, connected through marine water to the reference window edge and outside the D-109 signed beds in both native coordinates and projected drawing pixels. All prior endpoints were also blue. Of those starts, 1,515 formerly ended inside a signed native lake bed. Contact tests cannot prove the historical lake catchment is required or that the new watershed is geologically preferable.

The first changed steps occur 178–1,006 cells inside the original frame. The first-divergence elevation fell on 10,174 starts and remained unchanged on 156. One repeated divergence at native row 2092, column 3748 is in the old Carrand bed but treated as land by the current registration, affecting four starts. The old elevation there was 898.87 m, the joint solution 877.89 m and the Carrand water stage 914.40 m. This is a shoreline registration issue. The old signed footprint and the current shoreline cannot both be applied literally at that location.

[First changed steps and contacts](trace_r1/out/contacts.csv) · [Per-case summary](trace_r1/out/summary.json) · [Causal comparison](cause_r1/out/causes.csv)

## Why the routes changed

The paired counterfactual retains the open107 exterior but puts the shift105 heights back inside the full observation rectangle. All 10,330 recover their prior lake class. This isolates the change to the interior elevation response to adjoining receiving heights. Direct replacement of exterior receiver labels cannot explain the transfers. Only 52 of the first divergent steps occur within the original evaluation mask. The decisive changes are mostly in adjoining terrain.

At the first changed step, the median amount added above the same input minimum fell from 33.10–39.23 m across runs to about 0.071 m. Individual elevations fell by up to 402.33 m. In 6,639 cases the new height there is below the former receiving lake's water level. The old interior solve had raised ground to reach available targets. Lower seaward routes became available in the shared solve. This explains the direction of change without proving each new divide realistic. Do not force the historical catchments back into place.

The full-path check counts 1,483 former paths crossing a signed footprint at a dry routing cell. On the new surface eight starts still cross signed bed cells before reaching the sea. Each of four affected variations touches 21 old Carrand bed cells marked dry in the current source. These are repeated observations, not 84 unique locations. The remaining two variations have no such crossing in this transferred subset. The signed masks come from the hashed D-109 bed files. The drawing uses the existing registration and water classifier. Preserve the current shoreline ruling and the D-109 stages. Treat relative-depth transfer where footprints differ as unresolved pending reconciliation. Do not promote the provisional marine partition to authored geography.

## Flat routing

The [reusable solver](flat_router.py) takes the strict terrain receivers, approved terminal IDs, exclusion mask and physical neighbor distances. It certifies complete downstream paths first. It only reassigns cells stopped on exact equal heights, starting with lower flats. It avoids forbidden contacts and defers components with competing receiving systems. Within a single system it routes by shortest physical path over the flat. The deterministic tie break uses terminal and native indices. No height changes are allowed. Resolution and grid-rotation independence of the tie break remain unproven.

Eight [fixture checks](flat_r1/out/fixtures.json) exercised valid and blocked exits, same and competing systems, sequential flats, blocked downstream chains, a near-equality and an invalid receiver jump. On the six live open107 surfaces the solver changed zero receivers and the 9,230,007 scored starts in every case retained complete delivery. P2 stays released. An archived shift105 challenge retains that fixture's historical exclusions solely for regression testing. Across six runs, 15,399 of 34,828 previously unresolved starts gained a safe path. The remaining 19,429 remain unresolved on those old surfaces. All existing approved deliveries and the P4 checks passed. The old fixture is not a production surface.

[Live and archive results](flat_r1/out/results.json) · [Routing integration](runflat.in) · [Tests](tests.in)

Counts pool repeated starts over variations. They are not independent rivers, physical area or discharge.

## Erosion decision

The drainage engineering is sufficient for a bounded diagnostic outside the disputed northern catchments. Hold unrestricted erosion. The live interior has complete delivery under the tested controls, and the flat pass is a no-op there. No evidence supports restoring P2 protection. No erosion was run.

Before allowing erosion near the disputed shoreline, reconcile the older signed bed footprint with the current drawing in a shared coordinate frame. Recheck affected catchments, water levels, channel joins and any loss of the required connected lake system. A future trial should keep an unmodified control, use identical inflows, isolate the erosion effect, and check whether detail or divides change because of inherited grading. Keep observations away from the 303,210 unresolved exterior frame starts per variation. No full navigation or hydraulic proof is claimed.

[Job receipts](jobs.csv) and [array and source hashes](identities.csv) cover three supervised jobs, 201.61 seconds and 995,756 logical output bytes. The gates report the standing 54 unlocated obligations and unresolved corridor extents. The code is integrated with the diagnostic harness. No production deployment, terrain acceptance or source map change.
