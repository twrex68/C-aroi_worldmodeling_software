"""agent_D: character map of complex 14 and the zone ceilings (reads diag/c14_diag.npz)."""
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
d = np.load(HERE / "diag" / "c14_diag.npz")
MOD = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling")
oy, ox = d["origin"]
zb = d["zb"]; H, W = zb.shape
F = np.load(MOD / "intermediates/rf1/uplift_field_20260926_v6_lp/lp_uplift_field.npz")
ceil = F["ceiling"][oy:oy + H, ox:ox + W].astype(np.float64)
cls = d["cls"]
rows = []
for y in range(H):
    s = ""
    for x in range(W):
        c = "."
        if cls[y, x] in (4, 5):
            c = "M"
        if d["rim"][y, x]:
            c = "r"
        if d["spur"][y, x]:
            c = "s"
        if d["z1"][y, x]:
            c = "1"
        if d["z2"][y, x]:
            c = "2"
        if d["cx"][y, x]:
            c = "a" if d["rel"][y, x] else "?"
        if d["crest"][y, x]:
            c = "C"
        if cls[y, x] in (0, 1, 2):
            c = "~"
        s += c
    rows.append(s)
ys = np.nonzero(d["cx"].any(1) | d["z1"].any(1) | d["z2"].any(1))[0]
for y in range(max(0, ys.min() - 2), min(H, ys.max() + 3)):
    print(f"{y + oy:5d} {rows[y]}")
print("origin", oy, ox, "shape", H, W, "dyk dxk", float(d["dyk"]), float(d["dxk"]))
for nm in ("z1", "z2"):
    m = d[nm].astype(bool)
    print(nm, "ceil finite share", round(float(np.isfinite(ceil[m]).mean()), 3), "ceil p5/p50/p95", [round(float(np.nanpercentile(np.where(np.isfinite(ceil[m]), ceil[m], np.nan), q)), 1) for q in (5, 50, 95)],
          "z final p50", round(float(np.median(zb[m])), 1), "record p50", round(float(np.median(d["zrec"][m])), 1), "start p50", round(float(np.median(d["zst"][m])), 1))
m = d["cx"].astype(bool)
print("complex ceil p5/p50/p95", [round(float(np.percentile(ceil[m], q)), 1) for q in (5, 50, 95)], "Hc p50", round(float(np.median(d["Hc"][m])), 1))
# the crest profile: per column, the N-S sequence of cells (crest row(s), the released, the zones) and heights
for x in range(0, W, 6):
    col = [(y + oy, rows[y][x], int(zb[y, x])) for y in range(H) if rows[y][x] in "C?a12"]
    if col:
        print(x + ox, col)
