"""Repair the held native Stage C owner's same-command retry guard.

REUSE CHECK: c1_s12_medium_chain_v27.py already selects C34, v9 retained
restart, tracked-run v3 and the installed Windows owner. This same-line patch
adds report identity and stopped-owner validation before v9 may move scratch.
The ordinary path and the global launch hold remain unchanged.
"""
import ast
from hashlib import sha256
import os
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "c1_s12_medium_chain_v27.py"
TARGET = SCRIPTS / "c1_s12_medium_chain_v28.py"
EXPECTED = "5128b6a3bf3adfb5487a442c05f595c9f613567beb7415ec3341d457ae1b3e96"


def once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: unexpected parent edit site: " + old[:70])
    return body.replace(old, new, 1)


OWNER_GUARD = '''def _native_owner_report_attempt(report_raw, out_dir, work_dir, command, limits,
                                 profile_sha256, producer_name):
    """Bind a fresh owner report to all earlier stopped attempts before retry."""
    raw = HERE / report_raw
    if raw.is_symlink() or not raw.parent.is_dir():
        raise SystemExit("HOLD: native owner report parent is missing or linked")
    base = raw.resolve()
    if (not base.is_relative_to(PV.PROJECT) or base.parent == out_dir.parent
            or base.suffix or base.exists()):
        raise SystemExit("HOLD: native owner report base is unsafe or occupied")
    expected_limits = dict(zip(("memory_bytes", "output_bytes", "min_free_bytes",
                                "wall_seconds", "cpu_count"), limits))
    if any(v is None or v <= 0 for v in limits):
        raise SystemExit("HOLD: native source needs positive owned-job limits")
    attempt = 1
    while attempt <= 9999:
        stem = base.with_name(f"{base.name}_{attempt:04d}")
        start = stem.with_name(stem.name + ".start.json")
        result = stem.with_name(stem.name + ".result.json")
        lock = stem.with_name(stem.name + ".lock")
        present = [p.exists() for p in (start, result, lock)]
        if not any(present):
            break
        if not all(present) or any(p.is_symlink() for p in (start, result, lock)):
            raise SystemExit("HOLD: native owner attempt has incomplete or linked records")
        try:
            began = json.loads(start.read_text(encoding="utf-8"))
            ended = json.loads(result.read_text(encoding="utf-8"))
            prior_start = Path(ended["start_record"]).resolve()
            active = ended["accounting"]["active_processes"]
            recorded_limits = began["limits"]
        except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
            raise SystemExit(f"HOLD: native owner record unreadable: {exc}")
        if (began.get("schema") != "owned-process-start-v1"
                or ended.get("schema") != "owned-process-result-v1"
                or began.get("command") != command
                or Path(began.get("project", "")).resolve() != PV.PROJECT.resolve()
                or Path(began.get("cwd", "")).resolve() != HERE
                or Path(began.get("work", "")).resolve() != work_dir
                or Path(began.get("out", "")).resolve() != out_dir
                or prior_start != start
                or any(recorded_limits.get(k) != v for k, v in expected_limits.items())
                or type(active) is not int or active != 0
                or not ((ended.get("state") == "WORKER_EXITED"
                         and ended.get("exit_code") == 0)
                        or (ended.get("state") == "WORKER_FAILURE"
                            and type(ended.get("exit_code")) is int
                            and ended["exit_code"] != 0))):
            raise SystemExit("HOLD: native owner identity, limits or stopped state mismatch")
        attempt += 1
    if attempt > 9999:
        raise SystemExit("HOLD: native owner attempt count exhausted")
    for path in base.parent.glob(base.name + "_[0-9][0-9][0-9][0-9].*"):
        index = int(path.name[len(base.name) + 1:len(base.name) + 5])
        if index >= attempt:
            raise SystemExit("HOLD: native owner attempt sequence has a gap")
    archives = sorted(out_dir.parent.glob("_recovery_" + out_dir.name +
                                       "_verified_native_[0-9][0-9][0-9][0-9]"))
    for archive in archives:
        manifest = archive / "RETAINED_ATTEMPT.json"
        if archive.is_symlink() or not archive.is_dir() or not manifest.is_file():
            raise SystemExit("HOLD: native recovery archive is incomplete")
        try:
            saved = json.loads(manifest.read_text(encoding="utf-8"))
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            raise SystemExit(f"HOLD: native recovery manifest unreadable: {exc}")
        if (saved.get("schema") != "verified-native-retained-attempt-v1"
                or Path(saved.get("work", "")).resolve() != work_dir
                or Path(saved.get("output", "")).resolve() != out_dir
                or saved.get("selected_profile_sha256") != profile_sha256
                or saved.get("selected_producer") != producer_name):
            raise SystemExit("HOLD: native recovery archive identity mismatch")
    if attempt == 1 and (work_dir.exists() or out_dir.exists() or archives):
        raise SystemExit("HOLD: unowned native work or output cannot be retried")
    if attempt > 1 and not (work_dir.exists() or out_dir.exists() or archives):
        raise SystemExit("HOLD: prior native attempt has no retained evidence")
    return stem


'''


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: runner v27 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = once(body,
        '"""c1_s12_medium_chain_v27.py — held native resource-owner binding from v26.',
        '"""c1_s12_medium_chain_v28.py — held native owner retry guard from v27.\n'
        'REUSE CHECK: v27 owns C34, v9 retry, tracked-run v3 and Windows job limits.\n'
        'This same-line version binds fresh owner attempts and checks stopped state.\n\n'
        'c1_s12_medium_chain_v27.py — held native resource-owner binding from v26.')
    body = once(body, 'def _code_signatures(producer, tracked_run="c1_tracked_run_v2.py"):',
                OWNER_GUARD + 'def _code_signatures(producer, tracked_run="c1_tracked_run_v2.py"):')
    body = once(body,
        '        inputs, code = _signatures(name, s, part, cmd, needs)\n'
        '        if name == "stageC" and cmd[0] == "l3_uplift_field_v34.py":',
        '        inputs, code = _signatures(name, s, part, cmd, needs)\n'
        '        native_source = name == "stageC" and cmd[0] == "l3_uplift_field_v34.py"\n'
        '        tracked_name = "c1_tracked_run_v3.py" if native_source else "c1_tracked_run_v2.py"\n'
        '        retained_arg = (["--retained-scratch", str(out_dir.parent /\n'
        '                         f"_work_{out_dir.name}_verified_native")] if native_source else [])\n'
        '        full = ([sys.executable, tracked_name, "--retries", "0", *retained_arg,\n'
        '                 "--authority", AUTH, "--why", f"{why} ({s}, {G})", "--"]\n'
        '                + [str(c) for c in cmd])\n'
        '        owner_report = None\n'
        '        if native_source and not (out_dir / "COMPLETE.json").exists():\n'
        '            if not a.native_job_report:\n'
        '                raise SystemExit("HOLD: native source needs an owner report base")\n'
        '            work_native = out_dir.parent / f"_work_{out_dir.name}_verified_native"\n'
        '            source_profile = (HERE / _one_flag(cmd, "--verified-native-source", True)).resolve()\n'
        '            owner_report = _native_owner_report_attempt(\n'
        '                a.native_job_report, out_dir, work_native, full,\n'
        '                (a.native_job_memory_bytes, a.native_job_output_bytes,\n'
        '                 a.native_job_min_free_bytes, a.native_job_wall_seconds,\n'
        '                 a.native_job_cpu_count), PV.sha256(source_profile), cmd[0])\n'
        '        if native_source:')
    body = once(body,
        '        native_source = name == "stageC" and cmd[0] == "l3_uplift_field_v34.py"\n'
        '        tracked_name = "c1_tracked_run_v3.py" if native_source else "c1_tracked_run_v2.py"\n'
        '        retained = (["--retained-scratch", str(out_dir.parent /\n'
        '                     f"_work_{out_dir.name}_verified_native")] if native_source else [])\n'
        '        full = [sys.executable, tracked_name, "--retries", "0", *retained, "--authority", AUTH,\n'
        '                "--why", f"{why} ({s}, {G})", "--"] + [str(c) for c in cmd]\n', '')
    body = once(body,
        '            if any(v is None or v <= 0 for v in limits) or not a.native_job_report:\n'
        '                raise SystemExit("HOLD: native source needs explicit owned-job limits and fresh report")',
        '            if any(v is None or v <= 0 for v in limits) or owner_report is None:\n'
        '                raise SystemExit("HOLD: native source needs checked owner report and limits")')
    body = once(body, '"--report", str((HERE / a.native_job_report).resolve()),',
                      '"--report", str(owner_report),')
    ast.parse(body, filename=str(TARGET))
    if "RUN_ENABLED = False" not in body:
        raise SystemExit("REFUSED: hard launch hold changed")
    if TARGET.exists() and TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: runner v28 exists with different content")
    if not TARGET.exists():
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: runner v28 temporary readback")
        os.replace(temporary, TARGET)
    if TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: runner v28 final readback")
    print("runner v28 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
