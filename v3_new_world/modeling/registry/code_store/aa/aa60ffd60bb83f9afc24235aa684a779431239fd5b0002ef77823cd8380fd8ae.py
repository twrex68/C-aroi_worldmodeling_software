"""agent_B2 scratch: a constant-sweep copy of the draft v21 in the mirror (test instrument only; the deliverable is the
patcher's text). python make_variant.py <suffix> NAME=VALUE [NAME=VALUE ...]  -> l3_mountain_lem_v21_<suffix>.py"""
import re
import sys
from pathlib import Path

MIR = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\agent_B2\proj\v3_new_world\modeling\scripts")
p = (MIR / "l3_mountain_lem_v21.py").read_text(encoding="utf-8")
for kv in sys.argv[2:]:
    k, v = kv.split("=")
    pat = re.compile(r"^(" + re.escape(k) + r" = )([^ #]+)", re.M)
    assert len(pat.findall(p)) == 1, k
    p = pat.sub(lambda m_: m_.group(1) + v, p)
out = MIR / f"l3_mountain_lem_v21_{sys.argv[1]}.py"
out.write_text(p, encoding="utf-8")
print("wrote", out.name, sys.argv[2:])
