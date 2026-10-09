"""Agent K (v5 copy of k56: the labels for layout v3 / spec v3, R112-1) -- THE PLAN PLATE: Titha's rift zones and second, older shield
(layout v2 on spec v2) beside the plan before (layout v1) and the Big Island (ETOPO 2022 30", resampled to 1 km) at the SAME
km per pixel, with the summit-to-summit profiles (the col) and the rift cross-profiles measured the same way on both.
    python k56_r111_plan.py <layout v2 dir> <layout v1 dir> <out png> <out json>"""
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

L2, L1, OUTP, OUTJ = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
SLUG = "farhold_group"
WIN = PROJECT / "v3_new_world/modeling/intermediates/rf1/etopo2022_windows_20260924_v1"
F = {s: ImageFont.truetype("C:/Windows/Fonts/arial.ttf", s) for s in (11, 12, 13, 14)}
FB = {s: ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", s) for s in (13, 15, 18)}
Y0, X0, HH, WW = 2310, 1190, 410, 430          # the Stage D window's crop (frame rows / cols, 1 km)
ZM = 1.5                                       # display zoom (both Titha and the Big Island: the same km per pixel)


def hs_fixed(z, step_km):
    gy, gx = np.gradient(z.astype(np.float64), step_km * 1000.0)
    a, h = np.radians(315.0), np.radians(45.0)
    s = (np.sin(h) + np.cos(h) * (gx * np.cos(a) - gy * np.sin(a))) / np.sqrt(1 + gx ** 2 + gy ** 2)
    return np.clip(s, 0, 1)


def render(z, water):
    hs = hs_fixed(z, 1.0)
    stops = np.array([0, 300, 800, 1500, 2500, 4000, 6500.0])
    cols = np.array([(118, 160, 96), (168, 186, 116), (206, 196, 140), (196, 160, 118), (170, 132, 110), (200, 196, 196), (250, 250, 250)], float)
    t = np.clip(z, 0, 6500)
    rgb = np.stack([np.interp(t, stops, cols[:, i]) for i in range(3)], -1)
    rgb = rgb * (0.35 + 0.75 * hs[..., None])
    rgb[water] = (150, 180, 210)
    return np.clip(rgb, 0, 255).astype(np.uint8)


def up(a):
    im = Image.fromarray(a)
    return im.resize((int(round(a.shape[1] * ZM)), int(round(a.shape[0] * ZM))), Image.NEAREST)


def arc_profile(z, cy, cx, dy, dx, r, bearing, half_deg=25.0, flank_km=10.0):
    """the crest on the arc at distance r (km) from (cy, cx) within +-half_deg of the bearing; returns the arc-distance
    (km, crest at 0) and z - the flank mean (the flanks 10 km to either side), the relief and the width at half relief."""
    bs = np.radians(np.arange(bearing - half_deg, bearing + half_deg + 0.01, 0.25))
    yy = cy - r * np.cos(bs) / dy; xx = cx + r * np.sin(bs) / dx
    zz = ndimage.map_coordinates(z.astype(np.float64), [yy, xx], order=1)
    i = int(np.argmax(zz))
    dth = np.degrees(flank_km / r)

    def at(bd):
        b_ = np.radians(bd)
        return float(ndimage.map_coordinates(z.astype(np.float64), [[cy - r * np.cos(b_) / dy], [cx + r * np.sin(b_) / dx]], order=1)[0])
    bi = float(np.degrees(bs[i]))
    fl = 0.5 * (at(bi - dth) + at(bi + dth))
    s_km = (np.degrees(bs) - bi) * np.radians(1.0) * r
    rel = float(zz[i] - fl)
    half = fl + 0.5 * rel
    a_, b_ = i, i
    while a_ > 0 and zz[a_] > half:
        a_ -= 1
    while b_ < zz.size - 1 and zz[b_] > half:
        b_ += 1
    return s_km, zz - fl, rel, float((b_ - a_) * np.radians(0.25) * r), bi


def line_profile(z, p, q, dy, dx, n=400):
    t = np.linspace(0, 1, n)
    yy = p[0] + (q[0] - p[0]) * t; xx = p[1] + (q[1] - p[1]) * t
    d = t * np.hypot((q[0] - p[0]) * dy, (q[1] - p[1]) * dx)
    return d, ndimage.map_coordinates(z.astype(np.float64), [yy, xx], order=1)


def chart(w, h, series, xlab, ylab, title, xr=None, yr=None, marks=()):
    """a simple line chart: series = [(label, x, y, colour, width)]."""
    im = Image.new("RGB", (w, h), (255, 255, 255)); d = ImageDraw.Draw(im)
    L, R, T, B = 64, 14, 30, 40
    xs = np.concatenate([s_[1] for s_ in series]); ys = np.concatenate([s_[2] for s_ in series])
    x0, x1 = xr if xr else (float(xs.min()), float(xs.max()))
    y0, y1 = yr if yr else (float(ys.min()), float(ys.max()))
    X = lambda v: L + (np.asarray(v) - x0) / (x1 - x0) * (w - L - R)   # noqa: E731
    Y = lambda v: h - B - (np.asarray(v) - y0) / (y1 - y0) * (h - T - B)   # noqa: E731
    d.rectangle([L, T, w - R, h - B], outline=(120, 120, 120))
    for k in range(6):
        yv = y0 + (y1 - y0) * k / 5; yp = float(Y(yv))
        d.line([L, yp, w - R, yp], fill=(232, 232, 232)); d.text((4, yp - 7), f"{yv:,.0f}", font=F[11], fill=(60, 60, 60))
        xv = x0 + (x1 - x0) * k / 5; xp = float(X(xv))
        d.line([xp, T, xp, h - B], fill=(232, 232, 232)); d.text((xp - 12, h - B + 4), f"{xv:,.0f}", font=F[11], fill=(60, 60, 60))
    for (lab, x, y, col, wd) in series:
        pts = list(zip(X(x).tolist(), Y(y).tolist()))
        d.line(pts, fill=col, width=wd)
    yl = T + 4
    for (lab, x, y, col, wd) in series:
        d.line([L + 8, yl + 7, L + 30, yl + 7], fill=col, width=3); d.text((L + 36, yl), lab, font=F[11], fill=(0, 0, 0)); yl += 15
    for (xv, yv, txt) in marks:
        xp, yp = float(X(xv)), float(Y(yv))
        d.ellipse([xp - 4, yp - 4, xp + 4, yp + 4], outline=(0, 0, 0), width=2); d.text((xp + 6, yp - 14), txt, font=F[11], fill=(0, 0, 0))
    d.text((L, 8), title, font=FB[13], fill=(0, 0, 0))
    d.text(((L + w - R) // 2 - 40, h - 18), xlab, font=F[12], fill=(0, 0, 0))
    d.text((4, T - 22), ylab, font=F[11], fill=(0, 0, 0))
    return im


# ---------------------------------------------------------------- Titha: v2 and v1
P2 = np.load(L2 / f"{SLUG}_partition.npz"); z2 = np.load(L2 / f"{SLUG}_elev_feathered.npy").astype(np.float64)
P1 = np.load(L1 / f"{SLUG}_partition.npz"); z1 = np.load(L1 / f"{SLUG}_elev_feathered.npy").astype(np.float64)
rep = json.loads((L2 / f"{SLUG}_partition.json").read_text(encoding="utf-8"))["islands"]["W-ISL-01"]
r111 = rep["r111"]
sl = (slice(Y0, Y0 + HH), slice(X0, X0 + WW))
cls = P2["cls"][sl]; water = cls == 0
zone = P2["zone"][sl]; lines = P2["lines"][sl]; held2 = P2["held"][sl]; held1 = P1["held"][sl]; cone = P2["cone"][sl]
zz2, zz1 = z2[sl], z1[sl]
pal = {0: (205, 226, 240), 10: (168, 112, 86), 11: (92, 58, 48), 12: (204, 168, 112), 13: (224, 204, 146), 14: (196, 208, 138),
       15: (150, 196, 122), 16: (136, 186, 128), 17: (122, 80, 66), 18: (186, 120, 92)}
zrgb = np.zeros(zone.shape + (3,), np.uint8)
for c_, col in pal.items():
    zrgb[zone == c_] = col
hs = hs_fixed(zz2, 1.0)
zrgb = np.clip(zrgb * (0.55 + 0.55 * hs[..., None]), 0, 255).astype(np.uint8)
zrgb[(lines & 16) > 0] = (225, 40, 150)
pits = held2 & ~held1
summit = rep["summit_rc_frame"]; ss = r111["second_shield"]
s2 = ss["summit_rc_frame"]; col = ss["col_rc_frame"]
imZ = up(zrgb); imP = up(render(zz2, water)); imV1 = up(render(zz1, water))
dZ = ImageDraw.Draw(imZ); dP = ImageDraw.Draw(imP)


def mark(dr, rc, txt, shape="o", colr=(0, 0, 0), r_=5):
    x, y = (rc[1] - X0 + 0.5) * ZM, (rc[0] - Y0 + 0.5) * ZM
    if shape == "^":
        dr.polygon([(x, y - r_ - 2), (x - r_, y + r_), (x + r_, y + r_)], outline=colr, fill=None, width=2)
    elif shape == "*":
        dr.line([x - r_, y, x + r_, y], fill=colr, width=2); dr.line([x, y - r_, x, y + r_], fill=colr, width=2)
        dr.ellipse([x - r_, y - r_, x + r_, y + r_], outline=colr, width=2)
    else:
        dr.ellipse([x - r_, y - r_, x + r_, y + r_], outline=colr, width=2)
    if txt:
        dr.text((x + r_ + 3, y - 7), txt, font=FB[13], fill=colr)


lab_p, npit = ndimage.label(pits, np.ones((3, 3), bool))
for c_ in ndimage.center_of_mass(pits, lab_p, range(1, npit + 1)):
    for dr in (dZ, dP):
        mark(dr, (c_[0] + Y0, c_[1] + X0), "", "o", (0, 0, 0), 4)
for cid in np.unique(cone[cone >= 1000]):
    yx = np.argwhere(cone == cid).mean(0)
    mark(dZ, (yx[0] + Y0, yx[1] + X0), "", "o", (255, 255, 255), 2)
for dr in (dZ, dP):
    mark(dr, summit, "Titha 6,500", "^", (0, 0, 0), 7)
    mark(dr, s2, f"second shield {ss['summit_m']:,.0f}", "^", (0, 0, 120), 7)
    mark(dr, col, f"col {ss['col_m']:,.0f}", "*", (160, 0, 0), 6)
for r_ in r111["rifts"]:
    e = r_["crest_end_rc_window"]
    # the window coordinates of the layout's Titha window: recover from the summit offset
pr = rep["window_yxyx"]
for r_ in r111["rifts"]:
    e = r_["crest_end_rc_window"]
    rc_ = (e[0] + pr[0], e[1] + pr[2])
    mark(dZ, rc_, r_["name"].split(":")[0], "o", (225, 40, 150), 3)

# ---------------------------------------------------------------- the Big Island (ETOPO 2022 30"), resampled to 1 km
d = np.load(WIN / "hawaii_big_island.npz")
lat, lon = d["lat"], d["lon"]
latc = float(np.mean(lat))
zb = DA.resample(d["z"], latc, 1.0)
zb = np.where(zb > 0, zb, 0.0)
ns = DA.CELL_DEG * DA.KM_PER_DEG_EARTH
ew = ns * np.cos(np.radians(latc))
dlat = abs(float(lat[1] - lat[0])); dlon = abs(float(lon[1] - lon[0]))


def b_rc(la, lo):
    r0 = (float(lat[0]) - la) / dlat; c0 = (lo - float(lon[0])) / dlon
    return r0 * ns, c0 * ew


def b_peak(la, lo, rad=6):
    r, c = b_rc(la, lo); r, c = int(round(r)), int(round(c))
    sub = zb[r - rad:r + rad + 1, c - rad:c + rad + 1]
    k = np.unravel_index(int(np.argmax(sub)), sub.shape)
    return (r - rad + k[0], c - rad + k[1]), float(sub.max())


ml, zml = b_peak(19.475, -155.608); mk, zmk = b_peak(19.82, -155.47); hu, zhu = b_peak(19.69, -155.87)
ki = tuple(int(round(v)) for v in b_rc(19.406, -155.283))
landb = zb > 0


def colh(p, q, land):
    lo_, hi_ = 0.0, min(zb[p], zb[q])
    for _ in range(40):
        t = 0.5 * (lo_ + hi_)
        lab, _n = ndimage.label(land & (zb >= t), np.ones((3, 3), bool))
        if lab[p] > 0 and lab[p] == lab[q]:
            lo_ = t
        else:
            hi_ = t
    return lo_


col_mlmk = colh(ml, mk, landb)
imB = up(render(zb, ~landb))
dB = ImageDraw.Draw(imB)


def bmark(rc, txt, shape="^", colr=(0, 0, 0), r_=6):
    x, y = (rc[1] + 0.5) * ZM, (rc[0] + 0.5) * ZM
    if shape == "^":
        dB.polygon([(x, y - r_ - 2), (x - r_, y + r_), (x + r_, y + r_)], outline=colr, width=2)
    else:
        dB.ellipse([x - r_, y - r_, x + r_, y + r_], outline=colr, width=2)
    dB.text((x + r_ + 3, y - 7), txt, font=FB[13], fill=colr)


bmark(ml, f"Mauna Loa {zml:,.0f}"); bmark(mk, f"Mauna Kea {zmk:,.0f}", colr=(0, 0, 120)); bmark(hu, f"Hualalai {zhu:,.0f}", colr=(0, 0, 120))
bmark(ki, "Kilauea", "o")
# Earth rift cross-profiles (the same arc measure)
earth = {}
for nm, c_, b_, r_ in (("Mauna Loa SW rift @ 20 km", ml, 207.0, 20.0), ("Mauna Loa NE rift @ 16 km", ml, 67.0, 16.0), ("Kilauea East rift @ 25 km", ki, 90.0, 25.0)):
    s_, y_, rel, wd, bi = arc_profile(zb, c_[0], c_[1], 1.0, 1.0, r_, b_)
    earth[nm] = dict(s=s_, y=y_, relief_m=round(rel, 1), width_half_km=round(wd, 1), crest_bearing=round(bi, 1))
# Titha rift cross-profiles at 30 km (the plan v2), from the main summit
sy_, sx_ = summit[0] - Y0, summit[1] - X0
tith = {}
for r_, colr in zip(r111["rifts"], [(200, 30, 30), (30, 30, 200), (30, 140, 30)]):
    b0 = 0.5 * (r_["design"]["azimuth_deg"][0] + r_["design"]["azimuth_deg"][1])
    s_, y_, rel, wd, bi = arc_profile(zz2, sy_, sx_, 1.0, 1.0, 30.0, b0)
    tith[r_["name"].split(":")[0] + " @ 30 km"] = dict(s=s_, y=y_, relief_m=round(rel, 1), width_half_km=round(wd, 1), crest_bearing=round(bi, 1), colr=colr)
# summit-to-summit profiles through the col
pd_, pz_ = line_profile(zz2, (summit[0] - Y0, summit[1] - X0), (col[0] - Y0, col[1] - X0), 1.0, 1.0, 300)
qd_, qz_ = line_profile(zz2, (col[0] - Y0, col[1] - X0), (s2[0] - Y0, s2[1] - X0), 1.0, 1.0, 300)
td = np.concatenate([pd_, pd_[-1] + qd_]); tz = np.concatenate([pz_, qz_])
md_, mz_ = line_profile(zb, ml, mk, 1.0, 1.0, 300)
# the v1 plan along the same line (before R111)
p1d, p1z = line_profile(zz1, (summit[0] - Y0, summit[1] - X0), (col[0] - Y0, col[1] - X0), 1.0, 1.0, 300)
q1d, q1z = line_profile(zz1, (col[0] - Y0, col[1] - X0), (s2[0] - Y0, s2[1] - X0), 1.0, 1.0, 300)
t1z = np.concatenate([p1z, q1z])
c1 = chart(760, 330, [("Titha v3: main summit -> col -> second summit (plan)", td, tz, (160, 20, 20), 3),
                      ("Titha v1 along the same line (before R111)", td, t1z, (170, 170, 170), 2),
                      ("Mauna Loa -> Mauna Kea (ETOPO 2022, 1 km)", md_, mz_, (20, 20, 160), 3)],
           "distance from the higher summit (km)", "m", "Summit-to-summit profiles: the RIDGELINE's col",
           xr=(0, max(float(td.max()), float(md_.max())) + 2), yr=(0, 6700),
           marks=[(float(pd_[-1]), float(ss["col_m"]), f"col {ss['col_m']:,.0f} m"), (float(md_[int(np.argmin(mz_[30:-30])) + 30]), float(col_mlmk), f"Humu'ula col {col_mlmk:,.0f} m")])
ser = []
for k_, v_ in tith.items():
    ser.append((f"Titha {k_}: {v_['relief_m']:.0f} m, {v_['width_half_km']:.1f} km wide", v_["s"], v_["y"], v_["colr"], 3))
for (k_, v_), colr in zip(earth.items(), [(110, 40, 40), (40, 40, 110), (40, 110, 40)]):
    ser.append((f"{k_}: {v_['relief_m']:.0f} m, {v_['width_half_km']:.1f} km", v_["s"], v_["y"], colr, 1))
c2 = chart(760, 330, ser, "km along the arc from the crest", "m", "Rift cross-profiles: m above the flanks 10 km out (the arc measure; Earth thin lines)",
           xr=(-14, 14), yr=(-150, 650))

# ---------------------------------------------------------------- the plate
gap = 12
wA = imZ.width + imP.width + imV1.width + 2 * gap
Wt = max(wA, imB.width + c1.width + gap, c1.width + c2.width + gap) + 20
txt = []
txt.append(f"SECOND SHIELD (zone 17): bearing {ss['design']['azimuth_deg']} deg = the Farhold track (R45: Titha young, ageing NE along 041.9) -- the older edifice up-track, as Mauna Kea from Mauna Loa; "
           f"distance {ss['design']['distance_km']:.0f} km (summits {ss['summit_spacing_km']} km apart); radius {ss['design']['r_km']:.0f} km; summit {ss['summit_m']:,.0f} m (profile {ss['design']['summit_m']:,.0f} + a postshield cone); no caldera; "
           f"{ss['cones']} summit cinder cones; flanks {ss['slope_deg_summit_toe'][0]} -> {ss['slope_deg_summit_toe'][1]} deg; age factor 0.15 (main shield 0.05).")
txt.append(f"RIDGELINE: the NE rift's crest runs up the col; col {ss['col_m']:,.0f} m at {ss['col_from_main_summit_km']} km from the main summit = {ss['col_share_of_second_summit']:.2f} of the second summit "
           f"(Earth, measured here: Mauna Loa-Mauna Kea col {col_mlmk:,.0f} m, {col_mlmk / zmk:.2f} of Mauna Kea's {zmk:,.0f} m; summits 40.5 km apart).")
for r_ in r111["rifts"]:
    dz_ = r_["design"]
    txt.append(f"{r_['name']}: bearing {dz_['azimuth_deg'][0]:.0f} -> {dz_['azimuth_deg'][1]:.0f} deg, {dz_['length_km']:.0f} km, ridge {dz_['ridge_m']:.0f} m design (FWHM {dz_['fwhm_km']} km); measured relief p50 / max "
               f"{r_['relief_m_p50_max'][0]:.0f} / {r_['relief_m_p50_max'][1]:.0f} m; {r_['cones']} cones ({min(r_['cone_h_m']):.0f}-{max(r_['cone_h_m']):.0f} m), {r_['pits']} pit craters (held, closed); zone 18 beyond the toe {r_['zone18_px']} km2.")
txt.append(f"Pits realized (depth below the lowest rim cell): {r111['pits_realized']['depth_below_lowest_rim_m']} m; all closed {r111['pits_realized']['all_closed']}; held {r111['pits_realized']['held']}.  "
           f"Earth (measured here, same arc measure): " + "; ".join(f"{k_} {v_['relief_m']:.0f} m / {v_['width_half_km']:.1f} km" for k_, v_ in earth.items()) + ".")
txt.append("The 6,500 m datum: exactly one cell (the layout's summit check). R112-1: the rifts raised to Mauna Loa's level (NE / SW ~500 m, NW ~300 m p50 along the crest), the cones and pits kept; the NE taper lengthened so the col stays near 2,020 m. Layout v3 also drains the plateau's large closed plan basins (the straight NW-SE line).")
Ht = 70 + max(imZ.height, imB.height) + 24 + imB.height + 30 + c1.height + 24 + 18 * len(txt) + 40
cv = Image.new("RGB", (Wt, Ht + 200), (247, 246, 242)); dr = ImageDraw.Draw(cv)
dr.text((10, 8), "R111 / ADQ-160 PLAN (PROPOSED, for the author's confirmation): Titha's rift zones and its second, older shield with a ridgeline between -- R111 CONFIRMED with R112-1's rift raise (layout v3 on spec v3)", font=FB[18], fill=(0, 0, 0))
dr.text((10, 34), f"Frame rows {Y0}-{Y0 + HH}, cols {X0}-{X0 + WW} (1 km cells), shown at {ZM} px/km; the Big Island at the SAME scale. Zones: 10 shield, 11 caldera, 12 hill ring, 13 plateau, 17 second shield, 18 rift ridge beyond the toe; magenta = rift crests, white dots = rift / summit cones, black rings = pit craters (held).", font=F[13], fill=(30, 30, 30))
y = 60
x = 10
for im, lab in ((imZ, "zones (v2) + rift crests, cones, pits, col"), (imP, "the plan surface v3 (fixed light 315/45, no exaggeration)"), (imV1, "the plan surface v1 (before R111), same crop")):
    dr.text((x, y), lab, font=FB[13], fill=(0, 0, 0)); cv.paste(im, (x, y + 18)); x += im.width + gap
y += 18 + imZ.height + 14
dr.text((10, y), "The Big Island, ETOPO 2022 30\" resampled to 1 km (c1_dem_anchors_v1.resample), the same render and scale:", font=FB[13], fill=(0, 0, 0))
cv.paste(imB, (10, y + 18)); cv.paste(c1, (10 + imB.width + gap, y + 18))
y += 18 + max(imB.height, c1.height) + 14
cv.paste(c2, (10, y))
ty = y
for t_ in txt:
    pass
y += c2.height + 14
for t_ in txt:
    # wrap at ~260 characters
    words = t_.split(" "); line = ""
    for wd_ in words:
        if len(line) + len(wd_) > 250:
            dr.text((10, y), line, font=F[12], fill=(0, 0, 0)); y += 16; line = "    "
        line += wd_ + " "
    dr.text((10, y), line, font=F[12], fill=(0, 0, 0)); y += 18
cv = cv.crop((0, 0, Wt, y + 12))
cv.save(OUTP)
out = dict(plate=str(OUTP), crop_yxhw=[Y0, X0, HH, WW], zoom=ZM, r111=r111,
           earth=dict(mauna_loa_m=round(zml, 1), mauna_kea_m=round(zmk, 1), hualalai_m=round(zhu, 1), col_ml_mk_m=round(col_mlmk, 1),
                      rifts={k_: {kk: vv for kk, vv in v_.items() if kk in ("relief_m", "width_half_km", "crest_bearing")} for k_, v_ in earth.items()}),
           titha_rifts_at_30km={k_: {kk: vv for kk, vv in v_.items() if kk in ("relief_m", "width_half_km", "crest_bearing")} for k_, v_ in tith.items()})
OUTJ.write_text(json.dumps(out, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
print(json.dumps(out["earth"]), json.dumps(out["titha_rifts_at_30km"]))
