"""agent_A v20 scratch (2026-09-26): build a DRAFT of l3_mountain_lem_v20 in the scratch folder from the v20 patcher's text
(the patcher, imported, only builds `p`; it writes scripts\\l3_mountain_lem_v20.py only when run as __main__). The draft's
PROJECT root is pinned (its __file__ is in the scratch folder). Run the draft with PYTHONPATH=<scripts>.

    python build_draft20.py <out.py>
"""
import importlib.util
import sys
from pathlib import Path

SCR = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
spec = importlib.util.spec_from_file_location("mk20", SCR / "_s12_patchers" / "make_mountain_lem_v20.py")
mk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mk)
p = mk.p
OLD = "PROJECT = Path(__file__).resolve().parents[3]\n"
assert p.count(OLD) == 1
p = p.replace(OLD, "PROJECT = Path(r\"" + str(SCR.parents[2]) + "\")   # DRAFT (scratch): pinned\n")
out = Path(sys.argv[1])
out.write_text(p, encoding="utf-8")
print("wrote draft", out, len(p.splitlines()), "lines")
