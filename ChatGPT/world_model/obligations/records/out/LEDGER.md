# LP instance ledger, 23 November 2026

**25 November use.** The areas and IDs below are the planning denominator. The historical D02 prototype ran on the eastern hinterland face at LP-E024. For the corrected geographic scope and block proposals, see the [ledger guide](../LP_INSTANCE_LEDGER_README.md). Available source notes are in the JSON.

Read-only join released by the author ("Yes, build it"). It binds nothing. Subtype status restates manifest v6. Elevation, latitude and water-contact columns are measurements offered as hints. Machine-readable rows: [LEDGER.json](LEDGER.json), [LEDGER.csv](LEDGER.csv).

## Totals

| Quantity | Value |
|---|---:|
| instances | 105 |
| blocks | 3,184 |
| block_area_km2 | 99,516,190.1 |
| instanced_land_px | 27,178,845 |
| instanced_land_km2 | 93,109,908.5 |
| instanced_cells_50m | 37,243,963,464 |
| land_px_outside_instanced_blocks | 834,592 |
| land_km2_outside_instanced_blocks_where_block_area_known | 3,022,510.4 |
| sheet_land_px | 28,020,279 |
| lp_contracts | 111 |
| subtype_bound | 1 |

## By class, ordered by land area

| Class | Name | Instances | Land km² | Share | 50 m cells | Subtype bound | Operator | Qualified banks |
|---|---|---:|---:|---:|---:|---:|---|---|
| D09 | quiet veined plain | 44 | 51,022,648 | 54.8% | 20,409,059,094 | 1 | rolling form real-run (attempts 23, 26, on LP-E024 only); level form fixture only | A1 rolling dendritic (8 limited-use examples, manifest v6): n/r, level interior (4 of 7 referee cores): n/r, A2-A5 (rosters approved; D3 labelled fill allowed, proof gate open): n/r |
| D02 | collision front and hinterland | 4 | 10,065,106 | 10.8% | 4,026,042,342 | 0 | prototype front real-run on LP-E008 only, unqualified (zero cores) | D02-front: 0, D02-hinterland: 0 |
| D13 | lake-rich lowland | 4 | 6,353,690 | 6.8% | 2,541,475,961 | 0 | none | D13: 0 |
| D08 | plateau/escarpment country | 7 | 6,026,434 | 6.5% | 2,410,573,722 | 0 | none | D08: 0 |
| D01 | alpine/branching massif | 11 | 5,819,762 | 6.2% | 2,327,904,949 | 0 | none | alpine pairings (roster approved 9 Nov; no qualified count recorded): n/r |
| D17 | river-mouth/lake-margin lowland | 10 | 5,037,471 | 5.4% | 2,014,988,533 | 0 | none | D17-mouth: 0, D17-lake: 0 |
| D15 | fjord coast | 15 | 3,373,880 | 3.6% | 1,349,552,015 | 0 | none | E1/E2/E3 fjord (rosters approved 9 Nov; no qualified count recorded): n/r |
| D07 | rift corridor | 1 | 2,244,639 | 2.4% | 897,855,427 | 0 | none | D07: 0 |
| D06 | fault-block basin and range | 2 | 2,021,300 | 2.2% | 808,520,192 | 0 | none | D06: 0 |
| D11 | mountain-front piedmont | 3 | 499,281 | 0.5% | 199,712,435 | 0 | none | D11: 0 |
| D05 | rounded dissected uplands | 2 | 494,334 | 0.5% | 197,733,690 | 0 | none | D05: 0 |
| D16 | rocky coastal mosaic | 2 | 151,363 | 0.2% | 60,545,104 | 0 | none | D16: 0 |

"n/r" means no qualified count is recorded in the bank state file for that bank.

## Checks

