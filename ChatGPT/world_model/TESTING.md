# Reusable tests and GitHub checks

The suite exercises existing production contracts and installed numerical kernels using small deterministic fixtures. It runs on every GitHub **push**, **pull request**, and manual workflow dispatch on Windows and Linux with Python 3.13. Reports retain failures, errors, skips, test hashes and elapsed time for 14 days. CI is code verification, not approval of terrain, reference banks or a production launch.

The 12 November author correction separates Earth-terrain fitting/reproduction tests from generator banks. Each district/subdistrict bank needs 7-15 distinct regional examples, each 1,000-5,000 km2, at least 10,000 km2 total, and three continents where possible. Readiness tests cover sample and total-area boundaries, distinct physical/region identities, qualification/context evidence, missing metadata, evidence-bound continental exceptions and unchanged scientific holds. A documented exception still requires scientific review. Manifest v4 binds the confirmed study windows and exposes a separate numerical size screen. It reports seven size-screened examples, 11,096.332500 km2 and three continents, while qualification remains open and `district_reference_bank_requirements_unmet` remains a blocker. Tests prevent review confirmation, duplicate downloads or malformed area/resolution identities from becoming qualified support. The v4 regression also preserves v3 runner/stage pins and open gates. The 7,774 km2 fitting-test estimate and single-use sampler capacity impose no generator-area limit. Actual district carvers must demonstrate new landforms and novelty; a successful Earth-patch fit is insufficient.

The 11 November policy accepts 50 m global land and preserves declared finer plans. It is stored in `profiles/worlds/cearoi/policy_v1.json`; the preserved v3 manifest, its v4 reference-inventory successor and demonstrated slice still retain 25 m. Regression tests cover 50 m acceptance, a finer plan losing resolution, invalid source support, and explicit reporting of the required initial-terrain -> hydrology/climate -> refinement cycle. The report keeps full-cycle integration unverified. The opt-in v63 feedback slice now exercises climate-to-runoff reproduction, runoff-aware erosion, protected features, raw rerouting, downstream invalidation, exact null behavior, interrupted publication/recovery and exclusive writers on manufactured 50 m terrain. This proves an executable step, not calibrated real-unit climate regeneration.

## Run from the repository root

PowerShell, with the approved project environment already installed:

```powershell
$modelPython = (Resolve-Path 'ChatGPT/world_model/.venv/Scripts/python.exe').Path
$env:PYTHONPATH = (Join-Path $PWD 'ChatGPT') + ';' + (Join-Path $PWD 'v3_new_world/modeling/scripts')
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:OPENBLAS_NUM_THREADS = $env:OMP_NUM_THREADS = $env:MKL_NUM_THREADS = $env:NUMBA_NUM_THREADS = '1'
& $modelPython -B -m world_model.production_readiness ChatGPT/world_model/profiles/lp_production_manifest_v4.json
& $modelPython -B ChatGPT/world_model/tools/run_contract_tests_v5.py --report test-results/local-001.json
```

Manifest v3 (10 November) carries the eight candidate areas awaiting qualification and confirm plates, with the reconciled producer pins, fit_floor stage, runner v62 binding, environment lock and coverage summary preserved from v2. Validation statically extracts the bound runner and requires every stage's candidate to be observed, with the production hold intact. The immutable v1/v2 planning records retain their historical six-area banks and are now rejected by the current 7-15 count rule; regression tests check that refusal. A reported binding match is static selection evidence, never integration, qualification or launch authority; the per-swap window proofs belong to the pending integration allowance.

On Linux/macOS, use `ChatGPT/world_model/.venv/bin/python` and a colon-separated `PYTHONPATH`. Choose a fresh report name for each attempt; failed records are not overwritten. Use `--suite contracts` or `--suite terrain` for focused diagnosis. Run the complete suite before integration/push.

