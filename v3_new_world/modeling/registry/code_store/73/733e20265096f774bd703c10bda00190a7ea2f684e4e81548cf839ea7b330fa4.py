"""Agent K: the FULL-FRAME Stage D check on the final field (untracked; driver v35, the chain v4 flags): per island the
area, mean / max, the summit or highs against the R107-6 bands, the Stage A instruments (c1_dem_anchors_v1.metrics) and the
v1 incision measure on the island core (>= 5 km from the sea), the highest coast cell (the 1,100 m cap) and the cliff arcs
against their design; a plate of the five islands (fixed light 315/45, a light hypsometric tint, 1/2).
    python k47_full_plate.py <run dir> <partition dir> <out png> <out json>"""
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

RUN, PART, OUTP, OUTJ = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
SLUG = "farhold_group"
F = {s: ImageFont.truetype("C:/Windows/Fonts/arial.ttf", s) for s in (12, 13)}
FB = {s: ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", s) for s in (13, 17)}
S4 = ndimage.generate_binary_structure(2, 1)
NAMES = {1: "W-ISL-01 Titha", 2: "W-ISL-02", 3: "W-ISL-03 (+04)", 5: "W-ISL-05 Mon Alar", 6: "W-ISL-06"}
BANDS = {1: ("summit (held datum)", 6500.0, 6500.0, (10, 11)), 2: ("central high", 1900.0, 2300.0, (20,)), 3: ("central highs", 1500.0, 1900.0, (20,)),
         5: ("massifs", 2200.0, 2700.0, (30,)), 6: ("central high", 2400.0, 2800.0, (20,))}


def hs_fixed(z, step_km):
    gy, gx = np.gradient(z.astype(np.float64), step_km * 1000.0)
    a, h = np.radians(315.0), np.radians(45.0)
    s = (np.sin(h) + np.cos(h) * (gx * np.cos(a) - gy * np.sin(a))) / np.sqrt(1 + gx ** 2 + gy ** 2)
    return np.clip(s, 0, 1)


def render(z, water, step):
    hs = hs_fixed(z, step)
    stops = np.array([0, 300, 800, 1500, 2500, 4000, 6500.0])
    cols = np.array([(118, 160, 96), (168, 186, 116), (206, 196, 140), (196, 160, 118), (170, 132, 110), (200, 196, 196), (250, 250, 250)], float)
    t = np.clip(z, 0, 6500)
    rgb = np.stack([np.interp(t, stops, cols[:, i]) for i in range(3)], -1) * (0.35 + 0.75 * hs[..., None])
    rgb[water] = (150, 180, 210)
    return np.clip(rgb, 0, 255).astype(np.uint8)


def incision(z, land):
    yy, xx = np.mgrid[-3:4, -3:4]
    clo = ndimage.grey_closing(np.where(land, z, 0.0), footprint=(yy ** 2 + xx ** 2) <= 9)
    return np.maximum(clo - z, 0.0)


z = np.load(RUN / f"{SLUG}_lem.npy").astype(np.float64)
P = np.load(PART / f"{SLUG}_partition.npz")
isl, zone, cls = P["island_id"], P["zone"], P["cls"]
cliff, cliff_h = P["cliff"], P["cliff_h"]
rep = json.loads((RUN / "report.json").read_text(encoding="utf-8"))
land = cls > 0
coast = land & ndimage.binary_dilation(~land, S4)
res = dict(run=str(RUN), gates=rep["gates"], all_green=rep["all_green"], seconds=rep["seconds"], domain_px=rep["domain_px"],
           tiles=rep["tiles"], frame=rep.get("sheet_geom_v35"), islands={})
for iid, nm in NAMES.items():
    m = isl == iid
    ys, xs = np.nonzero(m)
    sl = (slice(max(0, ys.min() - 20), ys.max() + 21), slice(max(0, xs.min() - 20), xs.max() + 21))
    mm = m[sl]; zz = z[sl]; ld = land[sl]
    core = mm & (ndimage.distance_transform_edt(ld) >= 5)
    outl = ~ld; outl[0, :] = outl[-1, :] = outl[:, 0] = outl[:, -1] = True
    met = DA.metrics(zz, 1.0, core, ld, outl)
    inc = incision(zz, ld)
    hi = core & (zz >= 200.0)
    lab, zb = BANDS[iid][0], BANDS[iid]
    zm = np.isin(zone[sl], zb[3]) & mm
    cst = coast[sl] & mm
    arc = cst & (cliff[sl] == 1)
    res["islands"][nm] = dict(area_cells=int(mm.sum()), mean_m=round(float(zz[mm].mean()), 1), max_m=round(float(zz[mm].max()), 1),
                              high=dict(what=lab, band_m=[zb[1], zb[2]], max_m=round(float(zz[zm].max()), 1) if zm.any() else None,
                                        in_band=bool(zb[1] - 1e-6 <= float(zz[zm].max()) <= zb[2] + 1e-6) if zm.any() else None),
                              band_rms_m={k: round(v, 1) for k, v in met.get("band_rms_m", {}).items()}, relief10_median_m=met.get("local_relief_10km_m", {}).get("median"),
                              valley_spacing_km=met.get("valley_spacing_km"), hypsometric_integral=met.get("hypsometric_integral"),
                              uncut_share_ge200m=round(float((inc[hi] < 30.0).mean()), 3) if hi.any() else None,
                              incision_p90_max_m=[round(float(np.percentile(inc[core], 90)), 1), round(float(inc[core].max()), 1)],
                              coast=dict(cells=int(cst.sum()), max_m=round(float(zz[cst].max()), 1), cap_ok=bool(zz[cst].max() <= 1100.0),
                                         arc_cells=int(arc.sum()), arc_top_p50_m=round(float(np.median(zz[arc])), 1) if arc.any() else None,
                                         arc_design_p50_m=round(float(np.median(cliff_h[sl][arc])), 1) if arc.any() else None,
                                         share_ge_100m=round(float((zz[cst] >= 100.0).mean()), 4)))
    print(nm, json.dumps(res["islands"][nm]))
res["summit_6500_cells"] = int((z >= 6500.0 - 1e-6).sum())
res["max_m"] = float(z.max())
OUTJ.write_text(json.dumps(res, indent=1), encoding="utf-8")
f = 2
im = Image.fromarray(render(z[::f, ::f], ~land[::f, ::f], f * 1.0))
plate = Image.new("RGB", (im.size[0] + 20, im.size[1] + 120 + 32 * len(NAMES)), (248, 246, 240))
d = ImageDraw.Draw(plate)
d.text((10, 8), "Stage H v3 (Agent K): the FULL-FRAME Stage D check on the final field -- the five Farhold world islands (driver v35, chain v4 flags, untracked)", font=FB[17], fill=(0, 0, 0))
d.text((10, 32), f"farhold_group 3296 x 2304 at 1 km (1/2 here); fixed light 315/45, no exaggeration; gates {'ALL GREEN' if rep['all_green'] else rep['gates']}; "
                 f"{rep['tiles']} tiles, {rep['seconds']['total']:.0f} s; the plains (Titha N/W, Mon Alar's lowlands) are held for Stage F", font=F[13], fill=(30, 30, 30))
plate.paste(im, (10, 56))
y_ = 66 + im.size[1]
for i, (nm, r) in enumerate(res["islands"].items()):
    b = r["band_rms_m"]
    d.text((10, y_ + 32 * i), f"{nm}: mean {r['mean_m']:.0f} m, max {r['max_m']:.0f} m; {r['high']['what']} max {r['high']['max_m']} m (band {r['high']['band_m'][0]:.0f}-{r['high']['band_m'][1]:.0f}: "
                              f"{'in' if r['high']['in_band'] else 'OUT'}); bands 2-6/6-15/15-40 {b.get('2-6km')}/{b.get('6-15km')}/{b.get('15-40km')} m; valley sp. {r['valley_spacing_km']} km",
           font=F[12], fill=(0, 0, 0))
    d.text((30, y_ + 32 * i + 15), f"uncut {r['uncut_share_ge200m']}; incision p90/max {r['incision_p90_max_m']} m; highest coast cell {r['coast']['max_m']} m (cap 1,100: {'OK' if r['coast']['cap_ok'] else 'EXCEEDED'}); "
                                   f"cliff arcs top p50 {r['coast']['arc_top_p50_m']} m vs design {r['coast']['arc_design_p50_m']} m", font=F[12], fill=(0, 0, 0))
plate.save(OUTP)
print(OUTP, plate.size)
