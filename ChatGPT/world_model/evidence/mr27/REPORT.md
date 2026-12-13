# River terrain for the marked systems

Both marked split-outlet lakes now have a terrain constructor that starts each valley at the same lake level, grades it down to its own sea mouth, and builds higher land between the two valleys. The tests route water down the resulting ground by its steepest downhill neighbour. All four branches reached their indicated coasts. All **233,784 native cells** in the LP model and **114,251 cells** in the AU model drained to those mouths, with zero unintended sinks. The shared lake and sea surfaces stay level up to the actual banks. [Gentler terrain and drainage results](divlow_r1/out/DIVIDE_CHECK.json)

## Divides between lake outlets

The gentler construction produced separate valleys with raised plains or hill country between them. The heights below are engineering trials for lakes without a final rebuilt surrounding plain. Each lake was tested at 35 m and at 105 m above sea level. Each coast was fixed at 0 m. The table gives the highest point on the drainage divide above the shared lake surface.

| Lake on the author's map | Lengths of the two outlet valleys | Highest divide at a 35 m lake level | Highest divide at a 105 m lake level |
|---|---:|---:|---:|
| Northeastern LP lake | 1,417 km and 905 km | 238 m | 195 m |
| Western Arisca–Ulthwain lake | 1,563 km and 1,245 km | 185 m | 161 m |

At the lower lake setting the LP rivers fall an average of 0.0247 and 0.0387 m/km. The AU rivers fall 0.0224 and 0.0281 m/km. Every consecutive bed and water station descends. A steeper set of hillslope parameters also separates the catchments, with much taller divides. Both parameter settings passed at both lake levels, and overlapping terrain windows matched exactly. The gentler setting demonstrates the divergence with considerably less relief. Final stages and local relief depend on the rebuilt plains, fixed terrain features and the standing lake-to-plain rule. Discharge shares remain a hydrology result. The earlier AU evaporation deficits remain a climate feedback target. [Higher-relief comparison](divides_r3/out/DIVIDE_CHECK.json) · [Freshwater and climate ruling](../../../../AUTHOR_RULINGS_2026-09-23_R79.md)

## Main branches, meanders and existing terrain

Every marked system connects to a coast through its drawn branches and inland waters. The 19 LP and 12 AU line branches preserve four drawn forks. The four-pixel southern lake link is retained at the two distinct water bodies it touches. The two pairs of divergent outlets retain their own lake ports, coast contacts and directions. The default LP district entry supplies the ordered, clipped guide geometry to a window, including a branch with both endpoints outside the window. Thirty windows exercised all 19 LP edges. Four separate comparisons preserved the earlier lake, cargo, land and northern waterway fields. [Two-sheet topology and protected areas](topology_r1/out/NETWORK_READBACK.json) · [District readbacks](bindings_r3/out/RIVER_BINDINGS.json)

A terrain-aware meander fit connects two drawn LP confluences along a **751.8 km course**. There are 15,038 stations at 50 m spacing with the exact downstream join included. The fine bends use mapped high ground and dry plain as terrain cues. The tested 600 m bend allowance gave offsets of about 495 m and 514 m to opposite sides of the smoothed guide. The fitted line passes only through eligible dry terrain, without self-crossings or new junctions. Two overlapping requests reproduced the complete fit there. This produces a fine planform; the reach's bed depth and flow still depend on hydrology. [Meander measurements](meanders_r2/out/MEANDERS.json) · [Retained full course](meanders_r2/out/a/journal)

One drawn LP reach grazes the detailed Riftlands floor. A dry-side fitting guide keeps both original ends, clears the floor and its two-cell rim, and preserves the river's general course. Its largest displacement is bounded by 2.72 source pixels. The fitter carries that alternative and preserves the original line in the authored network. None of the nominal LP lines intersects the protected basin footprints or the four signed cargo lake beds. [Riftlands approach](riftpath_r1/out/RIFT_CORRIDOR.json)

## Scope and verification

The authored drawing and both geographic registrations now supply the formerly outstanding through-river routes. The map, required descents and acceptable intervening landforms are sufficient to proceed. Full catchment tributaries, production elevations and seasonal outflows remain to be computed. The construction here consists of native divergent-valley terrain and one finer river course. [Registered systems](../ms27/REPORT.md) · [Author's three rulings](../../obligations/records/lp_mega_rivers_20261127/RULING.md)

The first divide build detected an approach extending into open water. Trimming it to the actual shore exposed diagonal-only marine contacts on LP and lake contacts on AU. The retained diagnosis shows where the raw receivers stopped. Selecting a face-sharing wet cell in the same body restored both routes while preserving the original witnesses. The first district comparison also stopped on a mistyped old receipt digest. The corrected comparison checked the receipt against the prior committed file. All owned jobs are accounted for. [Raw receiver diagnosis](divdiag_r1/out/DIVIDE_DIAGNOSIS.json) · [Software suite](../mt27/REPORT.md)
