# Downstream coverage across Lishan and Palantine

16 December 2026 · domain104 · Phases A through C · Nonbinding diagnostic

## A. Locate the dependency

Replayed the 13 boundary103 cases. For each stop the independent steepest descent reproduces its contributing count exactly. [Inventory](audit_r1/out/stops.csv) includes native row and column, physical contributing area, heights, known and competing contacts and the earlier flat result. See [competition by source](audit_r1/out/summary.json). Counts refer to starting cells from a common 9,230,007-cell population. They are correlated upstream contributions, not river counts or discharge.

In free s461a20, 105,849 of the 107,244 starts in the earlier frontier-first or unsupported class compete with drawn channels. Only 1,395 compete with the window edge. The shared case gives 101,663 and 1,395. One exterior stop at native row 2070, column 6014 accounts for 103,890 and 99,704 of those starts (307,717 and 295,860 km² respectively). Its diagnostic elevation is 321.324 m. The earlier registered path required 338.597 m. A mapped group 14 contact at row 2035, column 6125 lies at 312.891 m. A low pass alone cannot prove a continuous path, so the tests below also check every step.

## B. Trace the receiving network

Rechecked the current LP drawing hash and reused the existing [net82 inventory](../net82/). Reconstructed one lower adjacent successor per existing routed source pixel within its group or into the designated receiving water. Every one of 102,531 samples has a descending chain in the old source representation. Of these, 97,526 remain available for ordinary channel contacts. Groups 37, 44 and 52 are excluded from that shortcut because the corrected rim and split supersede their old routing. The existing regional handoffs remain in place. [Group checks](links_r1/out/groups.json) and [directed links](links_r1/out/links.npz).

All 535 group 14 samples reach R01. Group 32 provides one descending R01 opening to sea. Ertu has one opening per arm through groups 91 and 92. These are distinct from direct arrival at either downstream arm. Group 22 links Saral to Carrand and group 125 leads from the southern island lake to sea in this diagnostic. Lake crossings use shared stages and explicit outlet links. They do not predict discharge. Carrand, Osul and Wuran remain distinct receiving contacts. No new northern lake transfers were assumed.

The three waterfall paths and both western arms retain the corrected crossings, geodesic profiles and separate downstream contacts. See [connections](links_r1/out/connections.json) and [stations](links_r1/out/stations.csv). These are reach checks. Raster channel delivery, bifurcation hydraulics and the northern water partition remain separate issues. The Santhoman canal remains excluded. The four small unassigned source groups in net82 remain unassigned.

## C. Change one factor at a time

Only the previous strict dry stops are evaluated. Every step may stay level or descend, including alternatives to the steepest descent. No depression filling, cut, imposed saddle, height update or new receiver assignment is applied. This is an existence test. Earlier flat-only results kept every descending choice fixed, so the two baselines differ. Reaching a registered channel or approach establishes contact. Terminal delivery still depends on the reach checks.

1. Original window, earlier mapped contacts.
2. Same window and heights, adding verified channels when the contact can step down to the source profile.
3. Add 128 native cells of adjoining terrain on each side.
4. Cover the entire routed LP network in the existing terrain reference, 5,870 by 6,250 native cells. Check that every routed source pixel is represented.
5. Add the full LP sheet as a sensitivity test. Outside the routed window only, use positive finite legacy v13 land as a provisional elevation guide and the current drawing for sea connected to the image edge. Unsupported land and inland blue remain unknown. The outer guide is not proposed terrain.

Each extent preserves the regional overlap exactly. The regional water mask is verified against the source after applying divide98's existing exclusion of six obsolete class 9 samples. Locked contacts, the rim and closed faces never relay a path. The test keeps existing P4 routes and previous resolved endpoints untouched by examining only strict stops. The full-sheet readback checks every stop unexposed to the preceding frame for identical results.

Multiple contacts are possible. Supported means at least one path with no reachable unknown or protected contact. It does not imply uniqueness. Open and protected counts include alternatives even when a known route exists. Interior stops lack any non-rising route to a known, unknown or protected contact. Neither depression legitimacy nor a need for excavation follows from that alone.

## Findings

Starts lacking any non-rising route to a known contact, by extent. The registered column changes only which drawn channels are recognized. Counts match for the two saddle treatments unless a pair is shown as free / shared.

