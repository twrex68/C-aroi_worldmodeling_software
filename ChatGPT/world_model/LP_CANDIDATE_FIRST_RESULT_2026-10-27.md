# LP candidate-first milestone — running result record, 27 October 2026 MDT

Session began before 14:51 MDT; exact start was not captured. This is the single running record for the milestone. Append at each go or stop point; retain failed attempts and their provenance.

## 27 October — preflight stop

- R148-1 and R148-2 were recorded verbatim in the root decision queue and ruling file.
- The consolidated G4 preflight was written. **The author go is pending.** Runner v33, contract v6, five-step probe, full run, readback and plates have not begun.
- Local Git commit is blocked: `git add` could not create `.git/index.lock` (`Permission denied`) even after this turn received write grants for the repository and `.git`. A separate write probe inside `.git` was rejected by automatic approval review because `sandbox_approval` is disabled for this session. The rulings and milestone documents remain uncommitted. No Git ACL or metadata workaround was attempted. This is a continuity stop before implementation; resume only when Git metadata writes work and the pending records can be committed.
- No whole-sheet artifact or G2 terrain stop occurred in this session. The milestone's product-visible progress condition is therefore not met.

## 27 October — Git metadata access restored

The author asked to fix the Git connection. A targeted permission request for the existing repository's `.git` metadata paths (`index`, `index.lock`, `objects`, `refs`, `logs`) was granted; `git add` then succeeded. The staged diff contained only the queue update, R148 and the three milestone records. The earlier denial remains recorded as a failed attempt. Commit these records before runner work. The single author go on the preflight is still pending; no terrain process has started.

## 27 October — commit and hook repair complete

The staged repository guard passed and commit `2e18e1f86` recorded the five intended files. The first commit attempt had stopped at the existing pre-commit hook because this sandbox could not execute the repository-local `cearoi.python` path. The same hook passed with Codex's bundled Python, and the repository-local setting was updated to its working Git Bash path. Direct hook execution then passed without a command override. The Git connection is operational in this checkout. The single author go remains pending; no terrain process has started.

## 27 October — author go; v33 binding built; runtime launch gate stopped

The author answered the consolidated preflight **“go”**. The parent-pinned `make_medium_chain_v33.py` generated exactly one new runner version `c1_s12_medium_chain_v33.py` and contract `s13_stage_d_input_contract_v6.json`. Static diff confirms v33 changes only the review driver binding from v60 to v61 and contract v5 to v6; v6 changes only its schema label and audited selector key/hash. The v61 driver SHA-256 matches `a87fe92a…1c9fa13`; a separate JSON/AST/hash check passed. No terrain file or equation changed.

**G5 launch gate is red.** This projectless Codex task's sandbox denied execution of the project-documented `C:\Users\Zakalwe\AppData\Local\Programs\Python\Python313\python.exe` even after a read grant to its directory. Codex's bundled Python 3.12 runs the patcher and Git guard but lacks SciPy and Numba; the installed v32 runner fails at import before `--help`. Thus the required ordinary/source-only/v32 dry-plan equality and the v6 runtime accept/reject checks could not run. **No five-step probe or full-duration LP process launched.** Do not treat static checks as qualification. At the next attempt, verify the direct Python/NumPy/SciPy/Numba environment, then run the v33 dry plans and v6 accept/reject tests before the exact probe. The second consecutive session without a whole-sheet artifact or G2 terrain stop meets Operating Law §7's stop-and-ask trigger.

The stop-point commit was attempted after the v33 files and this record were written. `git add` again failed to create `.git/index.lock` with `Permission denied`, even after a new exact-path Git metadata write grant. `index.lock` does not exist. The v33 patcher, runner, contract and updated records are therefore **uncommitted**. The two earlier commits remain intact. Do not infer a Git commit or a qualified runner from file existence.

## 27 October — repository-attached continuation; v33 binding go

