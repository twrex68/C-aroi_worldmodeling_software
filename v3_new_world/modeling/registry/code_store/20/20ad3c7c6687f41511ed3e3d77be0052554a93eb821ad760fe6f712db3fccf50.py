"""agent_D: the diagnosis plate of LP pass complex 14 (mountain_lem_20260926_v7_lp, the full-sheet final)."""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import plate_lib as PL

HERE = Path(__file__).resolve().parent
d = np.load(HERE / "diag" / "c14_diag.npz")
pr = np.load(HERE / "diag" / "proto_ramp.npz")
dj = json.load(open(HERE / "diag" / "c14_diag.json", encoding="utf-8"))
oy, ox = (int(v) for v in d["origin"])
dyk, dxk = float(d["dyk"]), float(d["dxk"])
ctrl = float(dj["proof"]["control_m"]); tol = float(dj["proof"]["tol_m"])
# the crop: the zones' extent + 6 cells (sheet rows / cols)
reg = d["cx"].astype(bool) | d["z1"].astype(bool) | d["z2"].astype(bool)
yy_, xx_ = np.nonzero(reg)
cy0, cy1 = max(0, yy_.min() - 6), min(reg.shape[0], yy_.max() + 7)
cx0, cx1 = max(0, xx_.min() - 6), min(reg.shape[1], xx_.max() + 7)
C = (slice(cy0, cy1), slice(cx0, cx1))
H, W = cy1 - cy0, cx1 - cx0
FY, FX = 16, 10                                   # 2.246 / 1.402 = 1.60 -> 16:10 keeps the physical aspect
g = {k: d[k][C] for k in ("zb", "zraw", "zst", "cls", "cx", "z1", "z2", "crest", "rim", "spur", "rel", "sub", "src", "dst", "blk_a", "reach_s", "reach_d")}
wat = np.isin(g["cls"], (0, 1, 2))

cv = Image.new("RGB", (1640, 1080), (246, 246, 244)); dr = ImageDraw.Draw(cv)
f13 = PL.font(13); f16 = PL.font(17)
dr.text((14, 8), "LP pass complex 14 (mountain_lem_20260926_v7_lp, driver v23, the full-sheet FINAL): why the route proof fails", fill=(0, 0, 0), font=f16)
dr.text((14, 32), f"sheet rows {oy + cy0}-{oy + cy1 - 1}, cols {ox + cx0}-{ox + cx1 - 1} at 1:1 (one native cell = {FX}x{FY} px = {dxk:.2f} km E-W x {dyk:.2f} km N-S; "
        f"north up); control {ctrl:.1f} m, tol {tol:.1f} m, route grade limit 0.25 (frozen, ADQ-119)", fill=(30, 30, 30), font=f13)


