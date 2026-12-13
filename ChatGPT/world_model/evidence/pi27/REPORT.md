# P9 east-shore outlet through LP-4 hill country

The P9 river now descends **150.92 km** through LP-4 to the east shore. Both relief trials connect all 2,232 modeled terrain cells to a single sea contact at 0 m. The 63 river stations include 62 dry hill-country cells. A face-connected sea component containing 11,537 native cells links the mouth to the east edge of the test window. Independent comparison with the original partition recovered every wet and dry cell and all 9,993 protected range cells in the window. [Final drainage and coastline checks](read_r2/out/READBACK.json)

The P9 place lookup returned the authored east-shore destination, the LP-4 isthmus and coast protection, and the LP-R11 hill and raised fin-valley binding. R102-1 supplies the hill-and-valley mean and peak relief fractions of 18% and 35% of the regional summit relief, averaged over 60 km. The trial fins follow the axis of the mapped LP-R11 footprint. They use a 45 km repeat and a curved crest, with raised ground between crests. The profile uses 750 m and 1,500 m trial summit relief, a 12 km half-width for valley incision and a 0.10 m/km river grade. The resulting head of the tested reach is 15.09 m above its mouth. Production hill heights and river grade must join the rebuilt terrain. [Geographic declarations](OBLIGATIONS.json) · [Regional ruling](../../../../AUTHOR_RULINGS_2026-09-26_R102.md) · [Public request and saved terrain](build_r3/out/BUILD.json)

| Trial summit relief | Median rise of exterior hill cells with strong regional membership | Largest valley cut |
|---|---:|---:|
| 750 m | 242.09 m | 257.22 m |
| 1,500 m | 484.17 m | 514.44 m |

Both trials preserve the original trial hills on 1,526 cells outside the valley cut. The two 11 × 11 and two 25 × 25 tile reruns reproduced every saved field exactly within their windows. The independent downhill trace found zero unintended sinks. [Window and terrain results](read_r2/out/READBACK.json)

All **274 source-basin cells** eligible for the LP-4 hill-valley operator now reach the shore. The remaining 704 consist of 502 mapped range-margin cells in LP-R13, 175 lone-mountain cells, and 27 cells labeled plain that meet the R124 mountain-interior threshold. They require the corresponding range, lone and mountain-interior terrain with its ruled elevations. The sampled river path is an engineering candidate for 50 m refinement. [Source-basin inventory](source_r1/out/SOURCE.json) · [Final source coverage](read_r2/out/READBACK.json)

The first bounded pass covered 226 eligible source cells and oriented fins using both ranges in the window. The source inventory found a further 48 reachable cells. The first extension retained the original river route but left 21 hillslope cells draining to ten unintended sinks. A diagonal spur on the broad eligibility mask lacked supporting face cells in the saved terrain. Requiring each added spur to connect by faces closed all ten sinks. The final build also takes its fin orientation specifically from LP-R11. [Initial trial](read_r1/out/READBACK.json) · [Failure](build_r2/out/FAILURE.txt) · [Sink diagnosis](diag_r1/out/DIAGNOSIS.json) · [Corrected readback](read_r2/out/READBACK.json)
