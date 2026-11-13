# Local tests and version-control attestations

Author ruling, 13 November 2026:

> we have no more github action minutes, remove tests from there and run locally, we will use that as pure version control with attestation files that local tests passed

This supersedes the hosted Windows/Linux Actions requirement for pushes, pull requests and merges. The single hosted test workflow is disabled and `.github/workflows/production-tests.yml` is removed. Git history retains the previous workflow and refused CI results. No account payment, spending limit or billing setting is changed.

The existing local v5 test runner, isolated environment, required Clarabel import, owned worker and full-suite gate remain. Commit local reports and [attestations](attestations/README.md) that bind the actual tested revision, source identities, report hashes, environment and outcome. Check applicability at the final publication commit. A local software pass does not admit terrain sources or certify generated terrain.

The latest applicable full local run is cn13: **395 tests passed, zero skips**, Python 3.13.9 on Windows. It ran before this policy change; tracked production code, tests, profiles and dependency inputs match the tested base. The [attestation](attestations/20261113_cn13_local.json) verifies that relationship and preserves the original report, log and owner identities. It separately inventories retained untracked files: their modification times predate the run, but their hashes were captured retrospectively. This is evidence of a local working-checkout pass, not a clean-checkout reproduction. Workflow removal, documentation and the attestation itself receive direct diff/content/hash checks. No new full-suite run or Linux run is claimed for these metadata-only changes.

PR #66 can now integrate under the author's local-attestation gate rather than waiting for hosted billing/minutes. This author decision supersedes the operational CI hold while preserving the scientific holds. Historical failed checks are not relabelled as passed.

The reply changes the testing/publication policy. It does **not** approve or credit the separate 400-second Guadix/Canterbury source-qualification proposal. The existing 196.45-second local balance, 300-second full-test reservation, CPU/RAM/disk protections, exhausted layout/terrain-attempt allowances and source-use manifest remain unchanged. No new numerical work, terrain generation or source admission occurs in this policy update.

REUSE CHECK: inspected the existing v5 report schema, test-source hashes, owned worker and repository content guard. They already provide local execution/results. The new files index and verify those receipts; no replacement runner, test framework or automatic hosted job is added.
