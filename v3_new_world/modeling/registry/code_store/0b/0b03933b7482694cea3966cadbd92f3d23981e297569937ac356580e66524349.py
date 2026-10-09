"""Patcher (2026-09-26): agent C's scratch build_bindings_all.py -> scripts/c1_rough_region_bindings_v1.py, the tracked
producer of the all-sheet --regions file, with --src / --out / --exclude added (nothing else changed). --exclude KE-1
applies R100-2's KE-1 row ("do not raise the entire west-coast plain into a plateau"). Written with the Write tool because
the builder's text carries Windows paths and escapes that a heredoc mangles.
"""
from pathlib import Path

NL = chr(10)
AC = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\agent_C")
S = Path(__file__).resolve().parents[2]
p = (AC / "build_bindings_all.py").read_text(encoding="utf-8")

head_old = '"""agent C (S12, 2026-09-26): the ALL-SHEET region bindings in Stage C v16' + "'s --regions format, from the tracked author"
assert p.count(head_old) == 1
head_new = NL.join([
    '"""c1_rough_region_bindings_v1.py -- the ALL-SHEET region bindings in Stage C v16/v17' + "'s --regions format: the tracked producer,",
    "agent C's build_bindings_all.py with --src / --out / --exclude added by the integrator (S12, 2026-09-26; nothing else changed).",
    "--exclude KE-1 applies R100-2's KE-1 row ('do not raise the entire west-coast plain into a plateau'): KE-1 keeps v15's local",
    "lone-cluster behaviour instead of a region raise.",
    "",
    "    python c1_tracked_run_v2.py --authority 'R101-1; R102-1/2' --why '...' -- c1_rough_region_bindings_v1.py --src <bindings.json> --out <dir> --exclude KE-1",
    "",
    "agent C (S12, 2026-09-26): the ALL-SHEET region bindings in Stage C v16's --regions format, from the tracked author"])
p = p.replace(head_old, head_new, 1)

old = NL.join([
    "AC = Path(__file__).resolve().parent",
    'RF = Path(r"C:\\Users\\Zakalwe\\Documents\\Claude\\Projects\\Cëaroi Worldbuilding\\v3_new_world\\modeling\\intermediates\\rf1")',
    'SRC = RF / "rough_country_bindings_20260926_v1" / "bindings.json"'])
assert p.count(old) == 1, "path block not found"
new = NL.join([
    "import argparse",
    "_ap = argparse.ArgumentParser()",
    '_ap.add_argument("--src", required=True, help="the tracked bindings.json (rf1/rough_country_bindings_20260926_v1)")',
    '_ap.add_argument("--out", required=True)',
    '_ap.add_argument("--exclude", nargs="*", default=[], help="region ids left out of --regions (e.g. KE-1 per R100-2)")',
    "ARGS = _ap.parse_args()",
    "SRC = Path(ARGS.src)",
    "AC = Path(ARGS.out)",
    "if AC.exists():",
    '    raise SystemExit(f"REFUSED: {AC} exists")',
    "AC.mkdir(parents=True)"])
p = p.replace(old, new, 1)

old2 = 'out = dict(schema="rough_region_bindings_v1", producer="agent C scratch build_bindings_all.py (S12, 2026-09-26): a PROPOSAL input for Stage C v16 --regions; the integrator ratifies",'
assert p.count(old2) == 1, "out block not found"
new2 = NL.join([
    "for _x in ARGS.exclude:",
    "    if _x in regions:",
    "        regions.pop(_x)",
    '        changes.append(_x + " EXCLUDED from --regions by the integrator (R100-2: its ground is not raised into a plateau; v15 lone-cluster behaviour stands)")',
    'out = dict(schema="rough_region_bindings_v1", producer="c1_rough_region_bindings_v1.py (agent C build_bindings_all.py + --src/--out/--exclude; S12, 2026-09-26)", excluded=ARGS.exclude,'])
p = p.replace(old2, new2, 1)

out = S / "c1_rough_region_bindings_v1.py"
assert not out.exists(), "producer exists"
out.write_text(p, encoding="utf-8")
import ast
ast.parse(p)
print("wrote", out, "lines", p.count(NL))
