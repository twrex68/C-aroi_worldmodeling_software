import numpy as np
from pathlib import Path
import sys

sys.path.insert(0, r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
import cearoi_s12_sheet_geom_v3 as G3

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
p = np.load(RF / "partition_20260925_v17e_ela_tarem" / "ela_tarem_partition.npz")
cls = p["cls"]
f = np.load(RF / "uplift_field_20261003_m1_ela_tarem" / "ela_tarem_uplift_field.npz")
prot = f["protect"]
upl = f["upl_type"]
fam = f["family"]

y0c, x0c = 7186, 3691

def gxx_at(y_local):
    g = G3.sheet_geom("ela_tarem")
    gp = g.geom_point(y0c + y_local, x0c + 200)
    return float(gp["gxx"][0, 0])

SY = 1.9339523  # km per row cell, constant in this window

def seg_len_km(p_a, p_b, n=50):
    ya, xa = p_a; yb, xb = p_b
    total = 0.0
    prev = None
    for t in np.linspace(0, 1, n):
        y = ya + (yb - ya) * t
        x = xa + (xb - xa) * t
        if prev is not None:
            dy = (y - prev[0]) * SY
            dx = (x - prev[1]) * gxx_at(y)
            total += (dy**2 + dx**2) ** 0.5
        prev = (y, x)
    return total

def sample_classes(p_a, p_b, n=80):
    ya, xa = p_a; yb, xb = p_b
    bad = []
    for t in np.linspace(0, 1, n):
        y = int(round(ya + (yb - ya) * t))
        x = int(round(xa + (xb - xa) * t))
        gy, gx = y0c + y, x0c + x
        c = cls[gy, gx]
        pr = prot[gy, gx]
        if c == 0 or pr or c == 5 or c == 4:
            bad.append((y, x, int(c), bool(pr)))
    return bad

trunk_pts = [(360, 236), (320, 221), (280, 206)]
trib_pts = [(300, 140), (320, 221)]
divide_pts = [(300, 320), (260, 305)]

print("=== trunk point classes ===")
for (y, x) in trunk_pts:
    gy, gx = y0c + y, x0c + x
    print((y, x), "cls", cls[gy, gx], "prot", bool(prot[gy, gx]), "upl_type", upl[gy, gx], "fam", fam[gy, gx])

print("\n=== trunk segment lengths (km) ===")
total = 0.0
for a, b in zip(trunk_pts[:-1], trunk_pts[1:]):
    L = seg_len_km(a, b)
    total += L
    print(a, "->", b, f"{L:.1f} km")
    bad = sample_classes(a, b)
    if bad:
        print("   BAD CELLS:", bad[:10], "..." if len(bad) > 10 else "")
print("TOTAL TRUNK:", f"{total:.1f} km")

print("\n=== tributary ===")
for (y, x) in trib_pts:
    gy, gx = y0c + y, x0c + x
    print((y, x), "cls", cls[gy, gx], "prot", bool(prot[gy, gx]))
Lt = seg_len_km(trib_pts[0], trib_pts[1])
print("tributary length:", f"{Lt:.1f} km")
bad = sample_classes(trib_pts[0], trib_pts[1])
if bad:
    print("   BAD CELLS:", bad[:10])

print("\n=== divide ===")
for (y, x) in divide_pts:
    gy, gx = y0c + y, x0c + x
    print((y, x), "cls", cls[gy, gx], "prot", bool(prot[gy, gx]))
Ld = seg_len_km(divide_pts[0], divide_pts[1])
print("divide length:", f"{Ld:.1f} km")
bad = sample_classes(divide_pts[0], divide_pts[1])
if bad:
    print("   BAD CELLS:", bad[:10])

# junction location check: percent along trunk
# cumulative lengths
cum = [0.0]
for a, b in zip(trunk_pts[:-1], trunk_pts[1:]):
    cum.append(cum[-1] + seg_len_km(a, b))
print("\ncumulative trunk lengths:", [f"{c:.1f}" for c in cum])
junc_frac = cum[2] / cum[-1]
print("junction (index2) at fraction:", junc_frac)
