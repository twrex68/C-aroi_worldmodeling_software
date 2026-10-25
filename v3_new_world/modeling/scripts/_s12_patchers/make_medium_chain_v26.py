"""Bind opt-in retained scratch tracking on the held native source branch.

REUSE CHECK: inspected runner v25, tracked-run v2/v3, provenance library,
source-support v9 retry, C34 and the R04 preflight. v25 already chooses C34
and stops before terrain; v3 corrects only the native scratch provenance
collision. Extend the runner line; ordinary tracked-run v2 remains its default.
"""
from hashlib import sha256
import ast
import os
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "c1_s12_medium_chain_v25.py"
TARGET = SCRIPTS / "c1_s12_medium_chain_v26.py"
EXPECTED = "9f63dffdd5615eb827d110418d055eaf41cfcf70f5a99d06b85f8162922d976e"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit(f"REFUSED: expected one occurrence of {old[:70]!r}")
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: runner v25 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = replace_once(body,
        '"""c1_s12_medium_chain_v25.py — held C34 source-only import selection from v24.',
        '"""c1_s12_medium_chain_v26.py — held native scratch provenance repair from v25.\n'
        'REUSE CHECK: v25 selects C34; tracked-run v3 keeps retained scratch out '
        'of generation provenance.\n\n'
        'c1_s12_medium_chain_v25.py — held C34 source-only import selection from v24.')
    body = replace_once(body,
        'def _code_signatures(producer):\n'
        '    files = [producer, *PV.local_imports(producer), Path(__file__),\n'
        '             Path(COMPLETE.__file__), HERE / "c1_tracked_run_v2.py",',
        'def _code_signatures(producer, tracked_run="c1_tracked_run_v2.py"):\n'
        '    files = [producer, *PV.local_imports(producer), Path(__file__),\n'
        '             Path(COMPLETE.__file__), HERE / tracked_run,')
    body = replace_once(body,
        '    code = _code_signatures((HERE / cmd[0]).resolve())\n'
        '    def add_ref(ref):',
        '    code = _code_signatures((HERE / cmd[0]).resolve(), "c1_tracked_run_v3.py")\n'
        '    def add_ref(ref):')
    body = replace_once(body,
        '        full = [sys.executable, "c1_tracked_run_v2.py", "--retries", "0", "--authority", AUTH,\n'
        '                "--why", f"{why} ({s}, {G})", "--"] + [str(c) for c in cmd]',
        '        native_source = name == "stageC" and cmd[0] == "l3_uplift_field_v34.py"\n'
        '        tracked_name = "c1_tracked_run_v3.py" if native_source else "c1_tracked_run_v2.py"\n'
        '        retained = (["--retained-scratch", str(out_dir.parent /\n'
        '                     f"_work_{out_dir.name}_verified_native")] if native_source else [])\n'
        '        full = [sys.executable, tracked_name, "--retries", "0", *retained, "--authority", AUTH,\n'
        '                "--why", f"{why} ({s}, {G})", "--"] + [str(c) for c in cmd]')
    ast.parse(body, filename=str(TARGET))
    if "RUN_ENABLED = False" not in body:
        raise SystemExit("REFUSED: hard launch hold changed")
    if TARGET.exists() and TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: runner v26 exists with different content")
    if not TARGET.exists():
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: runner v26 temporary write failed readback")
        os.replace(temporary, TARGET)
    if TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: runner v26 final write failed readback")
    print("runner v26 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
