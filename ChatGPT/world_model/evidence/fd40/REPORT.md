# Nine deferred LP fjord shore contacts

The survey replayed the ordinary D-110 export at each of the nine other detailed-district holes in the checked 736-square queue. All 2,172 previously missing cells were reproduced. Carrying the physically modeled shore to open sea supplies a bed and exact 0 m water for all of them, with zero unresolved detailed cells on each screen chart. The place lookups carry R94, R122, R125, R135, R137, D-110, and D-126. Existing mapped geography, shoreline stages and fixed numeric controls continue to govern each site. [Survey and measured source bounds](survey_r1/out/SURVEY.json) · [Owned nine-site readback](survey_r1_owner.result.json)

| Branch | Former gaps connected to sea | Added shore water reaching sea |
| --- | ---: | ---: |
| o881 | 19 | 26,061 |
| o928 | 52 | 41,820 |
| o2450 | 82 | 5,511 |
| o57 | 117 | 29,059 |
| o25 | 184 | 11,008 |
| o556 | 260 | 11,148 |
| o3516 | 336 | 25,110 |
| o716 | 515 | 5,821 |
| o2469 | 607 | 44,460 |

The o716 screen also closes all gaps. Its eastward extension shares a 3.2 km edge with the already checked o1598 chart. That edge calls for a paired assembly readback under the existing rulings. Among the isolated charts, o881 ranks first by full recovery and the fewest affected original cells.

The 25.6 and 32 km o881 contexts both fill all 19 original gaps at exact 0 m water. The independent reader traces 26,061 and 26,060 added wet cells to 503 wet cells on the native sea boundary. All 128 fixed beds and all 1,124 previously wet trunk and branch stations pass. Both charts retain coverage throughout the detailed district. One offshore cell is −0.0165 m bed in the smaller fit and remains outside coverage in the larger fit. One unpinned shore cell shifts from −0.0193 m bed to +0.0086 m dry ground. All fixed controls remain exact. Over the common part of the chart the maximum height difference is 5.109 m and the RMSE is 0.147 m. [o881 smaller fit](F:/LP-terrain/terrain/fjords/v6/fd40-o881-8cc243f9f23b14/coast-512.tif) · [o881 larger fit](F:/LP-terrain/terrain/fjords/v6/fd40-o881-8cc243f9f23b14/coast-640.tif) · [o881 build](fit_r3/out/BUILT.json)

The o928 pair recovers all 52 gaps and traces 41,820 added wet cells to 574 native sea boundary cells. Both charts preserve 32 fixed beds and all 454 previously wet marked stations. Coverage, shoreline and stages match exactly across the two fits. The maximum elevation difference is 0.00150 m. Both o881 and o928 fitting halos have zero overlap with the signed R13 shelves. The two sites remain versioned local products for regional assembly. [o928 smaller fit](F:/LP-terrain/terrain/fjords/v6/fd40-o928-44fd02a84c5f93/coast-512.tif) · [o928 larger fit](F:/LP-terrain/terrain/fjords/v6/fd40-o928-44fd02a84c5f93/coast-640.tif) · [Both independent readbacks](verify_r1/out/VERIFIED.json)

The first constructor imposed exact support equality across the entire chart and withheld o881 while retaining the fully matching o928 pair. A follow-up tried to reuse the immutable o928 restart identity with different provenance and stopped at the store check. The final constructor preserved the original o928 files and retained o881 under its own identity with the two differing cell states recorded explicitly. The independent reader reopened all four TIFFs and exited 0. [First fit owner](fit_r1_owner.result.json) · [Immutable-store refusal](fit_r2/out/FAILURE.txt) · [Final fit owner](fit_r3_owner.result.json) · [Verifier owner](verify_r1_owner.result.json)
