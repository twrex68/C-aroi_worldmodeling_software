# Shallow-baseline failure fixture and v146 test, 14 November 2026

Serves S1: reproduce the retained inland banding failure in an inexpensive
analytical component before considering another real terrain attempt. The author
authorized this comparison under the standing 600-second short-test ceiling.
No production/test-suite source change, terrain attempt, layout, download,
reference-range change or full-size release occurs.

## Result

The numerical failure is reproduced on the first frozen design. **v146 does not
repair it.** Initial and final heights are bit-identical to v145. The requested
surface meets all four existing scalar ranges, but both selected surfaces fail
them. This is a stronger analytical failure with the same low median slope/Hurst,
baseline-directed constraints and long straight drainage symptoms; it is not an
exact numerical or visual reproduction of the real review plate.

| Measurement | Requested | v145 final | v146 final | Original range |
|---|---:|---:|---:|---:|
| Median slope, degrees | 2.178857 | 0.139953 | 0.139953 | 1.085242 to 3.507171 |
| Slope p90, degrees | 3.978602 | 9.494495 | 9.494495 | 3.065854 to 9.332333 |
| 1 km relief, m | 29.907288 | 11.764114 | 11.764114 | 18.784897 to 54 |
| Hurst | 0.611090 | 0.086073 | 0.086073 | 0.421064 to 0.729895 |

The unchanged initialization has 71.07 percent southeast witness edges; 82.17
percent of interior witness edges are near binding using the retained two-endpoint
float32-ULP definition, and all those edges use half the baseline fall. The saved
real failure had approximately 72.78 percent southeast initial witnesses and
78.19 percent near binding, of which 96.73 percent used half the baseline fall.
The analytical plane is entirely southeast-descending, unlike the curved real
baseline, so these figures are diagnostic comparisons rather than exact matches.

The requested height-derived drainage has 11.19 percent southeast edges and a
99th-percentile straight-run length of 351 m. The final field has 50.63 percent
southeast edges, 6,879 m at that percentile and an 8,914 m longest straight run.
These measurements use physical metres on the registered spherical grid. No
new acceptable-direction percentage or run-length cutoff is introduced.

## Frozen design and preserved obligations

The retained 11,864,181-cell candidate blob was checksum-verified and inspected
read-only. Its 11,280,340 complete interior gradient stencils give median signed
south/east gradients of -0.00005554204773 and -0.00003998493292 m/m, with median
baseline slope 0.003967 degrees. Its controls contain one interior pilot anchor
and a 21-cell boundary collar. The previous steep V-shaped component with a fixed
centre line did not represent this regime.

The new manufactured plane has 511 by 347 cells, 177,317 total, at the retained
latitude/longitude origin and angular spacing, within the component guard and
50 m maximum cardinal spacing. The measured pilot datum remains exactly
308.0863342285156 m at the rounded fractional position. There are 34,273 fixed
cells, including that anchor and the fixed collar. East and south outer edges
are declared receiving ports. This is not a crop of the real terrain or a change
to authored geography. The chosen dimensions are not the largest possible
component under the guard; the early runbook's word "maximum" was imprecise.

The seed 20261112, qualified target mixture, original four ranges, 1,000 m taper,
30.131328581968866 m initial displacement limit, 60.26265716393773 m cut ceiling
and 0.005 target-grade rule are unchanged. The producer's actual requested-cut
budget remains the lesser of that ceiling and 0.55 times target relief, with
the same taper. Inputs, design and code hashes were frozen before the old run;
the successful failure reproduction was frozen again before v146. No follow-up
design, seed search, amplitude search or threshold adjustment was needed.

## Why v146 does not help

v146 proposes one request-floor topology. For initialization, closing that
proposal against the unchanged allowed intervals conflicts at **127 cells**.
Its existing safety fallback therefore keeps the previous feasible forest and
height field. For final carving the proposed squared error is 5,216,238.680408,
worse than the retained 5,194,026.560138, so it again keeps the previous result.
Initialization squared error remains 28,155,327.975614. Neither rejection is a
supervisor or startup failure: both are successful executions returning the
documented fallback. This negative result limits the previous small-fixture
improvement; it does not justify weakening controls or widening ranges.

