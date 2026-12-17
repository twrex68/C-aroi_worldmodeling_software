# C-054 · LP-E031 paired-bank test

**Do not promote.** Fitting the two banks together reduced the mismatch against the desired cross sections but did not resolve the loss of continuous small valleys. It beat the matched control in all four quadrants at the two-level light threshold. It trailed C-053 in three quadrants. The southeast fine-texture limit also failed.

[Toggle the six surfaces at full scale](COMPARE.html) · [Prior and fitted surface](verify_r3/out/COMPARISON.png) · [Method](METHOD.md) · [Saved checks](verify_r3/out/VERIFY.json) · [Matched sections](profile_r1/out/PROFILE.json)

## Final matched test

| Measure | C-053 | Same solver without paired fitting | C-054 |
| --- | ---: | ---: | ---: |
| Mean absolute bank rise error over 51,542 stations, m | 1.656 | 2.226 | 1.532 |
| Southeast median flank rise, m | 5.49 | 5.02 | 5.65 |
| Southeast paired breaks, 6,045 stations | 35.77% | 32.52% | 35.63% |
| Southeast sustained paired breaks out of 3,620 | 221 | 149 | 190 |
| Southeast normal-light contrast out of 3,620 | 1,011 | 955 | 982 |
| Southeast 1 km relief, m | 35.11 | 34.45 | 34.49 |
| Southeast fine residual, m | 0.4572 | 0.4098 | 0.4654 |

The final fit reduced target error by 31% compared with the control and by 7.5% compared with C-053. Simply iterating the solver without the bank terms worsened the result. The southeast texture ceiling is 1.02 times the C-051 residual of 0.4540 m, or 0.4630 m. C-054 exceeded it by 0.0024 m. All other 38 checks passed. All dry receivers, mapped beds, river stages, watershed membership and district crossings were preserved.

## Sustained contrast under normal northwest light

| Quadrant | Eligible stretches | C-053 | Control | C-054 |
| --- | ---: | ---: | ---: | ---: |
| Northwest | 2,582 | 1,168 | 1,145 | 1,177 |
| Northeast | 2,712 | 1,130 | 1,058 | 1,107 |
| Southwest | 2,661 | 1,176 | 1,131 | 1,170 |
| Southeast | 3,620 | 1,011 | 955 | 982 |
| Total | 11,575 | 4,485 | 4,289 | 4,436 |

The normal-light rendering still has indistinct shallow tributary sides. This is a diagnostic inspection. The failed verification prevented blind plate review. The small difference in contrast counts alone cannot establish a perceptible difference.

## Decision

Keep C-050 drainage, C-051 texture and C-053 as the comparison for continuity. The experiment supports coupling as a way to reduce local error, with no evidence that further tuning of its weights will recover whole reaches. It does not establish that preserving every receiver makes recovery impossible.

## Can these profiles coexist with exact drainage?

Of the 1,417 proposal stretches with sustained paired breaks, 1,187 lost them in both C-053 and C-054. A fixed-seed sample of 32 nonoverlapping windows from that subset was tested with linear programming. At all six stations on both banks, require at least the proposed inner rise, easing of grade over equal 100 m intervals and average height above the floor. A second probe caps each positive requirement at 0.10 m. This deliberately small threshold tests existence only. No surface was promoted or rendered from these probes.

The bounded problem fixes two outer rings, mapped channels, wet and perimeter heights, limits edits to ±8 m from C-053 and retains 1% of each existing flow inequality margin. Recompute every affected receiver before counting success. The relaxed problem allows unbounded changes on editable cells, releases the two rings and allows ties. Infeasibility even in this relaxation is evidence of a local geometric conflict. Feasibility there does not prove an exact solution.

| Target | Bounded success with exact links | Infeasible even relaxed | Undetermined |
| --- | ---: | ---: | ---: |
| Full proposal measures | 7 | 9 | 16 |
| Modest positive breaks | 24 | 7 | 1 |

[Corrected feasibility results](bound_r2/out/BOUNDS.json) supersede the first probe, whose readback mistakenly compared modest solutions against the full targets. These cases do not estimate district prevalence. Linear feasibility does not establish natural texture, relief or visual continuity.

A better next design would solve for a minimum sustained break across each reach, smooth within the available freedom and flag infeasible cross sections for a different width or alignment. Keep the flow graph unchanged. Validate under normal light before treating it as an improvement.

## Reproducibility

All six synthetic comparisons at 25, 50 and 100 m pitch including transposes retained drainage. The coupled arm reduced bank error relative to its control in each case. The shared projection refactor reproduced both C-053 arrays exactly. C-054 replay matched all 14 fields. Sixteen workers used 265.62 seconds. The obligations gate identified 25 rows without locators that it could not test.
