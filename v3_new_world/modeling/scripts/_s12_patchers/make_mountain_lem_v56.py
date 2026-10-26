#!/usr/bin/env python3
# REUSE CHECK: R135, the S13 handoff, Stage D v43/v55, registry and the saved
# LP lone assessment were read. Extend Stage D's own summit gate only;
# the v55 terrain path, tile inputs and checkpoint signatures are unchanged.
"""Parent-pinned local-target reading for the Stage D one-summit height gate."""

import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "l3_mountain_lem_v55.py"
TARGET = HERE / "l3_mountain_lem_v56.py"
EXPECTED = "0c7cb5e10f26637596acf9e18fdfbf5c922170894370add10af6b5637a454d9b"


def replace_once(body, old, new):
    if body.count(old) != 1:
        raise SystemExit(f"REFUSED v56: expected one patch point, found {body.count(old)}: {old[:80]!r}")
    return body.replace(old, new, 1)


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise SystemExit("REFUSED v56: parent hash changed")
    if TARGET.exists():
        raise SystemExit("REFUSED v56: target already exists")
    body = raw.decode("utf-8").replace("\r\n", "\n")
    body = replace_once(body, "#!/usr/bin/env python3\n",
        "#!/usr/bin/env python3\n"
        "# REUSE CHECK: Stage D v55 owns the terrain path; v43 already reads\n"
        "# per-cell lone targets. v56 repairs the compact-summit gate only.\n")
    body = replace_once(body,
        'def lone_checks(z, z_rec, cls, lab_l, i, sll, rpx, dyk, dxk, exclude=None, dom=None):',
        'def _lone_local_height_gate_v56(top, local_target, override=None):\n'
        '    """Check the realized crest against its own local target; retain acted-on rebase."""\n'
        '    target = float(local_target if override is None else override)\n'
        '    return abs(float(top) - target) <= 1.0, target\n\n\n'
        'def lone_checks(z, z_rec, cls, lab_l, i, sll, rpx, dyk, dxk, exclude=None, dom=None):')
    body = replace_once(body,
        '        tref = float(ltgt[sll][m].max()) if ltgt is not None else float(z_rec[sll][m].max())\n'
        "        if lp_on and 'target_new_exact' in lp_rows.get(i, {}):\n"
        "            tref = lp_rows[i]['target_new_exact']     # v19: the re-based target (reported old/new)\n",
        '        local_target56 = float(tref_field43[sll][iy_, ix_])\n'
        "        override56 = lp_rows.get(i, {}).get('target_new_exact') if lp_on else None\n"
        '        local_ok56, tref = _lone_local_height_gate_v56(top, local_target56, override56)\n')
    body = replace_once(body,
        "        else:\n            bad = abs(top - tref) > 1.0\n            reason43 = 'height_off_target' if bad else 'ok'\n",
        "        else:\n            bad = not local_ok56\n            reason43 = 'height_off_local_target_v56' if bad else 'ok'\n")
    TARGET.write_text(body, encoding="utf-8", newline="\n")
    print(TARGET, hashlib.sha256(TARGET.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
