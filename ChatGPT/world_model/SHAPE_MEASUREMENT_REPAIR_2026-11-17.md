# Shape measurement repair, 17 November 2026

Author scope: fix the audit's shape-measurement issue using existing local data and correct the high-block description. Drive and permissions are outside this task. D-34 hands primary writing back to Codex. This author instruction authorizes the scoped repair; no further decision about reusing the existing measurement code is needed.

Starting revision: df3582958b7ed688caf2a144cba713598631c235, branch claude/network-first-constructor-20261115. The two modified canon_final biology files are unrelated and stay untouched. No terrain attempt, review layout, acquisition, form variation, target change, commit or push is included.

## Reuse check and repair contract

Searched the code inventory, generation registry, modeling scripts and world_model by reference_use, district_descriptors, valley-floor shape and complete support. The catalog returned no additional shape consumer. Closest assets:

- reference_use.py already owns conservative coarsening, source eligibility and role masks. Extend it with one reusable shape measurement, preserving the existing functions and qualification rules.
- nf15/calibrate.py and diagnose.py, then ri16/lift_saved.py, define the historical filter and ratios. Their frozen evidence scripts/results stay reproducible. The corrected measurement extends that definition at the shared support boundary and gets a new evidence entry, not a second terrain producer.
- district_descriptors.py and v5 already cover the four registered referee quantities. They remain unchanged. The new shape comparisons do not replace or relax those ranges.

Historical shape definition: 3 km minimum filter, then Gaussian smoothing with sigma half that width and four-sigma finite support; floor level is clamped to the local height; valley-floor ground lies below 2 m above that level. Preserve these constants. At 50 m the combined footprint reaches 150 cells on one side and 149 on the other. Full source frames supply context outside the old comparison window; outside the source and excluded cells remain unknown, never repeated or filled observations.

Require complete support through both filters. Distance needs an observed floor witness closer than any unobserved floor cell, including frame boundaries. A quantile over only the endpoints with short witnessed distances would be selection-biased: retain lower/upper bounds and report an unresolved p90 rather than silently discarding long censored distances. Record role, physical grid, window location, population counts and every input/code identity. No role-core or whole-district claim from landscape-context subsets.

## Bounded execution brief

Use owned_process_v3 directly, existing project Python, four CPUs, one numerical thread, 4 GiB, 64 GiB free-disk floor and fresh sm17 job paths. No new launcher ecosystem. Retain every refusal or failed job.

- Focused regressions: expected 5-15 seconds, 120-second cap, 2 MB output. Independent plane/flat/footprint cases, excluded-value poison, crop-edge support, censored distance and unchanged old descriptors.
- Existing-data check: expected 30-120 seconds, 600-second ceiling, 10 MB text output. Bind the same five source frames/masks, same selected windows and historical reports. No source or terrain arrays exported, no constructor called.
- Complete local suite after implementation: expected 150-240 seconds, 600-second ceiling, 10 MB output. Reuse ri16/tests.py's in-process discovery and before/after complete source snapshot. Local pass only; no committed publication attestation is claimed without a requested commit.

Stop if retained support cannot establish the missing quantity: report the gap without gap filling, new source collection, changing the terrain form or trying another variant. Actual results and accounting follow below.

## Execution notes

- tests_r1: the sandbox denied the venv's existing base executable at Python313/python.exe. No owner or numerical worker started, no test ran. Tool-reported shell wall time 0.3317449 seconds. The parent directory remains as evidence; no retry under the same job name.
- Explained and requested normal-host execution of the three bounded local check types. The author approved: "Yes, run the focused tests, measurements on retained data and full suite outside the sandbox under the existing limits. Finish the repair and report the results." This is execution of the installed interpreter, not an installation, credentials operation or permission-setting change.
- Implemented shape_descriptors in reference_use.py and six focused regression methods in its existing test file. Existing descriptors and all terrain functions remain unchanged. Added an evidence worker that binds the historical five local frames/masks and selected core windows, measures using full retained context, records cropped-context limitations, and checks excluded-value invariance.
- Corrected the live handoff and path assessment; placed an explicit erratum beside the historical session observation. Values come from the existing independent saved readback, not a fresh terrain calculation.
- tests_r2: all 12 focused tests pass, zero skips. probe_r1 exposed my window-orientation mistake: the later ri16 diagnosis uses 305 rows by 469 columns, whereas nf15's calibration uses the frozen fixture's 469 rows by 305 columns. Retained the first code/config and outputs with probe_r1_ERRATUM.md. The corrected worker derives the shape from the fixture config, checks original eligibility fractions, and independently counts complete filter footprints. No metric constants or source masks changed.

## Use of historical shape results

The nf15/ri16 scripts and their saved reports remain historical reproduction records. Their filled-window shape output is not the current measurement entry point. Future comparisons must call reference_use.shape_descriptors on qualified support before selecting the comparison core, preserve its support counts and distance bounds, and cite the new evidence. No missing number may be replaced by the old filled-window value. Latest level-channel fixture/plane fields were not retained, so their shape ranking cannot be independently remeasured from their reports alone; this task does not regenerate them.

## Verified result

**The measurement bug is repaired and the checks pass. The historical shape calibration remains unvalidated.** `reference_use.shape_descriptors` propagates complete source/role support through both filters, uses retained surrounding context before selecting the core, and treats unknown floor classifications as censored distances. It exports summaries and support counts, not source arrays. Existing `relative_descriptors`, source permissions, the four registered referee quantities, the constructor, named v151 form and producer remain unchanged.

