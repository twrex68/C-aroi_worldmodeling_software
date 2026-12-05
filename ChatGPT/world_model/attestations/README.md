# Local-test attestations

The author requires local testing with committed evidence, using GitHub for version control. The existing v5 runner and owned-process reports remain the test system; this directory adds an index of auditable attestations, not another runner.

For each software change:

1. Finish implementation and capture the complete relevant source/input file set and SHA-256 hashes before the run. Follow the live author testing order: when tests precede the source commit, record a null tested revision, the base revision and exact pre-run identities, then recheck them after commit. If source is already committed, record that tested revision. Keep all relevant inputs unchanged during the run.
2. Run the complete v5 suite in the existing owned worker under the approved limits. Preserve the original JSON report, log and closed owner result, including failures. A focused suite alone does not replace the complete-suite gate.
3. Write a new, immutable JSON attestation here. Include the tested revision, source-scope pathspecs or file hashes, runner identity, report/log/owner paths and SHA-256 hashes, actual environment, suite, test count, failures, errors, skips, dependency preflight and limits. State `production_acceptance: false`.
4. Verify the attestation against the files before push/merge. Test-source hashes must match every discovered test. Relevant production/tests/profiles/dependency inputs must still match the tested revision or recorded file identities. Include new untracked inputs before testing. Record all actual skips and their disposition; never treat a missing solver as a pass.
5. Commit the attestation and reports. Additional documentation, evidence or workflow-only edits may reuse that pass only with an explicit unchanged-input check and a list of what was not rerun. A code, test, dependency, fixture or relevant configuration change invalidates that carry-forward and requires a fresh local run.

The JSON attestation binds the tested source revision or exact pre-run file identities rather than its own future commit ID, avoiding a self-reference. Verify the source relationship again at the final commit. Keep prior attestations; do not rewrite historical reports as if they tested later code. Record the actual tested platform, not a former hosted platform matrix. Local resource accounting and scientific/author gates are unchanged.

The 4 December LP-T001B suite passed all 816 tests with zero skips. The attestation binds 11,759 working-tree source and evidence identities. The native repair reproduced the frozen east_small height and both float64 limits. [Local attestation](20261204_lp_t001b_local.json) · [Independent readback](../evidence/t001b04/verify_r1/out/READBACK.json)

The [4 December harness attestation](20261204_harness_local.json) records 802 tests with zero failures, errors or skips. The checkout at `4cec1970d` included 9 additional local inputs identified by SHA-256. [Full suite report](../evidence/ha04/tests_r3/out/TESTS.json)

Earlier evidence includes the [25 November S0 attestation](20261125_s0_local.json). All 542 tests passed with zero skips on committed revision `2821e4a69`. All 11,101 pre-run input identities matched after the run. [Owner and verification record](../evidence/ap25/REPORT.md)

Earlier evidence: [16 November ri16 fresh local pass](20261116_ri16_local.json), 472 tests with zero skips at a committed revision, all 10967 source identities and the file set verified before and after. Network-first plains forms in producers v149 to v151 and real-unit schema v3; every earlier route is unchanged. Real attempt 22 drains the inland frame with exact controls and is held on relief. No accepted terrain.

Earlier evidence: [15 November nf15 fresh local pass](20261115_nf15_local.json), 454 tests with zero skips at a committed revision, all 10961 source identities and the file set verified before and after. Network-first plains construction is an opt-in component route (producer v148); every earlier route is unchanged. On the frozen fixture it reproduces independently verified heights on four seeds. No real-frame terrain.

Earlier evidence: [14 November hf14 carried local pass](20261114_hf14_local.json), 443 tests with zero skips under all 10956 unchanged software identities and complete file set. Documentation links, historical preservation and er14 facts verify after one retained checker correction. No fresh full suite, numerical experiment or production change.

Prior complete evidence: [14 November sv14 pass](20261114_sv14_local.json), 413 tests with zero skips on the preceding source; it does not cover the fm14 adapter/test edits.

Retained prior failure: [14 November si14 incomplete record](20261114_si14_incomplete.json), preserving the earlier full/focused timeouts without a passing claim.

Latest completed pass, earlier source: [14 November ca14 evidence-only attestation](20261114_ca14_local.json), carrying forward 410 tests with zero skips after all 10,942 input identities and the file set match. The author accepts the exact saved component improvement; separate header and analytical kernel scale checks pass. No production edit or fresh full suite.

