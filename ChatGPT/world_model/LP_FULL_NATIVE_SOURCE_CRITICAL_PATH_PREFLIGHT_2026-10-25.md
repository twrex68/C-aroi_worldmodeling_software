# LP source field: shortest controlled path to a continent terrain candidate — 25 October 2026 MDT

**Purpose.** The author directed the quickest path to viable LP continent generation after the [critical-path reassessment](../../consulting%20-%20claude/2026-10-25_lp_continent_critical_path_reassessment.md). This package has one product: an independently verified complete *pre-fit* LP Stage C field from the definitive Carry. It is not a Stage D erosion run, an accepted terrain sheet, a hydrology result or a GIS release. No producer is launched by this preflight. The operating law's §2.3 confirmation and §3 gates still apply.

## Exact reuse and remaining defects

**REUSE CHECK.** Read the October 18 Carrand handoff, S13 handoff, code inventory pointer, installed Stage C v34, source support v9, held runner v28, tracked-run v3, `world_model.owned_process_v1`, `world_model.windows_job`, `s13_complete_v5`, and the bounded 384-tile checker. The v9 importer and exact 1,920-tile Carry are reused unchanged. The 384-tile tracked interruption/rebuild and two independent 50-field reads already passed; another subset ladder would repeat evidence. The checker is bound to a prior 384-tile proof and therefore cannot certify a 1,920-tile field unchanged. The runner's native branch is held; its owner guard refuses a missing result after a host interruption. No C34 full LP source field exists at the proposed generation path. These are the only code/interface gaps in this package.

The source-only repair must be the next version of the **same** runner and existing owner/checker lines. It must add a narrow native-source release while keeping all other branches held; verify the prior Windows job is stopped before a host-interrupted retry; preserve and rebuild from immutable tiles with v9; and ensure a producer exit is marked *pending* until separate-process full-field verification. Do not alter source/terrain equations, Carry, the Stage D selector, or downstream stages. An automatic host-logon restart, if configurable, must invoke this same command only after rechecking the pinned interpreter, inputs and resource limits; a missing owner result must never imply a stopped process. If this cannot be proved, the source run stops before launch and the remaining G3 gap is reported.

## Fixed source and output contract

| Item | Bound choice |
|---|---|
| Source | `ChatGPT/world_model/profiles/lp_verified_native_source_contract_v1.json`, SHA-256 `6b7ee32a48d71ab8c048b7b383a92d5b806188e0e183c2a787d2eb17870502c2`; 240 groups / 1,920 tiles / 62,029,824 cells. Tile and control payloads are hashed at use. |
| Producer | Installed `l3_uplift_field_v34.py`, SHA-256 `f88bb1d99e45b19b1d83eff590e40f45980c0192e9759a1302f24abbe50adcf2`; importer v9 SHA-256 `e8c59136ea965703993195273a5f8583dacd82016811139c12e549c61e900207`. Rehash at launch. |
| Runner | v28 is the pinned parent for a source-only next version. `RUN_ENABLED=False` remains the default; only explicit `--verified-native-source` plus `--stop-after C` may enter the narrowly enabled branch. |
| Generation | Fresh `rf1/uplift_field_20261025_full_native_c34_lp`, sibling `_work_uplift_field_20261025_full_native_c34_lp_verified_native`, and a numbered report base outside `rf1`. The runner appends the slug to the tag. Recheck freshness before launch. No overwrite. |
| Product | One native 7,572 × 8,192 NPZ with exactly 50 registered fields, import table, tracked provenance, owner result, pending verification, separate acceptance receipt after primary and delayed readback. `source_pre_fit=true`; `terrain_complete=false`. |

## Measured cost and proposed hard stops (G1/G4)

