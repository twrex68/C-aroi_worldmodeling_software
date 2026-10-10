# Continuing on the existing Windows machine

On 9 October 2026 the author directed: “Instability noted, we will have to work around it until new hardware can be procured. Proceed.” This supersedes the previous operational hold in the dated host/schema handoff. The [host investigation](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/HOST_STABILITY.md>) remains evidence of unresolved application and system crashes. Continuation is authorized; host health is not established.

## Current limits

The versioned [operating profile](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/bounded_host_policy_v1.json>) governs the new ordinary-fixture runner and pass-1 trace adapter. Both parent launchers acquire the same kernel-held exclusive lock. An overlapping launcher fails before starting a worker. The pathname can remain after exit; do not delete it as a supposed stale lock. Windows releases ownership when the handle closes or its process dies. Older entry points do not automatically participate in this lock.

| Constraint | Current value and scope |
|---|---|
| Scheduling | One owned job at a time; no automatic retry; one attempt per trace generation |
| Private committed memory | 256 MiB per job, including descendants; not total machine RAM |
| CPU | One logical processor through affinity, below-normal priority; not a CPU utilization or heat guarantee |
| Active processes | Two, kernel enforced; includes subprocesses used by fixtures |
| Wall time | 120 seconds, polled every 0.05 seconds; termination and readback add overhead |
| Output | 8 MiB logical bytes under the job work root, polled; not a filesystem-wide quota |
| Free disk | At least 1 GiB before launch and during polling |
| Trace reads | At most 1 GiB cumulative worker hashing; metadata bounded by the existing strict reader; no array payload loading |

Job Objects enforce private-memory/process/affinity limits and kill descendants on controller-handle closure. Polled time/disk thresholds can overshoot between observations. Work outside the declared root requires separate budgeting; small content-addressed source/configuration snapshots are outside that root. The existing unexplained raw peak-counter observation during a denied allocation remains unresolved. Read sampled private memory and the raw kernel counter as distinct measurements.

## Working procedure

1. Keep code, decisions, profiles and small evidence in local Git. Preserve existing model arrays and failed attempts. Commit completed reviewable work before starting another substantial numerical step; a local commit is not a backup or terrain approval.
2. Split source/metadata work into short jobs. The current successful runs are ordinary small fixtures and read-only tracing, not full terrain or climate runs. Never launch the stale inherited medium chain under a new label.
3. Before a numerical pilot, declare exact source/data/geometry/control/environment bindings and supported units, masks and parameters. Measure one small representative tile, select a defensible memory/time/checkpoint budget, and record the cost. Changing a limit needs a new signed run configuration. The current limits are not estimates of a full model's needs.
4. Persist numerical state in immutable checkpoints at bounded work-unit boundaries. Include iteration, random-generator state, cumulative quantities and solver state where required. Validate recovered state independently. Require interrupted/restarted output equality against an uninterrupted small reference before enlarging the run. The small discharge-integral operator now meets that proof; every larger solver needs its own complete state and recovery evidence.
5. A native exception, unexpected worker exit or system restart stops that attempt. Keep its start/end/error records, check that the owned job has stopped, and verify every retained checkpoint and dependency before an explicit new attempt. Do not retry a deterministic failure unchanged. After a reboot, never infer completion from a directory or existing filename.
6. Increase tile size only after measured pilots and the applicable independent/visual gates pass. Prefer serial tiles and reusable intermediate products. Model quality, detail inside requested map windows and physical acceptance still govern those pilots.

The small discharge-integral worker now has exact output recovery at four controlled publication boundaries, documented in the [current handoff](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/HANDOFF_NUMERICAL_RECOVERY.md>). Its separate `numerical_recovery_policy_v1.json` permits two explicit attempts solely to prove intentional interruption/resume; normal jobs retain one attempt and no automatic failure retry. App interruption, whole-machine reboot/power loss, recovery for terrain/climate solvers and full production resource estimates remain unverified. No reboot, firmware/driver/security change, stress test, support message or dump upload is authorized by this operating procedure. Host remediation can be investigated separately when the author requests it; it is no longer a prerequisite for continuing the small authorized repair jobs.

## Reproduce the ordinary checks

Use the verified Python 3.13.9 executable from the environment guide; `python` below is shorthand. Run from the repository root and choose a fresh report:

```powershell
python ChatGPT/model_update_review_20261009/tools/run_portable_tests_v1.py --policy ChatGPT/world_model/profiles/bounded_host_policy_v1.json --report ChatGPT/world_model/evidence/portable_fixtures_next.json
```

This selection includes contract, provenance, completion, checkpoint, field, geometry, registration, payload and discharge tests. It excludes `test_supervisor`, which contains allocation stress and process-cap tests. The older 57-method full fixture result is preserved; it is not a claim that every old stress case was repeated against the new source set. The selected runner snapshots all current maintained Python files and profiles (currently seven), its own source and its operating policy; compares parent/worker identities; and records zero active processes before a passing claim. It avoids WMI platform discovery. That choice does not establish WMI as the cause of the earlier native fault.
