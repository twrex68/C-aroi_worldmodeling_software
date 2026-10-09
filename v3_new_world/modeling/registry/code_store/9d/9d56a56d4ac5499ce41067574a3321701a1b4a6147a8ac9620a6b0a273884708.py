"""agent_F launcher: run the scratch copy of l3_uplift_field_v18.py as if it lived in scripts/ (its PROJECT / RF come from
__file__ = scripts/l3_uplift_field_v18.py; nothing is written there -- the file need not exist).

    python run_v18.py <scratch v18.py> <v18 args ...>
"""
import sys
from pathlib import Path

SCR = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
src_path = Path(sys.argv[1])
src = src_path.read_text(encoding="utf-8")
fake = SCR / (src_path.name if src_path.name in ("l3_uplift_field_v18.py", "l3_uplift_field_v19.py", "l3_uplift_field_v20.py") else "l3_uplift_field_v18.py")
sys.argv = [str(fake)] + sys.argv[2:]
if str(SCR) not in sys.path:
    sys.path.insert(0, str(SCR))
g = {"__name__": "__main__", "__file__": str(fake), "__builtins__": __builtins__}
exec(compile(src, str(src_path), "exec"), g)