The same v9/tracker/owner stack rebuilt 384 tiles in **61.144 s** after a deliberate 360-read stop; peak reported private memory was about **479 MB**, final NPZ **189 MB**, raw slab **2,365,587,456 bytes**. A simple 5× tile extrapolation is about **306 s** plus full-field effects, not a measured full-LP runtime. The exact full raw slab is **11,661,606,912 bytes (10.86 GiB)**. The importer has one slab and one temporary NPZ; a retained nearly complete failed slab plus a second slab can occupy **23.32 GB** before compressed files. This is a one-time fixed source assembly, amortized across R04 and later windows; marginal 50-field readback is a separate scan. No full-import peak RAM or compression ratio has been measured.

**Proposed source-only limits for author confirmation:** one CPU; 8 GiB private-commit job cap; 48 GiB combined active work/output cap; 64 GiB minimum free space throughout; 20-minute wall stop per owned attempt; at most one automatic retained-source restart after an actual interruption. The 256 MiB review-window output cap does not apply to this full-source generation. At the latest read-only check C: had ~741 GB free; this and RAM/runtime are remeasured at launch. These are new source-only limits, not a change to an author-approved terrain or review-window limit. An enforced stop preserves all partial evidence and makes no accepted product. An uninterrupted failure may waste up to 20 minutes and one 11.66 GB slab; one bounded restart may use a second 20-minute attempt and retain both slabs. No next stage runs automatically.

**Author-approved §2.5 correction:** budget up to **70 created path events** including completed patchers, generated files, tiny fixtures, owner reports, tracker log/provenance, raw/temp/final source, primary and delayed receipts, and at most one recovery archive. These count temporary paths and repeats, correcting the v28 preflight miss. Stop and re-price before exceeding 70. No cleanup of the only recovery inputs.

## Ordered execution and gates

1. **Same-line repair and tiny qualification.** Pin the v28 parent; test the default hold, ordinary dry-plan identity, source-only selector, abandoned-owner stopped/live distinction, exact same-command/profile/limits retry, and pending-output refusal. Exercise one tiny owner interruption/recovery fixture. If the host scheduler cannot safely invoke the same checked command, stop. Any source or equation change fails this package.
2. **Launch preflight.** Rehash all selected code, profile and source identities; recheck direct Python 3.13.9 / NumPy 2.5.3 / SciPy 1.18.1 / Numba 0.67.0 and process semantics after any host event; check fresh paths, memory, disk and one-CPU owner; record the exact command and restart task; verify the independent checker is ready. A new NUL write, hash drift or resource anomaly blocks launch.
3. **One full source assembly.** Tracked v3 under the existing Windows owner, with v9 fsynced slab/temp archive and retained-source rebuild only if interrupted. No terrain fit. If a resource stop or unclassified failure occurs, preserve the generation and stop; no silent limit increase or extra attempt.
4. **Independent saved-file gates.** Separate process verifies 1,920 unique hashed tile payloads/controls and exact non-overlapping 62,029,824-cell coverage; ZIP and all 50 shapes/dtypes/raw-byte hashes; producer table, source/legacy registration and selected Carrand wet/island/bank/valley identities; owner and tracker records; whole NPZ SHA-256; then a delayed rehash. Only after both reads pass may the source field get a completion/acceptance record usable by a later Stage D plan. A red gate leaves a failed, preserved source generation.

**Next product after this source field:** a separately gated v54 plan-only run on the complete source to measure the post-pass R04 growth group, followed by the smallest complete-context bounded terrain proof. The held R04 west-front morphology remains a G2 blocker to a full LP terrain run; it is not repaired by source assembly.

## Decision boundary

Before beginning this combined repair-and-source cycle, state “I believe we are at that point” and obtain the author's §2.3 confirmation that the scope and source-only limits above exhaust the questions. If any code qualification, scheduler/relaunch, runtime or resource gate fails, stop before the full import. A separate §2.3 confirmation will precede the later Stage D terrain cycle.

**§7 wall-clock spent:** read-only review and this preflight; exact start timestamp was not captured.

**§7 compute and disk consumed:** code/document reads and current free-disk query only; no importer or terrain compute, no large output.

**§7 files added:** this preflight only.

**§7 product value:** fixes the exact one-field route from the definitive Carry to a complete LP source, with no further generic pilot between the source and R04 terrain proof.
