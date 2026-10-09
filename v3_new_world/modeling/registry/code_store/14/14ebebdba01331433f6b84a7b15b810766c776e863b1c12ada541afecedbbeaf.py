"""Scratch: which rays does l3_rift_authored_v2 clip, and why? Recomputes its u_req, bands and limits."""
import sys, runpy, types
from pathlib import Path
import numpy as np
S = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(S))
src = (S / "l3_rift_authored_v2.py").read_text(encoding="utf-8")
# stop right after the limits are computed and dump them
cut = src.index("    dev = np.abs(u - u_req)")
body = src[:cut] + """    dev = np.abs(u - u_req)
    deg = np.degrees(ang)
    print("clipped rays by 30-deg sector (theta: -90 = north/up, 180 = west/left):")
    for a0 in range(-180, 180, 30):
        m = (deg >= a0) & (deg < a0 + 30)
        c = m & (dev > 1)
        if c.any():
            print(f"  {a0:+4d}: {100*c.sum()/m.sum():5.1f}% clipped; u_req {u_req[c].min():6.1f}..{u_req[c].max():6.1f}; "
                  f"mtn room out {bo_m[c].min():5.1f}..{bo_m[c].max():5.1f} in {bi_m[c].min():5.1f}..{bi_m[c].max():5.1f}; "
                  f"limit lo {lo_u[c].max():6.1f} hi {hi_u[c].min():6.1f}")
        else:
            print(f"  {a0:+4d}: none")
    return
"""
body = body.replace("    for p in (OUT_H, OUT_P, OUT_C):\n        if p.exists():\n            raise SystemExit(f\"REFUSED: {p.name} exists\")\n", "")
body = body.replace('if __name__ == "__main__":', "if False:")
mod = types.ModuleType("diag"); mod.__dict__["__file__"] = str(S / "l3_rift_authored_v2.py")
exec(compile(body, "diag", "exec"), mod.__dict__)
sys.argv = ["x", "--outline", str(S.parent / "intermediates/rf1/heights_v16_20260923_v6/Rift outline_lp_rift_organic_diff_plate.png")]
mod.main()
