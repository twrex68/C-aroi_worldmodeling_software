# Corrected 384-tile tracked native-import preflight — 25 October 2026

**Status: read-only specification; launch held.** The author chose verbatim **“Prepare corrected 384-tile preflight (Recommended)”** after the held runner v27 resource-owner code cycle. This record supersedes the file-count and recovery-command estimates in [the earlier gate preflight](LP_NATIVE_TRACKED_384_TILE_GATE_PREFLIGHT_2026-10-25.md). It authorizes neither probe-code changes nor a 384-tile run. The approved Carrand Carry, LP source fields and terrain are unchanged.

## Purpose and exact scope

Qualify one *diagnostic* combination that has not yet been proved: verified native source import through **tracked-run v3 inside the installed Windows job owner**, with an intentional interruption after 360 tile reads, a verified retained-source restart, and independent multi-GB readback. Use the first 48 complete groups of the existing 240-group/1,920-tile approved rollout: **384 unique tiles, 1,536 × 8,192 = 12,582,912 cells, 50 fields**. This rectangle is not a reduced LP generation and cannot carry the rollout's `full_native_source_tiles_complete=true` claim. The October 19 direct v9 proof measured 9.759 s to interruption, 36.354 s to rebuild, a **2,365,587,456-byte** slab and **189,102,280-byte** NPZ. It contained 161,426 wet cells but no island, bank or valley cells; it tests source recovery, not Carrand feature fidelity.

The earlier direct probe, its independent checker, v9 source support, tracked-run v3, owner CLI and held runner v27 were inspected together. Pinned SHA-256 identities at this preflight are:

| Asset | SHA-256 |
|---|---|
| Verified LP source profile | `6b7ee32a48d71ab8c048b7b383a92d5b806188e0e183c2a787d2eb17870502c2` |
| v9 source support | `e8c59136ea965703993195273a5f8583dacd82016811139c12e549c61e900207` |
| October 19 scratch probe | `483cc9368e25d1a7c4cb333ed74f9402b397d61a3a4548e35b778dbef0e76020` |
| October 19 independent readback | `2672f30d1ef45e61c56c8f5d259670309870b1fb1640a1377561ef2e5c929eae` |
| tracked-run v3 | `3352d3d3785dddefb321f04e80b2eabfdeafbea45671c4c5a806e3c2bb858f81` |
| `world_model.owned_process_v1` | `935042bd43762e985d1d15d4fd4d0c94d32cfef105fe8acd01b3fb34171aa505` |
| held medium runner v27 | `5128b6a3bf3adfb5487a442c05f595c9f613567beb7415ec3341d457ae1b3e96` |

**REUSE CHECK:** the October 19 `_scratch/native_import_restart_probe_20261019.py` and `_readback_20261019.py` are the nearest bounded assets; extend those scratch diagnostics, not v9's source equations or a second importer. `l3_source_support_v9.prepare_verified_native_retry` is the sole archive/restart operation; `c1_tracked_run_v3` is the sole provenance wrapper; `owned_process_v1` is the already integrated resource owner. The live runner's native branch remains `RUN_ENABLED=False`. A scratch diagnostic cannot qualify its full C34 command branch.

## Required small code qualification before this run

The old scratch probe hardcodes its October 19 output and invokes v9 retry *inside* the producer. It cannot be passed unchanged to tracked-run v3: the tracker requires exactly one `--out` and a **fresh** `_work_<outname>_verified_native` sibling. On a second tracked launch that sibling still exists unless v9 archives it **before** the tracker starts. Extend the existing scratch probe to accept a fresh absolute `--out`, derive that sibling, and use the same scientific producer command on both attempts. Its deliberate failure is enabled only when there is no already verified retained-attempt archive; after the archive, it reads all 384 tiles. Put the success table in the output with v9's required `producer`, `generation`, `source_pre_fit=true`, `terrain_complete=false`, profile identity and `verified_native_import.npz_sha256` contract. Extend the existing independent checker to accept those paths and write its own receipt. Pin the updated diagnostic hashes in the eventual run record. Keep these scratch files diagnostic, parameterized by path and without an accepted full-source claim.

