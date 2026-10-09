"""agent_A2 scratch: apply scripts/_s12_patchers/make_mountain_lem_v22.py to v20 -> l3_mountain_lem_v20c.py here, with the one
scratch-only change of agent_A's drafts: PROJECT pinned (the driver finds rf1 from its own path, parents[3]).
The unpinned patcher output is l3_mountain_lem_v20c_unpinned.py (written by the patcher's own main); this checks the two
differ in that one line only."""
import importlib.util
from pathlib import Path

SCR = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
HERE = Path(__file__).resolve().parent
NL = chr(10)
spec = importlib.util.spec_from_file_location("mk22", SCR / "_s12_patchers" / "make_mountain_lem_v22.py")
mk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mk)
src = SCR / "l3_mountain_lem_v20.py"
p = mk.build(src.read_text(encoding="utf-8"), src.stem)
OLD = "PROJECT = Path(__file__).resolve().parents[3]" + NL
assert p.count(OLD) == 1
p2 = p.replace(OLD, "PROJECT = Path(r\"" + str(SCR.parents[2]) + "\")   # DRAFT (scratch): pinned" + NL)
unp = HERE / "l3_mountain_lem_v20c_unpinned.py"
if unp.exists():
    a = unp.read_text(encoding="utf-8").split(NL); b = p2.split(NL)
    d = [i for i, (x, y) in enumerate(zip(a, b)) if x != y]
    assert len(a) == len(b) and len(d) == 1 and a[d[0]].startswith("PROJECT = "), d
    print("pinned copy differs from the patcher's own output in line", d[0] + 1, "only")
out = HERE / "l3_mountain_lem_v20c.py"
out.write_text(p2, encoding="utf-8")
print("wrote", out)