For the 12 November retained-source review, the author approved a **300-second owned-process wall cap** for the complete local suite, replacing the proposed 140-second test allocation. Use the existing project environment under `owned_process_v3`, with a fresh output/report path, four CPUs, 4 GiB and the existing disk safeguard. Charge actual owner elapsed time against the current ledger; the larger cap is an allocation within the existing balance, not an extra 300 seconds or a waiver of failing tests. Exact authority: `evidence/LP_R04_20261025/retained_review_approval_20261112/APPROVAL.json`. This does not change CI job timeouts or scientific gates.

Version 5 imports Clarabel before discovery in every environment and for every suite. A missing module or broken binary import writes `passed: false`, records the dependency error and exits 1. The two solver test modules also require an actual import, so direct unittest discovery cannot silently skip them. Legitimate platform-specific skips remain visible in the report. Version 4 is retained as the historical entry point; new local and CI runs use v5.

The author approved moving the solver into a project-local environment on 10 November. `ChatGPT/world_model/.venv` is an isolated Python 3.13 environment with user-site and system-site packages excluded. Clarabel 0.11.1, cffi 2.1.1 and pycparser 3.12 came from the same retained, hash-verified wheels; numerical dependencies match `requirements-ci.txt`. All nine package imports resolve inside the project environment. This removes dependence on the repeatedly missing Windows Roaming user-site directory; its deletion cause remains unknown. The separate GIS pilot environment continues to serve rasterio/pyproj work.

For a fresh approved setup, use standard `python -m venv ChatGPT/world_model/.venv`, then its interpreter with `-m pip install -r ChatGPT/world_model/requirements-local.txt`. Existing environments should be reused. Local setup is distinct from the disposable CI environment; the requirements files do not qualify every historical producer or authorize terrain execution.

To read back retained project evidence locally, add `--verify-local-assets` to the manifest command. Large terrain/GIS arrays are not downloaded in CI. `--require-ready` must currently fail: the manifest deliberately records unresolved scientific production gates. A valid planning document must not masquerade as a production-ready terrain system.

## Coverage and limits

| Risk / technique | Reusable coverage |
|---|---|
| Unit and contract checks | Existing geometry, units, cell areas, graph routing, water balances, identity and typed stage/completion contracts |
| Boundary values / equivalence partitions | Valid and invalid sizes, types, masks, reference counts 0/6/7/15/16, retired file caps, time allocations, path traversal, finite observations and zero/negative weights |
| Independent numerical oracle | F126 small fit compared with a separately assembled dense least-squares problem; water storage compared with an independent scalar root and mass balance |
| Regression / metamorphic checks | F125→F126 null behavior remains exact; zero observation weight is exact; a constant datum shift preserves relief; accepted fixed values survive conflicting guidance |
| Static selection and repository records | Exact stage aliases and command-directory-relative paths; fixed commands, branch reassignments, alias snapshots, unknown/partial selections, unsafe paths and incidental lists. Runner v59 is parsed, never imported or run. Conditions and holds remain evidence, not execution/admission proof. Recursive profile coverage rejects nested unknown files; only the root index files are excluded |
| Component integration | Actual fitter→raw routing→durable checkpoint/reload on a manufactured 25 m slope; two overlapping slope tiles agree at their interface |
| Recovery / failure / resource checks | Existing checkpoint corruption/publication/recovery tests, owner stop and child-process lifecycle, memory/disk/CPU guards, symlink refusal and rejection of stale dependencies; file counts no longer stop work |
| Bounded raw GIS acquisition | Default archive bytes match v6; saved members reopen exactly; opt-in pauses respect request reserves and delayed wakeup; HTTP 429 records Retry-After and stops; verified recovery avoids refetching retained assets |
| Cross-platform compatibility | Same mathematical/contract suite on Linux and Windows; Windows Job Object tests execute on Windows and report platform skips elsewhere |
| Manifest integrity | Code/evidence hashes, typed identity records, explicit source-bank bindings, dependency order and the 11 November 50 m global land ceiling. Finer plans remain valid; stages cannot become coarser than their declared plan. Supplied effective source resolution must be finite, positive and at most 50 m. Missing historical source-resolution metadata does not qualify a source. Correctly hashed arbitrary JSON plus self-declared passes cannot establish scientific readiness; identity-only validation remains an explicit blocker |
| Audit regression invariants | A converged scalar fit must compromise nonintegrable context gradients; an unchanged held height and a downhill receiver can still lose to a competing route. Real fitter/router fixtures preserve these failure mechanisms without accepting terrain |
| Scientific system and acceptance tests | **Still require actual LP work units**, all positive drainage branches, complete receiving banks, authored geography, multi-scale district morphology, 7-15 distinct, globally varied qualified GIS/imagery references per district category, no recognizable copying, actual export readback and author visual review |

