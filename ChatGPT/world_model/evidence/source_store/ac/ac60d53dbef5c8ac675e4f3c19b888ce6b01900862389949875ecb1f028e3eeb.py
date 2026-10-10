"""Run ordinary contract/geometry regressions in one bounded Windows Job.

No allocation-stress tests, inherited kernels or WMI platform discovery. Parent
and worker preserve exact source identities. Fresh reports are mandatory.
"""
import argparse
from dataclasses import asdict
from datetime import datetime, timezone
import io
import os
from pathlib import Path
import shutil
import sys
import time
import unittest

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = ROOT / "ChatGPT/world_model"
sys.path.insert(0, str(PACKAGE.parent))
from world_model.provenance import snapshot_config, snapshot_source
from world_model.safe_io import file_identity, load_json, write_new_json
from world_model.supervisor import JobLimits, directory_usage
from world_model.windows_job import ExclusiveRunLock, WindowsJob

MODULES = ("test_contracts", "test_provenance", "test_completion", "test_checkpoint", "test_fields", "test_geometry",
           "test_registration", "test_payload", "test_discharge", "test_legacy_registration",
           "test_stream_payload", "test_routing_validation", "test_water_budget", "test_hydrology_audit", "test_receiver_cycles",
           "test_lake_area", "test_lake_storage", "test_cell_area")


def identities():
    result = []
    for group, files, snapshot, store in (
            ("code", sorted(p for p in PACKAGE.rglob("*.py") if "source_store" not in p.parts), snapshot_source, "source_store"),
            ("inputs", sorted((PACKAGE / "profiles").glob("*.json")), snapshot_config, "config_store")):
        rows = []
        for path in files:
            row = snapshot(path, PACKAGE / "evidence" / store)
            row["path"] = path.relative_to(PACKAGE).as_posix()
            row["stored"] = Path(row["stored"]).relative_to(PACKAGE).as_posix()
            rows.append(row)
        result.append(rows)
    return result


def changed(rows):
    return [r["path"] for r in rows if file_identity(PACKAGE / r["path"]) != {"sha256": r["sha256"], "bytes": r["bytes"]}]


