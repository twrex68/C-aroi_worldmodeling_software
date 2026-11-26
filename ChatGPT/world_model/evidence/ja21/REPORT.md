# Attempt 25 reached the intended D02 seam cell and stopped during D09 pit repair

**25 November S0 annotation.** R89-1 and D-97 place the LP-E008 front on the west and its hinterland at the eastern LP-E024 contact. D-91 limits the 1 October base to geography. Fixed parent heights and coarse sink assignments in this pilot describe the test fixture. Production heights and drainage follow authored controls. [Decision log](../../AUTHOR_DECISION_LOG_2026-11-15.md)

**21 November 2026, D-60.** LP-E008 saved a finite float64 collision front. LP-E024 built the approved connected forest, then stopped when 93 pit-repair routes were blocked. Attempt 25 ran once. The saved front resolves its internal drainage and the two fixed perimeter exceptions. The joined terrain, downstream seam destinations and four D09 morphology values remain unverified. [Author release](APPROVAL.json) · [Saved-field verification](verify_r1/out/VERIFY.json)

## The D09 stopping point

The prelaunch adapter reproduced both dated D02 windows and the seven-edge guided seam fixture bit for bit. On manufactured inputs of 74,305 and 131,841 joined cells, both dispatch orders and a deliberate interruption after the first saved panel reproduced the same terrain. The exact 2,281,500-cell real D09 network-only replay reproduced the approved receivers, metric steps and traversal order. [Prelaunch](PREFLIGHT.json)

On the one real generation, the D09 drainage forest, hillslope traversal and grading traversal each covered all 2,281,500 cells. During the seventh pit-repair iteration, 108 pits remained. The breach routine made 152 lowering operations and reported 93 blocked routes. The constructor had previously counted 56 pit lifts. It stopped at the registered descent check. Its in-progress heights were finite and preserved the fixed cells, but failed the height-limit check. The adapter therefore retained the counts and traceback and did not save those heights as a D09 panel. The blocked-route count does not measure the number of terminal sinks on a finished plain. [Constructor refusal](candidate_r1/out/D09_REFUSAL.json) · [Traceback](candidate_r1/out/FAILURE.txt)

| Frozen D09 rolling-plain gate | Registered range | Attempt 25 result |
|---|---:|---|
| Median slope | 1.085242 to 3.507171 degrees | Held, no measurable saved D09 height field |
| 90th-percentile slope | 3.065854 to 9.332333 degrees | Held, no measurable saved D09 height field |
| Median 1 km moving-window relief | 18.784897 to 54.000000 m | Held, no measurable saved D09 height field |
| Hurst exponent | 0.421064 to 0.729895 | Held, no measurable saved D09 height field |

## Raw drainage and fixed heights on the saved D02 front

All 1,140,750 saved front heights were finite. The verifier reopened the file, checked its SHA-256, and compared each protected sample to its original float64 C2 bits. All **296,669 of 296,669** fixed elevations matched. The front changed 804,756 eligible samples. The full join requires 481,008 fixed elevations across both districts. [Front file receipt](candidate_r1/out/FRONT.json) · [Saved front](candidate_r1/out/FRONT.npy)

| Destination under physical D8 | Front cells |
|---|---:|
| One of 24 sanctioned sinks | 762,345 |
| Definite unintended sink | 0 |
| Unbound exterior exit | 0 |
| Requires the missing D09 neighbor or downstream continuation | 378,405 |

The saved attempt 24 front had 220 definite unintended sinks trapping 495,320 cells. Attempt 25 had zero on the testable front. All 567 observed outward boundary arcs had bound continuations. The two fixed perimeter exceptions passed. The first went from (4102, 3734) to (4104, 3732), and the second from (4112, 3734) to (4113, 3734). The verifier retained the exterior paths, including eight re-entries. [Attempt 24 comparison](../jp21/REPORT.md) · [Attempt 25 routing](verify_r1/out/VERIFY.json)

All 60 current C2 seam donors, all 62 historical donors and both D-55 witnesses reached the limit of available terrain. None has a demonstrated wrong destination on the saved front. The mandatory donor (4111, 3743) reached chart **(2856, 389)**, the prescribed western cell. Its saved partial terminal ID 6963254 maps to that location in the 2,106-column exterior grid. The physical crossing to (2856, 390) and terminal (4108, 3748) require D09. Of the 1,950 native centers, 413 reached sanctioned sinks, 237 depended on the absent plain, and 1,300 had no saved height at their origin. [Per-donor routing and center comparisons](verify_r1/out/VERIFY.json) · [Exterior frame](../rc21/verify_r3/out/EXTERIOR.json)

## D02 valley width and incision

Width is the bank-to-bank distance at half depth. Incision is the valley floor's depth below the lower of the two outer shoulder medians. The two straight axes and the 50 m physical sampling were fixed before the run.

| Witness | Full span | Width | Incision |
|---|---:|---:|---:|
| Southern, L8 5064, 8.006 km from the toe | 2 km | 730.05 m | 9.77 m |
| Southern, L8 5064, 8.006 km from the toe | 4 km | 1,512.95 m | 31.09 m |
| Northern, L8 5041, 7.612 km from the toe | 2 and 4 km | Unmeasurable | Floor at 400 m search limit |

The southern measurements match attempt 24 to the displayed precision. Its 4 km section remains wider and shallower than the measured medians at Collegats (342 m wide, 274 m deep), the Chéran (1,176 m, 470 m) and the Rakaia (983 m, 121 m). Zero of eight upstream branch stations returned a measurable section at either span. D02 still has zero qualified structural reference cores. The review sheet shows angular steps in the saved front around both witnesses. [Matched references](../fq21/REPORT.md) · [Saved front review sheet](render_r2/out/REVIEW.png)

## Accounting

Generation stopped after 22.901352 owned seconds. The original review worker omitted its output directory and wrote zero bytes. A supervised worker saved the same sheet within the original review time, and both receipts are charged. One real attempt and one review layout were consumed. Attempts stand at 25/25 and layouts at 204/164, including the historical overrun of 40. The current blocker is strict D09 descent during height construction. The full LP plate and terrain acceptance remain held. [Generation receipt](candidate_r1_owner.result.json) · [Review receipt](render_r2_owner.result.json) · [Round close](checkpoint/CHECKPOINT.json)
