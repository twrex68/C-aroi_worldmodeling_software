# Implementation handoff: historical hydrology payloads

Recorded 10 October 2026. This historical milestone superseded the queue in `HANDOFF_NUMERICAL_RECOVERY.md`; its next-work queue is now superseded by [HANDOFF_LAKE_ACCOUNTING.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/HANDOFF_LAKE_ACCOUNTING.md>). The author authorized bounded continuation despite host instability. The original models, controls, arrays and authority records remain unchanged. No new terrain or climate release was adopted.

## Delivered

The maintained foundation now supports single-pass primitive streaming, production-scale unique sparse indices, exact-domain receiver/sentinel checks, partial and complete graph checks, and a water-volume ledger that refuses false closure. The [API/source guide](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/PAYLOAD_AND_WATER_VALIDATION.md>) documents code, configuration, limits, failure semantics and sources. This extends the earlier registration and exact discharge-recovery work; it does not replace its preserved evidence.

The [current ordinary fixture selection](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/portable_fixtures_v13.json>) passes **108 methods**, zero failures/errors/skips, with 50 maintained Python files and eight profiles snapshotted. Launcher time was 1.11 seconds, sampled private commitment 37,486,592 bytes (35.8 MiB), and zero active owned processes after exit. It includes a second-world 3×4 grid, three unequal phases and a different year, plus duplicate/range/cycle/CRC/mask, missing-storage, residual-loss, overflow and malformed-config cases. Complete-cycle tests include forty seeded graph comparisons with an independent Kahn algorithm and a 20,000-node path without a growing path stack. V11 specifically tested successful first-chunk access followed by late CRC refusal, and duplicate ZIP members. Allocation/process-cap stress cases remain excluded. Earlier passing selections and source sets remain preserved.

## Real historical Kal Ushar

The [read-only audit](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/jobs/hydrology_payload_v2/report.json>) checks preserved native hydrology v8 on its historical September 20 partition: **44,744,704 grid cells**, **12,597,492 in the routing domain**. Complete-file hashes, exact array headers, world/year/profile, maintained code, Python executable/DLL and policy are signed and rehashed before/after the two serial jobs. Selected compressed members are fully consumed and CRC-checked. No large array was copied into this package.

| Check | Result |
|---|---|
| Sparse river indices | 579,697 unique, in range, increasing and inside the exact historical domain |
| Annual grid | All finite/nonnegative; zero outside domain; exact agreement with the saved ≥5 m³/s river selection |
| Seasonal discharge | All 9,275,152 rates finite/nonnegative; all 579,697 weighted means consistent with annual flow |
| Numerical disagreement | Maximum absolute 0.00113678 m³/s, maximum relative 9.3673e-8, below explicit 2.3842e-7 float32 allowance |
| Receiver structure | All 44,744,704 checked: 32,147,212 outside, 6,636 sea endpoints, 15,577 terminal endpoints, 12,575,279 directed edges; no invalid sentinel/range/domain edge or self-loop |
| Three prescribed 64×64 mouth windows | 6,570 domain nodes; no internal cycles under independent path-following and Kahn checks; all three centers are sea endpoints |
| Window path closure | 6,031 paths resolve to sea inside their window; **539 leave their checked window and remain unresolved** |
| Modeled masks | 56,855 terminal-lake and 19,447 valley-lake cells, all inside domain, matching saved report counts |
| Authored lakes | 236,436 positive lake-ID cells, all in domain; no negative IDs. These remain distinct from modeled masks |
| Independent water/storage balance | **Incomplete**: missing storage change; reservoir evaporation is residual-derived; report volumes not recomputed from payload |

The first job scanned 265,461,704 selected payload bytes, took 12.11 seconds including post-run work, and sampled 86,499,328 bytes private commitment (82.5 MiB). The second scanned 581,681,152 selected bytes, took 17.17 seconds and sampled 120,209,408 bytes (114.6 MiB). Logical job evidence used 14,639 and 408,641 bytes respectively. Job-accounted read/write bytes were 77,147,164/3,196 and 23,206,915/397,403; these count worker I/O, not uncompressed payload volume or the parent's dependency hashing. Both jobs exited zero with no active owned process and stayed inside the normal 256 MiB/one-CPU/120-second/8 MiB policy. This is a measured reader cost, not an erosion/climate performance estimate or host-health proof. This stateless auditor writes no numerical checkpoint and makes no new recovery claim.

V1 preserves the first successful two-job audit. After adding stricter configuration checks and a second-world worker fixture, v2 reran the changed worker in a fresh generation. No automatic retry occurred. The [delivery receipt](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/hydrology_delivery_v2.json>) passes: 55 fixture source/profile identities, 23 audit snapshots, two attempts/completions, 6,570 retained graph edges and two original frozen semantic sources. The companion foundation/numerical/trace delivery checks retain fresh receipts `payload_foundation_delivery_v2.json`, `payload_numerical_delivery_v2.json` and `payload_trace_delivery_v1.json`; earlier failures and evidence are preserved.

