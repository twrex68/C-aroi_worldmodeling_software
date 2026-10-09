"""Agent K -- Stage H proposal: the OVERVIEW plate (the Farhold world islands on the world art, the R45-2 track at
041.9 deg from Titha with the 750 km cross-track tolerance of farhold_track v3, along/cross-track positions, the proposed
age order, the clipped art edges with the LP / AU sheet edges, the proposed native frames per body and the group frame)
and the ART FINDINGS plate (the W-ISL-03/04 neck, Titha's seam line, the two clipped coasts, the R16 red dot).
Read-only; writes agent_K/plates/ and agent_K/k09_track.json."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

Image.MAX_IMAGE_PIXELS = None
PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_metric_v1 as M  # noqa: E402

OUT = Path(__file__).resolve().parent
PL = OUT / "plates"
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
ART = PROJECT / "Review/Cearoi reference images/Cëaroi New World Map flat no grid.png"
ANN = PROJECT / "Review/Cearoi reference images/Cëaroi New World Map flat oceans and seas.png"
R = M.RADIUS_KM
AH, AW, LM = 3848, 8192, M.WORLD_LAT_MAX
ADLAT, ADLON = 2 * LM / AH, 360.0 / AW
F = {s: ImageFont.truetype("C:/Windows/Fonts/arial.ttf", s) for s in (12, 13, 14, 15, 16, 18)}
FB = {s: ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", s) for s in (14, 15, 16, 18, 20, 22)}
K03 = json.loads((OUT / "k03_identify.json").read_text(encoding="utf-8"))
K05 = json.loads((OUT / "k05_clip_edges.json").read_text(encoding="utf-8"))
K08 = json.loads((OUT / "k08_layouts.json").read_text(encoding="utf-8"))
TRK = json.loads((RF / "farhold_track_20260921_v3.json").read_text(encoding="utf-8"))
T0 = (TRK["titha"]["lat"], TRK["titha"]["lon"])     # (-5.443, 13.329): the track's own origin (farhold v3)
BRG = 41.9


def dest(lat, lon, brg, d_km):
    p1, l1, b, dr = np.radians(lat), np.radians(lon), np.radians(brg), d_km / R
    p2 = np.arcsin(np.sin(p1) * np.cos(dr) + np.cos(p1) * np.sin(dr) * np.cos(b))
    l2 = l1 + np.arctan2(np.sin(b) * np.sin(dr) * np.cos(p1), np.cos(dr) - np.sin(p1) * np.sin(p2))
    return np.degrees(p2), np.degrees(l2) % 360


def inv(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dl = np.radians(lon2 - lon1)
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    d = 2 * np.arcsin(np.sqrt(a))
    b = np.degrees(np.arctan2(np.sin(dl) * np.cos(p2), np.cos(p1) * np.sin(p2) - np.sin(p1) * np.cos(p2) * np.cos(dl))) % 360
    return d * R, b


def track_xy(lat, lon):
    d, b = inv(T0[0], T0[1], lat, lon)
    xt = np.arcsin(np.sin(d / R) * np.sin(np.radians(b - BRG))) * R
    at = np.arccos(np.clip(np.cos(d / R) / np.cos(xt / R), -1, 1)) * R
    if np.cos(np.radians(b - BRG)) < 0:
        at = -at
    return float(d), float(b), float(at), float(xt)


# ---- the track table (the six ids, five bodies)
names = {"W-ISL-01": "Titha", "W-ISL-05": "Mon Alar", "W-ISL-02": "(unnamed)", "W-ISL-03": "W-ISL-03/04 (one body)",
         "W-ISL-06": "(unnamed, UNLEDGERED-B)"}
rows = {}
for b in K03["bodies"]:
    if b["id"] == "W-ISL-04":
        continue
    la, lo = b["centroid_art"]
    d, br, at, xt = track_xy(la, lo)
    rows[b["id"]] = dict(name=names[b["id"]], centroid=[la, lo], dist_km=round(d), bearing=round(br, 1),
                         along_km=round(at), cross_km=round(xt), on_principal_limb=bool(abs(xt) <= 750 and at > 0),
                         area_km2=round(b["area_km2_art_B180"]))
# the two stitch-component centroids of 03 and 04 (as the R45-3 pair) for reference
for bid, (la, lo) in {"W-ISL-03 (N lobe, stitch)": (-1.18, 8.645), "W-ISL-04 (S lobe, stitch)": (-3.03, 8.294)}.items():
    d, br, at, xt = track_xy(la, lo)
    rows[bid] = dict(centroid=[la, lo], dist_km=round(d), bearing=round(br, 1), along_km=round(at), cross_km=round(xt))
(OUT / "k09_track.json").write_text(json.dumps(dict(origin=T0, bearing=BRG, radius_km=R,
                                                     tolerance_km=TRK["provenance"]["cross_track_tol_km"], rows=rows),
                                                indent=1), encoding="utf-8")
for k, v in rows.items():
    print(k, v)

# ---- overview plate
art = Image.open(ART).convert("RGB")
LAT_N, LAT_S, LON_W, LON_E = 8.5, -13.5, 3.0, 22.0
S = 2.6       # plate px per art px


def axy(lat, lon):
    return ((lon / ADLON - 0.5) - LON_W / ADLON) * S, (((LM - lat) / ADLAT - 0.5) - (LM - LAT_N) / ADLAT) * S


x0, y0 = int(LON_W / ADLON), int((LM - LAT_N) / ADLAT)
x1, y1 = int(LON_E / ADLON), int((LM - LAT_S) / ADLAT)
crop = art.crop((x0, y0, x1, y1))
crop = crop.resize((int(crop.size[0] * S), int(crop.size[1] * S)), Image.LANCZOS)
# lighten
crop = Image.blend(crop, Image.new("RGB", crop.size, (255, 255, 255)), 0.35)
d = ImageDraw.Draw(crop)
for la in range(-13, 9):
    _, y = axy(la, LON_W)
    d.line([(0, y), (crop.size[0], y)], fill=(200, 210, 220), width=1)
    d.text((3, y + 1), f"{la}°", font=F[12], fill=(90, 100, 110))
for lo in range(3, 23):
    x, _ = axy(0, lo)
    d.line([(x, 0), (x, crop.size[1])], fill=(200, 210, 220), width=1)
    d.text((x + 2, 3), f"{lo}°E", font=F[12], fill=(90, 100, 110))
# frames
cols = {"W-ISL-01": (170, 60, 40), "W-ISL-05": (120, 60, 160), "W-ISL-02": (40, 120, 60), "W-ISL-03": (30, 90, 170),
        "W-ISL-06": (200, 120, 0)}
for bid, fr in K08["frames"].items():
    xa, ya = axy(fr["lat_n"], fr["lon_w"])
    xb, yb = axy(fr["lat_s"], fr["lon_e"])
    if bid == "GROUP":
        for t in np.arange(0, 1, 0.02):
            pass
        n = 60
        for (p, q) in (((xa, ya), (xb, ya)), ((xb, ya), (xb, yb)), ((xb, yb), (xa, yb)), ((xa, yb), (xa, ya))):
            for i in range(n):
                if i % 2 == 0:
                    t0, t1 = i / n, (i + 1) / n
                    d.line([(p[0] + (q[0] - p[0]) * t0, p[1] + (q[1] - p[1]) * t0),
                            (p[0] + (q[0] - p[0]) * t1, p[1] + (q[1] - p[1]) * t1)], fill=(0, 0, 0), width=2)
        d.text((xa + 4, yb - 18), f"option (b): ONE group frame {fr['H']} x {fr['W']} = {fr['cells'] / 1e6:.1f} M cells",
               font=FB[14], fill=(0, 0, 0))
    else:
        d.rectangle([xa, ya, xb, yb], outline=cols[bid], width=2)
        d.text((xa + 3, ya + 3), f"{bid} frame {fr['H']}x{fr['W']}", font=F[12], fill=cols[bid])
# body outlines from the art masks
for b in K03["bodies"]:
    if b["id"] == "W-ISL-04":
        continue
    m = np.load(OUT / f"mask_{b['id']}.npy")
    oy, ox = b["mask_origin_art_px"]
    e = m & ~ndimage.binary_erosion(m)
    ey, ex = np.nonzero(e)
    for yy, xx in zip(ey, ex):
        X = (ox + xx - x0) * S; Y = (oy + yy - y0) * S
        d.rectangle([X, Y, X + S, Y + S], fill=cols[b["id"]])
# track line and tolerance
ss = np.arange(-1600, 2600, 10.0)
pts = [dest(T0[0], T0[1], BRG if s >= 0 else (BRG + 180) % 360, abs(s)) for s in ss]
P = [axy(a, o) for a, o in pts]
for i in range(len(P) - 1):
    if (i // 3) % 2 == 0:
        d.line([P[i], P[i + 1]], fill=(200, 0, 0), width=3)
for side in (-90, 90):
    Q = []
    for s in ss:
        a, o = dest(T0[0], T0[1], BRG if s >= 0 else (BRG + 180) % 360, abs(s))
        a2, o2 = dest(T0[0], T0[1], BRG if s + 1 >= 0 else (BRG + 180) % 360, abs(s + 1))
        _, fb = inv(a, o, a2, o2)
        qa, qo = dest(a, o, fb + side, 750.0)
        Q.append(axy(qa, qo))
    for i in range(0, len(Q) - 1, 2):
        d.line([Q[i], Q[i + 1]], fill=(230, 120, 120), width=1)
for s in (-1000, 1000, 2000):
    a, o = dest(T0[0], T0[1], BRG if s >= 0 else BRG + 180, abs(s))
    x, y = axy(a, o)
    d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(200, 0, 0))
    d.text((x + 6, y - 6), f"{s:+,} km along track", font=F[12], fill=(160, 0, 0))
# sheet edges (LP refit west edge, the art clip at 17.60; AU north edge)
for lo, lab in ((17.29, "LP sheet west edge (refit) 17.29°E"), (K05["W-ISL-06_clip"]["lon"], "art clip 17.60°E")):
    x, _ = axy(0, lo)
    for yy in range(0, crop.size[1], 14):
        d.line([(x, yy), (x, yy + 7)], fill=(220, 0, 200), width=2)
    d.text((x + 3, crop.size[1] - 40 if "refit" in lab else crop.size[1] - 22), lab, font=F[12], fill=(160, 0, 140))
_, y = axy(-10.70, 0)
for xx in range(0, crop.size[0], 14):
    d.line([(xx, y), (xx + 7, y)], fill=(220, 0, 200), width=2)
d.text((10, y + 3), "Arisca-Ulthwain sheet north edge 10.70°S = W-ISL-02's clipped south coast", font=F[12], fill=(160, 0, 140))
# the red dot and the proposed summit
rd = K03["author_red_dot"]
x, y = axy(rd["lat"], rd["lon"])
d.ellipse([x - 6, y - 6, x + 6, y + 6], outline=(255, 0, 0), width=3)
sm = K08["layouts"]["W-ISL-01"]["info"]["summit_latlon"]
x, y = axy(sm[0], sm[1])
d.polygon([(x, y - 10), (x - 9, y + 7), (x + 9, y + 7)], fill=(120, 0, 0))
# labels
age = {"W-ISL-01": "ACTIVE (youngest) - the plume", "W-ISL-06": "age 2: older shield (Reunion stage)",
       "W-ISL-03": "age 3: old eroded shields x2 (Kauai stage)", "W-ISL-02": "age 3: old eroded shield (Kauai stage)",
       "W-ISL-05": "age 4: old volcanic plateau"}
lpos = {"W-ISL-01": (14.5, -6.3), "W-ISL-05": (9.0, 6.6), "W-ISL-02": (4.2, -12.0), "W-ISL-03": (3.3, 0.6),
        "W-ISL-06": (17.0, -1.3)}
for bid, r in rows.items():
    if bid not in lpos:
        continue
    x, y = axy(lpos[bid][1], lpos[bid][0])
    t1 = f"{bid} {r['name']}  {r['area_km2']:,} km2"
    t2 = f"along {r['along_km']:+,} km, cross {r['cross_km']:+,} km ({'ON the principal limb' if r['on_principal_limb'] else 'OFF the limb'})"
    t3 = age[bid]
    w = max(d.textbbox((0, 0), t, font=F[13])[2] for t in (t1, t2, t3))
    d.rectangle([x - 4, y - 3, x + w + 6, y + 50], fill=(255, 255, 250), outline=cols[bid], width=2)
    d.text((x, y), t1, font=FB[14], fill=cols[bid])
    d.text((x, y + 17), t2, font=F[13], fill=(0, 0, 0))
    d.text((x, y + 33), t3, font=F[13], fill=(0, 0, 0))
# plate: the map + a right-hand panel (the identification table, legend, notes)
K11 = json.loads((OUT / "k11_track_fitpole.json").read_text(encoding="utf-8"))
STITCH = {"W-ISL-01": (237, 978703), "W-ISL-05": (192, 796154), "W-ISL-02": (73, 299099), "W-ISL-03": (22, 91263),
          "W-ISL-06": (13, 53878)}
RP = 700
W_ = crop.size[0] + RP + 60
plate = Image.new("RGB", (W_, crop.size[1] + 130), (248, 246, 240))
plate.paste(crop, (20, 110))
dp = ImageDraw.Draw(plate)
dp.text((20, 10), "STAGE H PROPOSAL (Agent K) — the Farhold world islands on the world art (8 km px), the R45-2 track "
                  "and the proposed native frames (no heights)", font=FB[20], fill=(0, 0, 0))
hdr = ["red dashed = the track great circle through Titha at 041.9° (R45-2: + = NE = older); pink = +-750 km "
       "(farhold_track v3's cross-track tolerance); outlines = the five drawn bodies (W-ISL-03 + 04 = ONE body at "
       "the art pixel); coloured boxes = the per-body 1.0 km/px frames (option a); black dashed = one group frame "
       "(option b); magenta = the straight clipped coasts = the LP / Arisca-Ulthwain inset edges in the world art; red "
       "ring = the author's R16 red dot; dark triangle = the proposed Titha summit ('southern center', R45-5)."]
tmpd = ImageDraw.Draw(Image.new("RGB", (10, 10)))


def wrap2(text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tmpd.textbbox((0, 0), t, font=font)[2] > width and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    lines.append(cur)
    return lines


yy = 40
for ln in wrap2(hdr[0], F[13], W_ - 40):
    dp.text((20, yy), ln, font=F[13], fill=(30, 30, 30)); yy += 17
X = crop.size[0] + 40
y = 110
dp.text((X, y), "The six ids, five bodies (areas on the art at 8 km; spherical, R 10,512.07 km)", font=FB[15], fill=(0, 0, 0))
y += 24
hdrs = ["id / name", "art km2", "stitch cells / km2", "centroid", "along / cross km (041.9°)", "(v3 fit 39.5°)"]
xs = [X, X + 175, X + 260, X + 390, X + 480, X + 620]
for xh, h in zip(xs, hdrs):
    dp.text((xh, y), h, font=FB[14] if False else F[12], fill=(60, 60, 60))
y += 18
for bid in ("W-ISL-01", "W-ISL-06", "W-ISL-03", "W-ISL-02", "W-ISL-05"):
    r = rows[bid]
    k11 = K11["rows"][bid]
    vals = [f"{bid} {r['name'][:14]}", f"{r['area_km2']:,}", f"{STITCH[bid][0]} / {STITCH[bid][1]:,}",
            f"{r['centroid'][0]:.2f}, {r['centroid'][1]:.2f}E", f"{r['along_km']:+,} / {r['cross_km']:+,}",
            f"{k11['along_km']:+,} / {k11['cross_km']:+,}"]
    for xh, v in zip(xs, vals):
        dp.text((xh, y), v, font=F[12], fill=cols[bid] if xh == X else (0, 0, 0))
    y += 18
y += 6
notes = [
    "W-ISL-03 + W-ISL-04 are one connected body on the art (neck ~112 km at 2.02°S); the stitch's 64-km raster split "
    "it into two 11-cell components (R45-3's 'pair'). Stitch components: N lobe -1.18, 8.65; S lobe -3.03, 8.29.",
    "The stitch areas (64-km cells of the world raster) are 7-27% under the art's: the raster loses coast cells "
    "(Titha 978,703 vs 1,056,997 km2). Quote the art areas (R45-6: area from the area-preserving measure).",
    "Only W-ISL-06 sits on the principal limb (cross 157-224 km). W-ISL-02 is v3's counter-limb (1,074-1,081 km "
    "SW, i.e. 'upstream' of the plume); W-ISL-03/04 and Mon Alar lie 1,047-1,172 km off the line. farhold_track v3 "
    "predates Mon Alar / W-ISL-06 (R45-3) and recorded 03/04's cross-track (768 / 798 km) at the rejection "
    "iteration about a dragged fit. The 'age by position on the track' (R85-1) therefore ranks only W-ISL-06 "
    "geometrically; the rest needs a reading -> ADQ-143.",
    "Proposed ages (by great-circle distance from the active vent, the plume-spread reading): Titha active; "
    "W-ISL-06 (763 km) older shield, Reunion stage; W-ISL-03/04 (1,078 km) and W-ISL-02 (1,092 km) old eroded "
    "shields, Kauai stage; Mon Alar (1,485 km) the oldest, an eroded volcanic plateau.",
    "Frames (option a, 100 km margins): Titha 2016 x 1312, Mon Alar 1152 x 1744, W-ISL-02 752 x 944, W-ISL-03/04 "
    "816 x 576, W-ISL-06 560 x 496 = 6.11 M cells; option b (one frame) 3200 x 2224 = 7.12 M cells. Local "
    "equirectangular, 1.0 km/px; E-W step within 1.85% of 1 km everywhere."]
for nt in notes:
    for ln in wrap2(nt, F[13], RP - 10):
        dp.text((X, y), ln, font=F[13], fill=(20, 20, 20)); y += 17
    y += 8
plate.save(PL / "stageH_overview_farhold_world_islands.png")
print("overview", plate.size)

# ---- the track inset to LP (the whole Farhold limb)
art2 = art.crop((int(2.0 / ADLON), int((LM - 21) / ADLAT), int(36.0 / ADLON), int((LM + 14) / ADLAT)))
s2 = 0.75
art2 = art2.resize((int(art2.size[0] * s2), int(art2.size[1] * s2)), Image.LANCZOS)
art2 = Image.blend(art2, Image.new("RGB", art2.size, (255, 255, 255)), 0.3)
d2 = ImageDraw.Draw(art2)


def a2(lat, lon):
    return (lon / ADLON - 0.5 - int(2.0 / ADLON)) * s2, ((LM - lat) / ADLAT - 0.5 - int((LM - 21) / ADLAT)) * s2


ss = np.arange(-1500, 5400, 20.0)
P = [a2(*dest(T0[0], T0[1], BRG if s >= 0 else BRG + 180, abs(s))) for s in ss]
for i in range(len(P) - 1):
    if (i // 3) % 2 == 0:
        d2.line([P[i], P[i + 1]], fill=(200, 0, 0), width=2)
for mbr in TRK["members"]:
    x, y = a2(mbr["lat"], mbr["lon"])
    if not (0 <= x < art2.size[0] and 0 <= y < art2.size[1]):
        continue
    d2.ellipse([x - 4, y - 4, x + 4, y + 4], outline=(0, 0, 0), width=2)
    if "along_track_km" in mbr and mbr["id"].startswith("LP"):
        d2.text((x + 5, y - 6), f"{mbr['id'][-3:]} {mbr['along_track_km']:,.0f}", font=F[12], fill=(0, 0, 0))
for bid, r in rows.items():
    if bid not in cols:
        continue
    x, y = a2(*r["centroid"])
    d2.ellipse([x - 6, y - 6, x + 6, y + 6], fill=cols[bid])
pl2 = Image.new("RGB", (max(art2.size[0] + 40, 1000), art2.size[1] + 80), (248, 246, 240))
pl2.paste(art2, (20, 60))
dp2 = ImageDraw.Draw(pl2)
dp2.text((20, 8), "The whole Farhold track (R45-2): Titha young at the SW end, ageing NE along 041.9° to the LP Farhold limb "
                  "(14 members, 1,152-5,004 km)", font=FB[16], fill=(0, 0, 0))
dp2.text((20, 32), "black rings = the LP limb members (along-track km, farhold_track v3); filled = the five world bodies",
         font=F[13], fill=(30, 30, 30))
pl2.save(PL / "stageH_overview_track_to_LP.png")
print("track inset", pl2.size)

# ---- the art findings plate: four 10x zooms
ann = Image.open(ANN).convert("RGB")
tiles = []


def zoom(img, la0, lo0, la1, lo1, k, title):
    xa, ya = int(lo0 / ADLON), int((LM - la0) / ADLAT)
    xb, yb = int(lo1 / ADLON), int((LM - la1) / ADLAT)
    c = img.crop((xa, ya, xb, yb)).resize(((xb - xa) * k, (yb - ya) * k), Image.NEAREST)
    return c, title


tiles.append(zoom(art, -1.7, 12.6, -3.8, 14.8, 7, "(1) Titha: a faint 1-px line crosses the join of the north lobe "
                                                  "and the main body (W inlet -> E notch, ~2.4-3.0°S). Similar faint "
                                                  "lines run inside the main body where brush blobs overlap -> reads "
                                                  "as a brush-overlap remnant, not water (ADQ-141)"))
tiles.append(zoom(art, -0.2, 7.2, -3.9, 9.7, 4, f"(2) W-ISL-03/04: ONE connected body at the art pixel, the lobes "
                                                f"joined by a neck ~{K08['layouts']['W-ISL-03']['info']['neck_width_km']} "
                                                f"km wide at {K08['layouts']['W-ISL-03']['info']['neck_lat']}°; the "
                                                f"64-km raster split it into two 11-cell components (ADQ-139)"))
tiles.append(zoom(art, -9.9, 7.4, -11.0, 10.4, 6, f"(3) W-ISL-02: a dead-straight south coast at "
                                                  f"{K05['W-ISL-02_clip']['lat']}° ({K05['W-ISL-02_clip']['km']} km, no "
                                                  f"coast stroke) = the Arisca-Ulthwain inset's north edge (10.70°S) in "
                                                  f"the world art (ADQ-140)"))
tiles.append(zoom(art, -1.9, 16.4, -4.4, 18.0, 6, f"(4) W-ISL-06: a dead-straight east coast at "
                                                  f"{K05['W-ISL-06_clip']['lon']}°E ({K05['W-ISL-06_clip']['km']} km, no "
                                                  f"coast stroke) = the LP inset's edge in the world art; the LP sheet "
                                                  f"itself draws ocean there (ADQ-140)"))
tiles.append(zoom(ann, 0.6, 9.6, -10.6, 16.6, 2, f"(5) Titha on the R16 annotated art: the red dot at {rd['lat']}°, "
                                                 f"{rd['lon']}°E sits at {rd['frac_from_north_edge']:.2f} of the "
                                                 f"island's N-S extent (lobe included) beside the 'hotspot island' "
                                                 f"label; R45-5 later put the peak in the 'southern center' (ADQ-142)"))


def wrap(text, font, width, dr):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if dr.textbbox((0, 0), t, font=font)[2] > width and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    lines.append(cur)
    return lines


colw = 560
tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
cells = []
for t, title in tiles:
    if t.size[0] > colw:
        sc = colw / t.size[0]
        t = t.resize((colw, int(t.size[1] * sc)), Image.NEAREST)
    lines = wrap(title, F[13], colw, tmp)
    cells.append((t, lines))
Wp = 2 * colw + 60
rows_ = [cells[i:i + 2] for i in range(0, len(cells), 2)]
Hp = 60 + sum(max(t.size[1] + 18 * len(l) + 30 for t, l in r) for r in rows_)
fp = Image.new("RGB", (Wp, Hp), (248, 246, 240))
dpf = ImageDraw.Draw(fp)
dpf.text((20, 12), "STAGE H PROPOSAL (Agent K) — the world art at its own pixel (8 km): findings for the author",
         font=FB[18], fill=(0, 0, 0))
y = 50
for r in rows_:
    x = 20
    h = 0
    for t, lines in r:
        for i, ln in enumerate(lines):
            dpf.text((x, y + 18 * i), ln, font=F[13], fill=(0, 0, 0))
        fp.paste(t, (x, y + 18 * len(lines) + 4))
        h = max(h, t.size[1] + 18 * len(lines) + 30)
        x += colw + 20
    y += h
fp.save(PL / "stageH_art_findings.png")
print("findings", fp.size)
