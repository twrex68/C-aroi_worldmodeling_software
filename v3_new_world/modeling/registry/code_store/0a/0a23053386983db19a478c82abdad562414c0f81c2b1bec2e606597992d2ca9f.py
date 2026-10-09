"""Agent K (v4 copy of k44_window_plate.py: the driver named from the run's report, "no coast in the window" when there is
none; K57_DRIVER overrides the driver label): a Stage H Stage-D WINDOW plate beside its ETOPO 2022 analogues at matched km/px (1 km), fixed light
(315 deg / 45 deg, no exaggeration, the driver's hs_fixed), with the Stage A instruments (c1_dem_anchors_v1.metrics: band
RMS 2-6 / 3-6 / 6-15 / 15-40 km, local relief, drainage density -> valley spacing, hypsometric integral) and the v1
proposal's incision measure (grey closing with a 6 km disc; incision = closing - z; uncut = land >= 200 m with incision
< 30 m) on named masks of the window (zones of the partition) and on each analogue's core.
    python k44_window_plate.py <run dir> <partition dir> <out png> <out json> <title> <mask spec> <analogues>
  mask spec: NAME=ZONES[@ISLAND] separated by ';', e.g. "shield=10;hill ring=12;plateau=13;edge=14"
  analogues: NAME separated by ',' (etopo2022_windows_20260924_v1 names), optional NAME:y0:x0:h:w crop at 1 km."""
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PROJECT = Path(os.environ.get("CEAROI_PROJECT", r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding"))
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import c1_dem_anchors_v1 as DA  # noqa: E402

RUN, PART, OUTP, OUTJ, TITLE, MSPEC, ANA = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]), sys.argv[5], sys.argv[6], sys.argv[7]
WIN = PROJECT / "v3_new_world/modeling/intermediates/rf1/etopo2022_windows_20260924_v1"
SLUG = "farhold_group"
F = {s: ImageFont.truetype("C:/Windows/Fonts/arial.ttf", s) for s in (12, 13, 14)}
FB = {s: ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", s) for s in (13, 15, 17)}


def hs_fixed(z, step_km, exag=1.0):
    gy, gx = np.gradient(z.astype(np.float64), step_km * 1000.0 / exag)
    a, h = np.radians(315.0), np.radians(45.0)
    s = (np.sin(h) + np.cos(h) * (gx * np.cos(a) - gy * np.sin(a))) / np.sqrt(1 + gx ** 2 + gy ** 2)
    return (np.clip(s, 0, 1) * 255).astype(np.uint8)


def render(z, water):
    hs = hs_fixed(z, 1.0).astype(np.float64) / 255.0
    # a light hypsometric tint under the fixed light (0, 500, 1,000, 2,000, 3,000, 6,500 m)
    stops = np.array([0, 300, 800, 1500, 2500, 4000, 6500.0])
    cols = np.array([(118, 160, 96), (168, 186, 116), (206, 196, 140), (196, 160, 118), (170, 132, 110), (200, 196, 196), (250, 250, 250)], float)
    t = np.clip(z, 0, 6500)
    rgb = np.stack([np.interp(t, stops, cols[:, i]) for i in range(3)], -1)
    rgb = rgb * (0.35 + 0.75 * hs[..., None])
    rgb[water] = (150, 180, 210)
    return np.clip(rgb, 0, 255).astype(np.uint8)


def incision(z, land):
    rr = 3
    yy, xx = np.mgrid[-rr:rr + 1, -rr:rr + 1]
    disc = (yy ** 2 + xx ** 2) <= rr * rr
    clo = ndimage.grey_closing(np.where(land, z, 0.0), footprint=disc)
    inc = np.maximum(clo - z, 0.0)
    hi = land & (z >= 200.0)
    return inc, (float((inc[hi] < 30.0).mean()) if hi.any() else None)


def measure(z, land, mask, name):
    outlets = ~land
    outlets[0, :] = outlets[-1, :] = outlets[:, 0] = outlets[:, -1] = True
    m = DA.metrics(z.astype(np.float64), 1.0, mask, land, outlets)
    inc, unc = incision(z, land)
    hi = mask & (z >= 200.0)
    m["uncut_share_ge200m"] = round(float((inc[hi] < 30.0).mean()), 3) if hi.any() else None
    m["incision_p90_max_m"] = [round(float(np.percentile(inc[mask], 90)), 1), round(float(inc[mask].max()), 1)] if mask.any() else None
    m["mask"] = name
    return m


def short(m):
    if "band_rms_m" not in m:
        return f"{m.get('mask')}: {m.get('note')}"
    b = m["band_rms_m"]
    return (f"{m['mask']}: {m['n_cells']} km2; band RMS 2-6 {b['2-6km']:.0f} / 6-15 {b['6-15km']:.0f} / 15-40 {b['15-40km']:.0f} m; "
            f"relief10 {m['local_relief_10km_m']['median']:.0f} m; valley sp. {m['valley_spacing_km']} km; HI {m['hypsometric_integral']:.2f}; "
            f"uncut {m['uncut_share_ge200m']}; incision p90/max {m['incision_p90_max_m']} m; mean {m['elev_mean_m']:.0f}, p99 {m['elev_p99_m']:.0f} m")


rep = json.loads((RUN / "report.json").read_text(encoding="utf-8"))
y0, x0, h, w = rep["window"]
z = np.load(RUN / f"{SLUG}_lem.npy").astype(np.float64)
zs = np.load(RUN / f"{SLUG}_lem_start.npy").astype(np.float64)
P = np.load(PART / f"{SLUG}_partition.npz")
sl = (slice(y0, y0 + h), slice(x0, x0 + w))
cls = P["cls"][sl]; zone = P["zone"][sl]; isl = P["island_id"][sl]
land = cls > 0
dsea = ndimage.distance_transform_edt(land)
edge = np.zeros_like(land); edge[15:-15, 15:-15] = True
core = land & (dsea >= 5) & edge
res = dict(run=str(RUN), window=rep["window"], title=TITLE, gates=rep.get("gates"), all_green=rep.get("all_green"), masks={}, start={}, analogues={})
for part_ in [q for q in MSPEC.split(";") if q.strip()]:
    nm, spec_ = part_.split("=")
    zs_, _, ii = spec_.partition("@")
    m = core & np.isin(zone, [int(v) for v in zs_.split(",")])
    if ii:
        m &= isl == int(ii)
    res["masks"][nm] = measure(z, land, m, nm)
    res["start"][nm] = measure(zs, land, m, nm + " (plan)")
res["masks"]["all land core"] = measure(z, land, core, "all land core")
# the sea cliffs (R107-7 / R108-1: no water-facing drop above 1,100 m): the coast cells' height above the sea (0 m), on the
# layout's arcs (cliff = 1) against their designed tops (cliff_h), and elsewhere; the window edge excluded
coast = land & ndimage.binary_dilation(~land, ndimage.generate_binary_structure(2, 1)) & edge
arc = coast & (P["cliff"][sl] == 1)
res["cliffs"] = dict(coast_cells=int(coast.sum()), max_drop_m=round(float(z[coast].max()), 1) if coast.any() else None,
                     cap_m=1100.0, cap_ok=bool(z[coast].max() <= 1100.0) if coast.any() else None,
                     arc_cells=int(arc.sum()),
                     arc_top_m_p10_p50_p90=[round(float(np.percentile(z[arc], q_)), 1) for q_ in (10, 50, 90)] if arc.any() else None,
                     arc_design_m_p10_p50_p90=[round(float(np.percentile(P["cliff_h"][sl][arc], q_)), 1) for q_ in (10, 50, 90)] if arc.any() else None,
                     other_coast_m_p50_p90=[round(float(np.percentile(z[coast & ~arc], q_)), 1) for q_ in (50, 90)] if (coast & ~arc).any() else None)
print("cliffs:", res["cliffs"])
ana_imgs = []
for a_ in [q for q in ANA.split(",") if q.strip()]:
    parts = a_.split(":")
    nm = parts[0]
    d = np.load(WIN / f"{nm}.npz")
    za = DA.resample(d["z"], float(np.mean(d["lat"])), 1.0)
    za = np.where(za > 0, za, 0.0)
    if len(parts) == 5:
        ay, ax, ah, aw = (int(v) for v in parts[1:])
        za = za[ay:ay + ah, ax:ax + aw]
    la = za > 0
    ds_ = ndimage.distance_transform_edt(la)
    ed_ = np.zeros_like(la); ed_[15:-15, 15:-15] = True
    res["analogues"][nm] = measure(za, la, la & (ds_ >= 5) & ed_, nm + " core")
    ana_imgs.append((nm, render(za, ~la)))
(OUTJ).write_text(json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
# ---- the plate: plan | Stage D (1 px = 1 km, x2), then the analogues at the same scale
Z = 2 if max(h, w) <= 520 else 1
imA = Image.fromarray(render(zs, ~land)).resize((w * Z, h * Z), Image.NEAREST)
imB = Image.fromarray(render(z, ~land)).resize((w * Z, h * Z), Image.NEAREST)
an = [(nm, Image.fromarray(im).resize((im.shape[1] * Z, im.shape[0] * Z), Image.NEAREST)) for nm, im in ana_imgs]
c_ = res["cliffs"]
lines_ = [short(m) for m in res["masks"].values()] + [short(m) for m in res["analogues"].values()] + [
    (f"sea cliffs: {c_['coast_cells']} coast cells, highest coast cell {c_['max_drop_m']} m (cap 1,100 m: {'OK' if c_['cap_ok'] else 'EXCEEDED'}); " if c_['coast_cells']
     else "sea cliffs: no coast in the window (its 15-cell edge excluded); ") +
    f"on the arcs ({c_['arc_cells']} cells) top p10/p50/p90 {c_['arc_top_m_p10_p50_p90']} m vs design {c_['arc_design_m_p10_p50_p90']} m; other coast p50/p90 {c_['other_coast_m_p50_p90']} m"]
txt_h = 18 * (len(lines_) + 4)
ah_ = max([im.size[1] for _, im in an] + [0])
Wp = max(2 * w * Z + 30, sum(im.size[0] + 10 for _, im in an) + 20, 1500)
Hp = 60 + h * Z + 40 + ah_ + 30 + txt_h
plate = Image.new("RGB", (Wp, Hp), (248, 246, 240))
d = ImageDraw.Draw(plate)
d.text((10, 6), TITLE, font=FB[17], fill=(0, 0, 0))
DRV = os.environ.get("K57_DRIVER") or str(rep.get("producer", "driver")).replace(".py", "")
d.text((10, 30), f"left: the plan surface (the Stage D start); right: Stage D ({DRV}, Stage H chain flags, untracked window {rep['window']}); "
                 f"1 px = {1.0 / Z:.1f} km; fixed light 315/45, no exaggeration; gates {'ALL GREEN' if rep.get('all_green') else rep.get('gates')}", font=F[13], fill=(30, 30, 30))
plate.paste(imA, (10, 54)); plate.paste(imB, (20 + w * Z, 54))
yA = 54 + h * Z + 12
d.text((10, yA), "ETOPO 2022 30\" analogues, resampled to 1 km (c1_dem_anchors_v1.resample), the same render and scale:", font=FB[13], fill=(0, 0, 0))
xa = 10
for nm, im in an:
    plate.paste(im, (xa, yA + 22)); d.text((xa + 4, yA + 24), nm, font=FB[13], fill=(255, 255, 255)); xa += im.size[0] + 10
yt = yA + 22 + ah_ + 12
for i, s_ in enumerate(lines_):
    d.text((10, yt + 18 * i), s_, font=F[12], fill=(0, 0, 0))
plate.save(OUTP)
print(OUTP, plate.size)
for s_ in lines_:
    print("  ", s_)
for nm, m in res["start"].items():
    print("   plan:", short(m))
