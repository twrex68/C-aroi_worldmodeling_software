# Bounded Windows execution and legacy bindings

The foundation supplies a reusable supervisor and checkpoint journal. Read-only Cëaroi reference audits and a small configurable discharge-integral recovery pilot have run through them. Numerical terrain and climate solves have not been migrated. The [current handoff](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/HANDOFF_NUMERICAL_RECOVERY.md>) records package status and remaining work; [operator interfaces](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/REGISTRATION_AND_NUMERICS.md>) specify exactly what the numerical pilot proves.

## Ownership and limits

`windows_job.WindowsJob` creates a named Windows Job Object with aggregate private-commit memory, active-process, CPU-affinity and below-normal priority limits. It creates the requested executable suspended, assigns it to the job, then resumes it. Descendants remain owned by that job; closing the last job handle terminates its processes. No shell, PATH executable selection, inherited process handles or breakaway flag is used. These choices follow the [Windows Job Object documentation](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects) and [CreateProcessW contract](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessw).

This is a trusted-worker execution boundary, not a filesystem/network sandbox. Affinity limits which processors can run a job, not its total CPU seconds. The memory cap covers the Windows job's private commitment, not all machine RAM or the filesystem cache. Wall time, work-root logical bytes, free disk and directory-entry counts are polled. A writer can exceed those budgets between polls. Physical model workers must additionally bound each allocation and write; arbitrary uploaded code must not be executed through this pilot.

`JobLimits` requires finite positive budgets, a polling interval of 0.01–1 second, at most 16 attempts and at most 64 active processes. One invocation performs one attempt. Cancellation/time-limit interruptions may resume with unchanged dependencies and verified checkpoints. Worker, validation, disk and native failures stop further launches at that generation root. Diagnose the cause and prepare an explicit new generation; there is no automatic retry loop.

`ExclusiveRunLock` holds a Windows file handle with no sharing. The leftover lock pathname is harmless after process death; ownership is the kernel-held handle. Each immutable attempt start records a unique job name. Restart checks that a previous named job has no active processes before launching another tree. This avoids using stale PIDs as permission to kill unrelated processes.

## Dependency and completion interfaces

Call `supervisor.run_stage(argv, root, expected, bindings=..., dependency_roots=..., limits=..., gate_reader=...)` with a validated `StageContract`, explicit executable, root-relative bindings and a caller-supplied independent gate reader. Bindings cover exactly the declared `inputs`, `code`, `configuration`, `geometry` and `controls` identities. The executable itself must be in the signed code set. Declared files are hashed before launch and again after successful execution. Seeds, output-affecting arguments, physical parameters and relevant environment belong in the contract's dependency material.

The caller still has to discover that complete material. The supervisor does not infer dynamic imports, command semantics, undeclared reads or a full runtime lock from Python.exe and its DLL. Each production adapter must explicitly include them. The current pilot caps common numerical thread environment variables at one; that is only an additional resource precaution.

**Runner qualification lesson (18 October 2026):** a launch hold must precede both execution **and reuse** of an existing completion record. A recorded command-line path list is not a closed input set when producers select partition, L8, reference imagery, geometry or other data internally. Compare the exact source-checked input and runtime identity on restart, and require independent stage gates before a completion record can advance a dependent stage. The [LP runner audit](LP_REUSE_CHECK_2026-10-18.md) records the concrete medium-chain findings; its v5 candidate is held pending these checks.

`dependency_snapshot.json` is immutable. Each attempt produces `attempts/NNN-start.json` and, when the supervisor can finish, `NNN-end.json`. A killed supervisor leaves its start record intact. Worker artifacts live in `artifacts/`; the supervisor publishes `completion.json` only after verifying outputs, dependency identity and the independent gates. Existing valid computation is reused. Failed QA remains `COMPUTED_FAILED_QA`, is reusable computation and cannot advance dependents. An audit gate grants only audit completion, never physical or author acceptance.

Diagnostics are currently written by the trusted pilot workers, not general stdout/stderr capture. The supervisor records exit code, cause, elapsed time, logical output bytes, process accounting and applied limits. Every later production adapter must provide bounded logs and propagate child failures.

## Checkpoint interface and durability limits

`CheckpointStore(root, signature, max_blob_bytes=..., max_entries=...)` manages immutable content-addressed blobs and contiguous `commit-000001.json` records. `commit(raw, state, on_phase=...)` flushes the bounded blob, publishes it exclusively using a same-volume hard link, flushes/publishes the commit and reads the result back. `recover()` verifies the complete committed chain, signature, blob identity and sequence. Unknown, gapped or corrupt commits cause refusal. Uncommitted blobs and temporary files cannot advertise progress.

The numerical caller owns the state schema and independently validates recovered state. The fixture does this for its counters and every expected partial sum. A production array checkpoint also needs array/grid/phase/state schemas, algorithm version and independent semantic checks. Do not fall back silently to earlier scientific state after a corrupt committed checkpoint.

This NTFS publication path has process-interruption evidence. It has no directory-flush guarantee or completed whole-machine reboot/power-loss proof. It refuses unsupported publication rather than silently replacing the exclusive operation. No reboot was requested or performed.

## Evidence and failures retained

The final [test report](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/contract_tests_v12.json>) records 57 passing methods, including parameterized failure boundaries. The 12-chunk fixture computes an independently known sum. It proves exact recovery after owned-worker kills at blob-flushed, blob-published, commit-flushed and commit-published boundaries. Tests also cover supervisor-process death with worker/child handles signalled, cancellation, whole-tree timeout, corrupt checkpoint refusal, persistent attempt caps, competing launch locks, root/child memory denial, process-count refusal, soft disk limits, changed dependencies, unsigned executables and zero-exit red QA. Unicode/space paths and a real symlink escape fixture are included; none skipped. These are tiny mechanics fixtures, not a terrain run or measured atlas performance.

Historical failures remain alongside successful records:

| Record | Finding and repair |
|---|---|
| Tests v8 | A constructor loop variable overwrote the job-name argument. Fixed the variable; retained the failed source and report. |
| Tests v9 | An assertion treated raw Windows peak accounting as measured successful allocation. Also, active-process count reached zero before one process handle signalled, producing a cleanup sharing error. Keep raw and sampled counters separately; wait on owned handles before returning. |
| Tests v10/v11 | 55, then 57 passing methods. Later v12 covers the final packet source set. |
| Binding planner stop v1 | Refused Sironia's selected integrity v3 because only v4/v5 had been inspected. Reviewed its actual reads before extending the adapter. |
| Native planner fault | Windows recorded Python/`python313.dll` fast-fail `0xc0000409`; no inventory was issued. The cause remains undetermined. A single explicit diagnostic attempt passed. See the [observed event](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/native_fault_observation_v1.json>). |
| Supervised bindings v1 | All 183 declared byte/header checks passed, but a separate profile comparison caught my hardcoded elevation datum label. Preserve v1 as byte evidence; its typed elevation binding is unsuitable for use. |
| Supervised bindings v2 | Read the datum from the signed world profile and gate the comparison. All 184 declared references and profile comparisons pass. |

The raw `reported_peak_job_memory_bytes` counter exceeded the configured cap during refused large allocations. Its interpretation remains unresolved; it does not establish the successfully allocated peak. We retain it alongside `sampled_peak_private_bytes`, applied limits and the worker's success/failure diagnostics. Sampling can miss peaks. The positive fixture successfully allocated 64 MiB under its 128 MiB job cap; root and child 256 MiB requests were refused. [Windows memory-limit fields](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_extended_limit_information) and [private-memory counter semantics](https://learn.microsoft.com/en-us/windows/win32/api/psapi/ns-psapi-process_memory_counters_ex) inform this distinction.

