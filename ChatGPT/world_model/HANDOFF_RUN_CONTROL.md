# Implementation handoff — foundation milestone 2

Recorded 9 October 2026. Current branch: `foundation/world-contracts-2026-10-09`. This follows [milestone 1](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/HANDOFF.md>) and the author's agreed procedure. It supplements the S13 handoff and effective rulings; it does not replace canon, adopt a candidate or change production pointers.

## Delivered

The portable foundation now has a standard-library Windows process-tree supervisor, explicit resource budgets, persistent attempts, declared dependency rehashing, immutable checkpoint commits/readback and strict completion publication. The [run-control guide](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/RUN_CONTROL.md>) documents interfaces, limits, exact failed checks and primary sources.

The [final fixture report](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/contract_tests_v12.json>) has 57 passing methods, no skips and preserved pre-run sources/configurations. It includes independent reference results, worker death at four checkpoint boundaries, supervisor-process death, child failure, concurrent locking, corruption/refused reuse and bounded memory/time/process/disk failures. No physical model or host reboot was performed. App interruption and production-model recovery remain open.

The [corrected actual audit](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/jobs/legacy_bindings_v2/artifacts/bindings.json>) verifies 184 references, approximately 19.16 GB, through this supervisor. It identifies exact relocated pass-1 records, 12 native terrain/mask bindings, 36 scalar field contracts and the candidate surfaces' implicit experimental pass-2 dependency. Elevation datum is now read from the signed Cëaroi profile. The first supervised audit remains preserved; its byte checks pass but its hardcoded datum label failed the later independent comparison. Do not use that first typed mapping.

## Status and limits

| Package | Current status | Still required |
|---|---|---|
| P0 / stage 1 | Original baseline plus immediate recorded/named implicit reads verified; explicit cold relocations and scalar mask/elevation metadata | Full recursive source/data closure; native phase/vector units; implemented geometry adapters; coverage/detail pilot decisions. |
| P1 / stage 2 | Completion, checkpoint and Windows supervision tested on tiny fixtures; read-only audit integrated | Read-only diagnosis of observed native Python fault and raw memory-counter interpretation; actual runner migration and complete signatures; app interruption, numerical recovery and scheduled reboot proof. |
| P2 / stage 3 | Interfaces and migration map prepared | Repair/document participating code and common masks; map import/preview/approval/build flow; complete-chain Cëaroi proof and independent synthetic second world. |
| P3–P8 | Agreed plan retained | Independent pilots and reviewed rollout, marine/GIS, seasonal water/climate, atlas and release gates. |

The inherited medium runner is still unchanged: old producer selection and directory-existence completion remain. It must not be used as if R01/R02 were repaired. The new supervisor proves its declared input set only; numerical adapters must include output-affecting arguments, environment, complete imports and implicit data reads.

The job memory limit is private commitment, not total machine RAM. Disk/time limits are polled and may overshoot; per-write/allocation bounds are additionally required. Raw Windows peak accounting was unexpectedly larger than the cap during denied allocations; keep the raw and sampled counters distinct. Its interpretation remains unresolved.

A metadata planner recorded a Python/`python313.dll` native fast-fail (`0xc0000409`). Cause is undetermined. One diagnostic planner and both supervised read-only audits subsequently passed. That does not establish host readiness for heavy models. The event and diagnostic output are retained; no install, setting change or reboot occurred.

## Next work, in order

1. Investigate the recorded native runtime failure read-only and characterize the raw memory counter with controlled diagnostic evidence. Avoid attributing it to hardware or numerical packages without proof. Prepare any proposed runtime change or reboot as a concrete reviewed action.
2. Close remaining P0 recursive inputs/imports and phase/vector schemas. Pin adopted pass 1 separately from experimental pass 2, and implement geometry conversion with independently known coordinate cases.
3. Integrate one bounded numerical runner behind the strict supervisor, with complete dependency material and numerical checkpoints. Compare interrupted/restarted state and final results against an uninterrupted run. Prepare a scheduled reboot pilot before requesting that disruptive action.
4. Carry out P2 fixes and documentation in reusable modules with world-specific profiles and compatibility adapters. Prove the imported-map→terrain preview/approval→topographic build→reader sequence on both a Cëaroi pilot and a second synthetic world. Do not close stage 3 on metadata portability alone.

Before costly terrain compute, present exact scope, affected generations, independent pilot results, resource preflight and unresolved visual/physical choices. Closed author decisions such as R139 remain closed. F80/F81 are still candidate terrain, and R71 still belongs to older geography. The user has authorized small fixtures, read-only checks, code repairs, documentation and local Git commits.

## Check delivery

From the repository root, choose a fresh report path:

```powershell
python ChatGPT/model_update_review_20261009/tools/verify_run_control_v1.py --tests ChatGPT/world_model/evidence/contract_tests_v12.json --bindings-job ChatGPT/world_model/evidence/jobs/legacy_bindings_v2 --expected-tests 57 --report ChatGPT/world_model/evidence/run_control_delivery_next.json
```

This verifies current versus tested source/configuration bytes, historical source snapshots, corrected typed bindings, saved audit completion and documentation links. It is separate from scientific model acceptance. The original `verify_foundation_v1.py` and its 35-test evidence remain historical, as do all stopped/failed records. No large dataset was copied into Git, modified, moved or deleted; all legacy numerical sources remain unchanged.

The saved [initial delivery check](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/run_control_delivery_v1.json>) passed: 271 historical source references, 28 configuration references, 36 field contracts, 41 cold-ledger members, 104 saved synthetic input instances and 87 local links. The final suite preserved all 27 packet Python sources and four profiles, with 57 tests passing in 12.94 seconds. A separate original-review verification rehashed all 72 audit/handoff paths (58 distinct hashes) and 16 legacy sources unchanged. These are exact recorded counts for this milestone, not full-project scientific test coverage.

Delivery check v2 correctly refused a handoff link I had pointed at its own still-unwritten report. The handoff now links the already-issued v1 record; v2 remains a failed documentation-check record. A fresh v3 check verifies the finished documentation after that correction, without replacing either prior report.
