# Implementation handoff: lake accounting

Recorded 10 October 2026. This is the historical lake milestone handoff. The later [current implementation handoff](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/HANDOFF_FINITE_CELL_AREAS.md>) supersedes its next-work queue. At recording, this handoff superseded the next-work queue in [HANDOFF_HYDROLOGY_PAYLOAD.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/HANDOFF_HYDROLOGY_PAYLOAD.md>). That handoff retains the exact historical Kal Ushar checks and their limitations. The author authorized bounded continuation around unresolved host instability. All original models, controls, arrays and rulings remain unchanged; no terrain/climate/lake generation was adopted.

## Delivered

Reusable [terminal-area](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/lake_area.py>) and [level-pool storage](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/lake_storage.py>) operators now independently retain rainfall, dry-floor/upstream runoff, explicit source, evaporation, seepage, outlet flow and actual storage change. The source defect's area counterexample correctly solves **100/22**, replacing the old continuous answer 9. Periodic routing has a bounded bracketed state solve, independent budget gates and failed-solve refusal; it never rescales annual outflow or silently adds source water.

The [lake API/science guide](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/LAKE_ACCOUNTING.md>) explains inputs, exported state, limitations, physical/atlas alternatives, cost and primary sources. Constant area, specified actual losses and a supplied monotone storage–discharge table are explicit restrictions. The area solver is a steady fractional-area diagnostic, not a physical mask. A future variable-area bed/routing adapter still needs its own implementation, tests and author review.

The [current ordinary fixtures](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/portable_fixtures_v16.json>) pass **130 methods**, zero failure/error/skip, with 54 maintained Python files and eight profiles snapshotted. New lake coverage includes 22 methods, independent Decimal recurrence/periodic-root checks, wet/dry/full/spill area cases, heterogeneous forcing, numeric source, dead pools, segmented outlets, 40 seeded inverse-oracle comparisons, loss/table/contract/overflow refusals and timestep refinement. Both Cëaroi and a different synthetic world profile pass seasonal storage tests with three unequal phases. One iteration intentionally fails periodicity and exports failed diagnostics only.

The full fixture job took **1.58 seconds**, sampled **37,916,672 bytes private commitment (36.2 MiB)**, exited zero and verified zero active owned processes. The usual 256 MiB/one-CPU/120-second/8 MiB/no-retry policy was unchanged. These costs do not predict a whole catchment or terrain/climate run. No lake checkpoint/kill/resume test was performed; earlier discharge recovery remains its own component proof.

The [independent lake receipt](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/lake_delivery_v1.json>) checks all 62 current/saved fixture identities and reconstructs the terminal case and six seasonal phase budgets across two profiles using independent high-precision arithmetic. Earlier 128- and 130-method revisions are retained as v14/v15. Preserved jobs are checked against their own frozen dependencies rather than rerun under changed source sets. All companion receipts pass:

| Receipt | Preserved evidence checked |
|---|---|
| [Historical payload](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/lake_hydrology_delivery_v1.json>) | 23 audit snapshots, two attempts/completions, 6,570 window edges and two original semantic sources |
| [Complete receiver graph](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/lake_receiver_delivery_v1.json>) | Exact job/dependencies/completion and all 44,744,704 visited cells |
| [Foundation](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/lake_foundation_delivery_v1.json>) | 271 source references, 28 configuration references, 36 field contracts, 41 cold-ledger members, 103 baseline/184 bound assets and 325 authority comparisons |
| [Discharge recovery](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/lake_numerical_delivery_v1.json>) | 16 registration originals, ten attempts, six completions, four exact restarts, 23 checkpoints and 35 packed tiny fixture files |
| [Original audit/trace](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/lake_trace_delivery_v1.json>) | 38 trace files, 11 indexed pairs, 72 original audit paths/58 distinct hashes and 16 original model sources |

## What remains open

1. Implement exact finite-cell area integration for rotated and fitted-polar grids, test against independent area oracles and bound its cost. Existing local polar metrics are infinitesimal; the current geometry code refuses rotated finite area. Do not use display resolution or planar cell estimates to certify real lake/catchment budgets.
2. Bind a bounded real lake/catchment pilot to exact current terrain, partition, forcing, receiving-water datum, lake/port identity and physical versus illustrative bed. Explain/compare the atlas and physical approaches and measure their actual pilot costs before adoption. Preserve R139 and final control carry. Do not mix adopted historical R71 climate with F80/F81 geometry by implication.
3. Close input dependencies and migrate real hydrology consumers. Five immediate historical pilot inputs still lack their original run-time hashes; present hashes cannot reconstruct them. Historical saved outputs have complete Kal Ushar receiver acyclicity and payload consistency, **not independently reconstructed water/storage closure**. The new small operators do not retroactively close that gap or other continents' graphs.
4. For real lake use, diagnose the current annual/seasonal forcing and outflow deficit first. Keep R75-3's ET lake 2 exception numerical and explicit; its old approximate annual deficit does not choose a modern source rate or seasonal distribution. Export existing soil/snow/groundwater/glacier states and independent losses before calling the whole catchment budget complete. Pressure parameter migration (C01) remains open.
5. Connect the real terrain/water reader, then repair/document participating C25/D43/seam7/glacial10 or tested successors with mandatory independent gates and model-specific recovery. The inherited medium runner remains **stale C23/D41/seam6/glacial5 with directory-based completion**. Do not launch it as repaired.
6. Stage 3 closes only when both Cëaroi and a second world pass imported map → semantic extraction → preview → exact author approval binding → topographic build → terrain/water reader without engine edits. Current portable components and archive/small-lake tests do not prove that full workflow.

The target remains useful detail within 5×5 km global and 2×2 km priority map windows, seasonal conditions and land/sailing/airship queries. No reboot, hardware/security changes, stress tests, installation, source retirement, data deletion, upload or remote publication happened.

## Reproduce

From the repository root, use the verified Python 3.13.9 executable (`python` below is shorthand) and **fresh** evidence names:

```powershell
python ChatGPT/model_update_review_20261009/tools/run_portable_tests_v1.py --policy ChatGPT/world_model/profiles/bounded_host_policy_v1.json --report ChatGPT/world_model/evidence/portable_fixtures_next.json
python ChatGPT/model_update_review_20261009/tools/verify_lake_delivery_v1.py --fixtures ChatGPT/world_model/evidence/portable_fixtures_next.json --expected-tests 130 --report ChatGPT/world_model/evidence/lake_delivery_next.json
```

The fixture launcher holds the common kernel serial lock and bounds the owned process tree. Evidence is exclusive and not overwritten; failed/numerically unconverged outputs cannot become a successful seasonal lake product. Tests cover actual-loss deficit refusal, not a chosen potential-evaporation drying model. Primary sources and exact APIs are listed in the lake guide.