`0xc0000409` is a [fast-fail exception code](https://learn.microsoft.com/en-us/cpp/intrinsics/fastfail?view=msvc-170). The observed event alone does not identify hardware, a package, compromised code or the original cause. Read-only host/runtime diagnosis remains required before heavy jobs. Actual Codex app interruption, host reboot and numerical model recovery remain untested.

## Actual Cëaroi audit and migration map

The original R71 adopted pass-1 records are present under the authorized cold-storage root `F:/Cearoi_archive/rf1_cold`. The supplied `COLD_MOVE_LEDGER_20261003.json` binds exact original paths to relocated files and member hashes. `tools/build_legacy_bindings_v1.py` accepts explicit project/cold roots, baseline, ledger, archive limit and fresh output. It resolves only the original path or that exact ledger relocation; it does not search for a latest version or adopt a substitute. Large arrays stay in place. Their hashes are streamed and headers inspected without loading payload arrays.

The [corrected bounded audit](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/jobs/legacy_bindings_v2/artifacts/bindings.json>) has 184 distinct assets: 143 on the project root and 41 on the cold root. It streamed 19,164,232,146 bytes, checked 325 authority comparisons over 137 assets, and bound 12 candidate terrain surfaces to partition/lake masks and three scalar field contracts each. Its 13 historical pass-1 generations include eleven continental grids, a world-island summary and forcing. The saved supervisor end records 17.19 seconds, zero active processes, a 256 MiB applied memory cap and two-CPU affinity. This audit time is influenced by caching and does not predict model time.

| Inherited read | Explicit binding and interpretation |
|---|---|
| F80/F81 integrity surface and recorded source/input list | Exact candidate surface, original R73 provenance and preserved code identities; numerical acceptance remains open. |
| Integrity v3/v4/v5 partition and protection reads | Named native partition, actual protection source and registration record. Water is `cls in {0,1,2} OR lake_id > 0`; land excludes water and class 3; class 3 is authored channel. These inherited meanings need a common operation-mask adapter. |
| Integrity routing floor | Exact experimental `l8_routing_20260924_v16_p2d_<slug>` input. Reproducing the candidate requires acknowledging that experimental dependency. It does not turn pass 2 into adopted hydrology. |
| R71 pass 1 | Exact old-geography records from the summary and relocation ledger. Never silently combine their grids with rebuilt terrain. World-island output is summary JSON, not a native flow grid. |
| LP crater outlet lookup | Explicit legacy `heights_v16_20260923_v12/lp_elev_v16.json` identity; coordinate functions still require migration. |
| Elevation datum | `planet_mean_sea_level`, read from the signed central profile; categorical mask fields have no vertical datum. |

The report explicitly sets `full_dependency_closure: false`. Immediate provenance and named implicit reads are verified; recursive source/data closure, native phase/vector hydrology schemas/units and implemented coordinate adapters remain open. Both adopted and candidate geography retain their distinct authority states. No authored control or numerical source was changed.

## Reproduce

Use the interpreter pinned in the repository environment guide. From the repository root:

```powershell
python ChatGPT/world_model/tools/run_contract_tests_v3.py --report ChatGPT/world_model/evidence/contract_tests_next.json
python ChatGPT/world_model/tools/run_legacy_binding_audit_v1.py --project-root . --cold-root F:/Cearoi_archive/rf1_cold --baseline ChatGPT/world_model/baselines/cearoi_p0_v2.json --ledger v3_new_world/modeling/registry/COLD_MOVE_LEDGER_20261003.json --work-root ChatGPT/world_model/evidence/jobs/legacy_bindings_next --generation-id legacy-bindings-next
```

The audit uses a 600-second wall budget, 256 MiB private-commit cap, two CPUs, four-process limit, 16 MiB polled output budget and one attempt. These limits were selected for streaming metadata inspection, not for terrain generation. Choose fresh report/generation paths when sources or dependencies change; completion and evidence cannot be overwritten. The active test runner v3 snapshots all packet Python sources and four profiles before execution and checks for mutation afterward. Snapshot sources are archival evidence, not modules to import from their hash-named directories.

Run the separate delivery verifier with explicit saved test and audit paths as described in the current handoff. It checks evidence, preserved sources, typed metadata, completion and documentation links; it does not repeat a 19 GB read or provide scientific acceptance.


## Terrain data retention, 11 October 2026

**Data preservation:** Keep all original inputs and versioned generated arrays, checkpoints, failed/superseded attempts and source/configuration provenance. [Retention policy v1](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_data_retention_v1.json>) and [integrity catalogue v1](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v1.json>) govern continuation. Verify prior saved bytes before each delivery. Arrays are managed local assets outside Git; this is preservation and integrity verification, not a verified independent backup.

Future long-running terrain producers must retain every published checkpoint in an immutable journal or versioned step files. Existing D46 stores a rolling latest state within each run; its separate reference/interruption/resume work directories are preserved, but earlier overwritten steps are not claimed as retained. Update and verify the successor before launching another long growth run. No cleanup or archive relocation is authorized.


## Immutable actual-driver checkpoint successor, 11 October 2026

The opt-in D47 candidate uses `saral_driver_growth_state_v2.py` and the existing tested `CheckpointStore` to preserve every published float64 growth state in a content-addressed, contiguous signed journal. Each state includes original pits, full convergence history and numerical diagnostics. The signature includes the scientific inputs, engine/adapter sources, chunk policy and relevant runtime versions. Recovery validates the complete journal and refuses changed signatures or a legacy rolling checkpoint; it never silently starts over.

On the actual registered 81 x 222 Saral core, [reference](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/saral_immutable_reference_v1.json>), [planned interruption](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/saral_immutable_interrupt_v1.json>) and [resume](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/saral_immutable_resume_v1.json>) retain states 25/50/75/100/125/150/175/200/220. The stop at 75 exits 86 intentionally. Resume copies its immutable journal into a fresh generation; the three copied records/blobs remain byte-identical and the final terrain, float64 state, pits, history, numerical records and convergence equal the uninterrupted run. The accepted 807 fixed bank/water cells remain exact. This proves core growth/resampling recovery, not whole-component fits, later stages, a host power-loss guarantee or full-chain restart. D45/D46 original evidence remains unchanged.

[Preservation catalogue v3](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v3.json>) supersedes v2 for the next comparison: all 401 former assets unchanged; 432 current assets, including 84 checkpoint blobs and 282 NPY/NPZ containers. The two bound original inputs match. Large binary assets remain managed local files outside Git; independent backup has not been verified. All subsequent production steps must retain their own immutable intermediate state and obey the existing one-CPU / 256 MiB / 120 s serial policy.


## Receiving migration and audit-runtime incident, 11 October 2026

Contract v57 binds C28/glacial v14 and a separate 26-cell receiving-only seal mask. Native protection is not cleared globally. Only the exact matched receiving control pack may use the additional domain. The current six-feature pack and diagnostic operator evidence are not full-source or full-glacial completion. Continue through the existing serial supervisor and immutable checkpoints after the runtime diagnostic below.

The read-only Python preservation audit intended as v4 crashed before publication. Windows records python313.dll access violation 0xc0000005; evidence/carrand_preservation_native_fault_v1.json retains the observation. No cause is established and no process remains live. The independent PowerShell/.NET audit v5 passes all saved-file hashes and both original inputs, without retrying Python or changing its installation. This verifies retained data, not host stability. Diagnose the incident using bounded read-only evidence before more numerical launches. Do not automatically retry a failed generation, attribute the event to hardware, or replace the pinned runtime silently.

## Complete receiving pack and bounded runtime continuation

Contract v58 binds four immutable NPZ/JSON parts covering all 3,941 receiving features. The eight new jobs, including one preserved size refusal and four successful export parts, retain the original one-CPU/256 MiB/120 s policy. The explicit post-fault import/JIT/profile diagnostic passed; the old crash cause remains unknown. Catalogue v6 is the next retention baseline (440 assets, all 435 previous assets unchanged).

C29/glacial15/helper3 and the complete-pack reader remain opt-in candidates. A whole-network crop must supply complete feature terrain context for the depth cap and monotonicity operations. The new guard refuses missing context before old edge clamping; it is not a proof of tiled equivalence. Do not silence it by clipping points, dropping branches, resetting upstream minima or reusing historical elevations as current terrain. Preserve exact source/pack signatures, the 26-cell mask and all original native protection. Current whole-component source/driver work remains next; no production-wide launch is authorized by these component checks.


## Complete contact-mountain source preparation

Contract v59 binds exact component membership, complete source domains, whole-native lone-cluster membership and fjord geometry. All jobs used the unchanged serial limits; two normal failed checks were diagnosed and retained as separate generations. Source windows are not independently draining driver tiles. Complete actual group boundaries before growth/fitting, and do not infer current summit safety from original source extrema or the initial fjord height bound. Catalogue v7 is the next retention comparison: 449 assets, with all 440 prior assets unchanged and nine new arrays bound.


## Actual contact source prefix

Contract v60 binds fresh source fields through the original stamp/fabric/start/fjord/lone equations. Native noise moments and family warps replay old windows exactly; no cropped normalization is used. Fifty-one independent checks validate the retained prefix, including exact overlap and full-component mountain equations. Do not feed these before-island fields to Stage D: island/pass rules, final blending/base rise, lake-ID migration and current datum carry remain. Catalogue v8 is the next retention baseline (462 assets, all 449 previous assets unchanged). All eight jobs passed at the existing serial limits.


## Contact source finishing and retained stage dependencies

Contract v61 binds original complete-island/pass assignments and certified source interiors through final family blending and R135 stamp-base rise. Thirty-seven independent checks reproduce actual source operators and retain all three complete target mountains. Expanded raw eligibility certifies every base-rise donor without changing the output footprint. Thirty-eight released-pass starts exceed copied source ceilings; the actual isolated D47 guard reconciles them, while the full driver/pass-shape proof remains required. Current lake-ID/datum carry and complete driver groups are next. Ten jobs ran serially (seven passes; two source-finishing refusals and one verifier memory refusal retained); no native fault or policy change. Catalogue v9 is the retention baseline: 470 assets, all 462 prior assets unchanged. These cores are not driver-ready terrain.


## Current contact source carry and driver context survey

Contract v62 binds separate current lake/flowing-body identities, physical water/beds and source land datum carry for 384,908 native cells. The actual C29 boundary runs in two serial jobs; 75 independent checks pass. Exact latest native plain controls and 5,334 dry-shore minima survive. Original IDs/reference and all relative source fields are preserved. The actual D47 initial group survey shows both target growth groups reach unknown support; a local tile also crosses unknown cells. Complete driver/pass/fitting context must be acquired before growth. Seven jobs pass without policy changes or native faults. Catalogue v10 preserves all 470 prior assets, with 476 now bound. This is source proof, not final terrain or hydrology acceptance.


## Whole-native driver-support preparation

Contract v63 retains exact whole-native lone and nonmain-land masks/remaps and complete membership for all eight LP rough regions. Refinement removes 3,769,954 cells introduced by coarse support bounds; the three contact mountains remain in a conservative northern initial group of 2,535,413 dilated cells (2,383,913 possible source cells). Twelve independent monolithic topology and whole-native packing checks pass. Actual pass preparation, exact source eligibility, full fit-group support, expanded source fields and growth remain; the 7,797,448-cell buffered rectangle is not a driver-ready tile. Eight serial jobs pass without a policy change or native fault. Catalogue v11 binds 485 retained assets, all 476 prior assets unchanged.


## 11 October continuation: full-native pass and island membership

Current contract v64 / audit SI-116 through SI-119 records eight serial bounded jobs. Source-pass decisions and positive island/upland membership are resolved. Held driver-pass effects are excluded from the northern contact group, including absorbed pockets. The refined upper mask remains a support envelope, not a final driver tile. Continue numeric source fields, raw stamp/margin positivity, exact hole support and complete fitting groups. The island v1 provenance gap was repaired by a transform-bound v2 replay, with every NPY member unchanged; both runs remain retained. Preservation catalogue v13 binds 498 assets and supersedes v12/v11 for future delivery checks. All prior arrays remain unchanged. No visual decision is pending and no growth job is live.


## 11 October continuation: complete source group and smoothing support

Contract v65 / audit SI-121 through SI-124 binds ten terminal passing bounded jobs. Exact holes, original island recipe choices, pre/post-pass ownership and every nearest source-pass donor are retained and independently checked. Initial upper support is unchanged after replacing hole rectangles with exact membership. Its 28 directly intersecting fitting groups connect through the driver 15 km spread to 51 whole source groups (5,069,775 cells); the exact graph and packed membership are saved. Forty-four independent checks plus the nine-check support survey pass. This is source support, not final prepared-domain or full-driver completion. Continue expanded numeric fields and whole growth/fitting dependencies under unchanged limits. Catalogue v14 preserves all 498 previous assets and binds 509 total. No numerical job is live and no visual decision is pending.

## 12 October continuation: complete range source prefixes

Contract v66 / audit SI-125 through SI-129 retains all 11 range prefixes (2,075,984 cells) and 21 whole component bases. Geometry/base/numeric verification passes 157 checks. Nineteen bounded jobs passed; the pre-run native fault and the normal allocation-refused verifier remain recorded. A fresh runtime probe and explicitly versioned continuation passed, as did the memory-corrected verification. No job is live, no visual decision is pending, and catalogue v15 verifies all 509 prior assets unchanged (542 total). Continue source margins/holes and remaining numeric passes under unchanged limits before actual D47 growth and final carving. The range arrays are before hole smoothing/base rise/current datum carry; they are not runnable final source.

## 12 October continuation: complete margin and enclosed-gap source

Contract v67 / audit SI-130 through SI-133 retains 698,576 margin/gap source cells, complete original donors/textures and the exact enclosed-gap/range smoothing patch. All 44 independent checks pass; all 18 serial bounded jobs are terminal and passed without a new runtime incident. Catalogue v16 verifies 542 prior assets unchanged and ten new arrays (552 total). No visual decision is pending. Continue initial source-positivity closure using the measured 14,820 raw margin zeros and exact later upland/pass precedence, then remaining complete numeric source and actual driver/growth/carving. Current datum carry leaves source u/protect/lem_extra unchanged by code inspection; expanded numerical carry still remains.

## 12 October continuation: initial source and northern growth membership

Contract v68 / audit SI-134 through SI-137: complete initial source membership resolves all zero-margin cases (240 overridden; 14,580 excluded). Current approved water removes four additional northern cells. The target group is closed at 2,383,909 movable cells; 24 independent checks pass. Five jobs passed; the diagnosed class-11-hole omission and refused monolithic-EDT allocation are retained with explicit corrected versions. Catalogue v17 verifies 552 prior assets unchanged and five new arrays (557 total). Continue full numeric source/pre-growth construction and 51-group fitting dependencies; serialize the four physical water controls into the actual source assembler before growth. No job is live and no visual decision is pending.

## 12 October continuation: complete raw lone/hill source fields

Contract v69 / audit SI-138 through SI-142: every raw class-5/6 cell now has complete whole-component statistics and numerical prefix fields (1,349,448 cells; 252 lone and 2,223 hill components). Fifty-nine independent checks pass. Thirteen bounded jobs succeeded; one null-profile failure is preserved with its four draft profiles and corrected v2 configurations. Catalogue v18 verifies all 557 previous assets unchanged and nine new arrays (566 total). Record 290 inherited raw start/ceiling cases for reconciliation after later overrides, retaining the actual D47 ceiling guard. Next: expanded upland/source assembly and current fixed-water controls, numerical driver preparation and whole-group fitting, then growth/carving. No job is live and no visual decision is pending.

## 12 October interim runtime stop during full fjord source construction

Full source-mask export and independent verification passed. Fjord numerical batches 1-9 were built; batches 1-8 were independently verified. The part-9 verifier parent suffered a native access violation during AST dependency discovery before run() created a work directory or launched a worker. The sequence stopped before parts 10-12. Exact Windows events and the faulthandler location are retained in evidence/carrand_fjord_native_fault_v1.json; no Carrand Python process remained. Root cause is unresolved. Preserve all outputs; do not automatically retry. A fresh bounded diagnostic and an explicit versioned startup change are the next recovery assessment, without changing Python or the resource policy. Contract v69 remains the last completed checkpoint.

## 12 October continuation: complete fjord source and bounded runtime recovery

Contract v70 / audit SI-143 through SI-147 supersedes the interim runtime stop as the current checkpoint. All 4,167,292 initial fjord source cells and all 252 whole-mountain summit targets are retained; 124 independent terrain checks pass with zero numerical differences. No summit requires raising under the fjord rule. The parent AST-discovery native fault remains undiagnosed and preserved. A six-check bounded diagnostic and an explicit v2 launcher with frozen source manifests passed; unchanged numerical workers completed the remaining batches. All 29 bounded jobs are terminal and passing under unchanged limits. Catalogue v19 verifies 566 prior assets unchanged and 18 new arrays (584 total). Continue remaining upland/region/island numerical fields and source assembly, fixed-water carry, actual driver preparation, whole-group fitting and growth/carving. No job is live and no visual decision is pending.

## 12 October continuation: complete lone-upland source fields

Contract v71 / SI-148 through SI-150 binds all 671,854 eligible lone-upland cells and all original numerical fields. Seven bounded jobs and 45 independent checks pass; all measured differences are zero and the global normalization maximum is recovered. No new native fault occurred. Catalogue v20 verifies all 584 previous assets unchanged and four new arrays (588 total). The v70 rounded maximum-distance diagnostic is corrected from original fractional evidence; no numerical array changed. Continue regional/island numerical source, final source assembly/current fixed-water carry, D47 preparation, whole fitting groups and actual terrain growth/carving. No job is live and no visual decision is pending.

## 12 October interim runtime stop during regional source verification

All ten regional numerical batches are built; independent batches 1-5 pass. Verifier 6 aborted in the parent during SciPy import, before bounded run()/worker creation: Python reported _PyEval_EvalFrameDefault: Executing a cache, and Windows recorded ucrtbase.dll 0xc0000409. Exact events and trace excerpts are preserved in carrand_regional_runtime_fault_v1.json. No Carrand Python process remains. This is the fourth native/fatal incident; the cause remains unknown. Stop numerical launches pending a fresh bounded diagnostic and explicit launcher change. Investigate worker-only heavy imports and an empty bytecode-cache prefix with writes disabled; do not modify the installed runtime or claim a cause from that mitigation. Contract v71 remains the last completed checkpoint.

## 12 October continuation: complete regional source and isolated runtime recovery

Contract v72 / SI-151 through SI-155 supersedes the interim stop as the current checkpoint. All 1,903,615 regional cells and 252 whole mountain targets are retained; 179 independent terrain checks pass within their original tolerances. One 30-cell component receives the existing regional prominence floor. The parent SciPy-import abort is preserved and undiagnosed. A seven-check bounded diagnostic and explicit v3 worker-only import/cache-isolation launcher passed, followed by all remaining numerical checks. Twenty-five successful jobs are terminal under unchanged limits; the normal packing refusal and parent abort remain separate. Catalogue v21 verifies all 588 prior assets unchanged and 13 new arrays (601 total). Continue island numerical fields, source assembly/four physical fixed-water controls, D47 preparation, whole-group fits and actual growth/carving. No visual decision is pending and no numerical job is live.

## 12 October continuation: complete island numerical source

Contract v73 / SI-156 through SI-159 records 45 legacy and 65 built plateau islands (857,400 source cells); 59 other selected plateau bodies retain their prior source ownership. Twelve bounded jobs and 80 independent checks pass with zero measured numerical difference. Catalogue v22 preserves all 601 previous assets and six new arrays (607 total). No new runtime incident occurred. Continue complete source assembly in original C29 order, exact source-pass donors, final family blend, whole base rise/current datum/four fixed-water controls, then numerical D47 preparation, whole-group fitting and growth/carving. Preserve prior upl_mean through the legacy island pass. No job is live and no visual decision is pending.

## 12 October continuation: assembled source through base rise

Contract v74 / SI-160 through SI-164 binds the reusable native source readers, complete background family raster, all 47 exact source-pass connections and seven finished source cores. Six jobs pass; 266 independent checks are exact. One ordinary JSON-reporting failure and a pre-worker name-collision refusal are preserved, with the old verifier restored byte-for-byte. Catalogue v23 retains all 607 prior assets and 11 new arrays (618 total). Continue current individual datum/four fixed-water carry and complete driver/fitting support, then actual D47 preparation, 51 whole groups and growth/carving. The complete pass set has 856 starts above copied ceilings before the later D47 guard. No numerical job is live; no decision is pending.

## 12 October continuation: complete northern movable source

Contract v75 / SI-165 through SI-169 binds all 2,383,909 movable source cells in 96 tiles, four fixed-water source cells and the restored full registered raise transition. Twenty-eight jobs pass; two ordinary failures are retained. Reuse source readers v2 with saved exact pass starts to avoid the 120 MiB noise-lattice allocation. Catalogue v25 preserves all 618 prior assets plus 101 new arrays. Full driver background/boundary fields, whole fits, growth/carving and hydrology remain; no visual decision is pending and no job is live.


## 12 October continuation: full-group resource decision

Contract v76 / SI-170 binds the exact 7,746,264-cell northern driver tile and proves that its mandatory inputs/geometry exceed the original 256 MiB cap. A scoped 4 GiB memory / 128 MiB-output pilot is proposed, not active. Keep the original policy until explicit author choice. No full solve was launched; v75 source and catalogue v25 remain intact.


## 12 October continuation: approved geometry pilot and complete northern native source

Contract v77 / SI-171 through SI-174 records author approval of 4 GiB / 128 MiB, a passing full native geometry pilot, and every native source cell saved and independently verified. All 42 ordinary background exports passed, including accepted fixed-island source classification. Catalogue v26 preserves 888 assets. Actual fine resampling needs 22,995,828 model cells; original-body allocation witnesses prove a 4.6873 GiB lower bound before runtime/buffers. The growth journal still has its internal 8 MiB blob limit. A concrete 8 GiB / 256 MiB policy is proposed, not active; author choice pending. No job is live or full terrain grown. Reuse the complete native source; finish D47 numeric preparation and global fits, checkpoint adaptation and the actual bounded growth/recovery proof after resource resolution.


## 12 October: resource ceiling resolved and driver preparation advanced

Contract v78 / SI-175–178 binds the author-authorized four-core / 12 decimal GB policy, retains serial 120-second jobs and 128 MiB output, and records exact fresh-process checkpoint recovery. Twelve successful jobs, one retained ordinary inventory failure and one pre-job setup error; no new native fault. The complete source has exact selected-group ownership; eight original full-sheet-normalized driver input fields are saved. Preservation v27: 910 assets / 945109857 bytes, all producer-bound; all 888 earlier assets and both original inputs unchanged. No job remains live. Continue full-context driver preparation, current-water/island precedence and inside-operator floor enforcement, then full resampling and the first actual whole-group growth/checkpoint measurement. No CPU/RAM approval remains pending.


## 12 October: complete fine-grid inputs; first full step reaches wall limit

Contract v79 / SI-179–185: native preparation and all 22,995,828 fine-grid cells verified. Current physical water/island flags corrected without source changes. Conservative model-cell floors prove all 1,555 native shore minimums through the original return operator; compiled active-floor recovery is exact on a small witness. First whole-group step: 120-second timeout, 6.568 GB peak, no completed step or checkpoint, zero active processes and unchanged inputs. Retain current policy until the scoped 600-second proposal is answered; do not request CPU/RAM again. Catalogue v28 preserves all 979 assets, including failed attempts; all 910 prior assets and both original inputs remain exact. Full evolution and hydrology are unfinished.


## 12 October: ten-minute limit active; complete-grid recovery and continuation verified

Contract v80 / SI-186–189: 600-second / four-core / 12 decimal GB / 256 MiB scoped limits approved. Full northern steps 1 and 2 pass, with exact fresh recovery and immutable journal segments. Catalogue v29 verifies all previous assets and new checkpoints. The pinned serial chain covers inherited steps 3–300 and stops without retry at the first failure. Read evidence/carrand_northern_growth_chain_v1/START.json, per-step RESULT files, STOPPED.json or COMPLETE.json before any continuation; never duplicate a running chain. COMPLETE means raw growth, not completed terrain or hydrology. All later fits, final local ceiling checks, terrain joins and hydrology remain.


## 12 October: serial growth active; exact native return prepared

Contract v81 / SI-190–192 records source-only preparation of the original float32-delivery return and its full-cell verifier. Numerical proof remains queued behind the active controller. Observe controller PID from its START record and confirm the live process before waiting; inspect STOPPED/COMPLETE/results before any next launch. Whole fitting needs 51 source groups, 37 with bounds outside the current tile. All 997 prior retained assets and both originals rehash unchanged. Do not confuse prepared code or partial return checks with finished terrain.


## 12 October: exact return proof passed; serial growth resumed

Contract v82 / SI-193–195: the original intermediate float32 rounding is now included and all native shore-floor bounds pass on the limiting surface. The actual fit membership contains 28 of 51 required source groups; complete external preparation/growth still precedes whole fits. Controller PID 51192 resumed after step eight, both proofs and stable catalogue v30 (1,011 assets, both originals unchanged). Check the process start identity and chain terminal/result records before any launch. Do not overlap jobs or replace held context with invented grown group data.


## 12 October evening: complete source-fit dependency inventory

Contract v83 / SI-196–198: source dependency mapping and independent verification pass. Four apparent missing members equal existing approved Falls water; 2,949,664 nonfixed source fit members remain in 66 other initial erosion regions. Region 12 has no held-pass contacts and a prepared, unexecuted source planner. Preserve exact source/current-datum context before D47 preparation. Controller PID 51192 resumed after the serial proof slot; always check its actual live handle and terminal records before launches. Catalogue v31 covers 1,019 unchanged/bound assets and both originals through step eleven, not later changing work directories. This remains preparation and raw growth, not final terrain or hydrology.


## 12 October evening: region-12 complete source preserved

Contract v84 / SI-199–201: all 96 source tiles and assembled region-12 arrays pass coverage, physical-control, source-ownership and shared-field checks. The next five queued context exports cover 832,048 cells; complete nonlocal operators remain unproven and no additional erosion is ready. The original controller resumed after step thirteen and the serial preparation slot. Catalogue v32 covers 1,122 bound assets and both originals, excluding subsequent live outputs. Confirm the actual live PID/start and terminal records before any numerical launch.


## 12 October evening: region-12 native driver preparation verified

Contract v85 / SI-202–205: complete context, expanded water-donor closure, eight exact full-sheet noise fields and both original D47 preparation halves pass. Thirty-two independent checks certify native preparation; preserve 27 source-owned minimum-height constraints in subsequent finer-grid conversion. Two bounded failures and one pre-job setup error are retained with fixes. Catalogue v33 verifies 1,178 assets and both originals through northern step fifteen. The same northern controller resumed; confirm its actual process identity and terminal records before any next numerical launch. Region-12 fine resampling, growth, whole fits and remaining terrain/hydrology remain.


## 12 October evening: region-12 fine grid and two actual growth steps verified

Contract v86 / SI-206–209: 11,842,614 fine-grid cells replay the original driver inputs exactly; 200 model bounds protect 27 native floors through the exact rounded return. First full step, fresh complete-state recovery and a contiguous second step pass. Region-12 step three is prepared, not executed; 298 raw steps remain. The original northern controller resumed after step seventeen. Catalogue v34 covers stable regional data through step two and northern data through step seventeen. Confirm live process identity and terminal records; keep jobs serial. Other dependencies, whole fits, final terrain and hydrology remain.


## 12 October evening: complete region-143 source and original pass geometry verified

Contract v87 / SI-210-213: 3,125,178 source-buffer cells and 118 held-pass geometry arrays retained. All 695 source checks and 46 geometry checks pass. Four of thirteen candidates have shaped geometry; eight small and one no-flank skip follow original rules. Saddle application and actual erosion ownership remain pending. Original northern controller resumed after step nineteen; Region 12 remains at two steps. Catalogue v35 verifies 1,270 assets / 4,703,500,626 bytes and original inputs. Policy: 600 seconds per job, four cores, 12 decimal GB, 256 MiB output, serial, one attempt, no automatic retry. Continue complete preparation and exact checkpointed evolution before whole fits, final terrain and hydrology.


## 12 October evening: Region 143 saddle heights and slopes applied and verified

Contract v88 / SI-214-217: original full-sheet pass textures, 2,500 certified mountain donors and the unedited saddle block produce 1,399,172 post-saddle selected cells. All 30 application checks and 54 independent checks pass. Fixed water and shore constraints remain preserved. Catalogue v36 verifies 1,281 assets / 5,132,773,726 bytes. The same northern controller resumed after step twenty-one. Continue complete transient preparation with the new held/released masks, then final ownership/fine-grid proofs and exact checkpointed growth. Other fit dependencies, whole fits, final terrain and hydrology remain. Scoped policy stays 600 seconds / four cores / 12 decimal GB / 256 MiB, serial, one attempt, no automatic retries.


## 12 October: author extends scoped jobs to 30 minutes

Contract v89 / SI-218-222: approval v4 and policy v4 change only wall_seconds from 600 to 1800. Use launch_carrand_scoped_worker_v5.py with newly bound profiles; old immutable profiles retain their historical limits. Four cores / 12 decimal GB / 256 MiB output, serial jobs, one attempt and no automatic retry remain. Exact northern step 24 passed. Controller v2 continues from it, with cooperative between-step holds. Old held controller 51192 was safely retired, not resumed. Catalogue v37 verifies 1,306 assets / 5,594,996,516 bytes. Region 143 source-context part 3 correctly refuses one omitted Carrand pocket cell; the six-cell prior Carrand assignment is located, but physical repair remains. The PowerShell setup native fault, diagnostic pass, partial outputs and ordinary guard refusals are retained. No native-fault cause or overall host stability is claimed. Continue via the current handoff.


## 12 October: Region 143 native preparation verified

Contract v90 / SI-223-227 binds the pocket repair, full nonlocal dependency proof, eleven saved original noise inputs, native preparation and actual fine geometry. Policy v4 remains unchanged. Northern controller v2 is held after step 30 only for the stable delivery, then resumes through its exact RELEASE record. No worker was interrupted. Region 143 needs fine-input null-floor handling and post-saddle ownership before actual 600-step growth. Catalogue v40 preserves 1,358 assets including all failed attempts.


## 12 October: serial Region 143 continuation before northern resume

Contract v91 / SI-228-231. Region 143 has two actual verified steps on its 4,972,220-cell grid and exact recovery. The new regional controller starts held for delivery, then runs 3-600 under unchanged policy v4. Northern controller 28784 stays held after step 31 until the regional chain completes successfully. Never independently release the northern hold during regional work. Both chains preserve all checkpoints, stop on failure and support cooperative between-step holds. Catalogue v41 verifies the stable 1,371 assets; later active output is excluded until catalogued.


## 12 October: native Saral land priority in Region 121

Contract v92 / SI-232-235: complete source export and independent verification preserve bank/valley targets and explicit fixed inner-bank routing. Region 143 is held at 13/600 for delivery; release only its carrand_region121_source_v1 hold to resume 14. Northern stays held at 31/300; Region 12 stays 2/300. No native fault, retry or new terrain decision. Catalogue v42 covers this stable checkpoint; later growth outputs require a fresh audit.


## 12 October: Region 121 contextual held passes verified

Contract v93 / SI-236-240: all six contextual held passes and independent replay pass; selected erosion ownership is 1,051,769 cells. Expanded source metadata has an explicit independent correction companion. Region 143 is held at 22/600 for delivery; release only carrand_region121_saddles_v1 to resume 23. Northern stays 31/300 and Region 12 stays 2/300. Catalogue v43 preserves both failed attempts and all corrected arrays. Six outer-context parts and full Region 121 driver preparation remain. No geography question or policy change.


## 12 October: Region 121 full native preparation verified

Contract v94 / SI-241-246: complete context, expanded nonlocal operands and original D47 preparation pass. Retain explicit bank protection and float64 native targets in context reader v3 and preparation v3. Region 143 is held at 41/600; release only carrand_region121_context_v1 after delivery to resume 42. Northern remains 31/300; Region 12 remains 2/300. Catalogue v44 includes all failures, outputs and original inputs. Next: actual fine-grid geometry/resampling, Region 121 growth and recovery.


## 12 October: Region121 fine grid and dry-bank correction verified

Contract v95 / SI-247-250. Source v48 prevents fixed dry-bank outlets in all five tile branches. Full5,000,246-cell fine grid passes50 checks with only18 outlet flags changed. Use fine_verified_v3 for first growth/recovery. Region143 held52/600: release only carrand_region121_fine_v1 after delivery to resume53. Northern stays31/300 and Region12 2/300. Catalogue v45 preserves every array and failed attempt.


## 12 October: Region 121 full growth and recovery verified

Contract v96 / SI-251–254. Two full erosion steps preserve all fixed banks and exact float64 history. Child controller 40604 waits for RUN_RELEASE after delivery, then runs 3–600 serially and releases Region143 at58. Regional then releases northern at32 after its completion. Do not release parents independently; use child boundary holds for intervening numerical jobs. Catalogue v46 preserves all evidence.


## 12 October: all remaining numeric sources verified

Contract v97 / SI-255–258. All 63 smaller fitting dependencies have separate verified numeric sources. Driver context, nonlocal preparation and growth remain. Region 121 controller 40604 is held at 23; release only carrand_remaining_sources_v1 after delivery to resume 24. Parent regional and northern holds stay intact. Catalogue v47 preserves every source array and checkpoint.


## 13 October: complete smaller-region context and noise operands

Contract v98 / SI-259–263. All63 context surveys, original preparation requirements and eleven full-sheet noise recipes are retained. See exact gate results before preparation. Region121 is held41; release only remaining_context_v1 after delivery to resume42. Parent holds remain. Catalogue v48 covers every new array and checkpoint.


## 13 October: all smaller-region native preparations verified

Contractv99 / SI-264–268. All63 native preparations and registered geometry pass. Working grids and growth remain; Region66 has four movable floor constraints. Preservation audit parser incident retained; dictionary-reader auditv27 passes unchanged integrity gates. Cataloguev49 retains every array and Region121 checkpoint42–74. Release only remaining_preparation_v1 after delivery to resume75; parents remain held.


## 13 October: working grids complete; full smaller-region erosion underway

Contractv100 / SI-270–274. All63 working grids verified; Regions66/7 completed300 steps; checkpointed/uninterrupted Region66 exact. Child controller40240 awaits RUN_RELEASE after delivery, then finishes61 regions and alone releases Region12194. Parent holds remain until successful child completion. Cataloguev50 retains all arrays and histories.


## 13 October: numerical continuation held after native metadata fault

Contractv101 / SI-275. Controller40240 remains initially held and has an explicit native-fault hold. RUN_RELEASE absent; parents unchanged. Preserve all completed numerical work. Diagnose the direct metadata runtime in a new bounded attempt and complete stable delivery before releasing any numerical work. Root cause remains unverified.


## 13 October: bounded metadata diagnostic passed

Contractv102 / SI-276–277. All3806 assets and1820 metadata files pass in the owned runtime; root cause remains unverified. Finish bounded publication and commit before releasing the exact child native-fault hold and RUN_RELEASE. All parent holds and numerical sources remain unchanged.


## 13 October: full prepared fitting membership verified

Contract v103 / SI-278–279. All 67 preparations and 51 group memberships are independently verified; four source-plan exclusions are approved water. Regions 66, 7 and 5 completed 300 steps. Controller 40240 is held at Region 16 for bounded metadata delivery and a local commit, then resumes its 60 remaining regions. Source pins, parent holds, resource limits and no-retry rules remain intact. Catalogue v51 preserves all 3,813 assets. Exact release/terminal receipts govern live state.


## 13 October: original native returns verified

Contract v104 / SI-280–281. Regions 66, 7, 5 and 16 have complete verified native returns. Controller 40240 is held at Region 38 for bounded delivery and local commit, then continues59 smaller regions. Preserve every parent hold until its controller's completion. Catalogue v52 retains all assets. Exact release/terminal receipts govern live state.


## 13 October: replacement serial controller after held-process loss

Contract v105 / SI-282–283. Old controllers are absent; old holds remain history. New controller10996 uses carrand_continuation_chain_v1, an initial exact START-bound RUN_RELEASE and cooperative next_task acknowledgments. It continues59 small regions and four larger schedules from verified checkpoints, with no numerical retry. Preflight revalidated all3823 assets, sources and eight checkpoint states. Boundaries, stop records and actual process identities govern live status.


## 13 October: recovery after observed host reboot

Contractv106 / SI-284–285. Controller10996 is absent after an unexpected Windows reboot. Region38 is complete; Region42 v2 has three retained zero-filled setup records and no published work. Recovery checks all3829 assets and nine growth states. New controller21780 / carrand_continuation_chain_v2 continues58 small regions and the four large schedules after exact initial release. Fresh v3 setup and controller records flush bytes before publication; profile bytes are flushed before numerical launch. No power-loss or host-stability guarantee is claimed. Old controller records and damaged setup remain historical; never overwrite them or retry them automatically.


## 13 October: complete prepared spread support

Contractv107 / SI-286. Seven small regions complete. Controller21780 acknowledges HOLD_prepared_spread_v1 before Region29; release only that hold after delivery/commit. Original full-grid fitting spread and independent cropped verification agree at every prepared member. This stage supplies the saved denominator and support, not completed terrain fitting. Continue56 small regions and the four large schedules; sources and limits unchanged.


## 13 October: complete core fitting fields and nine native returns

Contractv108 / SI-287–288. Controller21780 is acknowledged before Region27 under HOLD_core_fit_fields_v1. Complete raw core fields are verified at all51 groups and5,069,771 cells; five incremental native returns are disjoint from the previous four. After delivery/commit, release only this hold and continue54 small regions and four large schedules. All sources, checkpoints, failed setup evidence and author decisions remain preserved.


## 13 October: plateau-following inputs

Contract v109 / SI-289. Controller21780 is acknowledged before Region104 under HOLD_fit_followers_v1. Follower fields and original10-km operator probes pass independent verification. After delivery/commit, release only this hold and continue49 small regions and four large schedules. Full Windows FILETIME identity comes from Get-Process; CIM CreationDate is rounded and must not be used for an exact100ns comparison.


## 13 October: complete-component inventory

Contract v110 / SI-290. ACK_postfit_context_v1 holds controller21780 before Region58. Complete component selection and composed43-pixel texture support independently verified;63,587 missing source-context cells remain explicit. After delivery/commit, release this hold and continue36 smaller regions plus four larger schedules. Numerical jobs remain serial under policyv4; no erosion job was interrupted or repeated.


## 13 October: texture source coverage and native returns

Contract v111 / SI-291. ACK_texture_source_v1 holds controller21780 before Region34; release after final delivery/commit. All41 completed original smaller regions have verified native returns.63,587 missing texture source cells are retained and verified.59 additional candidate growth components require separate admission; never patch the running controller's pinned plan. Continue22 original small regions and four large schedules serially under policyv4.


## 13 October: additional texture source admission and completed original small returns

Contract v112 / SI-292. All63 original smaller regions have verified native returns. All59 extra donor source components are admitted and retained; wider context/preparation/erosion are pending. The failed no-saddle context check and read-only PowerShell native fault remain explicit records. Bounded recovery passed. Controller21780 stays held before Region121 step115 until final delivery/commit, then RELEASE_texture_admission_v1 resumes its unchanged larger-region queue. Policyv4 remains1800seconds,4 affinity slots,12,000,000,000-byte memory,serial numerical jobs,oneattempt,stoponfault.


## 13 October: complete texture contexts and command-runtime workaround

Contract v113 / SI-293. All59 raw and post-saddle context arrays are preserved and independently verified. 35 pass measured spatial gates;24 water-donor and two whole-hill/contact-halo closures remain, as do original noise/global group operands. Controller21780 is held before Region121 step131 until final delivery/commit, then RELEASE_texture_context_v1 resumes the unchanged queue. After the PowerShell CLR setup fault, use file-based Python commands via the existing cmd.exe; do not infer the underlying fault is fixed. Await setup completion before dependent launches. Policyv4 remains1800seconds,4 affinity slots,12,000,000,000-byte memory, 268,435,456-byte output,serial jobs,one attempt and stop on fault. No host configuration change is authorized by this workaround.


## 16 October: additional inputs delivered and idle-controller recovery

Contract v114 / SI-294. All59 spatial contexts and all11 original noise operands are saved and checked. Actual preparation, context-adapter validation, working grids and erosion remain. Requirementsv1 and extension-exportv1 stopped on diagnosed legacy identity-format mismatches; corrected fresh v2 attempts passed and all evidence is retained. Controller21780 is absent after an acknowledged idle boundary; cause unknown. Recovery checked all5654 assets and four journals. Replacement21708 waits before Region121 step145 until final delivery/commit, then chainv3 RUN_RELEASE resumes its unchanged large queue. Old chainv2 hold is retained. Policyv4, data retention and stop-on-fault remain unchanged.


## 16 October: all59 additional native preparations verified

Contract115/SI-295. Primary and secondary batches plus independent verification pass;59 regions,28,670 owned cells,5,889 independent checks. Every new region inherits600 growth steps. Working grids/resampling, recovery, erosion and native returns remain. Controller21708 completed Region121 through157 and is held before158. Final delivery/commit precedes chainv3 RELEASE_texture_preparation_v1. The setup prerequisite omission is diagnosed and retained; fresh profiles preserve all original gates. Policyv4 and stop-on-fault remain unchanged.


## 16 October: additional working grids,600-step growth and native return complete

Contract116/SI-296. All59 additional regions passed resampling, full600-step growth and independent native return. Largest-region checkpointed/uninterrupted comparison is exact;708 production checkpoints plus the separate pilot are retained. Combined122 smaller regions/716,394 native owned cells are complete. Four larger schedules and whole integration remain. Controller21708 is held before Region121167; final delivery/commit precedes RELEASE_texture_working_growth_v1. Policyv4 remains unchanged.


## 16 October: assembly preparation during live growth

Contract116 was committed and released; Region121 completed through191 at the saved observation. All126 preparations are bound by the assembly plan. Four terminal native returns remain. Both staged assembly workers reject incomplete input before array access; no additional numerical job ran. Continue chainv3 unchanged, then complete native returns, refresh the plan and run bounded assembly plus independent verification. See SI-297.


## 16 October: large native-return qualification

Contract117/SI-298. Four full native-return paths qualified on preserved partial checkpoints, with68 independent checks. Region143 legacy-schema failure is retained and corrected by evidence-backed absence handling; Region12 original prerequisite binding is preserved. No diagnostic may enter completed terrain assembly. All122 smaller regions remain complete; four larger schedules remain. Chainv3 held before211; final delivery/commit precedes matching release. Policyv4 unchanged; catalogue65 preserves every asset.


## 16 October: whole-fitting source preparation while chain v3 runs

Contract117 was committed and released. Region 121 completed through 247/600 at the saved observation. SI-299 records the original 13-stage fitting packet, seven independent structural checks and the retained source-inspection failure/fix. No auxiliary numerical job ran. Continue live erosion; after terminal returns and complete assembly, qualify actual fitting state and numerical scope equivalence under unchanged policyv4. The source-only plan cannot admit unfinished checkpoints.


## 16 October: complete prepared-height input columns

Contract118/SI-300. All126 regions /7,098,556 owned cells exported and independently compared against original inputs and prior core/follower operands. Catalogue66 passes. Controller21708 is held before267; final delivery and local commit precede RELEASE_prepared_height_columns_v1. No additional raw region, fit, integrated terrain or hydrology completion is claimed.


## 16 October: remaining owned fitting columns

Contract119/SI-301. All three packs /16 additional columns passed full independent checks on all126 regions and exact alignment with previous heights. Catalogue67 passes. Controller21708 held before282; final delivery/local commit precedes matching release. Unowned context, physical restoration controls, complete component/pass state and numerical fitting remain required.


Contract119 committed as 8a253377ade2940fefc0d63d152904cbf413644c; the matching remaining_fit_columns_v1 release was published for Region121 step282. The current runtime status is released; older held-state paragraphs describe their audit boundary. Numerical controls and policyv4 are unchanged.


## 16 October: all-owner complete component inventory

Contract120/SI-302. All126 original owners checked;4 additional lone and82 hill components included with complete source coverage. Fourteen independent checks and catalogue68 pass. Controller21708 held before301; final delivery/local commit precedes matching release. Complete numerical context and original ordered fitting remain pending.


Contract120 committed as bb4ab6778931c6356478af21b033eecb207ae7e9; the matching all_owner_postfit_context_v1 release was published for Region121 step301. The current runtime status is released; older held-state paragraphs describe their audit boundary. Numerical controls and policyv4 are unchanged.


## 16 October: original pass record assembly

Contract121/SI-303. Nineteen original pass records /10 shaped systems reconstructed and independently matched against fresh unedited saddle execution. Current component/texture pass coverage is complete; final lone influence closure remains pending. Catalogue69 passes. Controller21708 held before316; final delivery/local commit precedes matching release.


Contract121 committed as 00955b58b3e8a8948584e262136a6f5df5dd926f; the matching postfit_pass_records_v1 release was published for Region121 step316. The current runtime status is released; older held-state paragraphs describe their audit boundary. Numerical controls and policyv4 are unchanged.


## 16 October: original lone spatial dependency bounds

Contract122/SI-304. All252 original lone bounds verified; conservative closure exposes60 additional potential lone dependencies and pass19. No new erosion admitted. Failed verifier v1 retained; corrected signature v2 passes. Catalogue70 passes. Controller21708 held before338; final delivery/local commit precedes matching release. Refine actual eligible read/write support and finite ordering next.


Contract122 committed as 031e064b0b10a0fb275b6f09be0650d296808122; the matching lone_spatial_dependencies_v1 release was published for Region121 step338. The current runtime status is released; older held-state paragraphs describe their audit boundary. Numerical controls and policyv4 are unchanged.


## 16 October: narrower lone lowering dependency envelope

Contract123/SI-305. Original maximal-domain eligibility and all owned source values verified; 13 checks pass, 5,591,741 impossible rectangular height reads removed. Pass19 and full numeric context remain unresolved. Catalogue71 passes. Controller21708 held before362; final delivery/local commit precedes release. No new erosion or changed geography admitted.


Contract123 committed as 1f1ca30a468c34a16ccfc4cfd78d81bf5aae406b; the matching lone_lowering_eligibility_v1 release was published for Region121 step362. The current runtime status is released; older held-state paragraphs describe their audit boundary. Numerical controls and policyv4 are unchanged.


## 16 October: pass19 original record resolved

Contract124/SI-306. Source, geometry, donors, global noise, original saddle state and combined record replay pass. All19 refined-envelope passes covered; previous record bytes exact. Failed metadata verifier and rejected duplicate-stage setup retained with fixes. Catalogue72 passes. Controller21708 held before370 pending committed delivery/release. No new erosion ownership.


Contract124 committed as fd9764b48b01ac22bbcfcbc919668ab1c88f0e70; the matching pass19_context_v1 release was published for Region121 step370. The current runtime status is released; older held-state paragraphs describe their audit boundary. Numerical controls and policyv4 are unchanged.


## 16 October: exact unowned context and domain distinction

Contract125/SI-307. Four height/domain jobs passed.4,271,834 outside-domain raw-context candidates;85,257 active unowned cells;923,611 uncovered cells. The prior movable label now explicitly means unprotected. Catalogue73 passes. Controller21708 held before385 pending committed delivery/release. No new erosion, resource or geography change.


Contract125 committed as 54bfe2f23d22214bfa1dd7d094af76d2b94327dd; the matching unowned_height_context_v1 release was published for Region121 step385. The current runtime status is released; older held-state paragraphs describe their audit boundary. Numerical controls and policyv4 are unchanged.


## 16 October: missing current-source coverage complete

Contract126/SI-308. All923611 missing coordinates/60 source fields recovered and independently verified across15 paired-source batches. Initial schema-reference failure retained and corrected without source arithmetic changes. Catalogue74 passes. Controller21708 held before395 pending committed delivery/release. Source coverage complete; preparation/evolved context and whole terrain remain unfinished.


Contract126 committed as 2674660bd4ac17f4d74f259aa733975013af0eda; the matching uncovered_source_v1 release was published for Region121 step395. The current runtime status is released; older held-state paragraphs describe their audit boundary. Numerical controls and policyv4 are unchanged.


## 16 October: recovered saddle phase and active-context region dependencies

Contract127/SI-309. Original saddle/cast replay and independent global topology/graph checks pass.504803 active unowned coordinates map to52 conservatively required source regions;1374641 original domain cells, possible pass contacts19/21/22. No new erosion admitted. Catalogue75 passes. Controller21708 held before405 pending committed delivery/release. Full actual preparation, fitting and hydrology remain unfinished.


Contract127 committed as 1286f22f9523b845e2868eb962d831dd427efc58; the matching uncovered_postsaddle_v1 release was published for Region121 step405. The current runtime status is released; older held-state paragraphs describe their audit boundary. Numerical controls and policyv4 are unchanged.


## 16 October: complete computational source arrays

Contract128/SI-310. All52 source regions/6291273 source-buffer cells independently verified;8064 checks pass. Existing fitting targets unchanged. Region195 retains original pass19/21/22 dependencies. Catalogue76 passes. Controller21708 held before425 pending committed delivery/release. Actual post-saddle closure, transient preparation, fitting, terrain joins and hydrology remain unfinished.


Contract128 committed as e4128ac62ff018fb6d5a1ac3695f5d4077e82fe6; matching growth_source_v1 release published for Region121 step425. Current runtime status is released; earlier held paragraphs describe their audit boundary. Numerical controls and policyv4 remain unchanged.


## 16 October: original saddle state and complete context components

Contract129/SI-311. All22 original pass records and52 complete computational components verified; 1,377,734 candidate cells cover all504,803 required active identities. Minimum omitted-source guard clearance25 cells. Existing fitting targets unchanged; native preparation and further erosion admission remain pending. Catalogue77 passes. Controller21708 held before432 pending committed delivery/release.


Contract129 committed as decee80febb55878b756e777e3abc6b3f0ece4d8; matching pass2122_v1 release published for Region121 step432. Current runtime status is released; earlier held paragraphs describe their audit boundary. Numerical controls and policyv4 remain unchanged.


## 16 October: computational preparation support and source rings

Contract130/SI-312:52 original native tile partitions independently verified;296 missing-ring tiles/4,915,560 cells exported and retained. Expanded pass1 contact at172 explicitly pending. All22 numerical jobs passed. Catalogue78 preserves all prior8,180 assets. Controller21708 held before444 pending final delivery/local commit/release. Expanded source assembly and original preparation follow; resource policyv4 unchanged.


Contract130 committed as 2d691eaf047d9352930b30f3d9690f8cc9170b23; matching growth_preparation_support_v1 release published for Region121 step444. Earlier held paragraphs describe the audit boundary. Policyv4 and numerical controls unchanged.


## 16 October: expanded raw contexts and original saddle state

Contract131/SI-313:all52 expanded contexts/11,206,833 cells independently verified, original saddle effects carried, computational topology witness byte-identical. Catalogue79 preserves all prior8,552 assets. Controller21708 held before450 pending final delivery/local commit/release. Nonlocal operands and original native preparation remain next; policyv4 unchanged.


Contract131 committed as 13a3d09f2171fbb3c1e0303ecc347ca3f5146acb; matching growth_raw_context_v1 release published for Region121 step450. Earlier held paragraphs describe the audit boundary. Policyv4 and numerical controls unchanged.


## 17 October UTC: spatial requirements and measured extensions

Contract132/SI-314:52 geometry surveys retained; six exact context extensions/24 tiles/42,170 cells exported. Four hill closure gaps, region110 empty-local-upland branch and114 noise gaps explicitly pending. Legacy SHA-only metadata reference repaired in fresh v2 after retained v1 failure. Catalogue80 passes. Controller21708 held before456 pending delivery/commit/release; policyv4 unchanged.


Contract132 committed as 5f9457e4603aec9055cbc1a02661de91285d2f6d; matching growth_spatial_v1 release published for Region121 step456. Earlier held paragraphs describe the audit boundary. Policyv4 and numerical controls unchanged.


## 17 October UTC: exact whole-feature extensions verified

Contract133/SI-315:all52 enlarged raw/saddle contexts verified; six measured extension requirements closed, component witness byte-identical. Region110 branch,114 noise operands and independent global/geometry proofs remain. Catalogue81 retains all prior8,757 assets. Controller21708 held before461 pending delivery/local commit/release; policyv4 unchanged.


Contract133 committed as 307618b95df8d683632f761aa12c6d6fbf52fde7; matching growth_extensions_v1 release published for Region121 step461. Earlier held paragraphs describe the audit boundary. Policyv4 and numerical controls unchanged.


## 17 October UTC: region110 local preparation gate closed

Contract134/SI-316: real surrounding terrain verified; all52 measured local spatial gates pass. Native outputs and global/noise operands remain pending. Catalogue82 retains all8924 prior assets. Held before468 until delivery/commit/release; policyv4 unchanged.


Contract134 committed as ba52f25218de8e1753766ee7b43694d0a2aeb444; matching region110_context_v1 release published for Region121 step468. Earlier held paragraphs describe the audit boundary. Policyv4 and numerical controls unchanged.


## 17 October UTC: growth noise operands complete

Contract135/SI-317: all572 original noise pairs retained and verified; global geometry/group statistics and native preparation pending. Catalogue83 retains all9098 prior assets. Controller held before473 pending delivery/commit/release. Policyv4 unchanged.


Contract135 committed as 63bb8ad821e673246c84260ed5a60f5015947173; matching growth_noise_v1 release published for Region121 step473. Earlier held paragraphs describe the audit boundary. Policyv4 and numerical controls unchanged.


## 17 October UTC: preparation geometry and density verified

Contract136/SI-318: independent donor geometry, required island-group maxima and full stamp-density equivalence pass. Native adapter/source-table mapping and actual preparation remain. Catalogue84 retains all9680 prior assets. Held before479 pending delivery/commit/release. Policyv4 unchanged.


Contract136 committed as 26ed6e779d01ff0e8a0d78b44656f41f387ea96e; matching growth_geometry_v1 release published for Region121 step479. Earlier held paragraphs describe the audit boundary. Policyv4 and numerical controls unchanged.


## 17 October UTC: additional native preparation verified

Contract137/SI-319: all52 native preparations pass, both ownership masks retained. Working grids/context erosion and full terrain completion pending. Catalogue85 retains all9693 prior assets. Held before486 pending delivery/commit/release. Policyv4 unchanged.


Contract137 committed as af9db221be92246a8c18fd31738ee638f3fe4d84; matching growth_preparation_v1 release published for Region121 step486. Earlier held paragraphs describe the audit boundary. Policyv4 and numerical controls unchanged.


## Working-grid branch and shore-return diagnosis

Contract138/SI-320. Held before490 pending preservation/delivery/commit. All52 geometries pass; region165 zero-step shore-return failure remains unadmitted. Increment-transfer probe is experimental. Catalogue86 includes all9811 prior assets. Policyv4 unchanged.


Contract138 committed as 4ca736a4cfa82c8a5370d57fd3437e02e319d0a6; matching growth_working_v1 release published for Region121 step490. Earlier held paragraphs describe the audit boundary. Policyv4 and numerical controls unchanged.


## Localized shore return and working inputs

Contract139/SI-321. All51 rows-up inputs verified; seven-site return repair separately verified. Native195 and erosion/checkpoint/terminal integration remain. Catalogue87 retains all9822 prior assets. Held before493 pending delivery/commit/release. Policyv4 unchanged.


Contract139 committed as 1162081a26aefc5541f28775aacb2a7dbce04e0b; matching growth_return_comparison_v1 release published for Region121 step493. Earlier held paragraphs describe the audit boundary. Policyv4 and numerical controls unchanged.


## Native195 inputs and localized real erosion/recovery

Contract140/SI-322. Native195 working inputs pass;165 and213 each complete one full-model step and exact recovery. Remaining schedules/returns unfinished. Catalogue88 preserves all10236 prior assets. Held before497 pending delivery/commit/release. Policyv4 unchanged.


Contract140 committed as 3c3941d4887682966cfaeec1c1c57f045633bfbe; matching growth_native195_v1 release published for Region121 step497. Earlier held paragraphs describe the audit boundary. Policyv4 and numerical controls unchanged.


## Localized full schedules and replay

Contract141/SI-323:165 at600/600 and213 at300/300, exact independent uninterrupted replay. Catalogue89 preserves all10247 prior assets. Main controller held before504 pending final delivery/commit/release. Policyv4 unchanged.


Contract141 committed as cc222f0bc5f03f6898cefc17570312526481ed72; matching local_schedules_v1 release published for Region121 step504. Earlier held paragraphs describe the audit boundary. Policyv4 and numerical controls unchanged.


## Complete rows-up context schedules and native returns

Contract142/SI-324:51 contexts complete and independently returned;330219 native owned cells. Native195 and principal large schedules remain. Catalogue90 retains all11197 prior assets. Main controller held before506 pending delivery/commit/release. Policyv4 unchanged.


Contract142 committed as c70cb3a6376c04b19d58f073130978c8fd5ccc24; matching context_schedules_v1 release published for Region121 step506. Earlier held paragraphs describe the audit boundary. Policyv4 and numerical controls unchanged.


## Native195 complete; all52 raw context returns

Contract143/SI-325. Native195600/600 and independent native return pass; all52 contexts own1377734 distinct native cells. Catalogue91 preserves all11792 prior assets. Main held before512 pending delivery/commit/release. Principal schedules, whole fitting and hydrology remain. Policyv4 unchanged.


Contract143 committed as 339b10ed19dac2b653198df527190b3fb66d85ee; matching native195_growth_v1 release published for Region121 step512. Earlier held paragraphs describe the audit boundary. Policyv4 and numerical controls unchanged.


## Controller v3 terminal metadata repair

Region121 step600 passed numerically. V3 stopped afterward on the predicted `KeyError('final_checkpoint')`. V4 initial gate is held before Region143 step58; catalogue92 and Contract144 record the state. No completed numerical step is replayed.

V4 initial release was committed as b0d7e21a98141fa5afcd67e9ac01537e71319bc1 after catalogue92 passed. Region143 step58 passed in `carrand_continuation_chain_v4/JOB_0001_RESULT.json`. The controller remains serial; later receipts govern progress.