Earlier evidence: [14 November rr14 evidence-only attestation](20261114_rr14_local.json), carrying forward 410 tests with zero skips after all 10,942 input identities and the file set match. One saved comparison verifies complete drainage and substantially reduced horizontal terraces; no fresh suite or production-code change.

Earlier evidence: [14 November rp14 local pass](20261114_rp14_local.json), 410 tests, zero skips, bound to 10,942 unchanged inputs. Requested-terrain path selection and historical defaults pass; saved morphology review and full LP remain held.

Earlier evidence: [14 November br14 evidence-only attestation](20261114_br14_local.json), carrying forward 405 tests with zero skips after all 10,939 inputs and the file set match. One saved component drains and preserves controls but is held for visible horizontal terracing. No fresh suite or production-code change.

Earlier evidence: [13 November fi13 local pass](20261113_fi13_local.json), 405 tests, zero skips, bound to 10,939 unchanged inputs. Bounded-witness component integration and historical default custody pass; real terrain and morphology remain held.

Earlier evidence: [13 November fp13 evidence-only attestation](20261113_fp13_local.json), carrying forward the 399-test zero-skip Windows pass after checking all 10,936 unchanged inputs and the exact file set. Independent analytic/full-control proofs and six-window checks are separate evidence. No fresh full-suite run, production change or real terrain generation.

Earlier evidence: [13 November fr13 local pass](20261113_fr13_local.json), a fresh final Windows run of 399 tests, zero skips, bound to 10,936 unchanged inputs. Finite-cut and fixed-outflow regressions pass; the full-size construction hold is exercised before output creation. Saved-array and dated-imagery checks are separate evidence. No terrain or source admission.

Earlier evidence: [13 November fd13 evidence-only attestation](20261113_fd13_local.json), carrying forward the 395-test, zero-skip di13 Windows run after rechecking all 10,934 input identities. No fresh contract-suite run. Independent full-grid union-find verifies the saved drainage diagnosis, and separate dated-image/mask checks verify the fan-sector assessment. No production-code change, terrain attempt or source admission.

Earlier evidence: [13 November di13 local pass](20261113_di13_local.json), a fresh complete Windows run of 395 tests, zero skips. All 10,934 pre-run inputs remain identical after subsequent evidence-only work. Later image registration, partial masks and the saved review are separately verified; the contract suite does not test those evidence workers. No source admission or generated-terrain acceptance is claimed.

Earlier evidence: [13 November dq13 local pass](20261113_dq13_local.json), a fresh complete Windows run of 395 tests, zero skips. All 10,934 source-scope inputs match pre/post hashes. Separate native-grid, vector-population and independent scanline checks verify Death Valley terrain and partial quality masks. Imagery remains unavailable; no source admission or production acceptance is claimed.

Earlier evidence: [13 November dv13 local pass](20261113_dv13_local.json), a fresh complete Windows run of 395 tests, zero skips. All 10,934 source-scope inputs match pre/post hashes. Separate independent geometry and full-grid checks verify all 41 Death Valley provenance features and one million nominal study-cell assignments; no elevation pixels, source admission or production acceptance are claimed.

Earlier evidence: [13 November gq13 local pass](20261113_gq13_local.json), a fresh complete Windows run of 395 tests, zero skips. All 10,934 source-scope inputs match pre/post hashes. Separate full-cell and independent geometry checks verify the Guadix works holds and limited Canterbury core proposal; no source or production admission is claimed.

Earlier evidence: [13 November gs13 local pass](20261113_gs13_local.json), a fresh complete Windows run of 395 tests, zero skips. All 10,934 source-scope inputs match pre/post hashes. Independent native-footprint and complete-pixel checks separately verify the new source-screening evidence. No new source or production admission is claimed.

Earlier evidence: [13 November gc13 local pass](20261113_gc13_local.json), a fresh complete run of 395 tests with zero skips on Windows/Python 3.13.9. All 10,934 files in the declared source scope, including retained untracked files, were hashed before the run and verified unchanged afterward. The source-analysis workers also have separate complete-population, saved-mask and image readbacks. This remains a local working-checkout result, not a new Linux or hermetic clean-checkout claim.

Earlier evidence: [13 November cn13 local pass](20261113_cn13_local.json), 395 tests, zero skips on Windows/Python 3.13.9. Tracked production inputs match the tested base and the publication branch, and every discovered test matches its run-time hash. The local checkout also contains 2,376 retained untracked files in the broad source scope. Their hashes were inventoried retrospectively and their modification times predate that run; those timestamps are not cryptographic proof of their test-time contents. The hosted workflow removal and policy documentation were inspected separately; that test suite was not rerun for the metadata-only policy change.
