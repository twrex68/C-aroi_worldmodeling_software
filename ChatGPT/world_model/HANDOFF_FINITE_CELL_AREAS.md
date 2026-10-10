# Implementation handoff: finite cell areas

Later author-directed continuation: the [Carrand pilot handoff](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/HANDOFF_CARRAND_PILOT.md>) supersedes this historical milestone's next-work queue. The [consulting assessment](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/model_update_review_20261009/CONSULTING_REVIEW_2026-10-10.md>) closes the Kethara land-specific caveat for ten exact v17b masks and redirects the production area path to the fast formula. Measurements and failures below remain the original record.

Recorded 10 October 2026. This is the current continuation handoff, superseding the next-work queue in [HANDOFF_LAKE_ACCOUNTING.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/HANDOFF_LAKE_ACCOUNTING.md>). That record retains the lake milestone's measurements and limitations. The author authorized bounded continuation around unresolved host instability. Existing terrain, controls, arrays, registrations and rulings remain unchanged; no terrain/climate/lake product was adopted.

## Delivered

The reusable [finite-area API](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/cell_area.py>) integrates complete spherical footprints for rotated/sheared/reflected degree-affine grids and the fitted south-polar grid. It exports area, explicit numerical bounds, identities, radius and convergence status; unmet tolerance raises a failed diagnostic. Unique selected cells have an independently bounded aggregate. It uses explicit geometry/world inputs and no file or array discovery.

The [science/API guide](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/FINITE_CELL_AREAS.md>) documents the derivations, arithmetic assumptions, independent sources, caps, limitations and primary references. It also distinguishes finite area from infinitesimal local metrics, terrain-slope surface area and inferred land/lake fractions. The existing narrow geometry methods and whole-grid domain check were preserved. A separate explicit world-pixel-to-degree frame adapter permits valid selected footprints from native canvases that extend beyond the sphere, while still refusing invalid cells.

The [current fixture record](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/portable_fixtures_v21.json>) passes **147 methods**, zero failures/errors/skips, with 57 maintained Python files and eight profiles snapshotted. It took **1.88 seconds**, sampled **39,407,616 bytes private commitment (37.6 MiB)**, exited zero and verified zero active owned processes. The usual 256 MiB/one-CPU/120-second/8 MiB/no-retry policy was unchanged. A 256-cell polar selection took 0.164 seconds. Those measurements do not predict whole-grid or terrain/climate cost.

The [independent area receipt](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/cell_area_delivery_v2.json>) verifies all 65 current/saved source/profile identities, independent boundary references for 41 cells, all eleven native sheet geometries, exact endpoint aggregation and 72-cell sphere closure. Native coverage is 24 selected samples. One Kethara canvas corner (row 0, column 8,155) crosses a pole and is refused; **its land-mask status has not been checked**. This is selected-footprint evidence, not whole-sheet supported coverage, authored placement approval or catchment closure.

The first area suite revision [v17](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/portable_fixtures_v17.json>) failed two tests: the sphere test used the wrong aggregate result key, and the historical native test incorrectly required a whole canvas to fit the sphere. The corrected adapter retains the strict full-grid check. Intermediate successful v18–v20 records remain. The first [delivery receipt](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/cell_area_delivery_v1.json>) then rejected the sphere oracle's serialized 28-digit arithmetic against an 80-digit recomputation. The test now explicitly uses 80-digit arithmetic; v21 and receipt v2 pass. Failed evidence and exact source revisions are retained, not overwritten or treated as successful delivery.

All companion consistency receipts use the current fixture identity while checking older jobs against their own frozen dependencies:

| Receipt | Scope |
|---|---|
| [Lake accounting](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/area_lake_delivery_v1.json>) | Independent terminal sizing and two-world seasonal water/storage budgets |
| [Historical hydrology](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/area_hydrology_delivery_v1.json>) | Exact historical payload/window records and semantic sources |
| [Complete receiver graph](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/area_receiver_delivery_v1.json>) | Preserved all-44,744,704-cell acyclicity proof |
| [Foundation](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/area_foundation_delivery_v2.json>) | Current source, contracts, corrected bindings, authority comparisons and local documentation links |
| [Numerical recovery](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/area_numerical_delivery_v1.json>) | Original registrations and exact small discharge restarts |
| [Original audit/trace](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/area_trace_delivery_v1.json>) | Original audit/model sources and preserved dependency traces |

The first [foundation check](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/area_foundation_delivery_v1.json>) failed because this document linked to that check's output before the checker wrote it. The receipt was retained and the subsequent check passed; the navigation above points to the passing v2 receipt. This was a documentation-publication ordering error, not a numerical failure.

## Next work and acceptance boundaries

1. Bind a small real lake/catchment pilot to exact current terrain, partition/validity, phase forcing, receiving-water datum and lake/port identity. Inspect the actual masks and coordinate support, including the Kethara exception, before treating summed cells as real area. No clipping or automatic exclusion is implemented. Resolve or explicitly refuse ambiguous edge cells. The polar and rotated area calls are ready for that reader; mask-fraction integration, streaming aggregation and production recovery are separate work.
2. Present the physical versus authored-atlas bed/rating alternatives and measured pilot costs before adoption. The [lake guide](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/LAKE_ACCOUNTING.md>) preserves the tradeoffs. Do not silently combine older adopted R71 climate with F80/F81 candidate terrain. Preserve R139, final control carry, original author rulings and exact visual approval.
3. Close input dependencies and migrate real hydrology consumers. Five immediate historical pilot inputs still lack original run-time hashes; present hashes cannot reconstruct them. Historical Kal Ushar structural/acyclicity checks and new small area/lake operators do not prove independent real water/storage closure or other continents' graphs.
4. Diagnose current annual/seasonal forcing and outflow deficits, separately retain soil/snow/groundwater/glacier states and actual losses, and propagate area/forcing uncertainty through the budget. R75-3's old ET lake exception remains numerical and explicit; its approximate annual deficit cannot choose a current source rate or seasonal distribution. Physical variable-area storage and drying still need separate contracts/operators/tests. Pressure migration (C01) remains open.
5. Connect the real terrain/water reader and repair/document participating C25/D43/seam7/glacial10 or tested successors with mandatory independent gates and model-specific recovery. The inherited medium runner remains **stale C23/D41/seam6/glacial5 with directory-based completion**. Do not launch it as repaired.
6. Stage 3 closes only when Cëaroi and a second world both pass imported map → semantic extraction → preview → exact author approval binding → topographic build → terrain/water reader without engine edits. Current component tests do not prove that workflow or the requested useful detail inside 5×5 km global / 2×2 km priority map windows.

The author source index is incorporated through [SOURCE_INDEX_APPLICATION.md](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/SOURCE_INDEX_APPLICATION.md>). No new installation, hardware/security change, reboot, stress test, source retirement, data deletion, upload or remote publication occurred. New finite-area checkpoint/restart and app/reboot recovery were not tested. Earlier small discharge recovery remains its own component proof.

## Reproduce

From the repository root, use the verified Python 3.13.9 executable (`python` below is shorthand) and fresh evidence names:

```powershell
python ChatGPT/model_update_review_20261009/tools/run_portable_tests_v1.py --policy ChatGPT/world_model/profiles/bounded_host_policy_v1.json --report ChatGPT/world_model/evidence/portable_fixtures_next.json
python ChatGPT/model_update_review_20261009/tools/verify_cell_area_delivery_v1.py --fixtures ChatGPT/world_model/evidence/portable_fixtures_next.json --expected-tests 147 --report ChatGPT/world_model/evidence/cell_area_delivery_next.json
```

The fixture launcher holds the common kernel serial lock and bounds the owned process tree. The area checker reads small saved evidence and independently reconstructs its declared samples. New evidence is exclusive; replay of older revisions requires their exact saved paths/source/profile identities in a separate directory, never overwriting the active package.
