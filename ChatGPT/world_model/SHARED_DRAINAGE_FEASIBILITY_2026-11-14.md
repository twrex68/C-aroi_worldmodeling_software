# Shared initialization and carving feasibility, 14 November 2026

Serves S1 in the reusable worldbuilding generator. The author authorized diagnosis of the 3,034 blocked cells and a shared-stage feasibility test under the original reference, controls, physical limits and morphology ranges.

## Result

**The obstruction is diagnosed; the morphology repair remains held.** The shared-feasibility construction is mechanically valid, but reproduces the existing terrain exactly. Twenty existing field arrays match bit for bit; the two initial bound arrays now record the conservative shared corridor and are verified against it. No production, manifest or test-suite source changes. No new terrain attempt, layout or source acquisition/admission.

The unchanged fixture has 177,317 cells and 34,273 exact fixed cells. No noise amplitude, seed, grade, control, outlet, adjustment/cut budget, original reference or morphology range was changed. The historical initialization and final error caps remain 66.17204284667969 m and 16.56005859375 m. Both original squared errors remain exactly unchanged in the complete shared-corridor run.

## The blocked cells

All 3,034 blocked cells are editable; 3,023 lie in the complete measurement core. They form 139 eight-neighbor groups. The largest contains 1,947 cells. Every one of the 7,004 possible crossings from a blocked cell to the reachable set has a positive height contradiction:

- 6,400 crossings exceed the frozen historical-reference ceiling.
- 604 exceed the cut-only physical ceiling, meaning they would require a height above the selected initialization.
- Required extra height ranges from 0.000701904296875 m to 14.21417236328125 m. These are explanations, not approved increases.
- 5,140 crossing paths inherit their lower-bound source from fixed cells. This identifies numerical dependence on retained controls; it does not permit editing those controls or imply that authored geography is defective.

For every boundary edge the evidence retains the parent, child, required drop, available upper bound, contradiction and originating lower-bound cell. Independent graph walks recover all 139 groups and every source chain. All-path certificates are checked over all eight possible neighbors, including unreachable cells.

Initialization changes two things at once: the allowed cut interval and the origin-dependent drop requirement. A two-by-two read-only diagnosis separates them:

| Cut intervals | Origin used only to evaluate edge drops | Blocked cells |
|---|---|---:|
| Original initializer | Original initializer | 0 |
| Original initializer | Failed new initializer | 76,122 |
| Failed new initializer | Original initializer | 193 |
| Failed new initializer | Failed new initializer | 3,034 |

The mixed rows are counterfactual certificates, not allowed constructions or revised physics. Their differences are not an additive causal partition. Both interval placement and the numerical drop law matter; merely forwarding the same scalar cut budget between stages is insufficient.

## Shared-feasibility tests

The known feasible original pair is a certificate, not a new error reference. Original requested arrays remain the objective and cap references.

First, intersect all obligations along the single prescribed segment from the original initializer to the failed proposal. The exact continuous step bound is zero. There are 49,588 limiting constraints: 27,577 original initialization-witness edges, 19,097 low-final-drop edge upper bounds, and 2,914 initial/final pointwise lower bounds. This rejects that direction while preserving those witnesses; it is not a proof that other paths or initializers are impossible. Six exact analytic chain cases independently verify the segment behavior.

Second, construct a local corridor inside the jointly feasible region, without a solver replacement or a tuned blend. For each existing edge inequality, allocate its unused slack equally between free endpoints, or entirely to the free endpoint when the other is fixed. For a retained final edge below the target metric grade, also preserve the required positive initialization fall and its upper bound at twice the final fall. A split between representable heights gives strict positivity. Inward rounding and complete checks prove that every corner of the returned interval box preserves both witness forests, the cut budget and original reference bounds.

The original request is clipped into this corridor, so its pointwise squared error cannot increase relative to the retained initializer inside that corridor. The known final field certifies downstream feasibility. The existing projector then fits the unchanged historical final request under the new initializer and original limits, with a retained-certificate fallback if it worsens final fidelity.

The corridor has 46,885 cells with positive width and 130,432 singleton cells. Nevertheless, the original request selects the old initializer exactly. The final projector also returns the old final field exactly. The fallback is not used. This exposes the limit of this conservative construction, not a new accepted terrain result.