## Complete graph continuation

After commit `e053fb0`, the [complete receiver job](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/jobs/receiver_cycles_v1/report.json>) visited all **44,744,704 cells**, with **zero cycles** and **zero invalid domain edges**. Domain/endpoint counts match the prior separate streaming validator. It scanned 402,702,336 selected payload bytes, took 17.43 seconds, sampled 249,593,856 bytes private commitment (238.0 MiB), and ended with zero active processes. Logical evidence used 11,966 bytes; job-accounted read/write bytes were 22,595,476/913. The 256 MiB/one-CPU/120-second policy was unchanged. Compact arrays, traversal states and a 32 MiB overhead reserve were checked before launch; no full-grid file spool was created. There was one attempt and no automatic retry.

This closes whole-graph acyclicity for the **exact historical Kal Ushar output and domain**, independently of its producer's self-report. The earlier window-only evidence remains explicitly partial, including its 539 window escapes. The [cycle delivery receipt](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/receiver_cycle_delivery_v1.json>) verifies the complete job, current tested sources, exact dependencies, completion and measured limits. `hydrology_delivery_v3.json` ties the earlier real-payload jobs to the current 108-method fixture set. Current companion receipts are `cycle_foundation_delivery_v1.json`, `cycle_numerical_delivery_v1.json` and `cycle_trace_delivery_v1.json`. Scientific water/storage closure and full production integration remain open.

## Remaining work, in order

1. Produce independent seasonal storage/flow/loss/source counters from repaired small hydrology operators. Test lake wet/dry area, terminal accounting and periodic storage on analytical cases before a real catchment. Do not assign numerical residuals to evaporation, assume zero storage or sum sparse repeated river sections as a basin budget. Exact rotated/polar cell integration is still needed before area-dependent global gates.
2. Extend native/world-island/forcing input closure and read sets. Five immediate historical pilot inputs still lack their original run-time hashes; current hashes cannot reconstruct them. This audit checks saved outputs, not their complete generation provenance. Historical R71 geography stays distinct from F80/F81 rebuilt terrain. Other receiver graphs need their own bound checks; this result cannot certify them.
3. Connect a bounded real terrain/water reader and repair/document the actual participating C25/D43/seam7/glacial10 chain or tested successors. Preserve control/datum carry, R139 and final independent gates. The inherited medium runner is still stale C23/D41/seam6/glacial5 and directory-based completion; do not run it as repaired.
4. Present physical/visual approaches and measured costs before selecting new terrain behavior. Close stage 3 only when Cëaroi and a second world both pass imported map → semantic extraction → preview → exact approval binding → topographic build → terrain/water reader. Current portability tests cover components and this archive-reader schema, not that full workflow.

The target remains useful geography within 5×5 km global and 2×2 km priority map windows, seasonal conditions and land/sailing/airship routes. No installation, reboot, support message, upload, remote publication, source retirement or data deletion happened.

## Reproduce

From the repository root, use the verified Python 3.13.9 executable and **fresh** output names (`python` is shorthand):

```powershell
python ChatGPT/model_update_review_20261009/tools/run_portable_tests_v1.py --policy ChatGPT/world_model/profiles/bounded_host_policy_v1.json --report ChatGPT/world_model/evidence/portable_fixtures_next.json
python ChatGPT/model_update_review_20261009/tools/run_hydrology_payload_audit_v1.py --config ChatGPT/world_model/profiles/kal_ushar_historical_payload_audit_v1.json --policy ChatGPT/world_model/profiles/bounded_host_policy_v1.json --data-root F:/Cearoi_archive/rf1_cold --root ChatGPT/world_model/evidence/jobs/hydrology_payload_next
python ChatGPT/model_update_review_20261009/tools/run_receiver_cycle_audit_v1.py --config ChatGPT/world_model/profiles/kal_ushar_historical_payload_audit_v1.json --policy ChatGPT/world_model/profiles/bounded_host_policy_v1.json --data-root F:/Cearoi_archive/rf1_cold --prior-audit ChatGPT/world_model/evidence/jobs/hydrology_payload_next/graph/artifacts/result.json --root ChatGPT/world_model/evidence/jobs/receiver_cycles_next
```

All launchers acquire the common kernel-held serial lock. Jobs stop after unexpected failure and never overwrite existing evidence. Parent gate checks use independent sample arithmetic/window graph algorithms; complete cycle traversal is checked against independent Kahn fixtures and exact earlier domain counts. Water-budget independence flags remain false even when payload and graph gates pass.
