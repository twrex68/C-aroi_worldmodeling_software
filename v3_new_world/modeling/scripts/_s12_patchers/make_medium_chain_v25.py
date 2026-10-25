"""Select installed C34 for a held, source-only full-native import.

REUSE CHECK: inspected the code inventory, R04 full-native feasibility preflight,
held medium-chain v20-v24, source-support v9 retry, Stage C v29/v34, and the
384-tile same-command restart. The existing runner already owns tracking,
signatures and retained-source recovery. Extend its native branch in place;
do not create another launcher or change terrain producers/math. The ordinary
runner path and hard RUN_ENABLED=False hold stay unchanged.
"""
from hashlib import sha256
import ast
import os
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1]
SOURCE = SCRIPTS / "c1_s12_medium_chain_v24.py"
TARGET = SCRIPTS / "c1_s12_medium_chain_v25.py"
EXPECTED = "8e5f2825e4d163dede3ddf23c4ae118efd9aab2230bdb7c36b44caed9ebc2403"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit(f"REFUSED: expected one occurrence of {old[:70]!r}")
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED: runner v24 differs from pinned parent")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = replace_once(body,
        '"""c1_s12_medium_chain_v20.py — held approved physical-lake input binding from v19.',
        '"""c1_s12_medium_chain_v25.py — held C34 source-only import selection from v24.\n'
        'REUSE CHECK: existing v24 runner and v9 retry, C34 full-native branch; '
        'same-line selection only.\n\n'
        'c1_s12_medium_chain_v20.py — held approved physical-lake input binding from v19.')
    old_name = "l3_uplift_field_v29.py"
    if body.count(old_name) != 4:
        raise SystemExit("REFUSED: unexpected native Stage C selector count")
    body = body.replace(old_name, "l3_uplift_field_v34.py")
    body = replace_once(body,
        'ap.add_argument("--stop-after", choices=["D", "integrity"], default=None)',
        'ap.add_argument("--stop-after", choices=["C", "D", "integrity"], default=None)')
    body = replace_once(body,
        '    A = ARGS[s]; part = A["partition"]; fj = s in FJORD_SHEETS\n',
        '    A = ARGS[s]; part = A["partition"]; fj = s in FJORD_SHEETS\n'
        '    if a.verified_native_source and a.stop_after != "C":\n'
        '        raise SystemExit("HOLD: verified native import is source-only; select --stop-after C")\n'
        '    if a.stop_after == "C" and not a.verified_native_source:\n'
        '        raise SystemExit("HOLD: Stage C stop requires verified native source")\n')
    body = replace_once(body,
        'Stage C v29: exact verified native source import with verified retained-source restart',
        'Stage C v34: exact verified native source import with verified retained-source restart')
    body = replace_once(body,
        '    # 2 Stage D v39\n',
        '    if a.stop_after == "C":\n'
        '        print("== STOP after Stage C source import (as asked)"); return\n'
        '    # 2 Stage D v39\n')
    ast.parse(body, filename=str(TARGET))
    if "RUN_ENABLED = False" not in body:
        raise SystemExit("REFUSED: hard launch hold changed")
    if TARGET.exists() and TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: runner v25 exists with different content")
    if not TARGET.exists():
        temporary = TARGET.with_name(TARGET.name + ".tmp")
        with temporary.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(body)
            stream.flush()
            os.fsync(stream.fileno())
        if temporary.read_text(encoding="utf-8") != body:
            raise SystemExit("REFUSED: runner v25 temporary write failed readback")
        os.replace(temporary, TARGET)
    if TARGET.read_text(encoding="utf-8") != body:
        raise SystemExit("REFUSED: runner v25 final write failed readback")
    print("runner v25 sha256", sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