def panel(z, x0, y0, title, path=None, extra=None, extra_col=(255, 0, 255)):
    rgb = PL.shaded(z, dyk, dxk, 500.0, 2600.0, wat)
    U = PL.up(rgb, FY, FX)
    PL.wash(U, g["sub"].astype(bool), FY, FX, (60, 200, 90), 0.25)
    if extra is not None:
        PL.wash(U, extra, FY, FX, extra_col, 0.55)
    cv.paste(Image.fromarray(np.clip(U, 0, 255).astype(np.uint8)), (x0, y0))
    dd = ImageDraw.Draw(cv)
    PL.outline(dd, g["z1"].astype(bool), FY, FX, (30, 60, 220), 2, x0, y0)
    PL.outline(dd, g["z2"].astype(bool), FY, FX, (0, 170, 200), 2, x0, y0)
    PL.outline(dd, g["rel"].astype(bool) & g["cx"].astype(bool), FY, FX, (255, 140, 0), 2, x0, y0)
    PL.outline(dd, g["crest"].astype(bool), FY, FX, (220, 0, 0), 3, x0, y0)
    PL.outline(dd, g["cx"].astype(bool), FY, FX, (0, 0, 0), 2, x0, y0)
    PL.outline(dd, g["rim"].astype(bool) | g["spur"].astype(bool), FY, FX, (120, 60, 0), 2, x0, y0)
    for m_, c_ in ((g["src"].astype(bool), (30, 60, 220)), (g["dst"].astype(bool), (0, 170, 200))):
        for y, x in zip(*np.nonzero(m_)):
            X, Y = x0 + x * FX + FX // 2, y0 + y * FY + FY // 2
            dd.ellipse([X - 3, Y - 3, X + 3, Y + 3], fill=c_, outline=(255, 255, 255))
    if path is not None:
        py, px, pz = path
        py = np.asarray(py) - cy0; px = np.asarray(px) - cx0
        pts = [(x0 + x * FX + FX / 2, y0 + y * FY + FY / 2) for y, x in zip(py, px)]
        st = np.hypot(np.diff(py) * dyk, np.diff(px) * dxk) * 1000.0
        gr = np.diff(pz) / np.maximum(st, 1e-6)
        dd.line(pts, fill=(255, 255, 255), width=6); dd.line(pts, fill=(0, 0, 0), width=3)
        for i in np.nonzero(np.abs(gr) > 0.25)[0]:
            dd.line([pts[i], pts[i + 1]], fill=(255, 0, 0), width=6)
    for c_ in (5437, 5449, 5455):                   # the transect columns (panel D)
        X = x0 + (c_ - ox - cx0) * FX + FX // 2
        dd.polygon([(X - 5, y0 - 9), (X + 5, y0 - 9), (X, y0 - 1)], fill=(90, 90, 90))
    dd.rectangle([x0 - 1, y0 - 1, x0 + W * FX, y0 + H * FY], outline=(40, 40, 40))
    for k_, ln_ in enumerate(title.split("\n")[::-1]):
        dd.text((x0, y0 - 28 - 16 * k_), ln_, fill=(0, 0, 0), font=f13)


x0A, y0M = 14, 110
panel(g["zb"], x0A, y0M, "A. FINAL: the least-climb path, grade limit relaxed (red = a step > 0.25)\n"
      "magenta = the frontier of the set side 1 reaches at <= 0.25",
      (d["py"] + 0, d["px"] + 0, d["pz"]), g["blk_a"].astype(bool))
x0B = x0A + W * FX + 24
panel(pr["zb"][C], x0B, y0M, "B. PREVIEW (post hoc on A, not a model run): the floor g = 0.225\n"
      "violet = raised cells; the proof's route (no step > 0.25)", (pr["py"], pr["px"], pr["pz"]), pr["mod"].astype(bool)[C], (150, 60, 220))
xL = x0B + W * FX + 20
yl = PL.legend(dr, (xL, y0M), [
    ((60, 200, 90), "cells <= control + tol (the proof's sub-graph)"), ((30, 60, 220), "approach zone side 1 (S) + low ground (dots)"),
    ((0, 170, 200), "approach zone side 2 (N) + low ground (dots)"), ((0, 0, 0), "the complex (the class-9 polygon)"),
    ((220, 0, 0), "the crest (held at Hc = 2,070-2,111 m)"), ((255, 140, 0), "released approach cells"), ((120, 60, 0), "held rim / spur (mountain)"),
    ((255, 0, 255), "A: frontier of the side-1 set at <= 0.25"), ((150, 60, 220), "B: cells raised by the floor"), ((255, 0, 0), "a path step steeper than 0.25")], f13)
gs = dj["g_star"]
txt = [
    "DIAGNOSIS (the driver's own proof reproduced on the",
    "full-sheet final: bottleneck 2069.9 m, usable 0.0, no route)",
    "- the sub-graph <= control + tol is CONNECTED: 657 of 666",
    "  region cells, one component; no wall, no held cell, no gap",
    f"- the bottleneck GRADE (the minimal max-step joining the two",
    f"  sides' low ground inside it) = {gs:.3f} > 0.25: a CLIFF",
    f"- at <= 0.25 side 1 reaches {int(d['reach_s'].sum())} cells, side 2 {int(d['reach_d'].sum())}; the 99",
    "  frontier edges of the side-1 set (0.42-0.54) all climb onto",
    "  CREST cells (held; not rim, not spur) from zone-1 margin",
    "  cells (56, class 11) and released cells (43)",
    "- the complex is 4-9 rows (9-20 km) thick N-S; the crest band",
    "  (thickened toward side 1) fills its south half, so the crest",
    "  touches zone 1 directly on most columns (no S approach)",
    "- zone 1 (class 11, uplift faded to ~0 at the contact) was cut",
    "  by the model ~490 m below its start (1,301 -> 815 m):",
    "  1,100-1,300 m over ONE 2.25-2.65 km step (0.42-0.54)",
    "- side 2 (N) climbs 1-4 released cells at 0.13-0.31/step",
    "- the pass fit's side shift (-153..-415 m, p50 -250) drags",
    "  the approach down with the eroded zone"]