Before any multi-GB launch, prove with tiny paths that: the old direct probe interpretation is unchanged; the new tracker rejects occupied scratch; the first intended failure leaves no output provenance; external v9 retry archives the partial work; the second invocation has fresh work/output, disables injection only after validating that archive, and uses the same producer executable and arguments; an unexpected failure never triggers retry. This is a **separate bounded code cycle** needing its own operating-law §2.3 confirmation. Its small fixture outputs and file count need their own written cap; they are not hidden in the 384-tile budget below.

## Two-attempt run and recovery contract

Use one fresh diagnostic output under the installed runner's `v3_new_world/modeling/intermediates/rf1/`, provisionally `uplift_field_20261025_native_tracked_384_v1`, and its exact sibling `_work_uplift_field_20261025_native_tracked_384_v1_verified_native`. Reserve `_recovery_uplift_field_20261025_native_tracked_384_v1_verified_native_0001` for the failed slab. Owner reports have **different fresh** stems in `ChatGPT/world_model/evidence/LP_R04_20261025/`: `native_tracked_384_attempt1` and `native_tracked_384_attempt2`. Freeze final names in the launch record and refuse if any is occupied; never overwrite a prior generation.

1. Launch the same pinned scratch probe via tracked-run v3 (`--retries 0`, `--retained-scratch` equal to the exact sibling) inside `world_model.owned_process_v1`. Its `--out` is the reserved output. The probe intentionally raises after 360 **verified tile reads**. The owner must report worker failure, all owned processes stopped, and a partial `field.bin`; tracker log/ledger must identify the intentional marker and **no final output/provenance**. A different error, resource limit, missing slab or host event is a stop, not a restart trigger.
2. **Outside tracker and after the owned tree has stopped**, call the existing `l3_source_support_v9.prepare_verified_native_retry` once, with project root, the exact work/output pair, `field.npz`, `table.json`, the pinned profile SHA and the updated scratch producer's basename. It must fsync and atomically publish `_recovery_..._0001/RETAINED_ATTEMPT.json`, move the failed work there, and leave the original work/output paths absent. Verify the manifest selects the exact profile and producer, `retained_work=true`, `retained_output=false`, and the archived slab's size/hash. If v9 refuses or the manifest disagrees, stop. Do not repair the archive by hand or delete it.
3. Launch **the same scratch producer executable and arguments** through a new tracked-run v3 and a second owner report. The owner report path changes solely because its start/result/lock records must be fresh; the scientific command does not. The adapted probe must prove the archived attempt before omitting the injection, then import all 384 tiles from the immutable verified source. A second interruption or change to source identities is a failure. No automatic retry and no third attempt without a new decision.

The recovery call below is the exact proposed v9 operation between attempts, run from `v3_new_world/modeling/scripts` with the preflight-verified interpreter. The scratch producer basename is fixed here as `native_import_restart_probe_20261025_v2.py`; the code cycle must confirm that installed filename and pin its hash before launch. The caller first verifies the intended failure and absent output as described in step 1; this call must return the reserved archive, never `None`.

```python
from pathlib import Path
from l3_source_support_v9 import prepare_verified_native_retry

root = Path.cwd().resolve().parents[2]
out = root / "v3_new_world/modeling/intermediates/rf1/uplift_field_20261025_native_tracked_384_v1"
work = out.with_name("_work_" + out.name + "_verified_native")
archive = prepare_verified_native_retry(
    root, work, out, "field.npz", "table.json",
    "6b7ee32a48d71ab8c048b7b383a92d5b806188e0e183c2a787d2eb17870502c2",
    "native_import_restart_probe_20261025_v2.py",
)
expected = out.with_name("_recovery_" + out.name + "_verified_native_0001")
if archive != expected or work.exists() or out.exists():
    raise RuntimeError("Verified native retry did not produce the reserved fresh state")
```

The tracker logs both attempts as separate ledger rows, retaining the scratch path in its ledger while placing `PROVENANCE.json` only in successful final output. The owner reports resource state, **never scientific completion**. The diagnostic receipt is the completion signal after independent readback.

