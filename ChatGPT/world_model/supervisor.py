"""Bounded Windows stage execution with immutable attempts and strict reuse.

For trusted local workers only. Job Objects bound memory/processes/CPU affinity;
wall time and files under the work root are polled. This is not a filesystem or
network sandbox. Gate interpretation is an explicit independent caller adapter.
"""
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import os
from pathlib import Path
import shutil
import stat
import time
import uuid

from .checkpoint import publish_bytes
from .completion import StageContract, canonical_bytes, publish_completion, validate_completion
from .contracts import ContractError, exact_keys, number, positive_int
from .safe_io import file_identity, load_json, resolve_asset
from .windows_job import ExclusiveRunLock, WindowsJob, assert_previous_job_stopped


@dataclass(frozen=True)
class JobLimits:
    memory_bytes: int
    output_bytes: int
    wall_seconds: float
    process_limit: int = 4
    cpu_count: int = 2
    max_attempts: int = 3
    poll_seconds: float = 0.05
    min_free_bytes: int = 1024 * 1024
    max_files: int = 4096  # Historical receipt field; no file-count execution cap.

    def __post_init__(self):
        for key in ("memory_bytes", "output_bytes", "process_limit", "cpu_count", "max_attempts", "min_free_bytes", "max_files"):
            positive_int(getattr(self, key), key)
        number(self.wall_seconds, "wall_seconds", positive=True)
        if not 0.01 <= number(self.poll_seconds, "poll_seconds") <= 1:
            raise ContractError("Polling interval must be between 0.01 and 1 seconds")
        if self.max_attempts > 16 or self.process_limit > 64:
            raise ContractError("Supervisor supports at most 16 attempts and 64 active processes")


def verify_dependencies(expected: StageContract, bindings: dict, roots: dict) -> list[dict]:
    """Bind every declared file dependency to caller-supplied roots and rehash it.

    This proves the explicitly supplied set, not undiscovered/dynamic imports.
    No package executes during discovery or identity verification.
    """
    groups = {"inputs", "code", "configuration", "geometry", "controls"}
    exact_keys(bindings, groups, "dependency_bindings")
    deps = expected.as_dict()["dependencies"]
    result = []
    for group in sorted(groups):
        if not isinstance(bindings[group], dict) or set(bindings[group]) != set(deps[group]):
            raise ContractError(f"Actual {group} bindings must cover exactly the declared dependencies")
        for key, binding in sorted(bindings[group].items()):
            exact_keys(binding, {"root", "path"}, f"binding.{key}")
            if not isinstance(binding["root"], str) or binding["root"] not in roots:
                raise ContractError(f"Unknown supplied dependency root: {key}")
            path = resolve_asset(roots[binding["root"]], binding["path"])
            identity = file_identity(path)
            if identity["sha256"] != deps[group][key]:
                raise ContractError(f"Changed dependency: {group}.{key}")
            result.append({"group": group, "id": key, **binding, **identity})
    return result


def directory_usage(root: Path, *, max_files: int) -> int:
    """Logical bytes without following links; file counts do not stop work.

    The author retired file/path caps on 1 November 2026. Keep max_files in
    the call/receipt schema for compatibility, but enforce actual byte and
    free-disk limits in the supervisor. Link/type checks remain mandatory.
    """
    positive_int(max_files, "max_files")
    pending, total = [Path(root)], 0
    while pending:
        directory = pending.pop()
        try:
            contents = os.scandir(directory)
        except FileNotFoundError:
            if directory == root:
                raise
            continue  # The writer retired this previously enumerated temporary directory.
        with contents as entries:
            for entry in entries:
                try:
                    info = entry.stat(follow_symlinks=False)
                except FileNotFoundError:
                    continue  # own writer atomically removes a temporary after publication
                if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
                    raise ContractError("Work root contains a symlink/junction; refuse traversal")
                if stat.S_ISDIR(info.st_mode):
                    pending.append(Path(entry.path))
                elif stat.S_ISREG(info.st_mode):
                    total += info.st_size
                else:
                    raise ContractError("Unsupported work-root entry")
    return total


