# Attempt 26 verifies the LP-E008 collision front and LP-E024 rolling plain join

**25 November S0 annotation.** R89-1 and D-97 place the LP-E008 front on the west and its hinterland at the eastern LP-E024 contact. D-91 limits the 1 October base to geography. Fixed parent heights and coarse sink assignments in this pilot describe the test fixture. Production heights and drainage follow authored controls. [Decision log](../../AUTHOR_DECISION_LOG_2026-11-15.md)

**21 November 2026, D-62.** Attempt 26 reused the exact D02 panel saved by attempt 25 and constructed the float64 D09 panel once. Independent tracing of the saved join found that all 3,422,250 cells drain to 43 sanctioned sinks and all 481,008 protected heights retain their original C2 bits. All 29 diagnostic checks passed, including the four registered D09 morphology gates. D02 remains a prototype with one measurable valley section and zero qualified structural reference cores. [Saved join](candidate_r1/out/TERRAIN.npy) · [Independent readback](verify_r1/out/VERIFY.json) · [Review sheet](render_r1/out/REVIEW.png)

## Physical drainage and the district boundary

The verifier rebuilt the steepest descending D8 routes from the saved elevations using the Cëaroi frame geometry. It followed the pinned exterior paths through 15 re-entries. All 1,881 outward arcs matched the input, all re-entry heights were exact, and the readback found zero unintended sinks or unbound exits. Across the district boundary there are 2,725 fine-grid arcs from D02 to D09 and 131 in the other direction. [Routing and per-cell terminal counts](verify_r1/out/VERIFY.json)

| Binding | Saved result |
|---|---|
| Current C2 seam donors | 60/60 reached their native C2 sink |
| Historical L8 seam donors | 62/62 reached their assigned C2 sink |
| Two D-55 witnesses | North (4056, 3743) reached (4118, 3757). South (4104, 3743) reached (4108, 3748). |
| Prescribed crossing | Donor (4111, 3743) crossed from chart (2856, 389) to (2856, 390) and reached native sink (4108, 3748). |
| Two fixed perimeter exceptions | (4102, 3734) reached (4104, 3732). (4112, 3734) reached (4113, 3734). |

Every current and historical donor crossed the contact. The first crossing matched the original fine route for 59/60 current and 62/62 historical donors. The one changed current crossing was the prescribed correction. Exact agreement with the chart representation of the coarser native first crossing was 46/60 and 50/62 respectively. The verifier retains both original crossings and the observed crossing for each donor. [Per-donor first crossings](verify_r1/out/VERIFY.json)

All 1,950 native centers reached sanctioned sinks. Of these, 1,824 matched the original native destination and 1,844 matched the original fine destination. Among the 26 recorded editable off-seam centers where native and fine destinations already differed, 22 kept the fine destination, three went to the native one, and (4098, 3746) reached a third sanctioned sink, (4096, 3745). A further 101 centers changed from a previously common native and fine destination. These changes fall under the approved off-seam destination policy. [Center comparisons](verify_r1/out/VERIFY.json) · [Approved conditions](../pr21/APPROVAL_SCOPE.json)

## D09 rolling-plain morphology

The measurement mask contains 1,630,687 D09 cells. The slope calculation had 1,608,384 eligible samples. All four measures had complete required support. [Registered ranges](../bf14/baseline_r1/out/CONFIG.json) · [Saved-panel measurements](verify_r1/out/VERIFY.json)

| Measure | Saved D09 | Registered range | Result |
|---|---:|---:|---|
| Median slope | 2.058227° | 1.085242 to 3.507171° | Pass |
| 90th-percentile slope | 3.983899° | 3.065854 to 9.332333° | Pass |
| Median 1 km moving-window relief | 32.673085 m | 18.784897 to 54.000000 m | Pass |
| Hurst exponent | 0.722957 | 0.421064 to 0.729895 | Pass |

Attempt 25 stopped with 93 blocked pit-repair routes. In attempt 26 the native repair started with 216 nonport minima, restored 1,348 inward receivers and lowered 7,014 distinct cells. The saved plain retained all 196,023 fixed context elevations. Zero cells fell below their C2 parents or exceeded either the continuous taper limits or their translated, rounded limits. Maximum uplift was 60.262650 m. The independent drainage result above applies to the assembled terrain. [Generation receipt](candidate_r1/out/GENERATION.json) · [Independent checks](verify_r1/out/VERIFY.json)

## D02 valley width and incision

The saved D02 file matches attempt 25 byte for byte (SHA-256 `b8e5495c15d417f706b291dd6336d4270b82c4049cdc537b9f9a00678dd9b5c0`). All 296,669 protected samples and the seven-edge guide binding matched. Width is measured at half depth. Incision is the depth from the lower outer shoulder to the valley floor. [Front receipt](candidate_r1/out/FRONT.json) · [Matched reference sections](../fq21/REPORT.md)

| Section | Full span | Width | Incision |
|---|---:|---:|---:|
| Southern witness, L8 5064 | 2 km | 730.05 m | 9.77 m |
| Southern witness, L8 5064 | 4 km | 1,512.95 m | 31.09 m |
| Northern witness, L8 5041 | 2 and 4 km | Unmeasurable | Floor at the 400 m search limit |

The southern 4 km cut was shallower and wider than the screening-reference medians for Collegats (342 m wide, 274 m deep), the Chéran (1,176 m wide, 470 m deep) and the Rakaia (983 m wide, 121 m deep). None of eight upstream stations yielded a measurable section at either span. Angular steps are visible at both D02 witness sites in the review sheet. D02 morphology and terrain acceptance remain open. [Review sheet](render_r1/out/REVIEW.png) · [Section measurements and support](verify_r1/out/VERIFY.json)

## Execution and custody

The preflight reproduced the saved native height hashes and all declared exits on the 96,000- and 260,000-cell fixtures. Both dispatch orders and interruption after saving the front reproduced identical bounded terrain. Two null-path fixtures and the full height-free 2,281,500-cell D09 forest matched their prior records. The candidate reopened the attempt 25 front, retained it unchanged, and dispatched only LP-E024. The saved 2,925 by 1,170 float64 join has SHA-256 `e81ee1142873a202361877eb1f3068c376ae78f946bf25a1c07955041d7b503d`. [Preflight](PREFLIGHT.json) · [Approved release](APPROVAL.json)

Four supervised phases completed with zero nonzero exits. One terrain attempt and one review layout were consumed, with zero retries. Cumulative attempts stand at 26/26 and layouts at 205/165, including the historical overrun of 40. The production source is the D-61 revision, whose 497-test suite passed with zero skips. This round exercised the new pilot wiring and saved-field verifier. The full LP plate, seas and islands remain outside this pilot. [Round charges](checkpoint/CHECKPOINT.json) · [Retention inventory](checkpoint/RETENTION.json)