| Case | Original | Registered | Adjoining | All routed groups | Full LP |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base | 5,430 | 2,089 | 1,394 | 9 | 9 |
| 173 5 m | 4,824 | 2,138 | 1,503 | 23 | 23 |
| 173 20 m | 6,757 | 3,742 | 2,262 | 790 | 790 |
| 307 5 m | 4,906 | 1,851 | 1,513 | 124 | 124 |
| 307 20 m | 6,370 | 3,084 | 1,689 | 294 | 294 |
| 461 5 m | 6,354 | 3,185 | 2,443 | 1,050 | 1,050 |
| 461 20 m | 112,459 / 108,273 | 3,991 | 2,644 | 1,239 | 1,239 |

The independent [contact witnesses](sheet_r1/out/witness.json) for the largest affected stop show two ways to the same lake in both treatments. The 49-cell route reaches group 14 within the original window, with 21 level steps. The 312-cell route reaches R01 directly, with 136 level steps and 76 cells outside the original window. Both reach the same lake system. Neither establishes the actual channel or a strict grade. The wider window explains an alternative route. Recognizing the internal river explains why the same stop can already connect inside the original window.

The full LP sheet adds no previously missing connection in any case. It reduces the number of potentially competing unresolved routes. For s461 at 20 m, exposure falls from 4,010 to 1,341. The latter figure overlaps known connections. Only 1,239 have no known contact, of which 1,238 stop in the interior. These counts cannot be added. In the earlier frontier-first subset of this pair, allowing a path to dip and rise up to the starting level explains another 32 starts. No such routes were adopted.

[All 65 comparisons](sheet_r1/out/results.csv) · [Traversal cross-check](sheet_r1/out/verified.json) · [First pass](extent_r3/out/coverage.json)

The independent per-stop search and reverse propagation over the reachable cells agree for all six flags at every stop across the first four conditions in all 13 runs. The sheet test additionally checks unchanged flags where the preceding boundary was unreachable. All reports count upstream starting cells. The first row for an extent series reports total reachable in the gain field. Later gains are incremental.

## Remaining dependencies and recommendation

The [contact comparison](contact_r1/out/summary.json) separates possible contact sets from contributing counts. No tested stop can reach the outer LP sheet edge. Some still touch unsupported data. The [residual inventory](contact_r1/out/residual.csv) ranks these, protected contacts and dry interior stops by contributing area. W denotes direct water, G a drawn river group, with its diagnostic receiver after the dash. Multiple approaches can lead to the same water. Matching failure totals do not establish matching destinations. In s461 at 20 m, 232 of 4,713 shared stop coordinates differ in possible first contacts, and four stops occur only in the shared treatment. These are potential choices, not proven transfers.

Of the 1,238 interior failures in that case, 1,199 start their unresolved segment within four cells of the **old regional frame**. In s173 at 20 m the figure is 783 of 789. The baseline has zero of seven. Counted from [residual rows](contact_r1/out/residual.csv) with interior true and min(y−1350,5999−y,x−2700,6249−x) ≤ 4. The original construction excluded an outer strip from editing. This concentration implicates how elevations were constructed across that strip. Since the starting sample is selected for exterior stops, a causal conclusion needs a shifted-boundary test.

Carry the verified receiving graph into construction before setting regional elevations. Shift the construction boundary independently of geography and repeat with one shared elevation field across the join. Hold the evaluation footprint fixed, test whether stops move with the old strip, and compare actual downhill assignments, flat lengths and alternative receiving waters. Keep alternative branches explicit. Resolve unsupported contacts where they affect the decision. Defer saddle selection and erosion. No evidence here calls for changing the drawing, manually carving a route at the named stop or expanding past the LP sheet.

## Execution

Seven supervised jobs, 466.86 seconds, 10,529,405 logical output bytes. [Receipts](jobs.csv) and [source and array hashes](identities.csv). Retained extent_r1 unsigned label failure and extent_r2 legacy mask disagreement. Both corrected before comparison. The gates allowed each job with existing warnings about 54 unlocated obligations and unresolved corridor extents. No conflict identified among the controls tested. No production attempt, layout, erosion, map change or terrain acceptance.