- rows: pass
- unique_ids: pass
- blocks_sum_matches_v9_class_counts: pass
- cells_sum: pass
- neighbour_entries_twice_contracts: pass
- neighbours_resolve: pass
- instances with no contract neighbour: ['LP-E004', 'LP-E005', 'LP-E006', 'LP-E028', 'LP-E035', 'LP-E042', 'LP-E046', 'LP-E047', 'LP-E069', 'LP-E070', 'LP-E071', 'LP-E072', 'LP-E073', 'LP-E074', 'LP-E075', 'LP-E076', 'LP-E077', 'LP-E078', 'LP-E079', 'LP-E080', 'LP-E081', 'LP-E082', 'LP-E083', 'LP-E084', 'LP-E085', 'LP-E086', 'LP-E087', 'LP-E088', 'LP-E089', 'LP-E090', 'LP-E091', 'LP-E092', 'LP-E093', 'LP-E094', 'LP-E095', 'LP-E096', 'LP-E097', 'LP-E098', 'LP-E099', 'LP-E100', 'LP-E101', 'LP-E102', 'LP-E103', 'LP-E104', 'LP-E105']

## All 105 instances

| Instance | Class | Land km² | 50 m cells | Lat | Elev p50 / p95 m | Protected land | Lakes | Water contact | Neighbour classes | Crossings ch/ri/pa/la | Subtype | Author note |
|---|---|---:|---:|---:|---:|---:|---:|---|---|---|---|---|
| LP-E023 | D09 | 8,603,806 | 3,441,522,493 | 33.5 | 196 / 390 | 1% | 0 | ocean | D01 D07 D09 | 0/25/2/0 | needs_binding |  |
| LP-E019 | D09 | 7,335,987 | 2,934,394,944 | 29.0 | 182 / 493 | 2% | 0 | ocean | D02 D06 D08 D09 | 0/13/0/0 | needs_binding |  |
| LP-E024 | D09 | 6,985,353 | 2,794,141,171 | 32.3 | 252 / 496 | 4% | 0 | ocean | D02 D07 D08 D09 D17 | 1/29/1/0 | partially_bound |  |
| LP-E025 | D09 | 6,367,623 | 2,547,049,353 | 60.3 | 202 / 1906 | 2% | 0 | ocean+fjord | D01 D05 D09 D11 D15 D17 | 1/34/0/0 | needs_binding |  |
| LP-E020 | D09 | 5,835,300 | 2,334,120,081 | 63.7 | 208 / 1289 | 4% | 0 | ocean | D01 D02 D08 D09 D15 D16 D17 | 0/65/3/0 | needs_binding |  |
| LP-E037 | D13 | 5,416,250 | 2,166,499,823 | 52.2 | 84 / 452 | 6% | 1 | ocean+lake | D02 D15 D17 | 0/24/0/56 | needs_binding |  |
| LP-E031 | D09 | 5,236,802 | 2,094,720,773 | 12.0 | 131 / 315 | 0% | 0 | ocean | D08 | 0/0/0/0 | needs_binding |  |
| LP-E021 | D09 | 4,092,811 | 1,637,124,495 | 46.6 | 302 / 1220 | 7% | 0 | none | D02 D09 D17 | 2/25/0/0 | needs_binding |  |
| LP-E053 | D02 | 3,163,787 | 1,265,514,898 | 38.2 | 1634 / 5204 | 62% | 0 | none | D06 D09 D11 D13 D17 | 0/22/0/0 | needs_binding |  |
| LP-E051 | D02 | 2,915,500 | 1,166,199,924 | 50.8 | 1421 / 4769 | 68% | 0 | none | D09 D13 D17 | 1/36/0/0 | needs_binding |  |
| LP-E002 | D01 | 2,726,693 | 1,090,677,131 | 49.6 | 1728 / 4829 | 71% | 0 | none | D02 D05 D07 D09 D11 D17 | 0/48/2/0 | needs_binding | one of the THREE ranges of the long interior system (author round 5); type is a candidate  |
| LP-E015 | D08 | 2,407,739 | 963,095,430 | 21.8 | 552 / 831 | 0% | 0 | ocean | D09 | 0/0/0/0 | needs_binding |  |
| LP-E011 | D07 | 2,244,639 | 897,855,427 | 45.7 | -223 / 629 | 82% | 0 | none | D01 D02 D09 | 0/4/0/0 | needs_binding |  |
| LP-E041 | D15 | 2,137,479 | 854,991,527 | 71.0 | 1468 / 2402 | 11% | 1 | ocean+fjord+lake | D01 D09 D13 D17 | 0/58/4/2 | needs_binding | LP northern-coast fjordland (author round 4: 300-500 mi inland W/E, ~900 mi center near th |
| LP-E052 | D02 | 2,011,962 | 804,784,741 | 40.6 | 2369 / 5544 | 69% | 0 | none | D01 D02 D06 D07 D09 D13 D17 | 0/43/1/0 | needs_binding | one of the THREE ranges of the long interior system (author round 5); type is a candidate  |
| LP-E008 | D02 | 1,973,857 | 789,542,779 | 28.0 | 3064 / 5730 | 83% | 0 | ocean | D02 D06 D08 D09 | 0/30/1/0 | needs_binding | one of the THREE ranges of the long interior system (author round 5); type is a candidate  |
| LP-E067 | D06 | 1,827,712 | 731,084,634 | 33.5 | 333 / 885 | 3% | 0 | none | D02 D09 | 0/22/1/0 | needs_binding | LP basin and range (author round 5: west of the long interior range, east of E048, south o |
| LP-E036 | D09 | 1,544,440 | 617,775,876 | -6.1 | 77 / 240 | 1% | 0 | ocean | D01 D17 | 0/2/0/0 | needs_binding |  |
| LP-E057 | D17 | 1,398,710 | 559,484,183 | 56.6 | 317 / 1045 | 5% | 1 | lake | D02 D09 D13 D15 | 1/20/0/20 | needs_binding |  |
| LP-E003 | D01 | 1,359,562 | 543,824,778 | 12.5 | 1085 / 4505 | 58% | 0 | ocean | D08 D09 | 0/13/0/0 | needs_binding |  |
| LP-E033 | D09 | 1,350,559 | 540,223,423 | 8.6 | 109 / 1034 | 6% | 0 | ocean | D01 D08 D17 | 0/10/0/0 | needs_binding |  |
| LP-E018 | D08 | 1,021,943 | 408,777,367 | 7.8 | 502 / 2602 | 11% | 0 | ocean | D01 D09 | 0/5/0/0 | needs_binding |  |
| LP-E017 | D08 | 738,102 | 295,240,870 | 9.4 | 418 / 750 | 0% | 0 | ocean | D09 | 0/0/0/0 | needs_binding |  |
| LP-E065 | D17 | 723,077 | 289,230,742 | 30.6 | 294 / 336 | 0% | 1 | lake | D09 D13 | 2/1/0/9 | needs_binding |  |
| LP-E022 | D09 | 684,754 | 273,901,749 | 48.1 | 155 / 822 | 5% | 0 | ocean | D02 D09 | 1/10/0/0 | needs_binding |  |
| LP-E016 | D08 | 661,728 | 264,691,041 | 17.4 | 614 / 3811 | 18% | 0 | ocean | D01 D02 D09 | 0/5/0/0 | needs_binding |  |
| LP-E007 | D01 | 568,724 | 227,489,603 | 1.9 | 694 / 3119 | 48% | 0 | ocean | D09 D17 | 0/6/0/0 | needs_binding |  |
| LP-E013 | D08 | 514,428 | 205,771,164 | 25.4 | 549 / 883 | 3% | 0 | ocean | D02 D09 | 0/3/0/0 | needs_binding |  |
| LP-E066 | D17 | 513,626 | 205,450,618 | -0.8 | 138 / 276 | 0% | 1 | ocean+lake | D01 D09 | 0/0/0/0 | needs_binding |  |
| LP-E061 | D17 | 485,766 | 194,306,505 | 54.6 | 271 / 520 | 1% | 1 | lake | D05 D09 D11 D13 | 3/4/0/6 | needs_binding |  |
| LP-E014 | D08 | 478,703 | 191,481,065 | 25.2 | 541 / 2555 | 14% | 0 | ocean | D02 D06 D09 | 0/5/0/0 | needs_binding |  |
| LP-E045 | D15 | 470,696 | 188,278,250 | 71.0 | 702 / 1202 | 0% | 0 | ocean | D09 D16 | 0/0/0/0 | needs_binding | LP northern-coast fjordland (author round 4: 300-500 mi inland W/E, ~900 mi center near th |
| LP-E034 | D09 | 467,328 | 186,931,196 | 7.1 | 182 / 388 | 0% | 0 | ocean | D08 | 0/0/0/0 | needs_binding |  |
| LP-E062 | D17 | 464,732 | 185,892,610 | 51.5 | 310 / 684 | 3% | 1 | lake | D02 D09 D13 | 2/6/0/4 | needs_binding |  |
| LP-E064 | D17 | 456,926 | 182,770,452 | 41.2 | 331 / 488 | 2% | 1 | lake | D02 D09 D11 D13 | 0/3/0/6 | needs_binding |  |
| LP-E063 | D17 | 380,090 | 152,036,095 | 47.2 | 334 / 2307 | 15% | 1 | lake | D02 D09 D13 | 0/14/0/9 | needs_binding |  |
| LP-E029 | D09 | 363,095 | 145,238,138 | 39.0 | 361 / 2265 | 9% | 0 | none | D02 D06 D11 D17 | 0/10/0/0 | needs_binding |  |
| LP-E060 | D17 | 360,902 | 144,360,824 | 56.3 | 281 / 833 | 7% | 1 | lake | D01 D02 D09 D13 | 0/1/0/5 | needs_binding |  |
| LP-E010 | D05 | 340,744 | 136,297,620 | 52.5 | 388 / 1589 | 8% | 0 | none | D01 D09 D11 D13 D17 | 0/9/0/0 | needs_binding |  |
| LP-E040 | D13 | 320,943 | 128,377,262 | 30.8 | 272 / 320 | 0% | 1 | lake | D17 | 1/0/0/9 | needs_binding |  |
| LP-E039 | D13 | 318,609 | 127,443,509 | 51.7 | 287 / 361 | 0% | 1 | lake | D02 D17 | 1/0/0/4 | needs_binding |  |
| LP-E004 | D01 | 304,217 | 121,686,633 | 13.3 | 311 / 3918 | 41% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E038 | D13 | 297,888 | 119,155,367 | 54.5 | 266 / 319 | 0% | 1 | lake | D05 D17 | 2/0/0/6 | needs_binding | glacial lake region (author-confirmed glacial reading) |
| LP-E048 | D15 | 266,953 | 106,781,070 | 66.7 | 813 / 1312 | 0% | 0 | ocean | D09 | 0/0/0/0 | needs_binding | LP northern-coast fjordland (author round 4: 300-500 mi inland W/E, ~900 mi center near th |
| LP-E006 | D01 | 251,047 | 100,418,743 | 10.4 | 936 / 4030 | 52% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E054 | D11 | 215,736 | 86,294,420 | 59.1 | 327 / 2018 | 11% | 0 | none | D05 D09 | 0/6/0/0 | needs_binding |  |
| LP-E012 | D08 | 203,792 | 81,516,785 | 66.0 | 370 / 529 | 0% | 0 | ocean | D09 | 0/0/0/0 | needs_binding |  |
| LP-E001 | D01 | 202,468 | 80,987,353 | 70.3 | 222 / 1702 | 21% | 0 | ocean | D09 D15 | 0/8/0/0 | needs_binding |  |
| LP-E068 | D06 | 193,589 | 77,435,558 | 21.1 | 444 / 1490 | 27% | 0 | ocean | D02 D08 | 0/5/0/0 | needs_binding | LP basin and range (author round 5: west of the long interior range, east of E048, south o |
| LP-E005 | D01 | 182,254 | 72,901,470 | 13.6 | 1814 / 3344 | 58% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E056 | D11 | 178,495 | 71,398,098 | 40.2 | 506 / 1653 | 7% | 0 | none | D02 D09 D17 | 0/3/0/0 | needs_binding |  |
| LP-E058 | D17 | 170,073 | 68,029,130 | 65.7 | 240 / 2019 | 14% | 1 | ocean+lake | D13 D15 | 0/6/1/4 | needs_binding |  |
| LP-E028 | D09 | 169,396 | 67,758,503 | 45.8 | 1612 / 1864 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E032 | D09 | 168,030 | 67,212,161 | 18.1 | 105 / 307 | 0% | 0 | ocean | D08 | 0/0/0/0 | needs_binding |  |
| LP-E035 | D09 | 157,046 | 62,818,450 | 4.2 | 969 / 1783 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E009 | D05 | 153,590 | 61,436,070 | 56.8 | 464 / 1698 | 5% | 0 | none | D01 D09 D11 | 0/9/0/0 | needs_binding |  |
| LP-E030 | D09 | 143,049 | 57,219,494 | 24.1 | 178 / 380 | 0% | 0 | ocean | D08 | 0/0/0/0 | needs_binding |  |
| LP-E043 | D15 | 132,506 | 53,002,339 | 71.7 | 972 / 1682 | 17% | 0 | ocean | D09 | 0/0/0/0 | needs_binding | LP northern-coast fjordland (author round 4: 300-500 mi inland W/E, ~900 mi center near th |
| LP-E026 | D09 | 119,173 | 47,669,139 | 64.3 | 1345 / 2271 | 0% | 0 | ocean | D15 | 0/0/0/0 | needs_binding |  |
| LP-E055 | D11 | 105,050 | 42,019,917 | 55.8 | 404 / 2088 | 12% | 0 | none | D01 D05 D09 D17 | 0/4/0/0 | needs_binding |  |
| LP-E085 | D09 | 102,020 | 40,808,043 | 0.8 | 271 / 2837 | 45% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E027 | D09 | 100,251 | 40,100,384 | 57.6 | 323 / 1026 | 11% | 0 | none | D17 | 0/2/0/0 | needs_binding |  |
| LP-E044 | D15 | 99,134 | 39,653,741 | 72.3 | 1326 / 2165 | 0% | 0 | ocean | D09 | 0/0/0/0 | needs_binding | LP northern-coast fjordland (author round 4: 300-500 mi inland W/E, ~900 mi center near th |
| LP-E046 | D15 | 98,036 | 39,214,477 | 72.0 | 1873 / 2409 | 23% | 0 | ocean |  | 0/0/0/0 | needs_binding | LP northern-coast fjordland (author round 4: 300-500 mi inland W/E, ~900 mi center near th |
| LP-E080 | D09 | 95,778 | 38,311,054 | 3.1 | 1321 / 1797 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E050 | D16 | 94,768 | 37,907,253 | 68.1 | 128 / 332 | 0% | 0 | ocean | D09 D15 | 0/0/0/0 | needs_binding |  |
| LP-E091 | D09 | 89,137 | 35,654,889 | -2.8 | 2304 / 2755 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E059 | D17 | 83,568 | 33,427,374 | 63.4 | 717 / 2235 | 34% | 1 | lake | D13 | 0/8/0/12 | needs_binding |  |
| LP-E077 | D09 | 80,405 | 32,162,033 | 6.6 | 1514 / 1821 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E071 | D01 | 79,953 | 31,981,265 | 5.1 | 683 / 2652 | 49% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E098 | D09 | 76,371 | 30,548,417 | -9.4 | 1431 / 1736 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E088 | D09 | 75,846 | 30,338,276 | -1.8 | 138 / 164 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E096 | D09 | 61,475 | 24,590,153 | -6.5 | 1579 / 1922 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E087 | D09 | 60,938 | 24,375,228 | -0.0 | 1682 / 1849 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E083 | D09 | 58,386 | 23,354,369 | 1.7 | 1765 / 2287 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E094 | D09 | 56,742 | 22,696,989 | -6.5 | 1617 / 1889 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E049 | D16 | 56,595 | 22,637,851 | 69.6 | 186 / 1213 | 0% | 0 | ocean | D09 D15 | 0/0/0/0 | needs_binding |  |
| LP-E089 | D09 | 54,372 | 21,748,974 | -1.8 | 621 / 1451 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E090 | D09 | 53,832 | 21,532,775 | -3.0 | 336 / 654 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E072 | D01 | 52,065 | 20,825,888 | 2.3 | 560 / 2216 | 35% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E069 | D01 | 50,668 | 20,267,214 | 21.1 | 1356 / 1961 | 25% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E095 | D09 | 48,311 | 19,324,465 | -6.5 | 2554 / 2812 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E092 | D09 | 48,141 | 19,256,560 | -3.6 | 87 / 185 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E082 | D09 | 44,379 | 17,751,594 | 1.7 | 112 / 125 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E084 | D09 | 43,141 | 17,256,528 | 1.1 | 909 / 1532 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E070 | D01 | 42,112 | 16,844,871 | 10.5 | 221 / 2236 | 31% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E081 | D09 | 38,550 | 15,419,901 | 1.7 | 183 / 272 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E042 | D15 | 35,497 | 14,198,914 | 75.9 | 1131 / 1302 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding | LP northern-coast fjordland (author round 4: 300-500 mi inland W/E, ~900 mi center near th |
| LP-E104 | D15 | 35,135 | 14,053,892 | 71.6 | 1425 / 2445 | 32% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E047 | D15 | 33,707 | 13,482,881 | 72.8 | 933 / 1921 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding | LP northern-coast fjordland (author round 4: 300-500 mi inland W/E, ~900 mi center near th |
| LP-E079 | D09 | 32,457 | 12,982,863 | 4.7 | 1586 / 1732 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E097 | D09 | 31,974 | 12,789,795 | -7.1 | 1508 / 1908 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E076 | D09 | 29,837 | 11,934,940 | 10.5 | 1241 / 1792 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E078 | D09 | 29,554 | 11,821,566 | 7.0 | 1214 / 1804 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E105 | D15 | 26,839 | 10,735,538 | 63.4 | 237 / 908 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E075 | D09 | 22,591 | 9,036,404 | 15.2 | 1822 / 1970 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E074 | D09 | 20,322 | 8,128,682 | 18.8 | 1350 / 1768 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E086 | D09 | 19,578 | 7,831,056 | -0.0 | 200 / 359 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E093 | D09 | 17,556 | 7,022,292 | -4.7 | 178 / 261 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E103 | D15 | 15,682 | 6,272,910 | 74.0 | 584 / 1252 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E099 | D15 | 8,674 | 3,469,809 | 79.9 | 769 / 1462 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E073 | D09 | 6,149 | 2,459,425 | 72.8 | 856 / 1048 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E102 | D15 | 5,669 | 2,267,710 | 76.4 | 716 / 2151 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E101 | D15 | 4,064 | 1,625,676 | 77.5 | 439 / 1140 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
| LP-E100 | D15 | 3,808 | 1,523,281 | 78.7 | 473 / 963 | 0% | 0 | ocean |  | 0/0/0/0 | needs_binding |  |