**Post-adapter command binding:** both tracked attempts must invoke the same `_scratch/native_import_restart_probe_20261025_v2.py` SHA-256 `fe2dfa6faf8eaadcc4fcd50934230f92bc8f161fa1a539e9ed18eb30d3318442` with one identical `--out` pointing at the output above; `--profile` pointing at the absolute `ChatGPT/world_model/profiles/lp_verified_native_source_contract_v1.json`; `--profile-sha256 6b7ee32a48d71ab8c048b7b383a92d5b806188e0e183c2a787d2eb17870502c2`; `--source-support-sha256 e8c59136ea965703993195273a5f8583dacd82016811139c12e549c61e900207`; `--source-groups 240 --source-tiles 1920 --probe-groups 48 --probe-tiles 384 --shape-y 1536 --shape-x 8192 --interrupt-after 360 --expected-slab-bytes 2365587456`. The owner report stems alone differ. The independent checker is `_scratch/native_import_restart_readback_20261025_v2.py`; its `--prior-proof` is the absolute October 19 direct-proof directory and `--prior-proof-sha256` is `7dd4b4e0f7bad3f18fc0842f81dacc59b0fca364ce05bf45c1afe6a5fdd3da3f`. The pre-run checker SHA-256 `ea3b908e5571d743779df60e9bcda82da0465d3e4f0da2476bd8f405e1e003d5` was superseded **only after** the bounded run by the author-approved byte-safe log check, SHA-256 `6e57521eb8dee5f9d02d1df20802fdd52f69fbac6f51162a2e1060831ebb7f91`; the [readback result](LP_NATIVE_TRACKED_384_TILE_READBACK_RESULT_2026-10-25.md) binds the accepted receipts to that final checker. All identities were checked immediately before their respective launches.

## Limits, cost and G4 file budget

**Proposed limits for each owned attempt, not author-set limits for full LP:** one CPU, at most four owned processes, **600 s wall**, **8 GiB private commit**, **6 GiB logical active work plus output**, **12 GiB minimum free disk floor** and 0.1 s polling. The prior slab is 2.204 GiB; the successful raw slab plus a worst-case incompressible NPZ during write could approach 4.41 GiB active. Six GiB leaves room under this diagnostic cap. The archived failed slab is outside the owner's active work/output byte sum; the 12 GiB free floor protects space for it but does **not** cap total disk consumed. Approximate worst simultaneous retained data is failed slab + rebuilt slab + temporary NPZ, **7.10 GB decimal**, before logs and metadata. No cleanup is part of the test.

**G1 measured basis:** the direct 24-tile probe took 3.150 s and the 384-tile rebuild 36.354 s. A two-point fit is roughly 0.94 s fixed plus 0.092 s/tile marginal, **planning only**; tracked hashing and owner overhead are unmeasured at multi-GB scale. Bound exposure at two attempts × 600 s = **20 min wall maximum**, plus independent readback and analysis. Wrong premise wastes those attempts and up to several GB of retained diagnostic data, **zero approved sheets, Carry tiles or terrain arrays**. No agent, dependency install, source recomputation, erosion or GIS production is included.

**Corrected G4 file count:** budget **up to 30 created file paths** for the 384-tile cycle, counting transient names as well as final files. Planned slots: two owner runs × start/result/lock = 6; two tracker logs = 2; failed-work, archived-work and rebuilt-work slab paths = 3; archive manifest temp/final = 2; NPZ temp/final = 2; table temp/final = 2; final provenance = 1; tracked code-store additions up to 4; independent readback receipt temp/final and delayed receipt temp/final = 4; interpreter/cache or other expected metadata up to 4. **Total 30.** The tracker ledger is appended, not a new file. The failed slab's move changes its path without duplicating its bytes, but both names count here. If an added file is needed beyond this allocation, stop and revise the preflight with its invalidation cost before generating it. Directory creation is listed separately in the result. This budget corrects the prior code-cycle undercount of at least 18 generated files; it is an upper allocation, not a claim that every slot will be used. The proposed probe/checker code cycle has its own file budget and is excluded here.

