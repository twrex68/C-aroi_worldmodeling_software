"""Opt-in retained scratch exclusion for the existing provenance tracker.

REUSE CHECK: searched code inventory, tracked-run v1/v2, provenance library,
source-support v9 retry, and runner v25. v2 already records one tracked
producer and its generation; it mistakenly treats the native importer's
retained scratch as a second generation. Extend v2 in place with an exact,
opt-in sibling declaration. Its default path is unchanged.
"""
from hashlib import sha256
import ast
import os
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "c1_tracked_run_v2.py"
TARGET = SCRIPTS / "c1_tracked_run_v3.py"
EXPECTED = "607229e85e07f750deabd63a5531117ce9cb49959b47c96dfd672d9bed1e7499"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit(f"REFUSED: expected one occurrence of {old[:70]!r}")
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: tracked-run v2 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = replace_once(body,
        'c1_tracked_run_v2.py -- v1 + SKIP ENTRIES ANOTHER RUN OWNS.',
        'c1_tracked_run_v3.py -- v2 + exact opt-in retained native scratch sibling.\n'
        'REUSE CHECK: v2 owns provenance; v9 owns retained-source retry. '
        'The declared scratch stays in the ledger, not a generation.\n\n'
        'c1_tracked_run_v2.py -- v1 + SKIP ENTRIES ANOTHER RUN OWNS.')
    body = replace_once(body,
        '    ap.add_argument("--retries", type=int, default=0)\n',
        '    ap.add_argument("--retries", type=int, default=0)\n'
        '    ap.add_argument("--retained-scratch", default=None,\n'
        '                    help="exact native import work sibling; preserve without generation provenance")\n')
    body = replace_once(body,
        '    pargs = cmd[1:]\n',
        '    pargs = cmd[1:]\n'
        '    retained_scratch = None\n'
        '    if a.retained_scratch is not None:\n'
        '        outs = [pargs[i + 1] for i, token in enumerate(pargs[:-1]) if token == "--out"]\n'
        '        if len(outs) != 1 or any(token == "--out" for token in pargs[-1:]):\n'
        '            raise SystemExit("REFUSED: retained scratch requires one producer --out")\n'
        '        out = Path(outs[0])\n'
        '        out = (out if out.is_absolute() else PV.SCRIPTS / out).resolve()\n'
        '        given = Path(a.retained_scratch)\n'
        '        given = (given if given.is_absolute() else PV.SCRIPTS / given).resolve()\n'
        '        expected = out.parent / f"_work_{out.name}_verified_native"\n'
        '        if (given != expected or not out.is_relative_to(PV.PROJECT)\n'
        '                or given.exists()):\n'
        '            raise SystemExit("REFUSED: retained scratch is not a fresh native output sibling")\n'
        '        retained_scratch = given\n')
    body = replace_once(body,
        '    last = attempts[-1]\n',
        '    last = attempts[-1]\n'
        '    if last["return_code"] == 0 and retained_scratch is not None:\n'
        '        if retained_scratch not in new or not retained_scratch.is_dir():\n'
        '            raise SystemExit("REFUSED: successful native import lacks declared scratch")\n')
    body = replace_once(body,
        '        for p in (MOD.parent.parent / q for q in last["new"]):\n'
        '            if p.name.endswith(".provenance.json") or p.name == "PROVENANCE.json":',
        '        for p in (MOD.parent.parent / q for q in last["new"]):\n'
        '            if retained_scratch is not None and p.resolve() == retained_scratch:\n'
        '                continue  # preserved scratch is listed in attempts/ledger, not a generation\n'
        '            if p.name.endswith(".provenance.json") or p.name == "PROVENANCE.json":')
    body = replace_once(body,
        '    with open(LEDGER, "a", encoding="utf-8") as f:\n',
        '    if retained_scratch is not None:\n'
        '        ledger["retained_scratch"] = PV.rel(retained_scratch)\n'
        '    with open(LEDGER, "a", encoding="utf-8") as f:\n')
    ast.parse(body, filename=str(TARGET))
    if TARGET.exists() and TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: tracked-run v3 exists with different content")
    if not TARGET.exists():
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: tracked-run v3 temporary write failed readback")
        os.replace(temporary, TARGET)
    if TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: tracked-run v3 final write failed readback")
    print("tracked-run v3 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
