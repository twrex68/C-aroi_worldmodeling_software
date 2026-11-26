# D02 front repair and D09 connectivity for attempt 25

**25 November S0 annotation.** R89-1 and D-97 place the LP-E008 front on the west and its hinterland at the eastern LP-E024 contact. D-91 limits the 1 October base to geography. Fixed parent heights and coarse sink assignments in this pilot describe the test fixture. Production heights and drainage follow authored controls. [Decision log](../../AUTHOR_DECISION_LOG_2026-11-15.md)

**21 November 2026, D-59.** The attempt 24 D09 routing search misses 92 cells under its frozen settings. A height-free forest now connects them under the same bounds. The new D02 front removed the observed sink failure on both bounded fixtures. Each fixture was traced into the uncarved C2 plain and through the pinned exterior. Attempt 25 awaits an author decision. [Proposed scope](APPROVAL_SCOPE.json)

## What stopped the D09 forest

The replay used the exact float32 constructor input transported from C2, the 196,023 fixed context cells, 1,461 receiving cells, distance array, seed 20261112, form, frame and code hashes from attempt 24. The original constructor's network-only entry returned no height or terrain stage. Its seeded search reached 2,281,408 of 2,281,500 cells. Every one of the 18 editable components touches fixed ground. All 92 omissions occur in one component where the permitted rise tapers near controls. The travel-cost search had already settled its neighbors along routes carrying floors too high to reach these cells. The excess over available room at the best settled neighbor ranged from 0.00113 to 1.525 m, median 0.130 m. A separate search that explores the lowest feasible floor first reached every cell under the original limits. [Exact-mask replay and diagnosis](d09_r1/out/D09.json)

A second height-free check started only at those 92 omitted cells and followed raw float64 C2 descent to existing roots. Its 92 paths share 3,552 edges. Adding 92 receivers and changing 2,893 existing receivers produced a complete acyclic forest. Every receiver outside those paths and every unchanged edge length reproduced exactly. The frozen constructor's network-only return confirmed 2,281,500 of 2,281,500 cells, with zero original floor-room violations. The resulting edge list and hashes address connectivity. Carved plain heights, actual steepest drainage and D09 morphology still require a generated result. [Sparse route witness and identities](d09_r2/out/WITNESS.json)

## Why the D02 front developed sinks

At all 220 unintended minima in the saved front, uplift removed the original downhill step. Of these, 141 minima were fixed and 79 were editable. At the largest sink, holding 46,822 cells, the fixed donor at chart (449, 194) originally stood 3.807 m above its receiver. The front raised that receiver 107.846 m, leaving it 104.040 m above the donor. [Every saved minimum and its original receiver](diagnose_r1/out/DIAGNOSIS.json)

The v2 producer starts with the same float32 front increment on the original float64 datum. With a supplied descending reference forest, it limits each receiver's increment to the smallest increment delivered from an upstream donor. Processing high cells first propagates the restriction along each path. Fixed donors keep a strictly descending path, with no changes below the C2 parent. The opt-in retains the v1 bytes as its prefix. With the new control omitted, it reproduced the actual attempt 24 terrain bit for bit on both crops. [Versioned producer](../../collision_front_v2.py) · [Focused regression tests](../../tests/test_collision_front_v2.py)

| Bounded D02 fixture | Cells | Known attempt 24 sinks reproduced before repair | Unintended sinks after repair | Mandatory fixed elevations exact | Nominal added volume retained |
|---|---:|---:|---:|---:|---:|
| Full length of the contact, 78 columns wide | 228,150 | 106 | 0 | 21,119 / 21,119 | 70.1% |
| Largest failed basin, 321 rows across the front width | 125,190 | 44 | 0 | 69,937 / 69,937 | 76.7% |

Each fixture adds a fixed one-sample outer ring. The two crops overlap and were evaluated separately. Uncarved C2 supplies all terrain outside each crop, including D09. The independent verifier first reproduced all 3,422,250 original terminal labels, then recomputed physical D8 on the saved changes and their neighboring samples. Every cell in each fixture reached a sanctioned sink. The nullable v2 option and disabled form were tested, including sub-float32 descent and rejection of illegal reference edges. The 494-test working-tree suite passed with zero skips. [Saved fixture hashes and matched controls](fixtures_r1/out/WINDOWS.json) · [Independent routing](verify_r1/out/VERIFY.json) · [Suite report](tests_r1/out/TESTS.json)