Read-only C: free-space check on 25 October at approximately 16:14 MDT was **716,381,655,040 bytes**. A fresh physical-memory query was denied in this read-only shell; the earlier 16:13 snapshot found approximately **28,481 MiB** available, but that value is stale. Before launch, recheck disk, memory, pinned Python/NumPy/SciPy/Numba, code and profile hashes, absence of all reserved paths and host stability. A reboot or other host event invokes G5 and a separate relaunch-semantics check. The original NUL-write anomaly remains unresolved; any write/readback anomaly is a G2 stop.

**Path correction before any launch:** the first version of this preflight reserved `v3_new_world/modeling/rf1/`, but installed runner v27 sets `RF = "../intermediates/rf1"` and the prior tracked fixture archived under that actual directory. The output and recovery call above now use `modeling/intermediates/rf1`. The incorrect path was documentation only: no code, source tile, retained slab or run used it. Recheck the corrected reserved paths immediately before a code fixture or import.

## Independent readback and acceptance boundary

After the second owned tree stops, use a **separate process** to check both owner result records, two tracker ledger rows/logs, zero active owned processes, exact deliberate failure and archived recovery manifest, no scratch provenance, final output provenance, unchanged source identities, and no pre-existing file modification except the tracker ledger. Re-read the 384 unique tiles/48 groups and their coverage; inspect every NPZ member's dtype, shape **(1536, 8192)** and raw SHA-256 against the producer's 50-field report; compare whole-NPZ hash/size; hash both retained and rebuilt slabs; then perform a delayed second NPZ and manifest read. Record failures and the actual peak memory, time, disk and file-path count. A green readback is **source-import diagnostic qualification only**.

This cycle does not exercise the held runner v27's live C34 branch, a true host-crash relaunch, the full 1,920-tile field, Stage D growth, R04 landscape acceptance or GIS delivery. Those remain separately gated. In particular, source coverage of this northern rectangle cannot stand in for the Carrand Carry's lake, island or bank checks.

## Next decision and §7 spend

The **small scratch probe/readback adaptation and tiny contract proof are complete**. The next executable work is the two-attempt 384-tile run, conditional on a fresh §2.3 question and these limits and gates. If the diagnostic passes, assess full-native import resources and recovery with the real C34 runner; do not infer full-sheet readiness from the 384-tile receipt.

**Post-code readiness, 18:18 MDT:** the bounded adapter [code result](LP_NATIVE_TRACKED_384_ADAPTER_CODE_RESULT_2026-10-25.md) passed its tiny phase and refusal checks, with no source tile payload read. A read-only current-host check found **24,070 MiB available physical memory** and **752,410,681,344 bytes free disk**; these are transient values, not launch measurements. The exact diagnostic output, work and `_0001` recovery paths and both owner report starts remain absent. The tracker code closure would add exactly **two** content-addressed files (new probe and the installed source support), within the budget of four. Python 3.13.9, NumPy 2.5.3, SciPy 1.18.1 and Numba 0.67.0 were checked during the code cycle. Recheck all of these immediately before any actual launch. The code result does not waive G2 if a write anomaly recurs, G3 if retention fails, or G5 after a host event. The earlier NUL-write cause remains unassigned; this bounded write/readback diagnostic is intended to test that failure surface while preserving its inputs.

**I believe we are at that point for the bounded two-attempt 384-tile tracked source-import diagnostic.** A new author confirmation that questions are exhausted is required under §2.3 before the first owned attempt. This is a source-recovery test only; the held full LP producer and all terrain stages remain separate decisions.

**§7 wall-clock spent:** approximately 16:13–16:17 MDT on read-only contracts, resource/path screens and this record; no producer launched.

**§7 compute and disk consumed:** small shell reads, hashes and documentation only; no source slab, terrain or GIS data generated.

**§7 files added:** this one corrected preflight; existing author queue updated. No generated producer files in this cycle.

**§7 product value:** the LP source recovery test now has a checkable launch, retention, resource and readback contract before risking a multi-GB artifact.
