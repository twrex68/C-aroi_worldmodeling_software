"""Bind the existing Windows job owner on held native Stage C only.

REUSE CHECK: v26 already owns C34 selection, tracked-run v3 provenance and v9
retained retry. world_model.windows_job owns process trees. This patch only
connects them on the native branch; ordinary v26 launch and dry paths remain.
"""
import ast
from hashlib import sha256
import os
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "c1_s12_medium_chain_v26.py"
TARGET = SCRIPTS / "c1_s12_medium_chain_v27.py"
EXPECTED = "c3c81fdd967ad99e498692a460ce55ae9070b57eb92c67165d4353d9ef3ccb28"


def once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit("REFUSED: unexpected parent edit site: " + old[:70])
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: runner v26 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = once(body,
        '"""c1_s12_medium_chain_v26.py — held native scratch provenance repair from v25.',
        '"""c1_s12_medium_chain_v27.py — held native resource-owner binding from v26.\n'
        'REUSE CHECK: v26 owns tracked native import and retry; the existing '
        'world_model Windows job owns limits.\n\n'
        'c1_s12_medium_chain_v26.py — held native scratch provenance repair from v25.')
    body = once(body,
        '    code = _code_signatures((HERE / cmd[0]).resolve(), "c1_tracked_run_v3.py")\n'
        '    def add_ref(ref):',
        '    code = _code_signatures((HERE / cmd[0]).resolve(), "c1_tracked_run_v3.py")\n'
        '    owner_package = PV.PROJECT / "ChatGPT/world_model"\n'
        '    code.update({PV.rel(p): PV.sha256(p) for p in sorted(owner_package.glob("*.py"))})\n'
        '    def add_ref(ref):')
    body = once(body,
        '    ap.add_argument("--upstream-tag", default=None, help="reuse the fjord regions and Stage C field of this tag (so Stage D reuses its grown tiles)")',
        '    ap.add_argument("--upstream-tag", default=None, help="reuse the fjord regions and Stage C field of this tag (so Stage D reuses its grown tiles)")\n'
        '    ap.add_argument("--native-job-memory-bytes", type=int)\n'
        '    ap.add_argument("--native-job-output-bytes", type=int)\n'
        '    ap.add_argument("--native-job-min-free-bytes", type=int)\n'
        '    ap.add_argument("--native-job-wall-seconds", type=float)\n'
        '    ap.add_argument("--native-job-cpu-count", type=int)\n'
        '    ap.add_argument("--native-job-report", default=None)')
    body = once(body,
        '        r = subprocess.run(full, cwd=str(HERE))\n'
        '        print(f"== END {name} exit {r.returncode} {time.strftime(\'%H:%M:%S\')}", flush=True)',
        '        if native_source:\n'
        '            limits = (a.native_job_memory_bytes, a.native_job_output_bytes,\n'
        '                      a.native_job_min_free_bytes, a.native_job_wall_seconds,\n'
        '                      a.native_job_cpu_count)\n'
        '            if any(v is None or v <= 0 for v in limits) or not a.native_job_report:\n'
        '                raise SystemExit("HOLD: native source needs explicit owned-job limits and fresh report")\n'
        '            work_native = out_dir.parent / f"_work_{out_dir.name}_verified_native"\n'
        '            owner_cmd = [sys.executable, "-m", "world_model.owned_process_v1",\n'
        '                "--project", str(PV.PROJECT), "--cwd", str(HERE),\n'
        '                "--work", str(work_native), "--out", str(out_dir),\n'
        '                "--report", str((HERE / a.native_job_report).resolve()),\n'
        '                "--memory-bytes", str(a.native_job_memory_bytes),\n'
        '                "--output-bytes", str(a.native_job_output_bytes),\n'
        '                "--min-free-bytes", str(a.native_job_min_free_bytes),\n'
        '                "--wall-seconds", str(a.native_job_wall_seconds),\n'
        '                "--cpu-count", str(a.native_job_cpu_count), "--", *full]\n'
        '            r = subprocess.run(owner_cmd, cwd=str(PV.PROJECT / "ChatGPT"))\n'
        '        else:\n'
        '            r = subprocess.run(full, cwd=str(HERE))\n'
        '        print(f"== END {name} exit {r.returncode} {time.strftime(\'%H:%M:%S\')}", flush=True)')
    ast.parse(body, filename=str(TARGET))
    if "RUN_ENABLED = False" not in body:
        raise SystemExit("REFUSED: hard launch hold changed")
    if TARGET.exists() and TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: runner v27 exists with different content")
    if not TARGET.exists():
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: runner v27 temporary readback")
        os.replace(temporary, TARGET)
    if TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: runner v27 final readback")
    print("runner v27 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