def _save(path, document):
    publish_bytes(path, canonical_bytes(document) + b"\n")


def run_stage(argv: list[str], root: Path, expected: StageContract, *, bindings: dict, dependency_roots: dict,
              limits: JobLimits, gate_reader, cancel_requested=None, environment=None) -> dict:
    """Run or reuse one stage. Intentional interruptions may resume, never loop.

    Deterministic worker/validation failures stop future launches at this root.
    All attempts count toward a persistent cap. Exit zero cannot bypass gates.
    Trusted workers must write bounded diagnostics themselves in this pilot.
    """
    if not isinstance(expected, StageContract) or not isinstance(limits, JobLimits) or not callable(gate_reader):
        raise ContractError("Validated contract, limits and explicit gate reader required")
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    root = root.resolve(strict=True)
    directory_usage(root, max_files=limits.max_files)
    with ExclusiveRunLock(root / "supervisor.lock"):
        dependencies = verify_dependencies(expected, bindings, dependency_roots)
        if not isinstance(argv, list) or not argv or not isinstance(argv[0], str):
            raise ContractError("Explicit signed executable required")
        signed_code_paths = {resolve_asset(dependency_roots[row["root"]], row["path"])
                             for row in dependencies if row["group"] == "code"}
        if Path(argv[0]).resolve(strict=True) not in signed_code_paths:
            raise ContractError("Launch executable is absent from the declared code identities")
        snapshot = {"schema": "supervisor-dependencies-v1", "_meta": "Declared file dependencies verified before launch",
                    "contract": expected.as_dict(), "bindings": dependencies}
        contract_path = root / "dependency_snapshot.json"
        if contract_path.exists():
            if load_json(contract_path) != snapshot:
                raise ContractError("Stage root belongs to different dependencies; choose a new generation root")
        else:
            _save(contract_path, snapshot)
        artifacts = root / "artifacts"
        artifacts.mkdir(exist_ok=True)
        marker = artifacts / "completion.json"
        if marker.exists():
            verdict = validate_completion(load_json(marker), expected, artifacts, max_payload_bytes=limits.output_bytes)
            if not verdict["record_valid"]:
                raise ContractError("Existing completion is corrupt/stale: " + "; ".join(verdict["reasons"]))
            return {"schema": "stage-supervision-v1", "state": "REUSED", "completion": verdict,
                    "dependency_signature": expected.signature, "reboot_verified": False}
        attempts = root / "attempts"
        attempts.mkdir(exist_ok=True)
        starts = sorted(attempts.glob("*-start.json"))
        for index, path in enumerate(starts, 1):
            if path.name != f"{index:03}-start.json":
                raise ContractError("Attempt journal has a gap or malformed filename")
            saved = load_json(path)
            if saved.get("dependency_signature") != expected.signature:
                raise ContractError("Prior attempt has a different dependency signature")
            assert_previous_job_stopped(saved.get("job_name"))
            end = attempts / f"{index:03}-end.json"
            if end.exists() and load_json(end).get("state") not in {"CANCELLED", "TIME_LIMIT"}:
                raise ContractError("Prior nontransient failure requires diagnosis and a new explicit generation")
        if len(starts) >= limits.max_attempts:
            raise ContractError("Persistent attempt budget exhausted; no automatic relaunch")
        used = directory_usage(root, max_files=limits.max_files)
        if used >= limits.output_bytes or shutil.disk_usage(root).free < limits.min_free_bytes:
            raise ContractError("Insufficient work-root/free-disk budget before launch")
        sequence = len(starts) + 1
        job_name = "world-model-" + uuid.uuid4().hex
        start = {"schema": "stage-attempt-start-v1", "_meta": "Immutable owned process attempt",
                 "sequence": sequence, "dependency_signature": expected.signature, "argv": argv, "job_name": job_name,
                 "limits": asdict(limits), "written_utc": datetime.now(timezone.utc).isoformat()}
        _save(attempts / f"{sequence:03}-start.json", start)
        env = dict(os.environ) if environment is None else dict(environment)
        env.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1",
                   PYTHONDONTWRITEBYTECODE="1")
        state, reason, exit_code, metrics, pid = "SUPERVISOR_FAILURE", "", None, {}, None
        started = time.monotonic()
        try:
            with WindowsJob(memory_bytes=limits.memory_bytes, process_limit=limits.process_limit,
                            cpu_count=limits.cpu_count, name=job_name) as job:
                try:
                    job.start(argv, cwd=root, environment=env)
                    pid = job.pid
                    while True:
                        metrics = job.accounting()
                        used = directory_usage(root, max_files=limits.max_files)
                        if used > limits.output_bytes or shutil.disk_usage(root).free < limits.min_free_bytes:
                            state, reason = "DISK_LIMIT", "Polling output/free-disk budget exceeded"
                            break
                        if cancel_requested and cancel_requested():
                            state, reason = "CANCELLED", "Explicit caller cancellation"
                            break
                        if time.monotonic() - started >= limits.wall_seconds:
                            state, reason = "TIME_LIMIT", "Wall-clock budget exceeded"
                            break
                        if metrics["active_processes"] == 0:
                            exit_code = job.exit_code()
                            state = "WORKER_EXITED" if exit_code == 0 else "WORKER_FAILURE"
                            reason = "" if exit_code == 0 else f"Owned worker exit code {exit_code}"
                            break
                        time.sleep(limits.poll_seconds)
                finally:
                    if job.accounting()["active_processes"]:
                        job.terminate()
                        stop_until = time.monotonic() + 5
                        while job.accounting()["active_processes"] and time.monotonic() < stop_until:
                            time.sleep(0.01)
                    metrics = job.accounting()
                    stopped = job.wait_stopped()
                    exit_code = job.exit_code()
                    if metrics["active_processes"] or not stopped:
                        state, reason = "STOP_UNVERIFIED", "Owned process tree did not stop within cleanup budget"
        except (OSError, ValueError, RuntimeError) as exc:
            state, reason = "SUPERVISOR_FAILURE", str(exc)
        verdict = None
        if state == "WORKER_EXITED":
            try:
                if verify_dependencies(expected, bindings, dependency_roots) != dependencies:
                    raise ContractError("Dependency identities changed during the worker run")
                gates = gate_reader(artifacts)
                if not isinstance(gates, dict):
                    raise ContractError("Gate adapter must return an explicit gate mapping")
                record = {"schema": "stage-completion-v1", "_meta": "Supervisor verified artifacts and independent gate adapter",
                          **{k: expected.as_dict()[k] for k in ("world_id", "release_id", "generation_id", "stage_id")},
                          "dependency_signature": expected.signature,
                          "status": "COMPUTED" if all(g["passed"] is True for g in gates.values()) else "COMPUTED_FAILED_QA",
                          "artifacts": [{"path": name, **file_identity(resolve_asset(artifacts, name))}
                                        for name in expected.as_dict()["expected_outputs"]], "gates": gates}
                verdict = publish_completion(marker, record, expected, artifacts, max_payload_bytes=limits.output_bytes)
                state = record["status"]
            except (OSError, ValueError, RuntimeError, KeyError, TypeError) as exc:
                state, reason = "VALIDATION_FAILURE", str(exc)
        try:
            used = directory_usage(root, max_files=limits.max_files)
        except (OSError, ValueError) as exc:
            reason += f"; final work-root scan refused: {exc}"
            if state in {"COMPUTED", "COMPUTED_FAILED_QA"}:
                state = "VALIDATION_FAILURE"
        result = {"schema": "stage-supervision-v1", "_meta": "Windows pilot mechanics; no machine-reboot acceptance",
                  "attempt": sequence, "state": state, "reason": reason, "pid": pid, "exit_code": exit_code,
                  "dependency_signature": expected.signature, "elapsed_seconds": time.monotonic() - started,
                  "logical_work_bytes": used, "accounting": metrics,
                  "completion": verdict, "reboot_verified": False}
        _save(attempts / f"{sequence:03}-end.json", result)
        return result
