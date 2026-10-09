import hashlib
from pathlib import Path

V41 = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts\l3_mountain_lem_v41.py")
V42 = Path(__file__).parent / "l3_mountain_lem_v42.py"
PATCHER = Path(__file__).parent / "make_mountain_lem_v42.py"

for p, label in [(V41, "v41 source (binary, actual bytes on disk)"),
                 (V42, "v42 (binary, actual bytes on disk)"),
                 (PATCHER, "patcher script (binary, actual bytes on disk)")]:
    data = p.read_bytes()
    print(label, "->", hashlib.sha256(data).hexdigest(), len(data), "bytes")
