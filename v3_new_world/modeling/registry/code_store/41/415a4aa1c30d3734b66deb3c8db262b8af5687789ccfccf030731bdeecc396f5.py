"""Agent K (v5 copy of k52: the W-ISL-03 / 06 windows, the zone 24 / 25 labels "Stage D, not F", the v5 version labels): the Stage H FINAL-SURFACE plates beside the ETOPO 2022 analogues at matched km/px (1 km), fixed light
(315 / 45, no exaggeration, a light hypsometric tint), with the Stage A instruments (c1_dem_anchors_v1.metrics: band RMS
2-6 / 6-15 / 15-40 km, local relief, valley spacing, HI) and the v1 incision measure; per window: Stage D (left) | the final
surface after seam grade -> E -> F -> spike grade -> collapse -> integrity (right); plus the full frame, per island.
    python k52_final_plates.py <final surface npy> <stage D lem npy> <partition dir> <plates dir> <out json> <suffix>"""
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

ZF, ZD, PART, PL, OUTJ, SUF = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]), Path(sys.argv[5]), sys.argv[6]
WIN = PROJECT / "v3_new_world/modeling/intermediates/rf1/etopo2022_windows_20260924_v1"
SLUG = "farhold_group"
F = {s: ImageFont.truetype("C:/Windows/Fonts/arial.ttf", s) for s in (12, 13)}
FB = {s: ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", s) for s in (13, 16)}
S4 = ndimage.generate_binary_structure(2, 1)
DLAB = f"{ZD.parent.parent.name}/{ZD.parent.name}"
WINDOWS = [
    ("titha_r111", "W-ISL-01 Titha (R111): the young shield, its three rift zones and the second, older shield with the ridgeline", (2310, 1190, 410, 430),
     {"main shield": (10, 11), "second shield": (17,), "rift ridge beyond toe": (18,), "hill ring": (12,)}, ["hawaii_big_island"]),
    ("titha", "W-ISL-01 Titha: the young shield (summit 6,500 m held) and the W plateau edge", (2345, 1000, 360, 500),
     {"shield": (10,), "hill ring": (12,), "plateau": (13,), "graded edge": (14,), "plains (Stage F)": (15,)}, ["hawaii_big_island", "iceland:0:300:380:500"]),
    ("w-isl-02", "W-ISL-02 (Kauai stage): radial canyon country, planeze, the central high, wet-side cirques", (2517, 86, 642, 784),
     {"central high": (20,), "cirques": (21,), "planeze": (22,), "canyon country": (23,), "valley mouths (type-4: Stage D, not F)": (24,)}, ["kauai", "reunion"]),
    ("w-isl-03", "W-ISL-03 (+04) (Kauai-Oahu stage): two eroded shields and the isthmus", (1175, 234, 634, 410),
     {"central highs": (20,), "cirques": (21,), "planeze": (22,), "canyon country": (23,), "valley mouths (type-4: Stage D, not F)": (24,),
      "isthmus (type-4: Stage D, not F)": (25,)}, ["kauai", "reunion"]),
    ("w-isl-06", "W-ISL-06 (Reunion stage): the radial canyon island", (1499, 1815, 394, 372),
     {"central high": (20,), "cirques": (21,), "planeze": (22,), "canyon country": (23,), "valley mouths (type-4: Stage D, not F)": (24,)}, ["kauai", "reunion"]),
    ("mon_alar", "W-ISL-05 Mon Alar: the SE escarpment, a gorge, the trap benches, a massif", (560, 1380, 500, 520),
     {"massif": (30,), "high plateau": (31,), "benches": (32,), "margin": (33,), "lowland (Stage F)": (34,)}, ["ethiopian_rift", "iceland:0:300:380:500"]),
]


def hs_fixed(z, step_km):
    gy, gx = np.gradient(z.astype(np.float64), step_km * 1000.0)
    a, h = np.radians(315.0), np.radians(45.0)
    s = (np.sin(h) + np.cos(h) * (gx * np.cos(a) - gy * np.sin(a))) / np.sqrt(1 + gx ** 2 + gy ** 2)
    return np.clip(s, 0, 1)


def render(z, water, step=1.0):
    hs = hs_fixed(z, step)
    stops = np.array([0, 300, 800, 1500, 2500, 4000, 6500.0])
    cols = np.array([(118, 160, 96), (168, 186, 116), (206, 196, 140), (196, 160, 118), (170, 132, 110), (200, 196, 196), (250, 250, 250)], float)
    t = np.clip(z, 0, 6500)
    rgb = np.stack([np.interp(t, stops, cols[:, i]) for i in range(3)], -1) * (0.35 + 0.75 * hs[..., None])
    rgb[water] = (150, 180, 210)
    return np.clip(rgb, 0, 255).astype(np.uint8)


def measure(z, land, mask, name):
    outl = ~land
    outl[0, :] = outl[-1, :] = outl[:, 0] = outl[:, -1] = True
    m = DA.metrics(z.astype(np.float64), 1.0, mask, land, outl)
    yy, xx = np.mgrid[-3:4, -3:4]
    clo = ndimage.grey_closing(np.where(land, z, 0.0), footprint=(yy ** 2 + xx ** 2) <= 9)
    inc = np.maximum(clo - z, 0.0)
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


zf = np.load(ZF).astype(np.float64)
zd = np.load(ZD).astype(np.float64)
P = np.load(PART / f"{SLUG}_partition.npz")
cls, zone = P["cls"], P["zone"]
land = cls > 0
res = dict(final=str(ZF), stage_d=str(ZD), windows={}, analogues={})
ana_cache = {}
for key, title, (y0, x0, h, w), masks, anas in WINDOWS:
    sl = (slice(y0, y0 + h), slice(x0, x0 + w))
    ld = land[sl]; zo = zone[sl]; f_ = zf[sl]; d_ = zd[sl]
    core = ld & (ndimage.distance_transform_edt(ld) >= 5)
    edge = np.zeros_like(ld); edge[15:-15, 15:-15] = True
    core &= edge
    wrep = {}
    for nm, zs_ in masks.items():
        m = core & np.isin(zo, zs_)
        wrep[nm] = dict(final=measure(f_, ld, m, nm), stage_d=measure(d_, ld, m, nm + " (Stage D)"))
    wrep["all land core"] = dict(final=measure(f_, ld, core, "all land core"), stage_d=measure(d_, ld, core, "all land core (Stage D)"))
    coast = ld & ndimage.binary_dilation(~ld, S4) & edge
    wrep["coast_max_m"] = round(float(f_[coast].max()), 1) if coast.any() else None
    res["windows"][key] = wrep
    imgs = []
    for a_ in anas:
        parts = a_.split(":"); nm = parts[0]
        if a_ not in ana_cache:
            d = np.load(WIN / f"{nm}.npz")
            za = np.maximum(DA.resample(d["z"], float(np.mean(d["lat"])), 1.0), 0.0)
            if len(parts) == 5:
                ay, ax, ah, aw = (int(v) for v in parts[1:])
                za = za[ay:ay + ah, ax:ax + aw]
            la = za > 0
            ds_ = ndimage.distance_transform_edt(la)
            ed_ = np.zeros_like(la); ed_[15:-15, 15:-15] = True
            ana_cache[a_] = (za, la, measure(za, la, la & (ds_ >= 5) & ed_, nm + " core"))
        za, la, mm = ana_cache[a_]
        res["analogues"][nm] = mm
        imgs.append((nm, render(za, ~la)))
    Z = 2 if max(h, w) <= 520 else 1
    imA = Image.fromarray(render(d_, ~ld)).resize((w * Z, h * Z), Image.NEAREST)
    imB = Image.fromarray(render(f_, ~ld)).resize((w * Z, h * Z), Image.NEAREST)
    an = [(nm, Image.fromarray(im).resize((im.shape[1] * Z, im.shape[0] * Z), Image.NEAREST)) for nm, im in imgs]
    lines_ = ([short(v["final"]) for k_, v in wrep.items() if isinstance(v, dict)] + [short(ana_cache[a_][2]) for a_ in anas]
              + [f"highest coast cell of the window (final): {wrep['coast_max_m']} m (the 1,100 m cap)"])
    ah_ = max(im.size[1] for _, im in an)
    Wp = max(2 * w * Z + 30, sum(im.size[0] + 10 for _, im in an) + 20, 1500)
    Hp = 60 + h * Z + 40 + ah_ + 30 + 18 * (len(lines_) + 2)
    plate = Image.new("RGB", (Wp, Hp), (248, 246, 240)); dd = ImageDraw.Draw(plate)
    dd.text((10, 6), f"Stage H v5 (Agent K): {title} -- the FINAL surface", font=FB[16], fill=(0, 0, 0))
    dd.text((10, 30), f"left: Stage D ({DLAB}); right: the final surface (seam grade v5 -> E v5 (ice limit 2,500-3,000 m) -> F v8 -> spike grade -> collapse -> "
                      f"integrity v5; scratch, Agent K); window {[y0, x0, h, w]}; 1 px = {1.0 / Z:.1f} km; fixed light 315/45, no exaggeration", font=F[13], fill=(30, 30, 30))
    plate.paste(imA, (10, 54)); plate.paste(imB, (20 + w * Z, 54))
    yA = 54 + h * Z + 12
    dd.text((10, yA), "ETOPO 2022 30\" analogues resampled to 1 km (c1_dem_anchors_v1.resample), the same render and scale:", font=FB[13], fill=(0, 0, 0))
    xa = 10
    for nm, im in an:
        plate.paste(im, (xa, yA + 22)); dd.text((xa + 4, yA + 24), nm, font=FB[13], fill=(255, 255, 255)); xa += im.size[0] + 10
    yt = yA + 22 + ah_ + 12
    for i, s_ in enumerate(lines_):
        dd.text((10, yt + 18 * i), s_, font=F[12], fill=(0, 0, 0))
    p = PL / f"stageH_final_{key}_{SUF}.png"
    plate.save(p); print(p, plate.size)
    for s_ in lines_:
        print("  ", s_)
# ---- the full frame, final surface
isl = P["island_id"]
NAMES = {1: "W-ISL-01 Titha", 2: "W-ISL-02", 3: "W-ISL-03 (+04)", 5: "W-ISL-05 Mon Alar", 6: "W-ISL-06"}
coast = land & ndimage.binary_dilation(~land, S4)
res["islands"] = {}
for iid, nm in NAMES.items():
    m = isl == iid
    ys, xs = np.nonzero(m)
    s2 = (slice(max(0, ys.min() - 20), ys.max() + 21), slice(max(0, xs.min() - 20), xs.max() + 21))
    mm_ = m[s2]; ld = land[s2]; zz = zf[s2]
    core = mm_ & (ndimage.distance_transform_edt(ld) >= 5)
    me = measure(zz, ld, core, nm)
    cst = coast[s2] & mm_
    res["islands"][nm] = dict(mean_m=round(float(zz[mm_].mean()), 1), max_m=round(float(zz[mm_].max()), 1), coast_max_m=round(float(zz[cst].max()), 1),
                              band_rms_m={k: round(v, 1) for k, v in me.get("band_rms_m", {}).items()}, valley_spacing_km=me.get("valley_spacing_km"),
                              uncut=me.get("uncut_share_ge200m"), incision_p90_max_m=me.get("incision_p90_max_m"),
                              stageD_mean_m=round(float(zd[s2][mm_].mean()), 1), final_minus_stageD_mean_m=round(float((zz - zd[s2])[mm_].mean()), 1))
    print(nm, json.dumps(res["islands"][nm]))
f = 2
im = Image.fromarray(render(zf[::f, ::f], ~land[::f, ::f], 2.0))
plate = Image.new("RGB", (im.size[0] + 20, im.size[1] + 90 + 34 * len(NAMES)), (248, 246, 240)); dd = ImageDraw.Draw(plate)
dd.text((10, 8), f"Stage H v5 (Agent K): the FINAL surface of the five Farhold world islands (scratch post-D chain on Stage D {DLAB})", font=FB[16], fill=(0, 0, 0))
dd.text((10, 32), "farhold_group 3296 x 2304 at 1 km (1/2 here); fixed light 315/45, no exaggeration; seam grade v5 -> E v5 (ice limit 2,500-3,000 m) -> F v8 -> spike grade -> collapse -> integrity v5", font=F[13], fill=(30, 30, 30))
plate.paste(im, (10, 56))
y_ = 66 + im.size[1]
for i, (nm, r) in enumerate(res["islands"].items()):
    b = r["band_rms_m"]
    dd.text((10, y_ + 34 * i), f"{nm}: mean {r['mean_m']:.0f} m (Stage D {r['stageD_mean_m']:.0f}), max {r['max_m']:.0f} m; bands 2-6/6-15/15-40 {b.get('2-6km')}/{b.get('6-15km')}/{b.get('15-40km')} m; "
                                    f"valley sp. {r['valley_spacing_km']} km", font=F[12], fill=(0, 0, 0))
    dd.text((30, y_ + 34 * i + 15), f"uncut {r['uncut']}; incision p90/max {r['incision_p90_max_m']} m; highest coast cell {r['coast_max_m']} m (cap 1,100 m)", font=F[12], fill=(0, 0, 0))
p = PL / f"stageH_final_full_{SUF}.png"
plate.save(p); print(p, plate.size)
OUTJ.write_text(json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