The original nf15 comparison window is **469 rows by 305 columns**, 143,045 centers at 50 m. The corrected worker derives it from the hash-bound fixture and reproduces all five original eligibility fractions. `probe_r2` is the applicable measurement:

| Retained source | Original eligible fraction reproduced | Complete floor footprints in core | Complete floor footprints in entire retained frame |
|---|---:|---:|---:|
| Nebraska loess | 97.009333% | 0 | 0 |
| Kansas west | 99.904226% | 0 | 0 |
| Georgia plain | 97.237233% | 0 | 0 |
| Campina Cordoba | 96.825475% | 0 | 0 |
| Iowa till | 98.166311% | 0 | 0 |

This is a measured absence of support, not a claim that those source datasets are unusable. The historical 3 km minimum followed by a four-sigma-truncated Gaussian needs a **300 by 300 cell footprint**, about **15 by 15 km or 225 km2**, for each floor estimate. Every such footprint intersects excluded or unobserved cells in these retained frames. A separate rectangular-sum oracle confirms the filter count. Poisoning excluded target values leaves every reported result unchanged on all five sources. Small analytical regressions separately prove that valid complete footprints do produce measurements, so the zero result is not an unconditional refusal.

The three source shape quantities, median/top ratio and top/relief ratio are therefore reported as unavailable. Do not replace them with the old filled-window ranges or conclude that their numerical values were disproved. The magnitude and direction of fill bias remain unknown. The shape helper's relief for the top/relief ratio shares the floor-valid population; its null result does **not** invalidate the separate registered 1 km relief referee, which has its own shorter support rule.

The selected terrain still has the existing fixture/real evidence and its existing limits. No new terrain was made or accepted. No additional source or new bank was admitted. This change gives no release of attempt 23 or a layout.

## Validation and retained mistakes

- [Focused report](evidence/sm17/tests_r2/out/REPORT.json): **12 tests pass**, zero skips, including six new shape regressions. They cover the independently derived footprint, a plane oracle, excluded NaN/infinity/extreme values, context before crop, exact versus censored floor distances, transposition and physical grid spacing.
- [Applicable retained-data report](evidence/sm17/probe_r2/out/REPORT.json) and [input identities](evidence/sm17/probe_r2/out/INPUTS.json): five source checks, matching historical selection, independent footprint counts, excluded-value invariance and unchanged inputs. No constructor called; no heights, source arrays or review layout written.
- [Full local suite](evidence/sm17/tests_r3/out/TESTS.json): **478 tests, zero failures/errors/skips**, Clarabel imported. All **10,967** source identities and the complete file set match before/after, fingerprint `f63ed591529529aa05e432d55a20b1e4e4c51efd6980861ebf95cd9d3dc718ed`. Suite execution 158.760327 seconds; whole owned job 171.562262 seconds. This is the modified working checkout based on df3582958, not a committed publication attestation.
- [First measurement erratum](evidence/sm17/probe_r1_ERRATUM.md): my copied window dimensions were transposed relative to the original calibration. Its successful exit did not establish a like-for-like comparison. Old code/config and results are retained, charged, and superseded by probe_r2. The correction changed window binding and verification, not the metric or source masks.
- One pre-owner sandbox refusal: 0.3317449 tool-reported seconds, no worker/tests. A later PowerShell report-summary command had a parser error before reading data (0.2529716 tool-reported seconds); corrected by collecting the loop output before piping. One documentation patch was refused on an invalid context line and reapplied without that hunk. These administrative faults are not hidden as successful numerical jobs or charged as terrain execution.

## High-block correction and audit disposition

The saved independent verifier records **1,560,376** measured cells with coarse height at least 340 m: mean rise **18.220831 m**, median rise **15.597290 m**, and only **4.405861%** less than 0.5 m above coarse height, with none below it. The high block was substantially raised. Corrected the live handoff and path assessment, and put an erratum beside the historical session observation. Its own module and dispatch remain unbuilt.

TA-041's implementation defect is resolved by the complete-support measurement and tests. The scientific calibration portion remains open because the specified quantity is not observable on the retained masks. TA-033's high-block wording is corrected; its separate repair-status flag and other contract issues are outside this task and are not claimed resolved.

## Accounting and next action

Four owned jobs used **181.780870 seconds** under the standing short-test authority: focused 1.424273, superseded measurement 4.547964, corrected measurement 4.246371, full suite 171.562262. All ended with zero active descendants. Largest reported peak job memory was **959,606,784 bytes**, below 4 GiB. Every job preserved the four-CPU, single numerical-thread and 64 GiB free-disk safeguards. Actual payload and once-only ledger reconciliation are recorded in [CHECKPOINT.json](evidence/sm17/checkpoint/CHECKPOINT.json) and [RETENTION.json](evidence/sm17/checkpoint/RETENTION.json). Ordinary non-test balance remains 0.83 seconds; attempts remain 22/22 and layouts 198/158, preserving the historical overrun of 40. Unmeasured non-owner reading/editing time remains disclosed. The separate prior audit's uncharged receipt/payload is explicitly carried forward, not silently charged here.

**Next recommended decision:** define and justify a shape comparator with support that the existing eligible data can actually supply. Reuse the corrected support accounting; assess the physical meaning and required context before adopting another floor definition. Do not simply shorten the filter to obtain passing numbers, fill exclusions, lower terrain quality, or change the named form's constants to match unsupported targets. This task stops at that measured gap. A further real attempt cannot settle it. No commit or push was requested or performed.
