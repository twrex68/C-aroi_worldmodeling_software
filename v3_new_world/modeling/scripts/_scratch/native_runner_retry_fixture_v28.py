"""Bounded saved-report/refusal fixture for the held medium runner v28.

REUSE CHECK: exercises the installed v28 guard and v27/v28 dry entry points;
no parallel owner, importer or provenance implementation is created.
"""
import json
from pathlib import Path
import shutil
import subprocess
import sys

SCRIPTS = Path(__file__).resolve().parents[1]
PROJECT = SCRIPTS.parents[2]
sys.path.insert(0, str(SCRIPTS))
import c1_s12_medium_chain_v28 as runner

ROOT = SCRIPTS / "_scratch" / "_native_retry_fixture_v28"
if len(sys.argv) != 3:
    raise SystemExit("usage: native_runner_retry_fixture_v28.py SHEET SOURCE_PROFILE")
assert ROOT.resolve().is_relative_to(PROJECT.resolve())
if ROOT.exists():
    raise SystemExit("REFUSED: fixture directory already exists")
REPORTS, GENERATIONS = ROOT / "reports", ROOT / "generations"
REPORTS.mkdir(parents=True)
GENERATIONS.mkdir()
BASE, OUT = REPORTS / "owner", GENERATIONS / "field"
WORK = GENERATIONS / "_work_field_verified_native"
COMMAND = [sys.executable, "c1_tracked_run_v3.py", "--", "source.py"]
LIMITS = (1024, 2048, 4096, 30.0, 1)
PROFILE, PRODUCER = "a" * 64, "source.py"
CASES = []


def choose():
    return runner._native_owner_report_attempt(str(BASE), OUT, WORK, COMMAND,
                                               LIMITS, PROFILE, PRODUCER)


def held(label):
    try:
        choose()
    except SystemExit as exc:
        assert str(exc).startswith("HOLD:"), str(exc)
        CASES.append(label)
    else:
        raise AssertionError("expected hold: " + label)


def write(path, obj):
    path.write_text(json.dumps(obj), encoding="utf-8")


try:
    assert choose().name == "owner_0001"
    CASES.append("fresh owner identity")
    WORK.mkdir()
    (WORK / "field.bin").write_bytes(b"partial")
    held("unowned partial refused")
    STEM = REPORTS / "owner_0001"
    START = STEM.with_name(STEM.name + ".start.json")
    RESULT = STEM.with_name(STEM.name + ".result.json")
    LOCK = STEM.with_name(STEM.name + ".lock")
    start = dict(schema="owned-process-start-v1", command=COMMAND,
                 project=str(PROJECT), cwd=str(SCRIPTS), work=str(WORK),
                 out=str(OUT), limits=dict(zip(
                     ("memory_bytes", "output_bytes", "min_free_bytes",
                      "wall_seconds", "cpu_count"), LIMITS)))
    result = dict(schema="owned-process-result-v1", state="WORKER_FAILURE",
                  exit_code=2, accounting={"active_processes": 0},
                  start_record=str(START))
    write(START, start)
    LOCK.write_bytes(b"closed lock")
    held("incomplete owner report refused")
    write(RESULT, result)
    assert choose().name == "owner_0002"
    CASES.append("stopped failure gets fresh identity")
    result["accounting"]["active_processes"] = 1
    write(RESULT, result)
    held("active worker refused")
    result["accounting"]["active_processes"] = 0
    result["state"] = "TIME_LIMIT"
    write(RESULT, result)
    held("resource stop refused")
    result["state"] = "WORKER_FAILURE"
    write(RESULT, result)
    start["command"] = COMMAND + ["different"]
    write(START, start)
    held("changed scientific command refused")
    start["command"] = COMMAND
    write(START, start)
    archive = GENERATIONS / "_recovery_field_verified_native_0001"
    archive.mkdir()
    manifest = archive / "RETAINED_ATTEMPT.json"
    saved = dict(schema="verified-native-retained-attempt-v1", work=str(WORK),
                 output=str(OUT), selected_profile_sha256="b" * 64,
                 selected_producer=PRODUCER)
    write(manifest, saved)
    held("foreign recovery profile refused")
    saved["selected_profile_sha256"] = PROFILE
    write(manifest, saved)
    assert choose().name == "owner_0002"
    CASES.append("matched retained source accepted")
    later = REPORTS / "owner_0003.start.json"
    later.write_bytes(b"gap")
    held("report sequence gap refused")
    later.unlink()
    args = [sys.argv[1], "dry_fixture", "unused_work", "--dry"]
    for tail in ([], ["--stop-after", "C", "--verified-native-source",
                      sys.argv[2]]):
        outputs = []
        for version in ("v27", "v28"):
            p = subprocess.run([sys.executable, str(SCRIPTS / f"c1_s12_medium_chain_{version}.py"),
                                *args, *tail], cwd=SCRIPTS, text=True, capture_output=True)
            assert p.returncode == 0, (version, p.stderr)
            outputs.append(p.stdout)
        assert outputs[0] == outputs[1], "dry plan changed"
    CASES.append("ordinary and native dry plans byte-equal to v27")
    print(json.dumps(dict(passed=True, cases=CASES), indent=2))
finally:
    resolved = ROOT.resolve()
    if resolved.is_relative_to(PROJECT.resolve()) and resolved.parent == (SCRIPTS / "_scratch").resolve():
        shutil.rmtree(resolved)
