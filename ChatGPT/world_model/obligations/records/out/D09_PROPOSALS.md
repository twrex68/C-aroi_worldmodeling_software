# D09 plains subtype proposals, 23 November 2026

Drafted on the author's word ("Yes, draft them"). **These are proposals for correction by instance ID. Nothing is bound.** No plate was rendered, because a review layout needs its own release. Rows: [D09_PROPOSALS.json](D09_PROPOSALS.json), [D09_PROPOSALS.csv](D09_PROPOSALS.csv). Block-level results: [D09_BLOCKS.json](D09_BLOCKS.json). Code: [../propose_d09.py](../propose_d09.py).

## Result in one paragraph

A whole-instance subtype can be proposed with confidence for only 7 of the 44 plains, and those 7 are small (0.35 million km² together). The 15 large instances, 42.3 million km² or 83% of D09 land, are each a mixture, and none has a dominant subtype above 70% of its blocks. They should be bound by a block-level map inside the instance, with LP-E024 treated the same way. A further 21 small instances sit at 800 to 2,700 m with falls of 2 to 9 m per km and match no approved plains category.

## Share of measured plain area by proposed subtype

| Proposed subtype | Share of D09 plain area | Bank today | Form today |
|---|---:|---|---|
| A2 lowland (by elimination, see limits) | 46.5% | Roster approved, nothing qualified | None |
| A1 rolling | 30.1% | Eight limited-use examples | Run on real controls |
| Level interior | 16.2% | Four of seven cores | Fixture and planes only |
| High tilted plain, no category | 4.2% | None | None |
| A4 wet coastal | 1.7% | Roster approved, nothing qualified | None |
| Steeper than the A1 bank, no category | 1.1% | None | None |
| A5 mountain plain | 0.1% | Roster approved, nothing qualified | None |
| A3 dry highland | 0.0% | Roster approved, nothing qualified | None |

Measured area is 48.9 million km² of unprotected plain in 1,678 blocks.

## How each block was matched

Each 96 pixel block (about 215 km north to south) of each instance was measured on its unprotected plain pixels and tested in this order:

1. **A4 wet coastal**: median elevation under 30 m, ocean in the block, fall under 1 m per km (A4 roster signature).
2. **A5 mountain plain**: elevation of 600 m or more, and at least half of the instance's land perimeter faces D01 or D02 (A5 signature; the one-half reading is mine).
3. **A3 dry highland**: elevation of 600 m or more and an arid Köppen class at the block centre (A3 signature).
4. **Level interior**: fall under 0.52 m per km (the confirmed level bank spans 0.096 to 0.519).
5. **A1 rolling**: fall of 0.9 to 4.6 m per km below 600 m (the A1 references span 0.9 to 4.6).
6. **A2 lowland**: everything left below 600 m, which is fall between 0.52 and 0.9.

Fall is the median difference between neighbouring 24 pixel means (about 54 km) divided by their physical spacing. The thresholds are quoted from the written signatures and measured banks. They are not registered numbers.

## Limits that matter for your corrections

- **The elevations are the C2 parent surface.** D-8 calls that surface a placeholder. Fall measured on it reflects earlier synthetic relief as well as your drawn geography. Treat every row as a starting point.
- **A2 is assigned by elimination.** Its signature is low drainage density on well-drained lowland, which cannot be measured on a coarse placeholder. Here A2 means "falls between the level bank and the rolling bank". Nearly half the plains land in that gap, so the gap matters more than the label.
- **Dry lowland plains have no category.** 23.8% of the measured plain area is arid in the pass-2 climate and below 600 m. A3 covers dry plains only above 600 m. Those blocks were labelled by fall (14.2% A2, 4.8% level, 4.5% A1), which says nothing about pans or ephemeral drainage.
- **The climate field is a hint.** It is the pass-2 experiment on older terrain. Its longitude convention is not stored; I chose the one that puts 90% of LP block centres on classified land.
- **Enclosure is measured per instance, between instances.** Instances with no land neighbour score zero, which is why the 21 high isolated plains did not match A5.

## Questions for you

1. **Sub-instance binding.** May the 15 mixed instances and LP-E024 be bound by a block-level subtype map in place of one subtype each? If yes, the next step is a plate of that map for your correction, which needs one review layout.
2. **The 21 high isolated plains** (LP-E026, E028, E035, E073 to E080, E083, E084, E087, E089, E091, E094 to E098). Are they mountain plains (A5), dry highland (A3), or not plains?
3. **Dry lowland plains.** Should arid plains below 600 m get their own category, or fold into A2 or A3?
4. **The 0.52 to 0.9 m per km gap.** Is "A2 lowland" the right home for plains that are neither level nor rolling by the two measured banks?

## All 44 plains, largest first

Columns: C2 median elevation of unprotected plain; median fall; arid share; share of plain area in blocks containing ocean; share of land perimeter facing mountain instances.

