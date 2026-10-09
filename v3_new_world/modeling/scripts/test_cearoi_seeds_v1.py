"""Fixtures for cearoi_seeds_v1 (S7-04 repair). Run: python test_cearoi_seeds_v1.py

t01 determinism in-process; t02 key sensitivity; t03 GOLDEN values (frozen — if these
move, the seed schema changed and every generation re-rolls: that must be deliberate);
t04 cross-process stability under DIFFERENT PYTHONHASHSEED (the exact failure mode of
the v12 hash() seeds); t05 type discipline; t06 jitter range/coverage.
"""

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_seeds_v1 as S

FAIL = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  {detail}" if detail else ""))
    if not ok:
        FAIL.append(name)


# t01 — determinism in-process
a = S.feature_seed(1234, "lp", "env", 6)
b = S.feature_seed(1234, "lp", "env", 6)
check("t01_deterministic", a == b, f"seed={a}")

# t02 — every component matters
variants = [S.feature_seed(1235, "lp", "env", 6), S.feature_seed(1234, "et", "env", 6),
            S.feature_seed(1234, "lp", "cliffs", 6), S.feature_seed(1234, "lp", "env", 7),
            S.feature_seed(1234, "lp", "env", "6"), S.feature_seed(1234, "lp", "env")]
check("t02_sensitive", len({a, *variants}) == 7)

# t03 — GOLDEN values (frozen 2026-09-19; schema cearoi-seeds-v1)
g1 = S.feature_seed(1234, "lp", "env", 6)
g2 = S.feature_seed(20260919, "polnaria", "plateau")
g3 = round(S.jit_factor(20260919, "lp", "lake", 3), 12)
golden_path = Path(__file__).with_name("test_cearoi_seeds_v1_golden.json")
if golden_path.exists():
    g = json.loads(golden_path.read_text(encoding="utf-8"))
    check("t03_golden", [g1, g2, g3] == [g["g1"], g["g2"], g["g3"]],
          f"got {[g1, g2, g3]}")
else:
    golden_path.write_text(json.dumps({"g1": g1, "g2": g2, "g3": g3}, indent=1),
                           encoding="utf-8")
    check("t03_golden", True, "golden file CREATED (first run) — commit it")

# t04 — cross-process, different PYTHONHASHSEED (v12's failure mode)
child = ("import sys;sys.path.insert(0,r'%s');import cearoi_seeds_v1 as S;"
         "print(S.feature_seed(1234,'lp','env',6), repr(S.jit_factor(20260919,'lp','lake',3)))"
         % Path(__file__).resolve().parent)
import os
outs = []
for hs in ("1", "2", "random"):
    env = dict(os.environ, PYTHONHASHSEED=hs, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, "-c", child], capture_output=True, text=True,
                       env=env)
    outs.append(r.stdout.strip())
    if r.returncode != 0:
        outs[-1] = "ERR:" + r.stderr[-200:]
same = len(set(outs)) == 1 and outs[0].split()[0] == str(a)
check("t04_cross_process", same, f"outs={outs}")

# t05 — type discipline: floats refused, bool distinct from int
try:
    S.feature_seed(1234, "lp", 0.5)
    check("t05_float_refused", False)
except TypeError:
    check("t05_float_refused", True)
check("t05_bool_distinct",
      S.feature_seed(1234, "x", True) != S.feature_seed(1234, "x", 1))

# t06 — jitter factors stay in [1-amp, 1+amp] and actually spread
vals = [S.jit_factor(1234, "lp", "env", i) for i in range(500)]
check("t06_jitter_range", all(0.97 <= v <= 1.03 for v in vals)
      and (max(vals) - min(vals)) > 0.045, f"min={min(vals):.4f} max={max(vals):.4f}")

print(("ALL GREEN " if not FAIL else "FAILURES: ") + (", ".join(FAIL) or f"({6} suites)"))
sys.exit(1 if FAIL else 0)