The existing helper can propose a good forest on easier inputs, but its single
proposal is insufficient here. The next discriminating test is to locate the
127 closure conflicts and trace their fixed-control/interval dependencies,
distinguishing infeasibility of that particular proposal from any claim that
all varied drainage is impossible. Preserve this frozen regression and require
unchanged controls/bounds, complete drainage and original morphology ranges
before proposing a further real attempt. No height-selector or noise change is
established by this comparison.

## Verification and limits

Independent saved-output verification reconstructs physical control distance,
taper and budgets, all witness drops and routes, raw height-derived drainage,
fixed values and slope quantiles. The established pinned referee remains the
authority for complete-window relief and complete-segment Hurst. Numerical
sections were predetermined and retained; no review layout or visual acceptance
is claimed. The exact verification receipts below govern the checked scope.

The first verifier stopped at its section-distance comparison: `Not equal to
tolerance rtol=1e-12, atol=1e-08`, with maximum discrepancy 0.00059404 m and
relative discrepancy 2.02783883e-08. It compared stored float32 metric vectors
against float64 geometry at a tolerance stricter than their representation.
The retained corrected verifier checks the stored representation separately,
then bounds its discrepancy against spherical float64 lengths by two float32
relative ulps. Terrain, controls and physical height limits are unchanged.
The original worker and failed receipt remain retained and charged. An initial
patch preparation also refused an unmatched documentation line; it wrote no
files and ran no numerical work. The corrected patch was applied explicitly.

The previous full local suite remains **435 tests passed, zero skips**, carried
only after all **10,953** source input hashes and the complete file set match.
There is no fresh full-suite or Linux-run claim. The new analytical comparison
and independent checks are separate fresh owned jobs. No hosted Actions run.
Manifest v6 remains unchanged and production is neither ready nor authorized.

Implemented: a retained, repeatable failure fixture and comparison. Tested:
the actual v145/v146 kernels on identical inputs. Repaired or scientifically
accepted terrain: none. The full LP plate, novelty, missing banks and marine
construction remain held. No new author decision is needed for the next bounded
diagnostic test under the standing 600-second policy.

Evidence: [frozen design](evidence/bf14/FIXTURE_DESIGN.md),
[retained-frame summary](evidence/bf14/inspect_r1/out/SUMMARY.json),
[v145 result](evidence/bf14/baseline_r1/out/REPORT.json),
[v146 comparison](evidence/bf14/compare_r1/out/REPORT.json),
[independent readback](evidence/bf14/verify_r2/out/VERIFY.json),
[carried local attestation](attestations/20261114_bf14_local.json).

## Administrative closure recovery

The first close stopped with `AssertionError` at `close_round.py:118: assert raw.count(heading)==1`. README uses mixed line endings; detecting CRLF elsewhere did not identify the current-capabilities heading's LF ending. The local attestation, preliminary CONTROL and pointer text had been written, but README, the work record, checkpoint and shared ledgers had not. Their original ledger hashes were rechecked before recovery. The original close and partial CONTROL stay unchanged; the final checkpoint supersedes its preliminary balance. Recovery uses the heading's actual line ending, corrects the pending pointer balance and resumes the unchanged accounting tail once. Charge the measured 2.3251092 administrative seconds; there is no scientific rerun.

## Closed resources

Six owned jobs, including the retained first verification failure, charged 64.561788200 test seconds under the standing 600-second-per-test ceiling; known advisory preparation charged 2.4555339 ordinary seconds. Advisory read durations and the unavailable patch-tool duration are disclosed in ADVISORY_RECEIPT.json; no numerical work ran outside owners. Charged 18,324,967 retained bytes; 566,558,789 bytes remain. The finite non-test balance is 1.25 seconds and does not block authorized short tests. No new attempt, layout, storage credit, deletion or move. Attempts 20/20 and layouts 197/allowance 157 remain exhausted.