| Instance | Land km² | Lat | Elev m | Fall m/km | Arid | Coastal | Enclosed | Proposal | Confidence | Block shares |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| LP-E023 | 8,603,806 | 33.5 | 204 | 0.69 | 41% | 18% | 69% | A2 lowland | mixed: propose sub-instance split | A2 lowland 57%; A1 rolling 22%; level interior 19%; A4 wet coastal 1% |
| LP-E019 | 7,335,987 | 29.0 | 176 | 0.68 | 59% | 21% | 40% | A2 lowland | mixed: propose sub-instance split | A2 lowland 51%; A1 rolling 24%; level interior 23%; A4 wet coastal 1% |
| LP-E024 | 6,985,353 | 32.3 | 253 | 0.79 | 57% | 10% | 35% | A2 lowland | already bound in part; see note | A2 lowland 54%; A1 rolling 35%; level interior 11%; steeper than the A1 bank (no category) 0% |
| LP-E025 | 6,367,623 | 60.3 | 193 | 0.93 | 0% | 18% | 12% | A1 rolling | mixed: propose sub-instance split | A1 rolling 43%; A2 lowland 37%; high tilted plain (no category) 8%; level interior 7% |
| LP-E020 | 5,835,300 | 63.7 | 204 | 0.99 | 0% | 20% | 22% | A1 rolling | mixed: propose sub-instance split | A1 rolling 53%; A2 lowland 34%; level interior 4%; high tilted plain (no category) 3% |
| LP-E031 | 5,236,802 | 12.0 | 126 | 0.61 | 0% | 27% | 0% | A2 lowland | mixed: propose sub-instance split | A2 lowland 61%; level interior 26%; A1 rolling 10%; A4 wet coastal 4% |
| LP-E021 | 4,092,811 | 46.6 | 290 | 0.90 | 2% | 0% | 43% | A1 rolling | mixed: propose sub-instance split | A1 rolling 47%; A2 lowland 42%; level interior 8%; steeper than the A1 bank (no category) 2% |
| LP-E036 | 1,544,440 | -6.1 | 80 | 0.53 | 0% | 55% | 29% | A2 lowland | mixed: propose sub-instance split | A2 lowland 46%; level interior 43%; A4 wet coastal 6%; A1 rolling 5% |
| LP-E033 | 1,350,559 | 8.6 | 96 | 0.54 | 0% | 46% | 74% | level interior | mixed: propose sub-instance split | level interior 36%; A2 lowland 34%; A1 rolling 17%; A4 wet coastal 11% |
| LP-E022 | 684,754 | 48.1 | 147 | 0.82 | 0% | 44% | 78% | A1 rolling | mixed: propose sub-instance split | A1 rolling 45%; A2 lowland 37%; level interior 17% |
| LP-E034 | 467,328 | 7.1 | 161 | 0.59 | 0% | 60% | 0% | A2 lowland | mixed: propose sub-instance split | A2 lowland 51%; A1 rolling 29%; level interior 20% |
| LP-E029 | 363,095 | 39.0 | 345 | 0.58 | 0% | 0% | 19% | level interior | mixed: propose sub-instance split | level interior 44%; high tilted plain (no category) 25%; A1 rolling 21%; A2 lowland 10% |
| LP-E028 | 169,396 | 45.8 | 1257 | 2.19 | 0% | 81% | 0% | high tilted plain (no category) | gap: no approved category fits | high tilted plain (no category) 81%; A1 rolling 19% |
| LP-E032 | 168,030 | 18.1 | 125 | 0.83 | 0% | 74% | 0% | A2 lowland | mixed: propose sub-instance split | A2 lowland 62%; A1 rolling 26%; level interior 12% |
| LP-E035 | 157,046 | 4.2 | 953 | 5.21 | 0% | 100% | 0% | high tilted plain (no category) | gap: no approved category fits | high tilted plain (no category) 89%; level interior 11% |
| LP-E030 | 143,049 | 24.1 | 201 | 0.92 | 100% | 70% | 0% | A1 rolling | mixed: propose sub-instance split | A1 rolling 59%; A2 lowland 41% |
| LP-E026 | 119,173 | 64.3 | 1659 | 9.35 | 0% | 67% | 0% | high tilted plain (no category) | gap: no approved category fits | high tilted plain (no category) 70%; A1 rolling 16%; steeper than the A1 bank (no category) 13% |
| LP-E085 | 102,020 | 0.8 | 91 | 0.60 | 36% | 100% | 0% | A2 lowland | mixed: propose sub-instance split | A2 lowland 64%; A1 rolling 36% |
| LP-E027 | 100,251 | 57.6 | 329 | 1.43 | 0% | 0% | 0% | A1 rolling | clear | A1 rolling 85%; A2 lowland 15% |
| LP-E080 | 95,778 | 3.1 | 1381 | 6.59 | 0% | 100% | 0% | high tilted plain (no category) | gap: no approved category fits | high tilted plain (no category) 100% |
| LP-E091 | 89,137 | -2.8 | 2537 | 3.02 | 0% | 100% | 0% | high tilted plain (no category) | gap: no approved category fits | high tilted plain (no category) 73%; steeper than the A1 bank (no category) 27% |
| LP-E077 | 80,405 | 6.6 | 1664 | 3.05 | 0% | 100% | 0% | high tilted plain (no category) | gap: no approved category fits | high tilted plain (no category) 78%; steeper than the A1 bank (no category) 22% |
| LP-E098 | 76,371 | -9.4 | 1581 | 4.35 | 0% | 100% | 0% | high tilted plain (no category) | gap: no approved category fits | high tilted plain (no category) 100% |
| LP-E088 | 75,846 | -1.8 | 143 | 0.27 | 0% | 100% | 0% | level interior | clear | level interior 100% |
| LP-E096 | 61,475 | -6.5 | 1756 | 4.62 | 0% | 100% | 0% | high tilted plain (no category) | gap: no approved category fits | high tilted plain (no category) 100% |
| LP-E087 | 60,938 | -0.0 | 1727 | 5.01 | 0% | 100% | 0% | high tilted plain (no category) | gap: no approved category fits | high tilted plain (no category) 100% |
| LP-E083 | 58,386 | 1.7 | 1679 | 3.90 | 0% | 100% | 0% | high tilted plain (no category) | gap: no approved category fits | high tilted plain (no category) 100% |
| LP-E094 | 56,742 | -6.5 | 1705 | 4.71 | 0% | 100% | 0% | high tilted plain (no category) | gap: no approved category fits | high tilted plain (no category) 100% |
| LP-E089 | 54,372 | -1.8 | 797 | 5.22 | 0% | 100% | 0% | high tilted plain (no category) | gap: no approved category fits | high tilted plain (no category) 69%; A1 rolling 31% |
| LP-E090 | 53,832 | -3.0 | 297 | 1.76 | 0% | 100% | 0% | A1 rolling | clear | A1 rolling 100% |
| LP-E095 | 48,311 | -6.5 | 2665 | 12.02 | 0% | 100% | 0% | high tilted plain (no category) | gap: no approved category fits | high tilted plain (no category) 100% |
| LP-E092 | 48,141 | -3.6 | 73 | 0.62 | 0% | 100% | 0% | A2 lowland | mixed: propose sub-instance split | A2 lowland 52%; level interior 48% |
| LP-E082 | 44,379 | 1.7 | 113 | 0.14 | 0% | 100% | 0% | level interior | clear | level interior 100% |
| LP-E084 | 43,141 | 1.1 | 915 | 5.03 | 0% | 100% | 0% | high tilted plain (no category) | gap: no approved category fits | high tilted plain (no category) 100% |
| LP-E081 | 38,550 | 1.7 | 180 | 0.59 | 0% | 100% | 0% | A2 lowland | clear | A2 lowland 100% |
| LP-E079 | 32,457 | 4.7 | 1577 | 5.41 | 0% | 100% | 0% | high tilted plain (no category) | gap: no approved category fits | high tilted plain (no category) 100% |
| LP-E097 | 31,974 | -7.1 | 1515 | 8.17 | 0% | 100% | 0% | high tilted plain (no category) | gap: no approved category fits | high tilted plain (no category) 100% |
| LP-E076 | 29,837 | 10.5 | 1249 | 8.97 | 0% | 100% | 0% | high tilted plain (no category) | gap: no approved category fits | high tilted plain (no category) 100% |
| LP-E078 | 29,554 | 7.0 | 1222 | 5.75 | 0% | 100% | 0% | high tilted plain (no category) | gap: no approved category fits | high tilted plain (no category) 100% |
| LP-E075 | 22,591 | 15.2 | 1820 | 6.40 | 0% | 100% | 0% | high tilted plain (no category) | gap: no approved category fits | high tilted plain (no category) 100% |
| LP-E074 | 20,322 | 18.8 | 1301 | 9.18 | 0% | 100% | 0% | high tilted plain (no category) | gap: no approved category fits | high tilted plain (no category) 100% |
| LP-E086 | 19,578 | -0.0 | 202 | 1.09 | 0% | 100% | 0% | A1 rolling | clear | A1 rolling 100% |
| LP-E093 | 17,556 | -4.7 | 175 | 0.73 | 0% | 100% | 0% | A2 lowland | clear | A2 lowland 100% |
| LP-E073 | 6,149 | 72.8 | 860 | 8.49 | 0% | 100% | 0% | high tilted plain (no category) | gap: no approved category fits | high tilted plain (no category) 100% |

LP-E024 already has two recorded treatments: the A1 rolling bank in manifest v6 and at the LP-E008 contact (attempt 26), and the level-interior class on the inland frame (D-40). Its block results here (54% A2 by elimination, 35% A1, 11% level) are consistent with it being mixed.
