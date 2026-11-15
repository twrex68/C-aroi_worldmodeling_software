# Original-error drainage path selection, 14 November 2026

Serves S1 and reusable district terrain generation. Author: "Proceed with testing drainage path selection that respects both stages' original error requirements. Preserve controls, physical limits and morphology ranges, using the 600-second test allowance."

## Result

**Both predeclared path proposals are refused before fitting new heights.** The selector now checks separate original initialization and final-error obligations before spending on a terrain fit. This is an evidence-only prototype, not a production change or accepted terrain repair. No numerical limits, controls, references, seed, incision or morphology range were changed.

The prior cg14 pair has initial SSE 21,972,210.57212999 m2 and final SSE 3,589,530.4949564757 m2. Its maximum errors remain 66.17204284667969 m and 16.56005859375 m. The 177,317-cell fixture, 34,273 fixed cells and original metric geometry are unchanged.

## Proposals and observations

1. **Pointwise nonregression corridor.** Intersect the original joint box with each stage's old per-cell absolute-error interval, shifted by the exact retained generated incision where needed. The retained pair lies inside every interval. This sufficient condition guarantees both original squared errors and maximum errors cannot worsen, but is stricter than the actual aggregate-error requirement. Only 70,586 cells reach ports; 106,731 have no common-forest path inside this conservative corridor. No heights are selected. This does not rule out error redistribution, separate stage forests or other joint constructions.
2. **Prior-pair guidance inside a feasible ceiling.** Guide the joint flood using old final heights clipped between the original lower bound and the verified feasible upper witness from jt14. Fixed incision makes those heights a guide to the retained pair. The new tree changes 41,339 receivers relative to jt14 and reaches every cell. Close it against the original box, not the guidance. Its independent initial-SSE lower bound is 20,374,738.40704755 m2, below the original budget. Its final-SSE lower bound is **3,593,524.126826877 m2**, exceeding the original by **3,993.631870401092 m2**. Reject this tree before fitting. Changing objective weights cannot make this tree satisfy the final gate.

For any complete proposed tree, the lower bounds are continuous pointwise relaxations of its necessary closed intervals. They do not require initial float32 representability and therefore cannot overstate the attainable minimum by excluding such fields. If both bounds pass, that is only permission to try the one original combined-objective fit. Each original SSE and maximum error, exact representability, original physical laws and morphology remain separate gates afterward. Combined improvement never substitutes for either stage's own error requirement. A failed fitted candidate alone would not establish that its entire tree is infeasible.

## Does this exclude every shared tree?

No. Independently rechecking the least feasible height over all allowed shared paths gives these broader necessary lower bounds:

| Error | All-path lower bound | Original SSE limit |
|---|---:|---:|
| Initialization | 20,157,514.507002763 | 21,972,210.57212999 |
| Final | 3,571,137.969143552 | 3,589,530.4949564757 |

Both lie below their limits. The final bound leaves 18,392.52581292391 m2 of theoretical headroom; it does not prove a jointly feasible pair exists. The new selected tree adds 22,386.157683325 m2 to that relaxed final bound and consumes more than the headroom. Also, 49,460 retained final heights lie below the common-path necessary floor. The old separate-stage pair is therefore not a valid common-tree witness even though it is preserved inside the pointwise box.

These statements concern fixed retained incision, the original common-edge laws, original height boxes and represented final heights. They do not exclude coupled separate forests or variable-incision constructions. No new terrain field was fitted on the large fixture, so no new morphology or straight-run improvement is claimed. The old morphology failure remains unchanged.

## Reuse and verification

REUSE CHECK: searched drainage_contracts.py for ceiling guidance, witness interval closure and tree fitting; reviewed jt14 joint.py, probe.py and verify.py. Reused the exact joint flood, metric heap, original interval closure and bounded forest selector. error_paths.py adds proposal envelopes and independent per-stage gates in experimental evidence only. Existing producer, production manifest and test-suite source files are unchanged.

- 24 retained tiny cases, rotated/reflected across zero, constant editable and variable incision and variable metric lengths, exhaust all 3,000 represented fields using the two original stage laws. Both proposals are checked in each case, including exact flood minima, lower-bound soundness, original error gates and independent tree membership. All 48 tiny proposal results are admissible; the large fixture supplies the two actual refusal cases.
- All 24 feasible zero-error nulls return the exact original pair.
- Complete saved-array readback verifies both large refusals, all eight neighbor options, receiver adjacency, every stored joint drop, positive paths to ports, exact fixed bounds and necessary Bellman minima. A separate adjacency traversal reconstructs the entire selected tree closure. Spherical physical geometry agrees with its registered representation.
- Original reference identities, incision and budgets are checked. Independently accumulated SSE uses math.fsum and confirms the rejection margin without a tolerance change.
- The all-path lower-bound check is separate from the selected-tree check and explicitly does not reject every common-tree alternative.
- The 443-test, zero-skip cg14 full-suite pass carries under all 10,956 exact source identities and the complete file set. No fresh full suite or hosted Actions run is claimed. All 480 compressed tiny arrays are read back. Four owned jobs complete without failure or retry.

The implementation retains a 262,144-cell component limit and the existing 4 GiB/4 CPU supervisor. Conservative named-array allowance is 512 bytes per cell, about 91 MB here; the measured peak owned memory is recorded in each receipt. Production integration and its required full suite are deferred until a method passes the original fixture gates.

## Next discriminating test

Stop numerical variants after these two refusals. Trace both lower- and upper-bound propagation and their source chains that contribute the selected tree's excess final error above the all-path bound. Test whether bounded path exchanges can remove that specific excess, with fresh interval closure and both stage error gates, complete drainage, fixed controls, physical limits and morphology ranges. This is a hypothesis, not an approved or proved terrain recipe. Coupled separate forests remain an alternative if the shared-tree restriction proves unproductive. Do not tune weights on the excluded tree or loosen the original error cap.

No additional small time approval is needed for an intended-short test under the standing 600-second ceiling. Terrain attempts, review layouts and full LP remain held. No new source work is needed for this diagnosed software issue.

Evidence: `ChatGPT/world_model/evidence/er14/`, particularly `focused_r1/out/TESTS.json`, `probe_r1/out/REPORT.json`, `PROPOSALS.npz`, `verify_r1/out/VERIFY.json` and `checks_r1/out/IDENTITY.json`. Implemented: experimental routing refusal gates. Tested: exact tiny cases and complete saved analytical fixture. Scientifically validated or author-accepted terrain: none.

## Closed resources

Four successful owned jobs charged 16.684869300 test seconds under the standing 600-second-per-test ceiling; known advisory preparation charged 0.0000000 ordinary seconds. The reasoning reviewer used no tools; zero tool usage is recorded in ADVISORY_RECEIPT.json; no numerical work ran outside owners. Charged 8,305,761 retained bytes; 350,414,367 bytes remain. The finite non-test balance is 0.83 seconds and does not block authorized short tests. No new attempt, layout, storage credit, deletion or move. Attempts 20/20 and layouts 197/allowance 157 remain exhausted.