def worker(report):
    start = time.perf_counter()
    code, inputs = identities()
    output = io.StringIO()
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName("world_model.tests." + n) for n in MODULES)
    result = unittest.TextTestRunner(stream=output, verbosity=2).run(suite)
    mutations = changed(code + inputs)
    observations = [item for name, module in sorted(sys.modules.items()) if name.startswith("world_model.tests.test_")
                    for item in getattr(module, "OBSERVATIONS", [])]
    passed = result.wasSuccessful() and not result.skipped and not mutations
    write_new_json(report, {"schema": "portable-fixture-worker-v1", "passed": passed,
        "tests_run": result.testsRun, "failures": [(str(t), s) for t, s in result.failures],
        "errors": [(str(t), s) for t, s in result.errors], "skipped": [(str(t), s) for t, s in result.skipped],
        "changed_during_run": mutations, "code_identity": code, "input_identity": inputs,
        "modules": list(MODULES), "observations": observations, "output": output.getvalue(),
        "seconds": time.perf_counter() - start, "python": sys.version})
    return 0 if passed else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--policy", type=Path, required=True)
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.report.exists():
        parser.error("Evidence already exists; choose a fresh report")
    if args.worker:
        return worker(args.report)
    policy = load_json(args.policy)
    if policy.get("schema") != "bounded-host-policy-v1" or policy.get("serial_jobs") is not True or policy.get("automatic_retry") is not False:
        parser.error("Explicit serial, no-automatic-retry host policy required")
    limits = asdict(JobLimits(**policy["limits"]))
    start = time.perf_counter()
    report = args.report.resolve()
    work = report.with_suffix(".work")
    work.mkdir(parents=True, exist_ok=False)
    if shutil.disk_usage(work).free < limits["min_free_bytes"]:
        parser.error("Insufficient free disk for declared operating policy")
    code, inputs = identities()
    runner = snapshot_source(Path(__file__), PACKAGE / "evidence/source_store")
    policy_snapshot = snapshot_config(args.policy.resolve(), PACKAGE / "evidence/config_store")
    executable = {"path": sys.executable, **file_identity(sys.executable)}
    worker_path = work / "worker.json"
    argv = [sys.executable, "-B", str(Path(__file__).resolve()), "--worker", "--report", str(worker_path), "--policy", str(args.policy.resolve())]
    environment = {k: v for k, v in os.environ.items() if k.upper() not in {
        "PYTHONPATH", "PYTHONHOME", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"}}
    environment.update(PYTHONNOUSERSITE="1", PYTHONHASHSEED="0", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
                       MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")
    write_new_json(work / "start.json", {"schema": "portable-fixture-start-v1", "argv": argv, "limits": limits,
        "written_utc": datetime.now(timezone.utc).isoformat(), "runner": runner,
        "code_identity": code, "input_identity": inputs, "python_executable": executable, "policy_identity": policy_snapshot})
    reason, exit_code, accounting = None, None, None
    launched = time.perf_counter()
    with WindowsJob(memory_bytes=limits["memory_bytes"], process_limit=limits["process_limit"], cpu_count=limits["cpu_count"]) as job:
        job.start(argv, cwd=ROOT, environment=environment)
        while True:
            accounting = job.accounting()
            exit_code = job.exit_code()
            if exit_code is not None and accounting["active_processes"] == 0:
                break
            if time.perf_counter() - launched > limits["wall_seconds"]:
                reason = "wall time exceeded"
            elif directory_usage(work, max_files=limits["max_files"]) > limits["output_bytes"]:
                reason = "polled output budget exceeded"
            elif shutil.disk_usage(work).free < limits["min_free_bytes"]:
                reason = "polled free-disk floor exceeded"
            if reason:
                job.terminate()
                break
            time.sleep(limits["poll_seconds"])
        stopped = job.wait_stopped(seconds=5)
        accounting = job.accounting()
        exit_code = job.exit_code()
    worker_doc = load_json(worker_path) if worker_path.is_file() else None
    errors = []
    if reason:
        errors.append(reason)
    if not stopped or accounting["active_processes"] != 0:
        errors.append("owned process tree did not stop")
    if exit_code != 0 or worker_doc is None or worker_doc.get("passed") is not True:
        errors.append("worker failed or did not publish passing evidence")
    mutations = changed(code + inputs)
    if file_identity(Path(__file__)) != {"sha256": runner["sha256"], "bytes": runner["bytes"]}:
        mutations.append("external fixture runner")
    if file_identity(args.policy) != {"sha256": policy_snapshot["sha256"], "bytes": policy_snapshot["bytes"]}:
        mutations.append("operating policy")
    if worker_doc and (worker_doc["code_identity"] != code or worker_doc["input_identity"] != inputs):
        errors.append("parent/worker source identities disagree")
    if directory_usage(work, max_files=limits["max_files"]) > limits["output_bytes"]:
        errors.append("final output budget exceeded")
    doc = {**(worker_doc or {}), "schema": "bounded-portable-fixtures-v1",
        "_meta": "Selected ordinary fixtures only; no stress, full numerical model, app interruption or reboot proof",
        "written_utc": datetime.now(timezone.utc).isoformat(), "passed": not errors and not mutations,
        "supervision_errors": errors, "changed_during_run": mutations, "runner_identity": runner,
        "python_executable": executable, "policy_identity": policy_snapshot,
        "worker_report": {"path": str(worker_path), **file_identity(worker_path)} if worker_doc else None,
        "limits": limits, "accounting": accounting, "exit_code": exit_code, "process_tree_stopped": stopped,
        "total_seconds": time.perf_counter() - start, "command": sys.argv,
        "excluded": ["test_supervisor: contains allocation-stress/process-cap tests; earlier 57-case evidence remains historical"],
        "host_health_verified": False, "reboot_verified": False}
    write_new_json(report, doc)
    print(f"passed={doc['passed']} tests={doc.get('tests_run', 0)} exit={exit_code} active={accounting['active_processes']}")
    if not doc["passed"]:
        print(doc.get("output", ""))
        print(errors, mutations)
    return 0 if doc["passed"] else 1


if __name__ == "__main__":
    if "--worker" in sys.argv:
        raise SystemExit(main())
    with ExclusiveRunLock(PACKAGE / "evidence/host_serial.lock"):
        raise SystemExit(main())
