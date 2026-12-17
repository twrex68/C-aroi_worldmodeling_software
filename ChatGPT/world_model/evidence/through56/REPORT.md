# C-056 • LP-E031 regional continuity

**Failed. Retain C-050 drainage and the C-051 visual comparison.** [Switch the native views](COMPARE.html) · [40 km normal light](verify_r2/out/normal.png) · [76 km context](verify_r2/out/context.png) · [Checks](verify_r2/out/VERIFY.json) · [Measurements](verify_r2/out/results.json)

## What the experiment shows

The principal south-to-east river can join the retained branch and a smaller feeder at the C2 junction. All saved water samples have non-increasing wet paths to the end of the modeled reach. Each new axis descends strictly. The principal axis contains 1,369 samples and drops from 24.508 m to 13.096 m at the junction. The outlet continues to 12.945 m. That is one native link downstream. It ends inside the context. Neither discharge nor a 50 m route to sea was tested.

Of the 159,834 originally dry southeast starts, 71,408 reach modeled water, including any newly wet starts. The old panel had 21,254. These are 44.7% and 13.3%. The widened boundary and added water both affect the difference. It cannot establish that every destination is correct. The prototype uses the main branch, old reach, minor feeder and outlet from the regional graph. It does not bind all 89 boundary crossings.

## What failed

| Check | Saved result |
|---|---|
| Original wet cells, heights and stages | Exact |
| Dry descent within 76 km | All dry cells reach modeled water or a permitted outer sample |
| Original control catchments | Internal heights and receivers exact, one new outside donor each |
| C-050 dry links | 272,700 changed, including 11,524 original channel donors |
| C-050 channel elevations | 16,755 changed |
| 40 km crossings | 34 incoming and 33 outgoing, previously 31 and 33 |
| Straight runs at least 1 km | 411 across the trial, five in the central view |
| Southeast median 1 km relief | 38.26 m against 35.28 m in C-050 and 36.07 m in C-051 |
| Southeast fine residual | 0.440 m against 0.454 m in C-051, within limit |

The normal-light view still shows a smooth belt along the new channel and an obvious rectangular change in relief near the old panel boundary. The two river courses read more clearly than their smaller valleys. The visible extent is 801 samples at 50 m and the context is 1,521 samples. The outer band is experimental. Failed controls precluded blind review and acceptance.

## Reproduction and decision

The regional graph, prior reference comparisons and hydrology literature are documented in [tracks15](../tracks15/REGIONAL-CONTINUITY.md). The separate regional experiment uses the C2 parent, C-051 land template, preserved water and existing channel_network routines. The new branch radii, bank response, taper and outer relief amplitudes are exploratory. No production surface or frozen check was edited. The registry gate warned of 45 unlocated obligations and 15 unresolved routes.

The first build stopped on a short outlet. The first repair used the available complete link and the existing midpoint interpolation. The second repair protected the two draining subtrees and softened the join. Its grading still raised 334,861 samples by up to 27.69 m. Eight changed cells in the expanded protective band lie outside the two exact interiors. The readback uses independent steepest descent and reverse wet traversal. The original wet and stage checks do not certify correct hydraulics. See [jobs](jobs.csv), [source hashes](inputs.json), [saved evidence hashes](identities.csv) and [link differences](verify_r2/out/differences.npz). Binary outputs are retained locally.

Stop after the two repairs. The next decision is whether to test a fresh basin-first construction with both corridors and their divides defined before relief and a separately authorized replacement for the derived C-050 receiver field. Preserve authored routes, water stages and junctions, and explicitly reconcile changes to the previous synthetic drainage before another trial. No such change is authorized by this result.
