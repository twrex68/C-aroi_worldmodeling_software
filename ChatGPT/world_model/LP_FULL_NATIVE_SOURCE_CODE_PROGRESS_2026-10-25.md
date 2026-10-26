# LP full-native source cycle — code qualification progress, 25 October 2026 MDT

**Authority.** The author confirmed “Yes, points exhausted; proceed” for the source-only [critical-path preflight](LP_FULL_NATIVE_SOURCE_CRITICAL_PATH_PREFLIGHT_2026-10-25.md), including its one-CPU, 8 GiB memory, 48 GiB active-output, 64 GiB free-disk and 20-minute per-attempt limits. This is a code-and-source cycle only. No full source importer, Stage D erosion, terrain sheet or GIS producer has run yet. The accepted Carry is unchanged.

## Same-line work and reuse

**REUSE CHECK.** `owned_process_v1.py` and `windows_job.assert_previous_job_stopped` already own the Windows job/lock safety mechanism. `c1_s12_medium_chain_v28.py` already owns the C34 native selection, v9 retained-source retry, tracked-run v3, owner report identity and scientific hold. `_scratch/native_import_restart_readback_20261025_v2.py` already owns independent tile/field/delayed checks at bounded scope. The next versions extend those assets; no second importer, terrain model, owner framework or producer tree was made.

| New same-line asset | SHA-256 | Purpose |
|---|---|---|
| `ChatGPT/world_model/owned_process_v2.py` | `84079dcf35267c8c3528f366016207c5e14532717889583a9ed99856545e6bd8` | Explicitly reconcile a missing owner result only while its exclusive lock can be acquired and its saved Windows job is stopped; writes `HOST_INTERRUPTED`, never scientific completion. Parent v1 pinned by `make_owned_process_v2.py`. |
| `v3_new_world/modeling/scripts/c1_s12_medium_chain_v29.py` | `21bb07b3b64e7e4896bdaed2454b42cda8891bd9b0d5289029d79807db303b66` | Opt-in release of only verified native Stage C with `--stop-after C`; freeze source/runtime/code/limits in a durable launch contract; reconcile one interrupted owner and allow one retained-source rebuild. Other branches remain globally held. Parent v28 pinned by `_s12_patchers/make_medium_chain_v29.py`. |
| `v3_new_world/modeling/scripts/_scratch/native_import_restart_readback_20261025_v3.py` | `4234e7cdb03ec4f9ea2c4d835b5c838a000942b09bf245c1de47709ada37e04f` | Opt-in complete-field branch: independently hash all source payloads and non-overlapping coverage, decode all 50 NPZ members, compare physical-class source-tile samples, owner/provenance, counts and delayed readback. The v2 bounded `main` AST is unchanged. Parent v2 pinned by `_s12_patchers/make_native_import_readback_v3.py`. |

## Checks completed and remaining launch gates

- Both generated modules parse as Python. v28/v29 ordinary and native dry plans are byte-equal. Without the source-only flag, v29 stopped before Stage C hashing/launch; the flag without its verified source and `--stop-after C` was refused.
- A tiny fixture refused a changed prior command before reconciling; it then recorded a stopped abandoned owner and chose the second report stem. Another fixture proved a live exclusive lock is refused, then a stopped job can be recorded. A third fixture carried those stopped-owner bytes through v9's fsynced retained-source archive. These temporary fixtures were removed after verifying their resolved paths were inside the project.
- The accepted source profile, Stage C v34 and importer v9 hashes still match their recorded identities. The direct interpreter is Python 3.13.9 with NumPy 2.5.3, SciPy 1.18.1 and Numba 0.67.0. The current host reports about 48.0 GB available physical memory and ~741 GB free on C:. The task scheduler service is running. These must be rechecked immediately before launch and after any host event.
- The checker v3's bounded branch is AST-identical to v2. Its full branch refuses absent paths. The native source controls contain independent tile samples for water, island, bank and valley classes, and the checker names are present with native tile shapes. A complete-source readback is necessarily still untested because the full source does not yet exist; a red first readback must preserve the output and stop.
- **Still required before launch:** the author's pending §2.5 path-name and file-budget corrections; configure and verify a single same-command logon restart task; freeze the exact command and resource limits; check file freshness, host state, and source identities. The field remains pending independent acceptance after producer success. The held R04 morphology gate remains separate.

## Two prelaunch corrections approved by the author (§2.5)

1. The runner always appends the slug to `uplift_field_<tag>_<slug>`. The corrected fresh generation is `uplift_field_20261025_full_native_c34_lp` with its matching work path. No source run had started; zero approved data was invalidated.
2. The preflight's 40 created-path estimate omitted accumulated code/fixture events before the source run. The corrected ceiling is 70 path events including one retained restart and the two full-field receipts. Memory, output and wall limits are unchanged. Zero source or terrain data was invalidated.

The author replied **“Approved proceed”** to both corrections. The generation-specific restart task and C34 may now pass their remaining launch gates. No blanket Stage D enablement follows a source result.

**§7 wall-clock spent:** this source-only code and read-only qualification during the current session; exact start timestamp was not captured.

**§7 compute and disk consumed:** Python parse/dry checks, three tiny temporary fixtures and source-control reads; no full Stage C or terrain compute and no large output.

**§7 files added:** three generated next-version code files, three patchers, this progress record and the preflight; about 30 code/temporary fixture path events so far. The runner ledger has an unrelated pre-existing modification and was not staged or edited by this work.

**§7 product value:** the exact source-only route now has a tested stopped-owner/retained-source recovery handoff and a prepared full-field verifier, bringing the next operation directly to the definitive LP source artifact.
