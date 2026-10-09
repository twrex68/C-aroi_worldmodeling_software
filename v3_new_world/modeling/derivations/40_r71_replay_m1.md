# Derivation 40: M1, the R71 replay (2026-09-23)

**Authority:** the author, *"m1"* (R72-4). This is consolidation step M1 of
`ChatGPT/project_catalog_20260923/MODEL_CONSOLIDATION_PROPOSAL.md`.

**Gate:** re-run the adopted R71 chain from pinned inputs into fresh generations, with no
numerical change. The result must either reproduce the adopted artifacts or document exactly what
prevents exact replay.

## Result: EXACT REPLAY, all stages byte-identical

| stage | producer | replay generation | adopted generation | arrays identical | file bytes | runtime |
|---|---|---|---|---:|---|---:|
| winds | `c1_l5_winds_v7.py` | `l5_winds_20260922_v7_rp1` | `l5_winds_20260922_v6` | 15/15 | identical | 8.7 s |
| ocean | `c1_l4_ocean_repointed_v7.py` | `l4_ocean_20260922_v7_rp1_ocean` | `l4_ocean_20260922_v7_exp_sth` | 5/5 | identical | 27.5 s |
| thermal core | `c1_l4_thermal_core_v3.py` | `l4_thermal_core_20260922_v3_rp1` | `l4_thermal_core_20260922_v3_sth` | 9/9 | identical | 4.5 s |
| coupling | `c1_l4_ocean_ebm_couple_v3.py` | `l4_ocean_ebm_couple_20260922_v3_rp1` | `l4_ocean_ebm_couple_20260922_v3_r69_sth` | 8/8 | identical | 28.0 s |
| air2d | `c1_l4_air2d_v4.py` | `l4_air2d_20260922_v4_rp1` | `l4_air2d_20260922_v4_r69_sth` | 12/12 | identical | 117.4 s |
| L6 | `c1_l6_precip_v8.py` | `l6_precip_20260922_v8_rp1` | `l6_precip_20260922_v8_sth` | 10/10 | identical | 134.7 s |
| L7 | `c1_l7_koppen_v3.py` | `l7_koppen_20260922_v3_rp1` | `l7_koppen_20260922_v3_sth` | 15/15 | identical | 8.1 s |

**74 of 74 arrays** are identical (NaN-aware `array_equal`). Every output `.npz` is also
**byte-identical**: its SHA-256 equals the adopted file's. The chain is deterministic on this host
with its current libraries: Python 3.13.9, numpy 2.5.3, scipy 1.18.1. Total compute is about 5.5
minutes, not the ~55 minutes estimated beforehand.

**Consequence.** The R71 release is now reproducible from `releases/R71/scenario_r71_replay_v1.json`
and one command:

```
python v3_new_world/modeling/scripts/c1_replay_r71_v1.py
```

It is resumable. Use a new `replay_tag` in the scenario for a fresh replay, because generations
are never overwritten. The dossier's "NOT turnkey" line is closed.

## What was built (interface only, no numerics)

- **`scripts/c1_l5_winds_v7.py`** is v6 with interface changes only. It takes `--tag` for a fresh
  output generation `l5_winds_20260922_v7_{tag}`, `--freeze`/`--purpose`, and `--lag-entry`
  (default `lag_seed_air2d`, the pinned `l4_air2d_20260922_v3_r69_w4`). v6 wrote a fixed directory
  and read whatever "air2d" the default freeze selected. That is **the reason the adopted chain
  was not replayable**: once air2d v4 r69_sth was adopted, v6 would have taken its lag from the
  wrong air2d. Built by the patcher `scratchpad/make_winds_v7.py` (asserted single replacements).
- **`releases/R71/scenario_r71_replay_v1.json`** holds the parameters, the stage order, the exact
  arguments, and the replay/adopted output pairs.
- **`scripts/c1_replay_r71_v1.py`**, the runner. For each stage it does four things:
  1. runs the producer in a subprocess, logging to `releases/R71/replay_rp1/logs/<stage>.log`;
  2. records the return code, runtime and output hash in `state.json`;
  3. issues an **experiment freeze** `rf1/climate_stage_freeze_20260923_exp_replay_rp1_{1..6}.json`
     (`c1_climate_stage_freeze_v6.py --override`, accumulating the replayed winds, ocean_psi,
     thermal_core, climate_coupled, air2d and precip), so each downstream stage reads the replayed
     upstream through the F08 loader;
  4. compares array by array.

  The runner refuses to touch a generation that exists but is not recorded complete. Its reports
  are `releases/R71/replay_rp1/REPLAY_REPORT.{json,md}`.

**Direct-path reads that remain** (M2 debt): coupling `--core`, air2d `--coupled`, L7 `--l6` and
the winds' stitch. The runner passes the *replayed* paths explicitly, so the replay is honest, but
these inputs bypass the freeze's hash check.

## The host faults (NOT model faults)

The chain needed **four attempts**. The model was not the cause; the machine was.

