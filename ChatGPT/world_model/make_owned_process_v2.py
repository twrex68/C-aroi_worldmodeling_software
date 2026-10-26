"""Patch the installed Windows owner with stopped-job reconciliation.

REUSE CHECK: owned_process_v1 owns the job, lock, limits and resource result;
windows_job.assert_previous_job_stopped already checks a saved kernel job.
This version adds only an explicit interrupted-record command. It does not
declare scientific completion or introduce another launcher.
"""
import ast
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "owned_process_v1.py"
TARGET = HERE / "owned_process_v2.py"
EXPECTED = "935042bd43762e985d1d15d4fd4d0c94d32cfef105fe8acd01b3fb34171aa505"

RECONCILE = '''def reconcile_report(report_raw, project_raw):
    """Record an abandoned owner only after lock and saved Windows job stop."""
    project = Path(project_raw).resolve(strict=True)
    if not project.is_dir():
        raise ContractError("Project directory missing")
    report = _owned_path(report_raw, project)
    if report.suffix:
        raise ContractError("Report must be a stem")
    start_path = report.with_name(report.name + ".start.json")
    result_path = report.with_name(report.name + ".result.json")
    lock_path = report.with_name(report.name + ".lock")
    if (not start_path.is_file() or not lock_path.is_file()
            or result_path.exists() or any(p.is_symlink() for p in (start_path, lock_path))):
        raise ContractError("Incomplete owner record cannot be reconciled")
    start = load_json(start_path)
    if (start.get("schema") != "owned-process-start-v1"
            or Path(start.get("project", "")).resolve() != project
            or not isinstance(start.get("command"), list)
            or not isinstance(start.get("limits"), dict)):
        raise ContractError("Saved owner start identity is malformed")
    with ExclusiveRunLock(lock_path):
        assert_previous_job_stopped(start.get("job_name"))
        if result_path.exists():
            raise ContractError("Owner result appeared during reconciliation")
        result = dict(schema="owned-process-result-v1", state="HOST_INTERRUPTED",
                      reason="Owner exited before result; lock and saved job verified stopped",
                      exit_code=None, elapsed_seconds=None, logical_output_bytes=None,
                      accounting=dict(active_processes=0), start_record=str(start_path),
                      scientific_completion=False, reconciled_after_host_event=True,
                      written_utc=datetime.now(timezone.utc).isoformat())
        write_new_json(result_path, result)
    print(f"reconciled stopped owner: {result_path}", flush=True)
    return 0


'''


def once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: unexpected v1 edit site")
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: owner v1 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = once(body, '"""Own one trusted command with the existing Windows Job Object.\n',
                '"""owned_process_v2: v1 plus stopped-job record reconciliation.\n'
                'REUSE CHECK: v1 owns the job/limits; windows_job owns stopped-tree checks.\n\n')
    body = once(body, 'from .safe_io import write_new_json',
                'from .safe_io import load_json, write_new_json')
    body = once(body, 'from .windows_job import ExclusiveRunLock, WindowsJob',
                'from .windows_job import ExclusiveRunLock, WindowsJob, assert_previous_job_stopped')
    body = once(body, '\ndef main():\n', '\n' + RECONCILE + 'def main():\n')
    body = once(body, 'if __name__ == "__main__":\n    raise SystemExit(main())',
                'if __name__ == "__main__":\n'
                '    if len(sys.argv) == 5 and sys.argv[1] == "--reconcile-report" and sys.argv[3] == "--project":\n'
                '        raise SystemExit(reconcile_report(sys.argv[2], sys.argv[4]))\n'
                '    raise SystemExit(main())')
    ast.parse(body, filename=str(TARGET))
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: owner v2 exists with different content")
    else:
        tmp = TARGET.with_name(TARGET.name + ".tmp")
        with tmp.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
        tmp.replace(TARGET)
    print(sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
