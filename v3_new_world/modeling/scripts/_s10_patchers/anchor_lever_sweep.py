"""Scratch diagnostic (no generation): which single bucket lever brings the Earth anchor to 0.35?
Recompiles a copy of cearoi_hydro_v3's kernel with substituted constants."""
import sys, types, re
from pathlib import Path
import numpy as np
S = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(S))
src = (S / "cearoi_hydro_v3.py").read_text(encoding="utf-8").replace("cache=True", "cache=False")
import c1_l8_water_balance_v3 as WB


def variant(**kw):
    s = src
    for k, v in kw.items():
        s = re.sub(rf"^{k} = .*$", f"{k} = {v}", s, flags=re.M)
    if "AET_FRAC" in kw:
        s = s.replace("min(1.0, W / (0.75 * W_MAX))", "min(1.0, W / (AET_FRAC * W_MAX))")
        s = s.replace("W_MAX = ", f"AET_FRAC = {kw['AET_FRAC']}\nW_MAX = ", 1)
    m = types.ModuleType("hv"); exec(compile(s, "hv", "exec"), m.__dict__)
    return m


rows = []
for name, kw in [("base W150", {}), ("W_MAX 100", {"W_MAX": 100.0}), ("W_MAX 75", {"W_MAX": 75.0}),
                 ("W_MAX 50", {"W_MAX": 50.0}), ("AET curve 0.5", {"AET_FRAC": 0.5}),
                 ("AET curve 1.0", {"AET_FRAC": 1.0}), ("quick 0.8", {"QUICK_FRAC": 0.8})]:
    WB.H = variant(**kw)
    e = WB.earth_anchor(1.26)
    rows.append((name, e["runoff_ratio"], e["et_ratio"], e["fu_w"], [r["QP"] for r in e["rows"]]))
    print(f"{name:14s} runoff {e['runoff_ratio']:.3f}  ET {e['et_ratio']:.3f}  Fu w {e['fu_w']}  Q/P by lat {[r['QP'] for r in e['rows']]}", flush=True)
