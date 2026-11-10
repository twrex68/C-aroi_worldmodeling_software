# Required solver and project environment repair, 10 November 2026

The author's major finding is reproduced and repaired: a missing Clarabel installation must fail the suite, and the solver now lives in `ChatGPT/world_model/.venv`, isolated from Windows user-site and system-site packages. The cause of the two earlier user-site disappearances is still unknown.

## Behavior and verification

Before the repair, running v4 with user-site disabled reported `passed: true`, 266 tests and six solver skips. No packages were deleted to reproduce this. The retained baseline is `test-results/solver-missing-baseline-20261110.json`.

The next entry point, `tools/run_contract_tests_v5.py`, performs a real Clarabel import before test discovery, locally and in CI. Missing modules and binary-load errors produce a failed JSON report and exit 1. A zero-test run cannot pass. Both solver test modules now import Clarabel unconditionally, so direct unittest discovery and the historical v4 entry also fail when it is absent. Legitimate platform skips remain explicit.

Four regression tests cover missing Clarabel in a subprocess with CI set, broken binary import, legitimate platform skips with the solver present, and direct imports of both solver test modules with Clarabel blocked. All four pass. The real user-site-disabled negative run exits 1 with zero tests and `passed: false` (`solver-missing-fixed-20261110.json`).

The first full run in the isolated environment exposed fifteen errors in the Windows supervisor fixture, which assumed the runtime DLL lived beside the executable. A standard venv places its launcher under Scripts but keeps the DLL in the base installation. The fixture now binds and hashes both locations separately. No production provenance or pinned producer was changed. That failed run is retained as `elvis-solver-local-20261110-r1.json`.

The corrected full run passes all **270 tests, zero skips**, in 48.805851 seconds. It ran with `PYTHONNOUSERSITE=1` and `PYTHONUSERBASE` pointing to an absent directory. Both production manifests validate; production readiness remains false. Final local report: `test-results/elvis-solver-local-20261110-r2.json`. The regression suite, full-suite report and installation probe are summarized with hashes in `evidence/LP_R04_20261025/solver_environment_20261110/VERIFICATION.json`.

## Installation and reuse

Standard Python 3.13 venv and pip were reused. Clarabel 0.11.1, cffi 2.1.1 and pycparser 3.12 came from the three existing approved wheels after SHA-256 verification. The other six packages match the existing CI pins and were downloaded as binary wheels from official PyPI. Wheel hashes, install logs and pip's report remain under `.venv_install_20261110/`; `pip check` passed. All nine numerical/dependency imports resolve inside the project environment, including with Python isolated mode enabled. The normal base Python installation still supplies the standard library and interpreter DLL, as expected for a venv.

The repository's `cearoi.python` hook setting now points to this environment. README and TESTING document its executable and `requirements-local.txt`; CI uses the required-import test entry. Existing user/global packages and the separate GIS pilot environment were preserved.

One owned installation consumed 20.775556 seconds, with 126,652,416 bytes peak job memory. Source-round and environment payload accounting is consolidated in the current handoff and the session retention inventory. Pip's deleted transient files were not individually measured; retained-file inventory and sampled process I/O are distinguished. Green tests do not approve terrain or release the held exclusion-mask round.
