"""agent_D: the v23 | v24 (--pass-ramp) plate of LP pass complex 14 on a window run (argv: run_v23 run_v24 y0 x0 h w label)."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.sparse.csgraph import dijkstra

import plate_lib as PL

HERE = Path(__file__).resolve().parent
MOD = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling")
sys.path.insert(0, str(MOD / "scripts")); sys.path.insert(0, str(HERE / "v24"))
import l3_mountain_lem_v24 as D  # noqa: E402

ra, rb = HERE / "runs" / sys.argv[1], HERE / "runs" / sys.argv[2]
Y0, X0, HH, WW = (int(v) for v in sys.argv[3:7]); label = sys.argv[7]
BBOX = [2410, 2493, 5395, 5497]
RF = MOD / "intermediates" / "rf1"
sw = (slice(Y0, Y0 + HH), slice(X0, X0 + WW))
F = np.load(RF / "uplift_field_20260926_v6_lp" / "lp_uplift_field.npz")
prot = F["protect"][sw].copy(); pcol = F["pass_col"][sw].copy(); zs = F["z_start"][sw].astype(np.float32)
cls = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz")["cls"][sw]
z_rec = np.load(RF / "partition_20260924_v17d_lp" / "lp_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float32)
nt = D.G.NativeTransform.from_json(RF / "c1/refit_drymatched_20260918/lp/candidate_transform.json")
rows = D.pass_geometry(cls, prot, pcol, z_rec, zs, nt, Y0, X0)
r = [q for q in rows if q["bbox"] == BBOX][0]
bs = r["bs"]; dyk, dxk = r["dyk"], r["dxk"]
za = np.load(ra / "lp_lem.npy")[bs].astype(np.float64); zb = np.load(rb / "lp_lem.npy")[bs].astype(np.float64)
fill = np.load(rb / "pass_ramp_v24.npz")["fill"][bs]
RA = json.load(open(ra / "report.json", encoding="utf-8")); RB = json.load(open(rb / "report.json", encoding="utf-8"))
ca = [c for c in RA["pass_saddles_v19"]["complexes"] if c["bbox"] == BBOX][0]
cb = [c for c in RB["pass_saddles_v19"]["complexes"] if c["bbox"] == BBOX][0]
rtb = [q for q in json.load(open(rb / "pass_routes_v19.json", encoding="utf-8")) if q["id"] == cb["id"]][0]
pyb = np.array(rtb["y"]) - bs[0].start; pxb = np.array(rtb["x"]) - bs[1].start; pzb = np.array(rtb["z"])
# v23: the proof's least-climb path with the grade limit relaxed (the proof's cost and region)
z1, z2 = r["zones"]; reg = r["cx"] | z1 | z2
lim = np.where(r["cx"], r["Hc"] + r["tol"], r["ctrl_med"] + r["tol"])
src_m = z1 & (za <= np.percentile(za[z1], 25)); dst_m = z2 & (za <= np.percentile(za[z2], 25))
sub = reg & (za <= lim + 0.01)
G_, idx, ys, xs = D._grid_graph(sub, dyk, dxk, za, D.PASS_CLIMB_W)
dd, pred, _ = dijkstra(G_, directed=True, indices=idx[src_m & sub], min_only=True, return_predecessors=True)
dst = idx[dst_m & sub]; j = int(dst[np.argmin(dd[dst])]); pth = [j]
while pred[pth[-1]] >= 0:
    pth.append(int(pred[pth[-1]]))
pth = pth[::-1]
pya, pxa = ys[pth], xs[pth]; pza = za[pya, pxa]
# texture / change measures
raised = fill > 0
rel3 = lambda z_: D.ndimage.maximum_filter(z_, 3) - D.ndimage.minimum_filter(z_, 3)
meas = dict(region_px=int(reg.sum()), raised_px=int(raised.sum()), raised_share_of_region=round(float(raised.sum() / reg.sum()), 3),
            raised_in_complex=int((raised & r["cx"]).sum()), raised_in_zones=int((raised & ~r["cx"]).sum()),
            fill_m_p50_p90_max=[round(float(np.percentile(fill[raised], 50)), 1), round(float(np.percentile(fill[raised], 90)), 1), round(float(fill[raised].max()), 1)],
            relief3x3_raised_p50_v23_v24=[round(float(np.median(rel3(za)[raised])), 1), round(float(np.median(rel3(zb)[raised])), 1)],
            slope_gt_025_share_region_v23_v24=[round(float((D._slope_max(za, dyk, dxk)[reg] > 0.25).mean()), 3), round(float((D._slope_max(zb, dyk, dxk)[reg] > 0.25).mean()), 3)],
            changed_outside_region=int(((za != zb) & ~reg).sum()))
print(json.dumps(meas))
# crop
yy_, xx_ = np.nonzero(reg)
cy0, cy1 = max(0, yy_.min() - 6), min(reg.shape[0], yy_.max() + 7)
cx0, cx1 = max(0, xx_.min() - 6), min(reg.shape[1], xx_.max() + 7)
C = (slice(cy0, cy1), slice(cx0, cx1)); H, W = cy1 - cy0, cx1 - cx0
FY, FX = 16, 10
wat = np.isin(cls[bs][C], (0, 1, 2))
cv = Image.new("RGB", (1660, 1120), (246, 246, 244)); dr = ImageDraw.Draw(cv)
f13 = PL.font(13); f16 = PL.font(17)
oy, ox = bs[0].start + Y0, bs[1].start + X0
dr.text((14, 8), f"LP pass complex 14, window run {label} (y0 {Y0} x0 {X0} {HH}x{WW}; the Q5 flags; v6 field): driver v23 | v24 --pass-ramp", fill=(0, 0, 0), font=f16)
dr.text((14, 32), f"sheet rows {oy + cy0}-{oy + cy1 - 1}, cols {ox + cx0}-{ox + cx1 - 1} at 1:1 ({FX}x{FY} px per native cell = {dxk:.2f} x {dyk:.2f} km; north up); "
        f"control {ca['control_m']} m, tol {ca['tol_m']} m; the proof unchanged (grade limit 0.25, usable >= 0.5)", fill=(30, 30, 30), font=f13)


def panel(z, x0, y0, title, py, px, pz, wash=None):
    rgb = PL.shaded(z[C], dyk, dxk, 500.0, 2600.0, wat)
    U = PL.up(rgb, FY, FX)
    if wash is not None:
        PL.wash(U, wash[C], FY, FX, (150, 60, 220), 0.5)
    cv.paste(Image.fromarray(np.clip(U, 0, 255).astype(np.uint8)), (x0, y0))
    dd = ImageDraw.Draw(cv)
    PL.outline(dd, z1[C], FY, FX, (30, 60, 220), 2, x0, y0)
    PL.outline(dd, z2[C], FY, FX, (0, 170, 200), 2, x0, y0)
    PL.outline(dd, r["crest"][C], FY, FX, (220, 0, 0), 3, x0, y0)
    PL.outline(dd, r["cx"][C], FY, FX, (0, 0, 0), 2, x0, y0)
    py_ = np.asarray(py) - cy0; px_ = np.asarray(px) - cx0
    pts = [(x0 + x * FX + FX / 2, y0 + y * FY + FY / 2) for y, x in zip(py_, px_)]
    st = np.hypot(np.diff(py) * dyk, np.diff(px) * dxk) * 1000.0
    gr = np.diff(pz) / np.maximum(st, 1e-6)
    dd.line(pts, fill=(255, 255, 255), width=6); dd.line(pts, fill=(0, 0, 0), width=3)
    for i in np.nonzero(np.abs(gr) > 0.25)[0]:
        dd.line([pts[i], pts[i + 1]], fill=(255, 0, 0), width=6)
    dd.rectangle([x0 - 1, y0 - 1, x0 + W * FX, y0 + H * FY], outline=(40, 40, 40))
    for k_, ln_ in enumerate(title.split(chr(10))[::-1]):
        dd.text((x0, y0 - 22 - 16 * k_), ln_, fill=(0, 0, 0), font=f13)


y0M = 100
panel(za, 14, y0M, "v23: NO ROUTE; black = the least-climb path with the" + chr(10) + "grade limit relaxed (red = a step > 0.25)", pya, pxa, pza)
x0B = 14 + W * FX + 24
panel(zb, x0B, y0M, "v24 --pass-ramp: PROVEN; black = the proof's route" + chr(10) + "violet = cells raised by the graded approach floor", pyb, pxb, pzb, raised)
xL = x0B + W * FX + 20


def row(c):
    rt = c.get("route") or {}
    return [str(c.get("ok")), "yes" if c.get("route") else "none", str(rt.get("max_grade", "-")), str(rt.get("counter_climb_m", "-")),
            str(c.get("usable_crest_share")), str(c.get("flat_share")), f"{c.get('bypass')}/{c.get('bypass_foot')}",
            str(c.get("bottleneck_m")), str(rt.get("max_m", "-")), str(rt.get("drop_to_sides_m", "-")), str(rt.get("length_km", "-"))]


hdr = ["ok", "route", "max step", "counter-climb m", "usable crest", "flat share", "bypass/foot", "bottleneck m", "col m", "drop to sides m", "route km"]
va, vb = row(ca), row(cb)
yy = y0M - 20
dr.text((xL, yy), "the proof row of complex 14", fill=(0, 0, 0), font=f16); yy += 26
dr.text((xL, yy), "", font=f13)
dr.text((xL + 130, yy), "v23", fill=(0, 0, 0), font=f13); dr.text((xL + 280, yy), "v24 --pass-ramp", fill=(0, 0, 0), font=f13); yy += 18
for h_, a_, b_ in zip(hdr, va, vb):
    dr.text((xL, yy), h_, fill=(40, 40, 40), font=f13)
    dr.text((xL + 130, yy), a_, fill=(160, 0, 0) if a_ in ("False", "none", "0.0") else (0, 0, 0), font=f13)
    dr.text((xL + 280, yy), b_, fill=(0, 120, 0) if b_ in ("True", "yes") else (0, 0, 0), font=f13)
    yy += 18
yy += 12
fr = json.load(open(rb / "report.json", encoding="utf-8")).get("pass_ramp_v24", {}).get("complexes", [{}])[0]
for t in [f"raised cells: {meas['raised_px']} of the {meas['region_px']} region cells", f"  (complex {meas['raised_in_complex']}, approach zones {meas['raised_in_zones']})",
          f"fill m p50 / p90 / max: {meas['fill_m_p50_p90_max']}", f"3x3 relief of the raised cells p50: {meas['relief3x3_raised_p50_v23_v24'][0]} -> {meas['relief3x3_raised_p50_v23_v24'][1]} m",
          f"region cells steeper than 0.25: {meas['slope_gt_025_share_region_v23_v24'][0]} -> {meas['slope_gt_025_share_region_v23_v24'][1]}",
          f"cells changed outside the region: {meas['changed_outside_region']}; ceilings lifted: {fr.get('ceiling_lifted_px')}",
          f"gates v23: pass_route_proof {RA['gates']['pass_route_proof']}, all others green", f"gates v24: all_green {RB['all_green']}",
          "raw / start / domain / pass frame / tiles: bit-exact v23 = v24"]:
    dr.text((xL, yy), t, fill=(0, 0, 0), font=f13); yy += 17
yy = PL.legend(dr, (xL, yy + 10), [((30, 60, 220), "approach zone side 1 (S)"), ((0, 170, 200), "approach zone side 2 (N)"), ((0, 0, 0), "the complex"),
                                   ((220, 0, 0), "the crest (held)"), ((150, 60, 220), "raised by the floor (v24)"), ((255, 0, 0), "a path step > 0.25")], f13)


def grades(py, px, pz):
    st = np.hypot(np.diff(py) * dyk, np.diff(px) * dxk) * 1000.0
    return np.diff(pz) / np.maximum(st, 1e-6), np.concatenate([[0.0], np.cumsum(st) / 1000.0])


yP = y0M + H * FY + 90
ga, sa = grades(pya, pxa, pza); gb, sb = grades(pyb, pxb, pzb)
Pl = PL.Plot(dr, (70, yP, 780, yP + 260), (0.0, max(sa[-1], sb[-1]) + 0.5), (500, 2300),
             "the path profiles, S -> N: black = v23 (grade limit relaxed; red = a step > 0.25);" + chr(10) + "green = v24's proven route; grey dashed = v23's surface under v24's route",
             "distance along the path (km)", "m")
Pl.hline(ca["control_m"] + ca["tol_m"], (0, 120, 0), "control + tol"); Pl.hline(ca["control_m"], (120, 120, 120))
Pl.line(sa, pza, (0, 0, 0), 2)
for i in np.nonzero(np.abs(ga) > 0.25)[0]:
    Pl.line(sa[i:i + 2], pza[i:i + 2], (230, 0, 0), 5)
    dr.text((Pl.X((sa[i] + sa[i + 1]) / 2) + 6, Pl.Y((pza[i] + pza[i + 1]) / 2)), f"{ga[i]:+.2f}", fill=(200, 0, 0), font=f13)
Pl.dots(sa, pza, (0, 0, 0), 3)
Pl.line(sb, za[pyb, pxb], (140, 140, 140), 1, dash=True)
Pl.line(sb, pzb, (0, 150, 60), 3); Pl.dots(sb, pzb, (0, 150, 60), 4)
for i in range(len(gb)):
    dr.text((Pl.X((sb[i] + sb[i + 1]) / 2) - 12, Pl.Y((pzb[i] + pzb[i + 1]) / 2) + 6), f"{gb[i]:+.2f}", fill=(0, 110, 40), font=PL.font(11))
# N-S transects on v23 and v24 at three columns crossing the complex
cols = [5437, 5449, 5455]
ys_ = np.arange(max(0, 2436 - oy), min(za.shape[0], 2466 - oy))
Q = PL.Plot(dr, (880, yP, 1640, yP + 260), (0.0, (ys_.size - 1) * dyk), (500, 2300),
            "N -> S transects at cols 5437 (black) / 5449 (blue) / 5455 (orange):" + chr(10) + "v23 dashed, v24 solid; red dots = crest cells",
            f"km from row {ys_[0] + oy} (N) to row {ys_[-1] + oy} (S)", "m")
Q.hline(ca["control_m"] + ca["tol_m"], (0, 120, 0))
for c_, colr in zip(cols, [(0, 0, 0), (40, 90, 220), (210, 110, 0)]):
    x = c_ - ox
    km_ = (ys_ - ys_[0]) * dyk
    Q.line(km_, za[ys_, x], colr, 1, dash=True)
    Q.line(km_, zb[ys_, x], colr, 3)
    cm = r["crest"][ys_, x]
    Q.dots(km_[cm], zb[ys_, x][cm], (220, 0, 0), 4)
out = HERE / "plates" / f"c14_v23_v24_{label}.png"
cv.save(out)
print(out, cv.size)
json.dump(dict(measures=meas, v23=ca, v24=cb), open(HERE / "diag" / f"ab_{label}.json", "w"), indent=1, default=str)