| attempt | stage | failure | where |
|---|---|---|---|
| 1 | thermal core | exit 0xC0000005 (access violation), no output | during imports, before the first print; Windows Application log: python.exe faulting module **"unknown"** |
| 2 | air2d | `TypeError: 'range_iterator' object is not subscriptable` on `idx[i - 1, j]` (idx is a numpy array) | phase 10, after 10 clean phases: **interpreter memory corrupted** |
| 3 | air2d | `MemoryError` in `textwrap.dedent` | scipy.ndimage import, with 44 GB RAM free and no Windows resource-exhaustion event |
| 4 | air2d | `TypeError: 'list' object is not callable` | scipy.ndimage import (docscrape) |
| 5 | air2d → L7 | **clean** | |

**Isolation test.** Fresh processes were run 30 times per import:

| import | failures |
|---|---|
| `import numpy, scipy.sparse, scipy.ndimage, scipy.sparse.linalg` | **3/30**: 0xC0000374 heap corruption, 0xC0000409 fail-fast, 0xC0000005 |
| bare `pass` | 0/30 |
| `numpy` | 0/30 |
| `numpy, scipy` | 0/30 |
| `scipy.sparse` | 0/30 |
| `scipy.sparse.linalg` | **1/30** (0xC0000005) |
| `scipy.ndimage` | 0/30 |

**Host.** Intel i9-14900F (Raptor Lake, 24C/32T); 2×32 GB at stock 4800 (no XMP); Alienware BIOS
2.25.0 (2026-07-06).

**Other evidence on the host:**
- `ntdll.dll` crashes in `svchost` (wuauserv) and `wmiprvse` in the last two days;
- WHEA-Logger id 3 hardware events on 2026-09-11 and 2026-09-12;
- a page file of only about 4 GB (commit limit 67.7 GB on 63.7 GB RAM).

**Reading.** The pattern points to **CPU/platform instability**: random crashes in unrelated
processes, silent corruption, and nothing reproducible. It matches the known 13th/14th-generation
Raptor Lake degradation. It is **suspected, not proven**. It may also explain two earlier S10
symptoms: the "SuperLU segfaults after a few factorisations" and the Git-Bash deaths.

**Why the replay result can still be trusted.** A silently corrupted computation cannot produce
output byte-identical to a result computed independently a day earlier. The exact comparison is
therefore both the replay gate and an integrity check. By the same argument, the adopted R71
artifacts **are confirmed** to be the deterministic output of their code: the replay reproduced
them exactly.

**Future runs on this host that have no reference to compare against** (new physics, L8) carry a
small risk of silent corruption. The mitigation is to re-run and require a bit-exact match on any
result that will be adopted. That is cheap: the whole climate chain takes about 5.5 minutes. The
hardware check (Intel Processor Diagnostic Tool, BIOS/microcode status, warranty) is the author's.

**Retry procedure used** (nothing deleted):
- each faulted log was kept as `logs/air2d_{FAULTED_run2,MEMERR_run3,TYPEERR_import_run4}.log`;
- attempt 2's phase checkpoints were set aside as `rf1/_ckpt_l4_air2d_20260922_v4_rp1_FAULTED_run2`,
  so the clean run solved every phase afresh;
- attempt 1's thermal-core log was empty (0 bytes) and was overwritten by attempt 2's successful
  log, which is also kept as `thermal_core_run2_ok.log`.

## Small debts noted

- `c1_climate_stage_freeze_v6.py --override` hardcodes the override entries' `authority` as "R66-6:
  D08 ridge experiment" and `notes` as "derivation 35". The replay freezes therefore carry a
  misleading authority string. Entry paths, hashes and status (`experiment`) are correct. Fix in a
  v7 of the freeze tool (e.g. an `--authority` argument); do not edit v6 in place.
- The runner does not retry a native fault on its own. A retry wrapper would be reasonable given
  the host, but it must keep the fault logs, as was done by hand here.

## Files

| file | sha256 (first 16) |
|---|---|
| `scripts/c1_l5_winds_v7.py` | 8a7f47027e9bec88 |
| `scripts/c1_replay_r71_v1.py` | 09621042426d525b |
| `releases/R71/scenario_r71_replay_v1.json` | 2853708af3259cb7 |
| `releases/R71/replay_rp1/REPLAY_REPORT.json` | 428d722633dfe071 |
| `releases/R71/replay_rp1/state.json` | b4d9e10787ee6328 |
| exp freezes `climate_stage_freeze_20260923_exp_replay_rp1_1` … `_6` | 4ab82b78…, f09bd415…, dff7333a…, a0621cab…, 96042f0c…, 2e57cb22… |

**Replay generations** (all under `rf1/`, each byte-identical to its adopted twin):
`l5_winds_20260922_v7_rp1`, `l4_ocean_20260922_v7_rp1_ocean`, `l4_thermal_core_20260922_v3_rp1`,
`l4_ocean_ebm_couple_20260922_v3_rp1`, `l4_air2d_20260922_v4_rp1`, `l6_precip_20260922_v8_rp1`,
`l7_koppen_20260922_v3_rp1`.

Production is unchanged: freeze **v16** and the adopted generations remain the baseline. The rp1
generations are replay evidence (purpose experiment), not replacements.
