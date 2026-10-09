"""agent_A2 scratch: does make_mountain_lem_v22 apply to a v21-like source? A stand-in for v21 (not the real one, which
does not exist yet): v20 with its head renamed to v21 and edits in the regions the other engineer patches (a constant, the
transient-upland block, the v10 upland-group fit block, an argparse flag, a report key). Also: the patcher's text changes
(a v22 built from v20) touch nothing outside the lone code."""
import importlib.util
from pathlib import Path

SCR = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
NL = chr(10)
spec = importlib.util.spec_from_file_location("mk22", SCR / "_s12_patchers" / "make_mountain_lem_v22.py")
mk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mk)
v20 = (SCR / "l3_mountain_lem_v20.py").read_text(encoding="utf-8")
f = v20.replace('"""' + NL + "l3_mountain_lem_v20.py --", '"""' + NL + "l3_mountain_lem_v21.py -- v20 with (stand-in) ..." + NL + NL + "l3_mountain_lem_v20.py --", 1)
edits = [
    ("LONE_CORE_OFF = 1.0", "UPL_GROUP_NEW = 1.0   # stand-in v21 constant" + NL + "LONE_CORE_OFF = 1.0"),
    ('    ap.add_argument("--lone-prominence", action="store_true"', '    ap.add_argument("--stand-in-v21", action="store_true")' + NL + '    ap.add_argument("--lone-prominence", action="store_true"'),
    ("    lab_l, n_l = ndimage.label(cls == 5, np.ones((3, 3), bool))", "    pass   # stand-in v21 upland-group fit edit" + NL + "    lab_l, n_l = ndimage.label(cls == 5, np.ones((3, 3), bool))"),
    ("lone_prominence_v19=lp_rep,", "lone_prominence_v19=lp_rep, stand_in_v21=None,"),
]
for a, b in edits:
    assert f.count(a) == 1, a
    f = f.replace(a, b, 1)
p = mk.build(f, "l3_mountain_lem_v21")
compile(p, "v22_from_fake_v21", "exec")
print("applies to the v21 stand-in and compiles;", p.count("stand-in"), "stand-in markers carried")
# the lines a v22 built from v20 changes: all inside the lone code (report their line numbers in v20)
p0 = mk.build(v20, "l3_mountain_lem_v20")
a_, b_ = v20.split(NL), p0.split(NL)
import difflib
ch = [op for op in difflib.SequenceMatcher(None, a_, b_, autojunk=False).get_opcodes() if op[0] != "equal"]
for op in ch:
    print(f"  {op[0]:8s} v20 lines {op[1] + 1}-{op[2]} -> v22 lines {op[3] + 1}-{op[4]}")
