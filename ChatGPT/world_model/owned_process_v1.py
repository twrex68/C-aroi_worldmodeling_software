"""Own one trusted command with the existing Windows Job Object.

REUSE CHECK: world_model.windows_job owns process trees and supervisor.py owns
polling/accounting. This command exposes those mechanics to the installed S13
runner without a cross-tree Python import or a second provenance pipeline.
It publishes a resource result only, never scientific completion.
"""

import argparse
from datetime import datetime, timezone
import os
from pathlib import Path
import shutil
import sys
import time
import uuid

from .contracts import ContractError
from .safe_io import write_new_json
from .supervisor import directory_usage
from .windows_job import ExclusiveRunLock, WindowsJob


def _owned_path(path, project):
    path = Path(path)
    if not path.is_absolute() or path.is_symlink():
        raise ContractError("Absolute non-link project path required")
    resolved = path.resolve()
    if not resolved.is_relative_to(project) or path.parent.resolve(strict=True) != resolved.parent:
        raise ContractError("Path escapes project or uses a linked parent")
    return resolved


def _usage(path, max_files):
    if not path.exists():
        return 0
    if not path.is_dir() or path.is_symlink():
        raise ContractError("Owned output path changed type")
    return directory_usage(path, max_files=max_files)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--project", required=True)
    ap.add_argument("--cwd", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--report", required=True, help="fresh stem; .start.json and .result.json are created")
    ap.add_argument("--memory-bytes", required=True, type=int)
    ap.add_argument("--output-bytes", required=True, type=int)
    ap.add_argument("--min-free-bytes", required=True, type=int)
    ap.add_argument("--wall-seconds", required=True, type=float)
    ap.add_argument("--cpu-count", type=int, default=1)
    ap.add_argument("--poll-seconds", type=float, default=0.1)
    ap.add_argument("command", nargs=argparse.REMAINDER)
    a = ap.parse_args()
    command = a.command[1:] if a.command and a.command[0] == "--" else a.command
    if not command or not Path(command[0]).is_absolute():
        ap.error("absolute executable required after --")
    if any(type(v) is not int or v <= 0 for v in
           (a.memory_bytes, a.output_bytes, a.min_free_bytes, a.cpu_count)):
        ap.error("positive resource bytes and CPU count required")
    if a.wall_seconds <= 0 or not 0.01 <= a.poll_seconds <= 1:
        ap.error("positive wall time and 0.01..1 second poll required")
    project = Path(a.project).resolve(strict=True)
    cwd = Path(a.cwd).resolve(strict=True)
    if not cwd.is_dir() or not cwd.is_relative_to(project):
        ap.error("cwd must be a project directory")
    work, out, report = (_owned_path(p, project) for p in (a.work, a.out, a.report))
    if work == out or work.parent != out.parent or work.exists() or out.exists():
        ap.error("fresh sibling work and output paths required")
    if report.suffix or report.parent == work.parent:
        ap.error("report stem must be outside the output parent and lack a suffix")
    start_path = report.with_name(report.name + ".start.json")
    result_path = report.with_name(report.name + ".result.json")
    lock_path = report.with_name(report.name + ".lock")
    if any(p.exists() for p in (start_path, result_path, lock_path)):
        ap.error("fresh report identity required")
    if shutil.disk_usage(work.parent).free < a.min_free_bytes:
        ap.error("free disk below minimum before launch")
    job_name = "world-model-" + uuid.uuid4().hex
    started = time.monotonic()
    environment = dict(os.environ)
    environment.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
                       MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1",
                       PYTHONDONTWRITEBYTECODE="1")
    start = dict(schema="owned-process-start-v1", job_name=job_name, command=command,
                 project=str(project), cwd=str(cwd), work=str(work), out=str(out),
                 limits=dict(memory_bytes=a.memory_bytes, output_bytes=a.output_bytes,
                             min_free_bytes=a.min_free_bytes, wall_seconds=a.wall_seconds,
                             cpu_count=a.cpu_count, poll_seconds=a.poll_seconds),
                 written_utc=datetime.now(timezone.utc).isoformat())
    state, reason, exit_code, metrics = "OWNER_FAILURE", "", None, {}
    with ExclusiveRunLock(lock_path):
        write_new_json(start_path, start)
        try:
            with WindowsJob(memory_bytes=a.memory_bytes, process_limit=4,
                            cpu_count=a.cpu_count, name=job_name) as job:
                try:
                    job.start(command, cwd=cwd, environment=environment)
                    while True:
                        metrics = job.accounting()
                        used = _usage(work, 4096) + _usage(out, 4096)
                        if used > a.output_bytes or shutil.disk_usage(work.parent).free < a.min_free_bytes:
                            state, reason = "DISK_LIMIT", "Output/free-disk budget exceeded"
                            break
                        if time.monotonic() - started >= a.wall_seconds:
                            state, reason = "TIME_LIMIT", "Wall-clock budget exceeded"
                            break
                        if metrics["active_processes"] == 0:
                            exit_code = job.exit_code()
                            state = "WORKER_EXITED" if exit_code == 0 else "WORKER_FAILURE"
                            reason = "" if exit_code == 0 else f"Owned command exit {exit_code}"
                            break
                        time.sleep(a.poll_seconds)
                finally:
                    if job.accounting()["active_processes"]:
                        job.terminate()
                    stopped = job.wait_stopped()
                    metrics = job.accounting()
                    exit_code = job.exit_code()
                    if not stopped or metrics["active_processes"]:
                        state, reason = "STOP_UNVERIFIED", "Owned tree did not stop"
        except (OSError, ValueError, RuntimeError) as exc:
            state, reason = "OWNER_FAILURE", str(exc)
        try:
            final_bytes = _usage(work, 4096) + _usage(out, 4096)
        except (OSError, ValueError) as exc:
            final_bytes = None
            state, reason = "OWNER_FAILURE", f"Final output scan: {exc}"
        result = dict(schema="owned-process-result-v1", state=state, reason=reason,
                      exit_code=exit_code, elapsed_seconds=time.monotonic() - started,
                      logical_output_bytes=final_bytes, accounting=metrics,
                      start_record=str(start_path), scientific_completion=False,
                      written_utc=datetime.now(timezone.utc).isoformat())
        write_new_json(result_path, result)
    print(f"owned result: {result_path} state={state} exit={exit_code}", flush=True)
    return 0 if state == "WORKER_EXITED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
