# D09 pit repair and attempt 26 proposal

**25 November S0 annotation.** R89-1 and D-97 place the LP-E008 front on the west and its hinterland at the eastern LP-E024 contact. D-91 limits the 1 October base to geography. Fixed parent heights and coarse sink assignments in this pilot describe the test fixture. Production heights and drainage follow authored controls. [Decision log](../../AUTHOR_DECISION_LOG_2026-11-15.md)

**21 November 2026, D-61.** Both bounded crops reproduced the attempt 25 constructor refusal. The repaired native float64 fields drain from every cell through a declared exit, preserve every fixed elevation bit for bit and meet the original per-cell height limits. The complete D09 terrain and the real D02/D09 join still require an authorized attempt. [Independent readback](verify_r2/out/VERIFY.json) · [Proposed release](APPROVAL_SCOPE.json)

## Why 93 routes stopped

Attempt 25 retained counts and a traceback. It did not retain the 93 starts, their chosen receivers or a legal provisional D09 height field. All 2,281,500 cells had a forest, hillslope and grading assignment. On the seventh pit-repair pass, lifting the 108 remaining pits would have exceeded their local upper limits. The fallback then walked each pit's chosen receiver chain, lowering mutable receivers by successive float32 steps. It reported 93 blocked walks and 152 lowering operations. Those are operation counts and can include shared cells. [Saved refusal](../ja21/candidate_r1/out/D09_REFUSAL.json)

The frozen code and the saved coverage counts narrow down the block. Each start was a nonroot. On the graded form a nonroot takes a valid grading receiver, a connected hillslope receiver or its connected forest receiver. The fallback never walks through an immutable receiver. With these invariants, its blocked branch is reached when a fixed receiver is at or above the donor's then-current height. The fallback has no lower-bound argument and keeps earlier cuts if a later receiver blocks. The real provisional field failed its bounds check. A three-cell regression separately reproduced a partially applied cut below its 10.5 m lower limit before the next fixed receiver blocked. It is impossible to recover the individual real route coordinates or cut depths from the retained counters. [Frozen constructor](../../network_first.py) · [Source-input check and lower-bound reproduction](diagnose_r1/out/DIAGNOSIS.json)

## Reproduction on the original C2 inputs

Two nested eastern D09 windows used the original elevations, seeded noise, metric, tapered limits and control distances. Each window adds an explicitly fixed rim and binds each outward crossing to its original C2 continuation. These controls isolate the crop without prescribing an interior repair path. Both frozen constructions stopped at the same check as attempt 25. Both contained the same 14 blocked starts at plain column 740. Each selected receiver was an immediate fixed neighbor 0.223 to 0.253 m higher. The required lift exceeded the local upper bound by 0.036 to 0.253 m. Neither crop's failed breach made a cut. A separate regression above exercises the real run's additional failure mode in which a partial cut survives a refusal.

The larger window contains the smaller one, giving 14 distinct starts across the two fixtures. Eleven also appear among the previously recorded **forest** omissions. Overlap with the 93 **pit-repair** starts is unknown. [Pinned fixture inputs](baseline_r1/out/FIXTURES.json) · [14 individual routes](baseline_r1/out/BASELINE_east_large.json)

## Repair and verification

The opt-in constructor transports the designed float32 height increments once onto the original float64 C2 parent. For a cell without a lower neighbor it follows a descending C2 neighbor and caps that neighbor's added height at the donor's uplift to preserve the parent drop. Each cut remains at or above C2. It stops cutting as soon as the cell drains or reaches a declared port. Fixed cells keep their original bits. The final setting also preserves original inward downhill choices at fixed nonport perimeter cells. The caller must use the returned native height directly. [Versioned constructor](../../network_first_v2.py) · [Repair implementation](../../pit_drainage.py)

The first setting cleared every nonport minimum, but four origins on the larger crop drained through an undeclared exit at chart (2149, 867). The second setting preserved the inward routing at that boundary. The two-setting stop was observed. [First readback, retained](verify_r1/out/VERIFY.json) · [Second readback](verify_r2/out/VERIFY.json)

| Independent saved-field check | Small crop, 400 by 240 | Large crop, 650 by 400 |
|---|---:|---:|
| Origins reaching a declared exit by strict physical D8 | 96,000 / 96,000 | 260,000 / 260,000 |
| Original physical exit arcs reproduced | 141 / 141 | 671 / 671 |
| Fixed and rim samples bit-exact | 16,837 / 16,837 | 27,407 / 27,407 |
| Unintended sinks / unbound exits | 0 / 0 | 0 / 0 |
| Original lower / upper bound violations | 0 / 0 | 0 / 0 |
| Samples differing from the uncarved parent | 76,644 | 206,797 |

The verifier independently checked the original continuous taper and the tighter inward-rounded producer bounds translated to C2. Neither crop contains an interior sanctioned sink. Routing reaches declared crop exits with sealed exterior labels. It does not verify carved D09 drainage to interior sinks on the full footprint. As a precision control, casting the larger final crop back to float32 sent three origins through an undeclared exit. With the opt-in absent, two successful manufactured sizes reproduced all former returned heights, constructor reports and stage arrays byte for byte. The two original crop refusals and their breach arrays also reproduced. [Null-path proof](repair_r2/out/NULL.json)

A separate check on the **unchanged** full D09 parent found that all 2,280,039 nonport cells have strict native descent to the 1,461-port set. Casting that parent to float32 creates 1,575 nonport minima, 324 of them fixed. This check used no generated full-panel heights. The four D09 morphology gates and the real seam destinations still require independent readback of a saved joined result. [Full input feasibility](diagnose_r1/out/DIAGNOSIS.json)

## Attempt 26 for approval

The full working-tree contract suite passed 497 tests with zero skips, including the native precision, inward perimeter and impossible-reference regressions. The run has no publication attestation. [Suite receipt](tests_r1/out/TESTS.json)

Request one diagnostic on the same 2,925 by 1,170 C2 footprint. Reuse the hash-verified D02 front from attempt 25 and its seven-edge guide. Run the original D09 rolling-plain form with its certified forest and the new native pit repair. Before generation, the wired adapter must reproduce the bounded fixtures, the null and restart controls, and the D09 forest identities. If a route blocks, retain per-route coordinates and stages within the release.

| Resource | Requested |
|---|---:|
| Real attempts / review layouts / automatic retries | 1 / 1 / 0 |
| Generation / independent readback / review | 600 / 180 / 120 owned seconds |
| Worker resources | 8 GiB, 4 CPUs, 1 numerical thread |
| Retained output from existing allowance / free-space floor | 350,000,000 bytes / 64 GiB |

Reopen all 3,422,250 saved native heights. Check all 481,008 protected samples, every physical sink and exterior exit, all 60 current and 62 historical seam destinations, both D-55 witnesses, both perimeter exceptions and the mandatory crossing. Report all four D09 morphology measures and the matched D02 width and incision. The D02 structural bank still has zero qualified cores. This round consumed zero attempts and zero layouts. Attempts stand at 25/25. [Exact proposal and hashes](APPROVAL_SCOPE.json) · [Round accounting](checkpoint/CHECKPOINT.json)