Thirty small generic cases cover index permutations, feasible nulls, narrow float32 intervals, a fixed interior cell and unequal metric targets. All 240 interval-box corners satisfy both stages' exact inequalities; 24 cases permit a changed initializer, so the helper is not an unconditional no-op. These cases establish mechanics only, not morphology or production readiness.

## Original morphology and validation

The final measurements are unchanged: median slope 0.1902365638862752 degrees, slope p90 4.56011201941505 degrees, 1 km relief 14.705902099609375 m and Hurst 0.3502594961719477. Median slope, relief and Hurst still fail their original ranges. No visual, novelty or scientific acceptance is claimed.

Fresh independent checks verify complete boundary coverage, all four all-path certificates, strict shared witness constraints, exact controls/caps, six segment cases, 30 corridor cases and saved output readback. The prior 443-test zero-skip full suite carries only after all 10,956 input identities and the full file set match. No fresh full suite is claimed because production and test sources are unchanged.

Six owner receipts remain. Two failed:

- The segment worker produced a 35,884,574-byte detailed constraint report and exceeded my underestimated 25 MB per-job output reservation. It closed `DISK_LIMIT`, exit 124, reason `Output/free-disk budget exceeded`, at 39,558,959 logical bytes. This was a per-job reservation error, not exhaustion of disk or the round's 100 MB allowance. Its saved arrays and raw report are independently verified as retained orphan evidence; its failed owner is not promoted. No terrain retry or allowance increase occurred. The large raw report stays local with its SHA-256 and a committed compact verification record.
- The first verifier incorrectly required all 22 arrays to equal history, including the two deliberately changed initial bound arrays. The corrected verifier requires exact equality of the other 20 arrays and verifies those two bounds against the new certificate. The failed script, assertion and owner remain retained; no physical or scientific assertion was weakened.

## Evidence and next test

Evidence is under `ChatGPT/world_model/evidence/sf14/`: `focused_r1/out/REPORT.json` records the obstruction; `verify_r2/out/SEGMENT_COMPACT.json` binds the complete local segment report; `probe_r2/out/REPORT.json` records the shared-corridor run; `verify_r2/out/VERIFY.json` records independent checks; `checks_r1/out/IDENTITY.json` binds the generic tests and carried suite.

Implemented: experimental reusable shared-certificate helpers and diagnosis. Tested: the bounded fixtures and saved arrays above. Scientifically validated: no generated terrain. Author-accepted: test scope only. Full LP and production adoption remain held.

The next discriminating test must choose initialization and final drainage paths together, while preserving the original references, controls, physical bounds and fidelity/morphology gates. Do not tune another blend or tighten the retained trees again. A candidate must demonstrate new permissible topology, complete drainage, unchanged original maximum-error caps, no worse original squared errors and all four morphology ranges before any real-attempt proposal. The scoped 600-second test authority remains available; no additional approval is needed for that bounded test.

## Closed resources

Six owned jobs, including two retained failed owners, charged 31.238239300 test seconds under the standing 600-second-per-test ceiling; known advisory preparation charged 0.0000000 ordinary seconds. The reasoning reviewer used no tools; zero tool usage is recorded in ADVISORY_RECEIPT.json; no numerical work ran outside owners. Charged 64,270,478 retained bytes; 376,334,925 bytes remain. The finite non-test balance is 0.83 seconds and does not block authorized short tests. No new attempt, layout, storage credit, deletion or move. Attempts 20/20 and layouts 197/allowance 157 remain exhausted.

## Post-close review clarification

Review clarification: the segment and local corridor are conservative subsets of jointly feasible initialization/carving pairs. Their unchanged result does not rule out coordinated improvements outside the tested corridor, potentially even with the retained drainage trees. Joint path selection is the next proposed investigation, not a proved necessity. Original references, controls, limits, ranges, results and adoption holds are unchanged.

This append supersedes any implication above that joint topology changes were proved necessary. The closed experiment and its original inventory remain unchanged historical evidence. This documentation-only follow-up has no numerical job or new test claim.