The shared-slope fixture proves a narrow interface invariant; it does not prove arbitrary regional stitching. The suite does not test full terrain runtime, all subclass calibration, physical realism, source licensing/quality or absence of recognizable repeated landforms. Those remain explicit production gates in the integration plan. There is no invented overall “realism percentage.” An assertion that simply repeats a producer's own reported success is not an independent oracle.

## Maintaining the checks

`test_observed_source_context.py` exercises v129's narrow observed-context correction through real 50 m cell integration. A complete observed core may have excluded surrounding cells, which remain unavailable. Poisoned excluded heights leave outputs bit-identical; missing core support, falsely observed exclusions and incomplete exact gradient stencils still fail. Fully observed cases match v128 exactly. The historical production chain remains pinned to v127. This does not implement whole-unit selection, multi-frame source identity or physical single use.

`test_district_bank_producer.py` exercises the next plains producer, v128, through actual 50 m placement with 25 m manufactured donors. It accepts every count from 7 through 15, refuses six, sixteen and duplicate identities, and compares shared-band outputs bit for bit with v127. An AST comparison restricts the version change to the nine count guards, their documentation/diagnostics and inherited style normalization. The pinned historical chain remains on v127 until the new whole-unit profile is deliberately bound; the successor's tests do not qualify or admit a donor.

The complete real unit's 50 m control proof is recorded in `UNIT1_50M_CONTROL_SUPPORT_2026-11-11.md`. Its separate saved-array verifier checks all 11,864,181 cells using direct bilinear arithmetic, conservative control footprints, complete native-basin coverage and source/anchor identity. It does not call the producer's support builder or interpolation routine. This verifies control preparation, not terrain generation, whole-basin fitting or scientific acceptance.

For a diagnosed production defect, add the smallest reproducible fixture to the existing suite, state the physical/contract invariant, demonstrate the failure when practical, repair the existing producer, and preserve a default-path comparison. Avoid tests that merely mirror implementation. When a pinned producer intentionally changes, review its scientific diff and update the manifest identity in the same commit; do not regenerate hashes blindly to silence CI.

Review `git diff --check`, staged diff and repository content guard before each staged commit. Commit code/tests together when they form one repair; keep scientific proposals and actual author approvals distinct. Use the canonical GitHub repository for future work. Do not merge failing checks or promote a candidate from green CI alone. No workflow can substitute for author field review.

## Requested reading and implementation references

The author's three testing references informed the test organization: [GeeksforGeeks—types of software testing](https://www.geeksforgeeks.org/software-testing/types-software-testing/) distinguishes functional/nonfunctional and test levels; [GeeksforGeeks—testing techniques](https://www.geeksforgeeks.org/software-testing/software-testing-techniques/) informs boundary/partition and black-/white-box coverage; [freeCodeCamp—types of software testing](https://www.freecodecamp.org/news/types-of-software-testing/) informs the balance of focused tests, integration and acceptance. Their categories are applied to concrete terrain risks above, not treated as a requirement to create every possible test label.

Workflow mechanics follow primary documentation: [GitHub—building and testing Python](https://docs.github.com/en/actions/tutorials/build-and-test-code/python) and [GitHub—workflow triggers](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow). The workflow grants read-only repository access, performs no terrain run or external GIS fetch, and exposes skipped tests in its reports.