This continuation began by 16:04 MDT. The author supplied the transfer handoff and pasted candidate-first directive, following the prior session's §7 stop-and-ask. The transfer inventory and source hashes are recorded in the existing handoff. The prior repository's five pending files were reviewed and committed as `27ccab476`; the repository guard passed and unrelated `RUN_LEDGER.jsonl` and untracked evidence were untouched. The v33 patcher reran idempotently against the pinned v32 and contract v5 parents, producing the expected v33/v6 hashes. No terrain file or equation changed.

G5: direct project Python 3.13.9 imported NumPy 2.5.3, SciPy 1.18.1 and Numba 0.67.0. Ordinary v32/v33 dry plans matched exactly (four lines each); source-only plans matched exactly (two lines each); review plans matched after only the intended v60→v61 driver-name substitution (two lines each). Contract v6 selected driver hash `a87fe92a64aed3252aa8fa616d25a65a7d9b4755816f25de5af539c9f1c9fa13`, with v59/v60 absent from its audited selectors. The contract requires local-ceiling, family-rough and lone-roughness-budget flags, and forbids the v59 exception flag. Read-only host check: 33,429,954,560 B free physical RAM of 68,423,794,688 B total, 708,388,634,624 B free on C:, and zero other Python processes. The 32 GiB owned memory limit, 24 GiB active output limit, 64 GiB free floor, four workers and 30-minute probe stop remain unchanged. This releases only the exact-command five-step probe on fresh paths; its independent checker and gates must pass before the detached full run.

## 27 October — five-step whole-LP probe passed; full-run go

The fresh v61 probe ran under `world_model.owned_process_v3` with four workers, a 1,800 s wall stop, 34,359,738,368 B owned-memory limit, 25,769,803,776 B active-output limit and 68,719,476,736 B free-disk floor. Its command was derived from the recorded v61 full-plan scientific command, removing `--tile-plan`/`--plan-only` and adding only `--prefix-steps 5`; output, work, tag and authority were fresh. The owner recorded `WORKER_EXITED`, exit 0, 1,205.128 s wall, 27,578,900,480 B peak job memory and 969,919,276 B active output. This is a diagnostic prefix, not completed terrain.

The adapted 98-line v59 independent checker (`_scratch/stage_d_prefix_readback_20261027.py`, SHA-256 `8d936de19133b0aa229706aac98ba91c95c74757bf28697f9e0a0965adbca9ca`) read every tile checkpoint, every final array and their provenance. It checked the saved v61 plan SHA-256 `3e67fef6c7599d7f327833e13f2d8fb9307685aaee3d2793013380ffe9888a80`, C34 NPZ SHA-256 `2f2a5c194f56d9bbb623d5d7ae5618571169d3122373140349560725d2c94c98`, 153 exact tile bboxes/owned counts and 11,005,281 domain cells. Receipt `lp_candidatefirst_prefix5_v61_readback.json` (SHA-256 `fe8c65a566d7ce3665c3b00909c62ae27d6c42061c3cdb7a15bb0b5bef3717b4`) passed. The first direct-script invocation found no parent-module import; rerunning the unchanged checker as a module from the scripts directory resolved that scratch invocation issue without touching terrain or the checker logic.

The saved report has zero local-ceiling excess and green source-minimum, protected-cell, held-cell, ceiling, pass-route and outlet gates. `one_summit_per_lone` is red in the known height-off-local-target family; R148-2 directs it onto plates and permits continuation. No nonfinite or new refusal appeared. Post-probe host check: 36,258,279,424 B free physical RAM, 706,363,957,248 B free disk and zero competing Python processes. The five-step gate therefore releases the single fresh, detached full-duration Stage D attempt under the already approved 18 h stop, four workers and unchanged other resource limits. G6 readback and review plates remain required before any terrain claim.

**§7 wall-clock spent:** initial session began before 14:51 MDT; current continuation began after the author's go, exact start not captured; code binding and static checks only.
**§7 compute and disk consumed:** no terrain compute; three small text files and read-only metadata/hash checks.
**§7 files added:** R148 ruling, consolidated preflight, this running result, handoff, v33 patcher, v33 runner and v6 contract; root queue updated.
**§7 product value:** v61 is statically bound on the existing line but uncommitted; no whole-sheet artifact or G2 terrain stop occurred, and runtime qualification remains blocked.