## The mandatory seam donor

Using fine C2 receivers for the front preserved 62/62 historical destinations, both D-55 witnesses, both approved perimeter exceptions and 59/60 current C2 destinations. All 60 raw first-crossing arcs matched the fine input. That comparison retains the input's pre-existing mismatch. Donor (4111, 3743) must reach (4108, 3748). Its fine route turns from chart (2857, 376) to (2858, 377), three sample rows south of the native guide by the time it crosses the seam. The path reaches (4113, 3744) beyond the crop.

Entering D09 on the native guide at chart (2857, 390) also leads to the wrong sink on the uncarved plain. Entering one sample farther north, at (2856, 390), reaches the required sink. Both entries are in the same native receiving cell. The straight eastward guide encounters competitors at the toe that would require more uplift than the existing prototype allows. These comparisons locate the control conflict within a few subcells. [Donor paths](verify_r1/out/VERIFY.json) · [Boundary and height-headroom check](diagnose_r2/out/CONTACT.json)

The second bounded setting changed seven D02 reference receivers within the mandatory donor's native footprint. On the saved 228,150-cell contact fixture, physical D8 followed all 20 planned steps. It crossed from chart (2856, 389) to (2856, 390) and reached the required native sink (4108, 3748). All 60 current and all 62 historical seam donors reached their assigned destinations. The other 59 current fine crossing arcs and all 62 historical fine crossing arcs reproduced. Both D-55 witnesses and both fixed perimeter exceptions passed. All 228,150 cells reached sanctioned sinks, with zero unintended minima. All 26,429 fixed and outer-ring elevations were bit-exact. Every guide point within D02 also retained its C2 elevation. [Saved guide and independent readback](verify_r2/out/GUIDE.json)

The first guided worker saved its height array and exited before producing its report. The recovery worker checked that file's SHA-256, rederived the guide, and traced the saved array without rebuilding the terrain. The nonzero exit and the original bytes are retained. [Original receipt](fixtures_r2_owner.result.json) · [Recovery worker](recover_guide.py)

## Attempt 25 for author approval

Request one diagnostic join of LP-E008 and LP-E024 on the same 2,925 by 1,170 C2 chart. Carry the seven D02 receiver changes and the certified D09 forest into the real adapter under the same fixed heights, two perimeter exceptions, class recipes and sanctioned sinks. Before spending the attempt, the wired adapter must reproduce the bounded controls, height-free D09 identities, and dispatch and restart checks. The joined height field is the first test of how the two carved districts drain together.

| Resource | Proposed release |
|---|---:|
| Attempts / review layouts / automatic retries | 1 / 1 / 0 |
| Generation / independent saved readback / review | 600 / 180 / 120 owned seconds |
| Memory / CPU | 8 GiB per worker, 4 CPUs, 1 numerical thread |
| Output / free-space floor | 350,000,000 bytes from existing allowance / 64 GiB |

The saved terrain must preserve all 481,008 fixed elevations, drain all 3,422,250 cells to sanctioned sinks, preserve the 60 current and 62 historical assignments, and satisfy both D-55 witnesses and perimeter exceptions. Recheck the mandatory donor at its measured crossing. Measure D02 incision and width on complete 2 and 4 km sections and report all four D09 referee values. The D02 bank still has zero qualified structural cores. Dated exclusions and mapped structural areas covering the reference sections remain missing. Attempt 24's one measurable 4 km section was 1,513 m wide and 31.1 m deep. The full repaired front's morphology is open. [Mapped references](../fq21/REPORT.md) · [Approval scope](APPROVAL_SCOPE.json)

The round used standing short-test authority. Attempts remain 24/24 and review layouts 203/163. The author retains the decision on the single real diagnostic. [Closed accounting](checkpoint/CHECKPOINT.json)