yy = yl + 12
for t in txt:
    dr.text((xL, yy), t, fill=(0, 0, 0), font=f13); yy += 17


def grades(py, px, pz):
    st = np.hypot(np.diff(py) * dyk, np.diff(px) * dxk) * 1000.0
    return np.diff(pz) / np.maximum(st, 1e-6), np.concatenate([[0.0], np.cumsum(st) / 1000.0])


yP = y0M + H * FY + 80
g1, s1 = grades(d["py"], d["px"], d["pz"])
g2, s2 = grades(pr["py"], pr["px"], pr["pz"])
P = PL.Plot(dr, (70, yP, 760, yP + 230), (0.0, max(s1[-1], s2[-1]) + 0.5), (500, 2300),
            "C. elevation along the path, S -> N: black = A's path (the proof's cost, grade limit relaxed; red = step > 0.25);\n"
            "green dashed = B's proven route on the preview floor", "distance along the path (km)", "m")
P.hline(ctrl + tol, (0, 120, 0), "control + tol"); P.hline(ctrl, (120, 120, 120))
P.line(s1, d["pz"], (0, 0, 0), 2)
for i in np.nonzero(np.abs(g1) > 0.25)[0]:
    P.line(s1[i:i + 2], d["pz"][i:i + 2], (230, 0, 0), 5)
    dr.text((P.X((s1[i] + s1[i + 1]) / 2) + 6, P.Y((d["pz"][i] + d["pz"][i + 1]) / 2)), f"{g1[i]:+.2f}", fill=(200, 0, 0), font=f13)
P.dots(s1, d["pz"], (0, 0, 0), 3)
P.line(s2, pr["pz"], (0, 150, 60), 2, dash=True); P.dots(s2, pr["pz"], (0, 150, 60), 3)
cols = [5437, 5449, 5455]
ys_ = np.arange(max(0, 2436 - oy), min(d["zb"].shape[0], 2466 - oy))
Q = PL.Plot(dr, (860, yP, 1620, yP + 230), (0.0, (ys_.size - 1) * dyk), (500, 2300),
            "D. N -> S transects at cols 5437 (black) / 5449 (blue) / 5455 (orange): final (solid), model raw (dashed),\n"
            "start (thin); red dots = crest cells; the zone-1 margin sits 1,100-1,300 m under the crest one cell away",
            f"km from row {ys_[0] + oy} (N) to row {ys_[-1] + oy} (S)", "m")
Q.hline(ctrl + tol, (0, 120, 0))
for c_, colr in zip(cols, [(0, 0, 0), (40, 90, 220), (210, 110, 0)]):
    x = c_ - ox
    km_ = (ys_ - ys_[0]) * dyk
    Q.line(km_, d["zst"][ys_, x], colr, 1)
    Q.line(km_, d["zraw"][ys_, x], colr, 1, dash=True)
    Q.line(km_, d["zb"][ys_, x], colr, 3)
    cm = d["crest"][ys_, x].astype(bool)
    Q.dots(km_[cm], d["zb"][ys_, x][cm], (220, 0, 0), 4)
dr.text((14, 1056), "zone 1 = the S side (rows 2454-2462), zone 2 = the N side (rows 2440-2448); the crest runs E-W along the corridor (42.5 km). "
        "Arrows on top of A/B mark the transect columns of D.", fill=(40, 40, 40), font=f13)
out = HERE / "plates" / "c14_diagnosis_v7_lp.png"
out.parent.mkdir(exist_ok=True)
cv.save(out)
print(out, cv.size, (H, W))
