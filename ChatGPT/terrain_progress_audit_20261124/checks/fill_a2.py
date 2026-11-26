import io

p = 'REPORT.md'
s = io.open(p, encoding='utf-8', newline='').read()
A2 = '''Regions were derived by a separate session from each round's own configuration files, scripts and saved-array origins, not from its report, and each was run through `check_region.py` (`checks/ROUNDS_VS_REGISTRY.json`, one `region_<round>.txt` per round). All 39 rounds resolved. **[independent]**, with one correction by this audit, noted below.

| Region worked | Rounds | Native box (y0, x0, y1, x1) | Rulings that applied | Not carried | Named in the rounds' reports |
|---|---|---|---:|---|---|
| LP-E008 and LP-E024 pilot window | fq21, rc21, jp21, ja21, jn21 (attempts 24 to 26); fc21 on its western half | 4048, 3734, 4113, 3764 | 11 | `OBL-R89-1` (fronts of LP-R04 and LP-R05 face west), `OBL-R43-1` (the boundary is a closing ocean with a suture) | None |
| D02 stations on that contact | sq21 | 4053, 3734, 4107, 3744 | 11 | The same two | None |
| Station 5064 | tv21, cv21, cw21, sb21, br21, rd21 | 4102, 3741, 4106, 3744 | 10 | `OBL-R43-1` | None |
| Plain sliver east of the contact | pr21 | 4080, 3753, 4096, 3764 | 7 | None | None |
| Manufactured join seeded from two real reservoirs | mj21 | 4056, 3743, 4109, 3759 | 10 | `OBL-R43-1` | None |
| Corprey shore crossing | sh21, nj21, ks21, se21, ac21, sc21, sl22, cj22, ff22, si22, sw22, we22, bs22, ax22 | from 6420, 5742, 6785, 6085 down to a 7 by 7 cell tile at 6611, 5908 | 7 | None | One cites R117 in general |
| D01 and D15 coastal contact | mp22, cb23 | 670, 2688, 684, 2781 | 17 | 8: the fjord district and its upland (`OBL-R94-1`, `R103-1`, `R121-6`, `R122-1`, `R125-1`, `R135-2`, `R137-2`, `R142-1-2`) | None of the eight. cb23 cites R13 and R117-3; mp22 cites R42 |
| The two R13 fjord mouths | mb22, fm22 | 331, 6356, 1010, 6679 | 21 | 12: the eight above plus `OBL-R13-1`, `R116-4`, `R117-6`, `R135-3` | Each cites four of the twelve |
| Shelf beyond the mouths | rs22 | 278, 6349, 766, 7234 | 21 | The same 12 | One of the twelve |
| Island outlets toward Minith | mp22 | 5721, 2292, 7258, 5909 (an enclosing box, medium confidence) | 14 | 4: `OBL-R100-2-LP-4`, `R101-1-LP-4`, `R101-3a`, `R127-1-Palantine` | None |
| Inland frame, attempts 22 and 23 | ri16, rl17 | 3379, 5378, 3473, 5460 (recomputed, approximate) | 7 sheet-wide rules | None | None |
| No world region | ds21 (analytical planes), bh21 and hs22 (Earth survey data only) | | | | |

**Correction.** The independent session placed the inland frame at 1841, 4255 to 6021, 7095 by subtracting 50 m cell offsets from native pixel coordinates, which made the box about forty times too large and reported 23 uncarried rulings. This audit had also told it that a native pixel is about 1.36 km; it is about 2.24 km north to south. Recomputed from the same anchor (native 3414.5, 5411.5; frame position 1573, 1156; frame 4,179 by 2,839 cells), the frame is about 94 by 82 native pixels and overlaps no located ruling beyond the sheet-wide rules. The pilot window, which the same session derived, agrees with its cell count at 2.24 km per pixel and with the box this session used on 23 November. The Minith throat itself inverts to a row just beyond the bottom of the LP sheet: it lies on the Arisca-Ulthwain sheet, which has no locators.

**What this shows.**

1. **No round in the window named a ruling it broke.** 12 of the 36 rounds on real ground worked where at least one ruling was not carried. Their reports cite rulings at all in five cases, and never the ones that applied to the land.
2. **Attempts 24 to 26 and the six station rounds stand on `OBL-R89-1`.** The front form was built on the east face of LP-E008. Confirmed by the author as hinterland on 23 November. The drainage mechanics, pit repair, dispatch and restart results do not depend on the role and stand. The front morphology and the station 5064 fit do not.
3. **`OBL-R43-1` was on file and unused**: the Lishan and Palantine boundary as a closing ocean with a suture and underthrusting. It governs how the collision range is structured at exactly this contact.
4. **The coastal and marine rounds worked inside the author's fjord district without it.** The D01 and D15 contact and both R13 mouths lie in the outlined district whose land is the R94 upland. Those rounds graded a coast and measured shelves on the old surface there. The two mouths were treated with their sill and stage (R13, R116-4, R117-6 were cited in part), which is why some of that work is reusable as a check of function.
5. **The Corprey rounds and attempts 22 and 23 contradict no located ruling.** Their problems are the ones the 23 November audit found: no transferable result at Corprey, and a level plain built to rolling-plain targets inland.
6. **Sheet-wide rules now appear in every lookup**, including the island contract on an inland plain. That is noise and should be narrowed by class in stage S1.

**Governing documents against the registry.** Fresh search of the README, the 20 November architecture, the 16 November coding prompt, the 20 November handoff and `district_carver.py` for the identifiers of the 81 uncarried LP rows' source rulings: the architecture cites R13 and R117 (for the two fjord mouths and the sea floor) and nothing else from that list; the others cite none. The architecture's "west-dipping LP-E008 front" and "43 sanctioned sinks" are now annotated at its head and amended in the plan update. Manifest v6 names one physical control. **[fresh for the architecture and plan; inspected for the rest, from the 23 November erratum 2]**'''
assert s.count('PENDING_A2') == 1
io.open(p, 'w', encoding='utf-8', newline='').write(s.replace('PENDING_A2', A2))
print('ok')
