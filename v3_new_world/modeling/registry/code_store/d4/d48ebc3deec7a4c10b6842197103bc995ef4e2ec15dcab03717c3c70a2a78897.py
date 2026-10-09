"""Agent K -- Stage H PROPOSAL (R85-1 / ADQ-77 a, ADQ-78 a): the world-island native frames and the interior LAYOUT
plates + tables, for the author's correction BEFORE any heights are produced. NO HEIGHT FIELD IS COMPUTED OR SAVED:
the zones are drawn geometrically on the 1-km outline, the lines (canyons, rivers) are marched geometrically (radial
direction + the pull of the nearest coast + seeded wiggle), and every elevation is a proposed BAND in a table.

Inputs (read-only): the world art `Review/Cearoi reference images/Cëaroi New World Map flat no grid.png` (8192 x 3848,
equirectangular 0..360E, +-84.375, R16-4), k03_identify.json (the art measurements), k07_earth_analogues.json (ETOPO
2022 numbers), the L8 pass-2 water balance (P_year, for the wet side only), cearoi_metric_v1 (R = 10,512.07 km),
cearoi_seeds_v1 (stable SHA-256 seeds, project seed 20260918, keys "agentK_stageH_proposal", <id>, <purpose>).
Outputs (agent_K/ only): plates/*.png, k08_layouts.json.

The native frame proposed (per body): local equirectangular, rows uniform in latitude (dlat = 1 km / 183.4703 km per
degree), columns uniform in longitude with dlon = 1 km at the frame's centre latitude; 100 km margin beyond the art
bbox; H, W rounded up to a multiple of 16.
"""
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
import cearoi_seeds_v1 as SS  # noqa: E402

OUT = Path(__file__).resolve().parent
PLATES = OUT / "plates"
PLATES.mkdir(exist_ok=True)
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
ART = PROJECT / "Review/Cearoi reference images/Cëaroi New World Map flat no grid.png"
WIN = RF / "etopo2022_windows_20260924_v1"
SEED = 20260918
SKEY = "agentK_stageH_proposal"
KMD = M.KM_PER_DEG
AH, AW, LM = 3848, 8192, M.WORLD_LAT_MAX
ADLAT, ADLON = 2 * LM / AH, 360.0 / AW
MARGIN_KM = 100.0
FB = "C:/Windows/Fonts/arialbd.ttf"
FR = "C:/Windows/Fonts/arial.ttf"
F = {s: ImageFont.truetype(FR, s) for s in (12, 13, 14, 15, 16, 18, 20)}
FBD = {s: ImageFont.truetype(FB, s) for s in (13, 14, 15, 16, 18, 20, 24)}

K03 = json.loads((OUT / "k03_identify.json").read_text(encoding="utf-8"))
K07 = json.loads((OUT / "k07_earth_analogues.json").read_text(encoding="utf-8"))
BOD = {b["id"]: b for b in K03["bodies"]}

# ---------------------------------------------------------------- the art landness (continuous, for the 1-km outline)
_art = np.asarray(Image.open(ART).convert("RGB"))
AY0, AY1 = int((LM - 9.0) / ADLAT), int((LM + 16.0) / ADLAT)
AX0, AX1 = int(2.0 / ADLON), int(23.0 / ADLON)
_B = _art[AY0:AY1, AX0:AX1, 2].astype(np.float32)
_RED = _art[AY0:AY1, AX0:AX1].astype(np.int16)
del _art
LANDNESS = np.clip((233.0 - _B) / (233.0 - 86.0), 0.0, 1.0)   # ocean (83,172,233) -> 0; fill (109,170,86) -> 1


def sample_land(lat, lon):
    ay = (LM - lat) / ADLAT - 0.5 - AY0
    ax = lon / ADLON - 0.5 - AX0
    return ndimage.map_coordinates(LANDNESS, [ay, ax], order=1, mode="nearest")


def sample_art_rgb(lat, lon):
    ay = np.clip(np.rint((LM - lat) / ADLAT - 0.5 - AY0).astype(int), 0, _RED.shape[0] - 1)
    ax = np.clip(np.rint(lon / ADLON - 0.5 - AX0).astype(int), 0, _RED.shape[1] - 1)
    return _RED[ay, ax].astype(np.uint8)


# ---------------------------------------------------------------- frames
def make_frame(lat_max, lat_min, lon_min, lon_max, margin_km=MARGIN_KM):
    phic = 0.5 * (lat_max + lat_min)
    cosc = np.cos(np.radians(phic))
    lat_n = lat_max + margin_km / KMD
    lat_s = lat_min - margin_km / KMD
    lon_w = lon_min - margin_km / (KMD * cosc)
    lon_e = lon_max + margin_km / (KMD * cosc)
    dlat = 1.0 / KMD
    dlon = 1.0 / (KMD * cosc)
    H = int(np.ceil((lat_n - lat_s) / dlat)); H = ((H + 15) // 16) * 16
    W = int(np.ceil((lon_e - lon_w) / dlon)); W = ((W + 15) // 16) * 16
    lat = lat_n - (np.arange(H) + 0.5) * dlat
    lon = lon_w + (np.arange(W) + 0.5) * dlon
    ani = [float(np.cos(np.radians(lat[0])) / cosc), float(np.cos(np.radians(lat[-1])) / cosc)]
    return dict(lat_n=float(lat_n), lat_s=float(lat_n - H * dlat), lon_w=float(lon_w), lon_e=float(lon_w + W * dlon),
                dlat_deg=float(dlat), dlon_deg=float(dlon), phi_c=float(phic), H=H, W=W, cells=H * W,
                ew_step_km_range=[round(min(ani), 5), round(max(ani), 5)],
                anisotropy_max_pct=round(100 * max(abs(1 - a) for a in ani), 2), lat=lat, lon=lon)


def frame_public(fr):
    return {k: v for k, v in fr.items() if k not in ("lat", "lon")}


def grids(fr):
    LA = np.repeat(fr["lat"][:, None], fr["W"], 1)
    LO = np.repeat(fr["lon"][None, :], fr["H"], 0)
    return LA, LO


def rc_of(fr, lat, lon):
    return (fr["lat_n"] - lat) / fr["dlat_deg"] - 0.5, (lon - fr["lon_w"]) / fr["dlon_deg"] - 0.5


def cell_area(fr):
    """km2 per cell: 1 km (N-S) x cos(lat)/cos(phi_c) km (E-W)."""
    a = np.cos(np.radians(fr["lat"])) / np.cos(np.radians(fr["phi_c"]))
    return np.repeat(a[:, None], fr["W"], 1)


# ---------------------------------------------------------------- the coastline as an ordered contour
DIRS = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]   # clockwise from N


def trace_outer(mask):
    """Moore-neighbour tracing of the outer boundary (8-connected land) -> ordered (r, c) list."""
    m = np.pad(mask, 1)
    ys, xs = np.nonzero(m)
    k = np.lexsort((xs, ys))[0]
    start = (int(ys[k]), int(xs[k]))
    cur, b = start, 6          # backtrack direction index: W
    out = [start]
    first_move = None
    for _ in range(4 * int(mask.sum()) + 100):
        found = False
        for i in range(8):
            d = (b + 1 + i) % 8
            ny, nx = cur[0] + DIRS[d][0], cur[1] + DIRS[d][1]
            if m[ny, nx]:
                prev = (b + i) % 8          # the last empty neighbour checked
                pb = (cur[0] + DIRS[prev][0] - ny, cur[1] + DIRS[prev][1] - nx)
                b = DIRS.index(pb) if pb in DIRS else (d + 4) % 8
                nxt = (ny, nx)
                found = True
                break
        if not found:
            break
        if first_move is None:
            first_move = nxt
        elif cur == start and nxt == first_move:
            break
        cur = nxt
        out.append(cur)
    pts = np.array(out[:-1] if len(out) > 1 and out[-1] == start else out) - 1
    return pts


def contour_lengths(pts, fr):
    d = np.diff(np.vstack([pts, pts[:1]]), axis=0).astype(float)
    rows = pts[:, 0].clip(0, fr["H"] - 1)
    ew = np.cos(np.radians(fr["lat"][rows])) / np.cos(np.radians(fr["phi_c"]))
    return np.hypot(d[:, 0], d[:, 1] * ew)        # km per step


# ---------------------------------------------------------------- geometric line marching
def march(start, d0, body, centre, gy, gx, rng, step=1.5, w_away=0.25, w_coast=0.30, wig=0.20, max_km=2500,
          keep=0.62):
    p = np.array(start, float)
    d = np.array(d0, float); d /= np.linalg.norm(d) + 1e-12
    pts = [p.copy()]
    H, W = body.shape
    for _ in range(int(max_km / step)):
        a = p - centre; a /= np.linalg.norm(a) + 1e-9
        iy, ix = int(round(p[0])), int(round(p[1]))
        g = np.array([gy[iy, ix], gx[iy, ix]]); g /= np.linalg.norm(g) + 1e-9
        d = keep * d + w_away * a + w_coast * g + wig * rng.normal(size=2)
        d /= np.linalg.norm(d) + 1e-12
        p = p + step * d
        iy, ix = int(round(p[0])), int(round(p[1]))
        if not (0 <= iy < H and 0 <= ix < W) or not body[iy, ix]:
            pts.append(p.copy())
            break
        pts.append(p.copy())
    return np.array(pts)


def smooth_noise(shape, wl_km, rng):
    """Seeded smooth noise, unit std, wavelength ~wl_km (1-km cells): coarse normal grid, cubic zoom."""
    gh, gw = max(2, int(shape[0] / wl_km) + 2), max(2, int(shape[1] / wl_km) + 2)
    g = rng.normal(size=(gh, gw))
    z = ndimage.zoom(g, (shape[0] / gh + 1e-9, shape[1] / gw + 1e-9), order=3)[:shape[0], :shape[1]]
    if z.shape != tuple(shape):
        z = np.pad(z, ((0, shape[0] - z.shape[0]), (0, shape[1] - z.shape[1])), mode="edge")
    return (z - z.mean()) / (z.std() + 1e-9)


def raster_lines(lines, shape):
    m = np.zeros(shape, bool)
    for ln in lines:
        for i in range(len(ln) - 1):
            n = int(max(abs(ln[i + 1] - ln[i]).max() * 2, 1))
            for t in np.linspace(0, 1, n + 1):
                y, x = (ln[i] * (1 - t) + ln[i + 1] * t)
                iy, ix = int(round(y)), int(round(x))
                if 0 <= iy < shape[0] and 0 <= ix < shape[1]:
                    m[iy, ix] = True
    return m


def line_len_km(ln):
    return float(np.hypot(*np.diff(ln, axis=0).T).sum())


def in_poly(lat, lon, poly):
    inside = np.zeros(lat.shape, bool)
    n = len(poly)
    for i in range(n):
        y1, x1 = poly[i]; y2, x2 = poly[(i + 1) % n]
        cond = ((y1 > lat) != (y2 > lat)) & (lon < (x2 - x1) * (lat - y1) / (y2 - y1 + 1e-12) + x1)
        inside ^= cond
    return inside


# ---------------------------------------------------------------- cliffs (R96 20%) with R106-4 graded patches
def pick_cliffs(pts, seglen, score, target_km, rng, forced=(), min_arc=40.0, max_arc=260.0, gap=30.0):
    """Arcs (index ranges on the closed contour) on the highest-score coast, totalling ~target_km.
    forced: list of (i0, i1) arcs taken first (the authored ones)."""
    n = len(pts)
    taken = np.zeros(n, bool)
    arcs = []
    cum = np.concatenate([[0], np.cumsum(np.tile(seglen, 2))])

    def arc_len(i0, i1):
        if i1 < i0:
            i1 += n
        return cum[i1] - cum[i0]
    for (i0, i1) in forced:
        idx = np.arange(i0, i1 + (n if i1 < i0 else 0) + 1) % n
        taken[idx] = True
        arcs.append(dict(i0=int(i0), i1=int(i1), km=float(arc_len(i0, i1)), kind="authored"))
    total = sum(a["km"] for a in arcs)
    order = np.argsort(-score)
    for c in order:
        if total >= target_km:
            break
        if taken[c]:
            continue
        L = float(rng.uniform(min_arc, max_arc))
        L = min(L, target_km - total + 15.0)
        # grow both ways from c until length L, stopping before taken cells (+gap)
        half = L / 2
        i0, acc = c, 0.0
        while acc < half and not taken[(i0 - 1) % n]:
            i0 = (i0 - 1) % n; acc += seglen[i0]
        i1, acc2 = c, 0.0
        while acc2 < L - acc and not taken[(i1 + 1) % n]:
            i1 = (i1 + 1) % n; acc2 += seglen[i1]
        al = arc_len(i0, i1)
        if al < min_arc * 0.6:
            continue
        idx = np.arange(i0, i1 + (n if i1 < i0 else 0) + 1) % n
        # keep a gap around arcs
        g = int(gap)
        taken[np.arange(i0 - g, i1 + (n if i1 < i0 else 0) + g + 1) % n] = True
        arcs.append(dict(i0=int(i0), i1=int(i1), km=float(al), kind="proposed"))
        total += al
    # R106-4 graded patches
    for a in arcs:
        L = a["km"]
        share = 0.10 if L >= 250 else (0.05 if L >= 50 else 0.0)
        a["graded_share"] = share
        a["graded"] = []
        if share == 0:
            continue
        npatch = 1 if L < 250 else (2 if L < 600 else 3)
        each = share * L / npatch
        i0, i1 = a["i0"], a["i1"] + (n if a["i1"] < a["i0"] else 0)
        span = np.arange(i0, i1 + 1)
        for k in range(npatch):
            lo = int(len(span) * k / npatch); hi = int(len(span) * (k + 1) / npatch)
            s0 = int(rng.integers(lo, max(lo + 1, hi - max(2, int(each)))))
            acc = 0.0; j = s0
            while acc < each and j < len(span) - 1:
                acc += seglen[span[j] % n]; j += 1
            a["graded"].append([int(span[s0] % n), int(span[j] % n), round(acc, 1)])
    return arcs


def arc_points(pts, a):
    n = len(pts)
    i0, i1 = a["i0"], a["i1"] + (n if a["i1"] < a["i0"] else 0)
    return pts[np.arange(i0, i1 + 1) % n]


def sub_points(pts, i0, i1):
    n = len(pts)
    i1 = i1 + (n if i1 < i0 else 0)
    return pts[np.arange(i0, i1 + 1) % n]


# ---------------------------------------------------------------- the wet side (L8 pass 2 P_year, quadrants)
WB = np.load(RF / "l8_water_balance_20260923_v2_a2/water_balance_v1.npz")
P_YEAR, P_LAT = WB["P_year"].astype(np.float64), WB["lat"].astype(np.float64)


def p_quadrants(LA, LO, body, cy, cx):
    Rc, Cc = P_YEAR.shape
    fr_ = np.interp(-LA[body], -P_LAT, np.arange(Rc))
    fc = (LO[body] % 360.0) / (360.0 / Cc)
    p = ndimage.map_coordinates(P_YEAR, [fr_, fc], order=1, mode="nearest")
    yy, xx = np.nonzero(body)
    ang = np.degrees(np.arctan2(xx - cx, -(yy - cy))) % 360      # bearing from the centre
    q = {}
    for name, (a0, a1) in {"N": (315, 45), "E": (45, 135), "S": (135, 225), "W": (225, 315)}.items():
        sel = ((ang >= a0) | (ang < a1)) if a0 > a1 else ((ang >= a0) & (ang < a1))
        q[name] = round(float(p[sel].mean()), 0) if sel.any() else None
    return q, round(float(p.mean()), 0)


# ---------------------------------------------------------------- the body masks at 1 km
def body_mask(fr, seeds_latlon):
    LA, LO = grids(fr)
    L = sample_land(LA, LO) >= 0.5
    lab, n = ndimage.label(L, np.ones((3, 3), bool))
    ids = set()
    for (la, lo) in seeds_latlon:
        r, c = rc_of(fr, la, lo)
        r, c = int(round(r)), int(round(c))
        if lab[r, c] == 0:
            win = lab[r - 8:r + 9, c - 8:c + 9]
            v, cnt = np.unique(win[win > 0], return_counts=True)
            if len(v):
                ids.add(int(v[np.argmax(cnt)]))
        else:
            ids.add(int(lab[r, c]))
    body = np.isin(lab, list(ids))
    others = L & ~body
    return body, others, LA, LO, L


def edt_grad(body):
    dist = ndimage.distance_transform_edt(body)
    ds = ndimage.gaussian_filter(dist, 6.0)
    gy, gx = np.gradient(-ds)          # points toward the nearest coast
    return dist, gy, gx


# ================================================================ the layouts
ZONE_STYLE = {
    # code: (name, rgb)
    0: ("ocean", (205, 226, 240)),
    1: ("other land (another body)", (205, 205, 205)),
    10: ("shield (young flanks)", (168, 112, 86)),
    11: ("summit caldera", (92, 58, 48)),
    12: ("moderate hills on the plateau", (204, 168, 112)),
    13: ("plateau (the 500 m base)", (224, 204, 146)),
    14: ("plateau edge easing into plains (graded)", (196, 208, 138)),
    15: ("broad plains, tropical jungle (N / W)", (150, 196, 122)),
    16: ("north lobe: plains, low rise", (136, 186, 128)),
    20: ("central eroded high", (150, 100, 80)),
    21: ("cirque amphitheatre", (178, 136, 176)),
    22: ("planeze (uncut shield surface)", (220, 196, 136)),
    23: ("canyon country (dissected flank)", (192, 142, 96)),
    24: ("coastal lowland / valley-mouth plain", (152, 198, 124)),
    25: ("isthmus plain", (138, 202, 150)),
    30: ("central volcanic massif", (150, 100, 80)),
    31: ("high plateau (trap surface)", (208, 180, 122)),
    32: ("stepped benches", (232, 214, 162)),
    33: ("plateau margin: escarpment + gorges", (176, 126, 96)),
    34: ("coastal lowland / embayment plain", (152, 198, 124)),
}


def titha_layout(fr):
    b = BOD["W-ISL-01"]
    body, others, LA, LO, L = body_mask(fr, [(b["centroid_art"][0], b["centroid_art"][1]), (-1.0, 12.9)])
    # is the north lobe attached at 1 km (landness >= 0.5)?
    lab1, _ = ndimage.label(body, np.ones((3, 3), bool))
    rN, cN = (int(round(v)) for v in rc_of(fr, -1.0, 12.9))
    rM, cM = (int(round(v)) for v in rc_of(fr, -6.0, 13.0))
    lobe_attached = bool(lab1[rN, cN] == lab1[rM, cM])
    # the neck seam row: the narrowest land between the lobe and the main body (lat -2.4 .. -3.4)
    main = body & (LA < -2.95)
    lobe = body & (LA >= -2.95)
    area = cell_area(fr)
    # the summit: centroid of the main body's southern half ("the southern centre", R45-5)
    yy, xx = np.nonzero(main)
    wts = area[main]
    cy_m, cx_m = (yy * wts).sum() / wts.sum(), (xx * wts).sum() / wts.sum()
    sh = main & (np.arange(fr["H"])[:, None] > cy_m)
    yy2, xx2 = np.nonzero(sh)
    w2 = area[sh]
    sy, sx = (yy2 * w2).sum() / w2.sum(), (xx2 * w2).sum() / w2.sum()
    s_lat, s_lon = float(fr["lat"][int(round(sy))]), float(fr["lon"][int(round(sx))])
    rng = SS.rng(SEED, SKEY, "W-ISL-01", "layout")
    R_SH, R_SH_ALT, R_HILL, R_CAL = 90.0, 140.0, 230.0, 3.0
    r_km = np.hypot(np.arange(fr["H"])[:, None] - sy, (np.arange(fr["W"])[None, :] - sx) *
                    (np.cos(np.radians(LA)) / np.cos(np.radians(fr["phi_c"]))))
    # the plateau: SE of the boundary B (lat, lon) -- N and W of it ease into plains (R45-5)
    Bpts = [(-3.70, 15.55), (-4.50, 14.30), (-5.10, 13.20), (-5.80, 12.50), (-6.60, 12.20), (-7.60, 12.15),
            (-8.40, 12.35), (-9.40, 12.55)]
    poly = Bpts + [(-11.5, 12.55), (-11.5, 17.5), (-3.70, 17.5)]
    plateau = main & in_poly(LA, LO, poly)
    d_plat = ndimage.distance_transform_edt(~plateau)
    ramp = main & ~plateau & (d_plat <= 85)
    plains = main & ~plateau & ~ramp
    zones = np.zeros(body.shape, np.uint8)
    zones[others] = 1
    zones[plains] = 15
    zones[lobe] = 16
    zones[ramp] = 14
    zones[plateau] = 13
    # the hill belt: an irregular ring around the shield (seeded angular harmonics + smooth noise), on the plateau
    ang_s = np.arctan2(np.arange(fr["H"])[:, None] - sy, np.arange(fr["W"])[None, :] - sx)
    wob = (1.0 + 0.16 * np.sin(2 * ang_s + rng.uniform(0, 6.28)) + 0.12 * np.sin(3 * ang_s + rng.uniform(0, 6.28))
           + 0.08 * np.sin(5 * ang_s + rng.uniform(0, 6.28)))
    wob = wob + 0.10 * smooth_noise(body.shape, 60.0, rng)
    zones[plateau & (r_km < R_HILL * wob)] = 12
    zones[main & (r_km < R_SH)] = 10
    zones[main & (r_km < R_CAL)] = 11
    dist, gy, gx = edt_grad(body)
    # lines: young radial gullies on the shield; plateau rivers from the shield toe outward
    lines = {"gully": [], "river": [], "canyon_cliff": []}
    for k in range(20):
        a = 2 * np.pi * k / 20 + rng.uniform(-0.08, 0.08)
        st = np.array([sy, sx]) + 10 * np.array([np.cos(a), np.sin(a)])
        ln = [st]
        p = st.copy(); d = np.array([np.cos(a), np.sin(a)])
        while np.hypot(*(p - [sy, sx])) < R_SH - 4:
            d = d + 0.18 * rng.normal(size=2); d /= np.linalg.norm(d)
            d = 0.7 * d + 0.3 * (p - [sy, sx]) / np.linalg.norm(p - [sy, sx]); d /= np.linalg.norm(d)
            p = p + 2.0 * d; ln.append(p.copy())
        lines["gully"].append(np.array(ln))
    for k in range(13):
        a = 2 * np.pi * k / 13 + rng.uniform(-0.12, 0.12)
        st = np.array([sy, sx]) + (R_SH + 2) * np.array([np.cos(a), np.sin(a)])
        if not main[int(st[0]), int(st[1])]:
            continue
        lines["river"].append(march(st, [np.cos(a), np.sin(a)], body, np.array([sy, sx]), gy, gx, rng,
                                    w_away=0.30, w_coast=0.22, wig=0.16))
    # plains rivers: from the graded plateau edge out across the N/W plains (meandering, to the coast)
    pgy, pgx = np.gradient(ndimage.gaussian_filter(d_plat.astype(np.float64), 8.0))
    edge_cells = np.argwhere(ramp & (d_plat > 2) & (d_plat < 6))
    if len(edge_cells):
        order = np.argsort(np.arctan2(edge_cells[:, 0] - sy, edge_cells[:, 1] - sx))
        pick = edge_cells[order][np.linspace(0, len(order) - 1, 9).astype(int)]
        for (py_, px_) in pick:
            d0 = np.array([pgy[py_, px_], pgx[py_, px_]])
            lines["river"].append(march((py_, px_), d0, body, np.array([sy, sx]), gy, gx, rng,
                                        w_away=0.05, w_coast=0.30, wig=0.30, keep=0.70))
    # the north lobe: a few rivers radiating from its low central rise
    if lobe.any():
        ly, lx = np.nonzero(lobe)
        lc = np.array([ly.mean(), lx.mean()])
        for k in range(6):
            a = 2 * np.pi * k / 6 + rng.uniform(-0.3, 0.3)
            st = lc + 25 * np.array([np.cos(a), np.sin(a)])
            if body[int(st[0]), int(st[1])]:
                lines["river"].append(march(st, [np.cos(a), np.sin(a)], body, lc, gy, gx, rng,
                                            w_away=0.25, w_coast=0.25, wig=0.28))
    # the coast contour (the main body + lobe as one outline when attached)
    pts = trace_outer(body)
    seg = contour_lengths(pts, fr)
    coast_km = float(seg.sum())
    plat_lat = LA[pts[:, 0], pts[:, 1]]
    plat_lon = LO[pts[:, 0], pts[:, 1]]
    # the authored southern tip: contour points within 175 km of the southernmost point
    i_s = int(np.argmax(pts[:, 0]))
    dS = np.hypot(pts[:, 0] - pts[i_s, 0], pts[:, 1] - pts[i_s, 1])
    tip = dS <= 175
    idx = np.nonzero(tip)[0]
    # contiguous range around i_s
    n = len(pts)
    i0 = i_s
    while tip[(i0 - 1) % n] and (i_s - i0) % n < n - 1:
        i0 = (i0 - 1) % n
    i1 = i_s
    while tip[(i1 + 1) % n] and (i1 - i_s) % n < n - 1:
        i1 = (i1 + 1) % n
    # proposed further cliffs: the plateau's east coast (plateau-adjacent contour, lon >= 14.4, lat < -3.6)
    zc = zones[pts[:, 0], pts[:, 1]]
    nb = ndimage.maximum_filter(np.isin(zones, (12, 13)).astype(np.uint8), size=7)[pts[:, 0], pts[:, 1]] > 0
    score = np.where(nb & (plat_lon >= 14.4) & (plat_lat < -3.6), 1.0 + rng.random(n) * 0.2, -1.0)
    arcs = pick_cliffs(pts, seg, score, 0.20 * coast_km, rng, forced=[(i0, i1)], min_arc=60, max_arc=330, gap=25)
    arcs = [a for a in arcs if a["kind"] == "authored" or score[(a["i0"] + ((a["i1"] - a["i0"]) % n) // 2) % n] > 0]
    # rivers ending in the authored cliff arc: waterfalls (hanging valleys), one graded canyon (R106-4) per patch
    cliff_idx = set()
    for a in arcs:
        for p_ in arc_points(pts, a):
            cliff_idx.add((int(p_[0]), int(p_[1])))
    # the NW bay and its fringing reef (R45-5): the contour inside the bay box
    bay = (plat_lat > -4.25) & (plat_lat < -2.2) & (plat_lon > 11.0) & (plat_lon < 13.75)
    reef_pts = pts[bay]
    reef_km = float(seg[bay].sum())
    # P quadrants
    pq, pmean = p_quadrants(LA, LO, body, sy, sx)
    tab = zone_table(zones, area, body)
    info = dict(summit_latlon=[round(s_lat, 3), round(s_lon, 3)], summit_rc=[round(float(sy), 1), round(float(sx), 1)],
                main_centroid_latlon=[round(float(fr["lat"][int(round(cy_m))]), 3),
                                      round(float(fr["lon"][int(round(cx_m))]), 3)],
                red_dot_latlon=[K03["author_red_dot"]["lat"], K03["author_red_dot"]["lon"]],
                north_lobe_attached_at_1km=lobe_attached,
                shield_radius_km=R_SH, shield_radius_alt_km=R_SH_ALT, hill_belt_outer_km=R_HILL,
                caldera_diameter_km=2 * R_CAL, plateau_boundary_B=Bpts, ramp_width_km=85,
                coast_km=round(coast_km, 0), reef_km=round(reef_km, 0), P_by_quadrant=pq, P_mean=pmean,
                lobe_km2=round(float(area[lobe].sum()), 0), main_km2=round(float(area[main].sum()), 0))
    rd_r, rd_c = rc_of(fr, K03["author_red_dot"]["lat"], K03["author_red_dot"]["lon"])
    markers = [(sy, sx, "proposed summit 6,500 m (a)", (120, 0, 0)), (rd_r, rd_c, "R16 red dot (b)", (230, 0, 0))]
    return dict(body=body, zones=zones, lines=lines, pts=pts, seg=seg, arcs=arcs, reef_pts=reef_pts, info=info,
                table=tab, centre=(sy, sx), LA=LA, LO=LO, extra_circles=[(sy, sx, R_SH_ALT, "shield alt. (b) 140 km")],
                markers=markers)


def old_shield_layout(fr, bid, highs_hint, params, isthmus=False, clip=None):
    b = BOD[bid]
    body, others, LA, LO, L = body_mask(fr, [(b["centroid_art"][0], b["centroid_art"][1])] +
                                        [(h[0], h[1]) for h in highs_hint])
    area = cell_area(fr)
    rng = SS.rng(SEED, SKEY, bid, "layout")
    dist, gy, gx = edt_grad(body)
    zones = np.zeros(body.shape, np.uint8)
    zones[others] = 1
    zones[body] = 22
    highs = []
    for (la, lo) in highs_hint:
        r0, c0 = rc_of(fr, la, lo)
        # move to the local distance-to-coast maximum within 60 km (the most interior point near the hint)
        r0, c0 = int(round(r0)), int(round(c0))
        win = dist[max(0, r0 - 60):r0 + 61, max(0, c0 - 60):c0 + 61]
        k = np.unravel_index(np.argmax(win), win.shape)
        highs.append((max(0, r0 - 60) + k[0], max(0, c0 - 60) + k[1]))
    lines = {"canyon": []}
    cirques = []
    canyon_w = params["canyon_halfwidth_km"]
    r_high = params["high_radius_km"]
    for hi, (hy, hx) in enumerate(highs):
        nc = params["n_canyons"][hi]
        base = rng.uniform(0, 2 * np.pi)
        for k in range(nc):
            a = base + 2 * np.pi * k / nc + rng.uniform(-0.18, 0.18)
            st = np.array([hy, hx]) + (r_high[hi] * 0.6) * np.array([np.cos(a), np.sin(a)])
            if not (0 <= int(st[0]) < fr["H"] and 0 <= int(st[1]) < fr["W"]) or not body[int(st[0]), int(st[1])]:
                continue
            if isthmus and params.get("neck_row") is not None:
                pass
            ln = march(st, [np.cos(a), np.sin(a)], body, np.array([hy, hx]), gy, gx, rng,
                       w_away=0.34, w_coast=0.20, wig=0.14)
            lines["canyon"].append(ln)
        # cirques at the heads of the n_cirques canyons on the wet side
    # cirques: on the canyons whose start bearing faces the wettest quadrant
    pq, pmean = p_quadrants(LA, LO, body, highs[0][0], highs[0][1])
    wet = max((k for k in pq if pq[k] is not None), key=lambda k: pq[k])
    wet_ang = {"N": -np.pi / 2, "E": 0.0, "S": np.pi / 2, "W": np.pi}[wet]   # in (row, col) atan2(dy, dx) terms
    cand = []
    for ln in lines["canyon"]:
        v = ln[min(6, len(ln) - 1)] - ln[0]
        ang = np.arctan2(v[0], v[1])
        cand.append((abs(((ang - wet_ang + np.pi) % (2 * np.pi)) - np.pi), ln))
    cand.sort(key=lambda t: t[0])
    for _, ln in cand[:params["n_cirques"]]:
        c = ln[min(len(ln) - 1, int(params["cirque_offset_km"] / 1.5))]
        ra = float(rng.uniform(*params["cirque_radius_km"]))
        cirques.append((c[0], c[1], ra, ra * float(rng.uniform(0.7, 0.95))))
    # secondary (tributary-scale) canyons: started between the primaries further out, so the dissection reaches the
    # flanks of a large island (the LEM earns the real network; these mark where the major cuts are proposed)
    d_high = np.full(body.shape, 1e9)
    for (hy, hx) in highs:
        d_high = np.minimum(d_high, np.hypot(np.arange(fr["H"])[:, None] - hy, np.arange(fr["W"])[None, :] - hx))
    lines["canyon2"] = []
    for hi, (hy, hx) in enumerate(highs):
        reach = float(np.percentile(d_high[body & (d_high < 1e8)], 90))
        for frac in params.get("secondary_at", (0.38, 0.62)):
            nsec = int(round(params["n_canyons"][hi] * (1.0 + frac)))
            base = rng.uniform(0, 2 * np.pi)
            for k in range(nsec):
                a = base + 2 * np.pi * k / nsec + rng.uniform(-0.12, 0.12)
                st = np.array([hy, hx]) + frac * reach * np.array([np.cos(a), np.sin(a)])
                iy, ix = int(round(st[0])), int(round(st[1]))
                if not (0 <= iy < fr["H"] and 0 <= ix < fr["W"]) or not body[iy, ix] or dist[iy, ix] < 15:
                    continue
                lines["canyon2"].append(march(st, [np.cos(a), np.sin(a)], body, np.array([hy, hx]), gy, gx, rng,
                                              w_away=0.30, w_coast=0.28, wig=0.16))
    # canyon country: a buffer around the canyon lines, wider near the high; the width scale is solved so the
    # planeze (uncut surface) share meets the target (the ETOPO uncut-surface measure of the analogue)
    cm1 = raster_lines(lines["canyon"], body.shape)
    cm2 = raster_lines(lines["canyon2"], body.shape)
    dcan1 = ndimage.distance_transform_edt(~cm1)
    dcan2 = ndimage.distance_transform_edt(~cm2)
    wmap = canyon_w[1] + (canyon_w[0] - canyon_w[1]) * np.exp(-d_high / params["canyon_decay_km"])
    # the fixed zones first: valley-mouth plains, central highs, cirques, the isthmus
    mouth = np.zeros(body.shape, bool)
    for ln in lines["canyon"] + lines["canyon2"]:
        e = ln[-1]
        rr = np.hypot(np.arange(fr["H"])[:, None] - e[0], np.arange(fr["W"])[None, :] - e[1])
        mouth |= body & (rr <= params["mouth_plain_km"]) & (dist <= params["mouth_plain_km"])
    highm = np.zeros(body.shape, bool)
    for hi, (hy, hx) in enumerate(highs):
        ang = np.arctan2(np.arange(fr["H"])[:, None] - hy, np.arange(fr["W"])[None, :] - hx)
        wob = 1.0 + 0.18 * np.sin(3 * ang + rng.uniform(0, 6.28)) + 0.10 * np.sin(5 * ang + rng.uniform(0, 6.28))
        rr = np.hypot(np.arange(fr["H"])[:, None] - hy, np.arange(fr["W"])[None, :] - hx)
        highm |= body & (rr <= r_high[hi] * wob)
    cirm = np.zeros(body.shape, bool)
    for (cy, cx, ra, rb) in cirques:
        rr = np.hypot((np.arange(fr["H"])[:, None] - cy) / rb, (np.arange(fr["W"])[None, :] - cx) / ra)
        cirm |= body & (rr <= 1.0)
    isth = np.zeros(body.shape, bool)
    if isthmus:
        # the saddle between the two shields: t = d1 / (d1 + d2) near 0.5 (curved, not a straight band)
        (h1y, h1x), (h2y, h2x) = highs[0], highs[1]
        d1 = np.hypot(np.arange(fr["H"])[:, None] - h1y, np.arange(fr["W"])[None, :] - h1x)
        d2 = np.hypot(np.arange(fr["H"])[:, None] - h2y, np.arange(fr["W"])[None, :] - h2x)
        t = d1 / (d1 + d2 + 1e-9)
        isth = body & (np.abs(t - 0.5) <= params["isthmus_t_half"]) & ~cirm
    fixed = mouth | highm | cirm | isth
    tgt = params["planeze_target"]
    tot = float(area[body].sum())
    lo_s, hi_s = 0.05, 8.0
    for _ in range(40):
        sc = 0.5 * (lo_s + hi_s)
        cut = body & ~fixed & ((dcan1 <= sc * wmap) | (dcan2 <= 0.6 * sc * wmap))
        share = float(area[body & ~fixed & ~cut].sum()) / tot
        if share > tgt:
            lo_s = sc
        else:
            hi_s = sc
    params["canyon_width_scale_solved"] = round(sc, 3)
    params["canyon_halfwidth_solved_km"] = [round(sc * canyon_w[0], 1), round(sc * canyon_w[1], 1)]
    zones[cut] = 23
    zones[mouth] = 24
    zones[highm] = 20
    zones[cirm] = 21
    zones[isth] = 25
    pts = trace_outer(body)
    seg = contour_lengths(pts, fr)
    coast_km = float(seg.sum())
    n = len(pts)
    # headland score: land fraction in a 40-km disc, weighted toward the wet (windward) side
    lf = ndimage.uniform_filter(body.astype(np.float32), size=81)[pts[:, 0], pts[:, 1]]
    v = np.stack([pts[:, 0] - highs[0][0], pts[:, 1] - highs[0][1]], 1).astype(float)
    ang = np.arctan2(v[:, 0], v[:, 1])
    windw = 1.0 + 0.35 * np.cos(ang - wet_ang)
    score = lf * windw + 0.05 * rng.random(n)
    forced = []
    clip_pts = None
    if clip is not None:
        la_c, lo_c = LA[pts[:, 0], pts[:, 1]], LO[pts[:, 0], pts[:, 1]]
        if clip["edge"] == "south":
            sel = la_c <= clip["lat"] + 0.03
        else:
            sel = lo_c >= clip["lon"] - 0.03
        clip_pts = pts[sel]
        score[sel] = -1.0          # not counted in the 20% (an option, ADQ)
    arcs = pick_cliffs(pts, seg, score, 0.20 * coast_km, rng, forced=forced, min_arc=40,
                       max_arc=params.get("max_arc_km", 200), gap=25)
    tab = zone_table(zones, area, body)
    info = dict(highs_latlon=[[round(float(fr["lat"][int(h[0])]), 3), round(float(fr["lon"][int(h[1])]), 3)]
                              for h in highs], coast_km=round(coast_km, 0), P_by_quadrant=pq, P_mean=pmean,
                wet_quadrant=wet, n_canyons=len(lines["canyon"]), n_secondary=len(lines["canyon2"]),
                canyon_halfwidth_solved_km=params["canyon_halfwidth_solved_km"],
                canyon_lengths_km=[round(line_len_km(ln), 0) for ln in lines["canyon"]],
                cirques_km=[[round(2 * c[2], 0), round(2 * c[3], 0)] for c in cirques])
    if clip_pts is not None:
        info["clip_coast_km"] = round(float(len(clip_pts)) * 1.0, 0)
    return dict(body=body, zones=zones, lines=lines, pts=pts, seg=seg, arcs=arcs, info=info, table=tab,
                highs=highs, cirques=cirques, LA=LA, LO=LO, clip_pts=clip_pts, centre=highs[0], extra_circles=[])


def mon_alar_layout(fr):
    b = BOD["W-ISL-05"]
    body, others, LA, LO, L = body_mask(fr, [(b["centroid_art"][0], b["centroid_art"][1])])
    area = cell_area(fr)
    rng = SS.rng(SEED, SKEY, "W-ISL-05", "layout")
    dist, gy, gx = edt_grad(body)
    zones = np.zeros(body.shape, np.uint8)
    zones[others] = 1
    # principal axis
    yy, xx = np.nonzero(body)
    cy, cx = yy.mean(), xx.mean()
    cov = np.cov(np.stack([yy - cy, xx - cx]))
    ev, evec = np.linalg.eigh(cov)
    ax = evec[:, np.argmax(ev)]
    proj = (yy - cy) * ax[0] + (xx - cx) * ax[1]
    half = np.percentile(np.abs(proj), 95)
    massifs = []
    for f in (-0.55, 0.0, 0.52):
        p = np.array([cy, cx]) + f * half * ax
        r0, c0 = int(round(p[0])), int(round(p[1]))
        win = dist[max(0, r0 - 70):r0 + 71, max(0, c0 - 70):c0 + 71]
        k = np.unravel_index(np.argmax(win), win.shape)
        massifs.append((max(0, r0 - 70) + k[0], max(0, c0 - 70) + k[1]))
    tot = float(area[body].sum())
    pts = trace_outer(body)
    seg = contour_lengths(pts, fr)
    coast_km = float(seg.sum())
    n = len(pts)
    lfp = ndimage.uniform_filter(body.astype(np.float32), size=81)[pts[:, 0], pts[:, 1]]
    # gorge mouths: the 7 most embayed coast points (lowest land fraction), spaced >= 150 km apart (the drawn notches)
    order = np.argsort(lfp)
    mouths = []
    for i in order:
        p = pts[i]
        if all(np.hypot(*(p - q)) > 150 for q in mouths):
            mouths.append(p)
        if len(mouths) >= 7:
            break
    lines = {"gorge": [], "river": [], "scarp": []}
    for m in mouths:
        # from the nearest massif to the mouth: a persistent, wandering path (marched toward the mouth)
        ms = min(massifs, key=lambda q: np.hypot(*(np.array(q) - m)))
        p = np.array(ms, float) + 50 * (m - ms) / (np.linalg.norm(m - ms) + 1e-9)
        d = (m - p) / (np.linalg.norm(m - p) + 1e-9)
        ln = [p.copy()]
        for _ in range(3000):
            to = (m - p); dn = np.linalg.norm(to)
            if dn < 2:
                break
            d = 0.72 * d + 0.28 * to / dn + 0.16 * rng.normal(size=2)
            d /= np.linalg.norm(d)
            p = p + 1.5 * d
            ln.append(p.copy())
        lines["gorge"].append(np.array(ln))
    # the bands: distance to the coast, perturbed by smooth noise (the scarps wander) and pulled inland along the
    # gorges (the escarpment retreats up the gorges as re-entrants); the thresholds are solved for the shares
    gm = raster_lines(lines["gorge"], body.shape)
    dg = ndimage.distance_transform_edt(~gm)
    deff = dist + 28.0 * smooth_noise(body.shape, 90.0, rng) - 55.0 * np.exp(-dg / 14.0)
    massm = np.zeros(body.shape, bool)
    for (my, mx) in massifs:
        rr = np.hypot(np.arange(fr["H"])[:, None] - my, np.arange(fr["W"])[None, :] - mx)
        ang = np.arctan2(np.arange(fr["H"])[:, None] - my, np.arange(fr["W"])[None, :] - mx)
        wob = 1.0 + 0.2 * np.sin(3 * ang + rng.uniform(0, 6.28)) + 0.1 * smooth_noise(body.shape, 40.0, rng)
        massm |= body & (rr <= 55 * wob)
    lf = ndimage.uniform_filter(body.astype(np.float32), size=101)
    near_mouth = np.zeros(body.shape, bool)
    for m in mouths:
        near_mouth |= np.hypot(np.arange(fr["H"])[:, None] - m[0], np.arange(fr["W"])[None, :] - m[1]) <= 55
    low = body & ~massm & (dist < 24) & ((lf < 0.55) | near_mouth)

    def share(mask):
        return float(area[mask].sum()) / tot
    vals = np.sort(deff[body & ~massm & ~low])
    wts = None
    # plateau (high + benches + massifs) ~ 0.58; high plateau + massifs ~ 0.33
    def thr_for(target):
        lo_, hi_ = float(vals.min()), float(vals.max())
        for _ in range(50):
            mid = 0.5 * (lo_ + hi_)
            s = share((body & ~low & (deff >= mid)) | massm)
            if s > target:
                lo_ = mid
            else:
                hi_ = mid
        return mid
    d2 = thr_for(0.58)
    d1 = thr_for(0.33)
    zones[body] = 33
    zones[body & (deff >= d2)] = 32
    zones[body & (deff >= d1)] = 31
    zones[low] = 34
    zones[massm] = 30
    for (my, mx) in massifs:
        base = rng.uniform(0, 2 * np.pi)
        for k in range(5):
            a = base + 2 * np.pi * k / 5 + rng.uniform(-0.25, 0.25)
            st = np.array([my, mx]) + 58 * np.array([np.cos(a), np.sin(a)])
            if 0 <= int(st[0]) < fr["H"] and 0 <= int(st[1]) < fr["W"] and body[int(st[0]), int(st[1])]:
                lines["river"].append(march(st, [np.cos(a), np.sin(a)], body, np.array([my, mx]), gy, gx, rng,
                                            w_away=0.3, w_coast=0.25, wig=0.18))
    # the scarps: the bench-step edges drawn as dotted lines
    for code in (32, 31):
        reg = np.isin(zones, (31, 30)) if code == 31 else np.isin(zones, (32, 31, 30))
        edge = body & reg & ~ndimage.binary_erosion(reg)
        lines["scarp"].append(np.argwhere(edge))
    pq, pmean = p_quadrants(LA, LO, body, cy, cx)
    wet = max((k for k in pq if pq[k] is not None), key=lambda k: pq[k])
    wet_ang = {"N": -np.pi / 2, "E": 0.0, "S": np.pi / 2, "W": np.pi}[wet]
    ang = np.arctan2(pts[:, 0] - cy, pts[:, 1] - cx)
    score = lfp * (1.0 + 0.35 * np.cos(ang - wet_ang)) + 0.05 * rng.random(n)
    score[np.isin(np.arange(n), [i for i in range(n) if low[pts[i, 0], pts[i, 1]]])] = -1.0   # no cliffs on lowlands
    arcs = pick_cliffs(pts, seg, score, 0.20 * coast_km, rng, min_arc=60, max_arc=260, gap=30)
    tab = zone_table(zones, area, body)
    info = dict(massifs_latlon=[[round(float(fr["lat"][int(m[0])]), 3), round(float(fr["lon"][int(m[1])]), 3)]
                                for m in massifs], bench_step_dist_km=[round(float(d2), 0), round(float(d1), 0)],
                coast_km=round(coast_km, 0), P_by_quadrant=pq, P_mean=pmean, wet_quadrant=wet,
                gorge_mouths_latlon=[[round(float(fr["lat"][int(m[0])]), 2), round(float(fr["lon"][int(m[1])]), 2)]
                                     for m in mouths],
                plateau_cover_high_plus_benches=round(float(area[np.isin(zones, (30, 31, 32))].sum()) / tot, 3))
    return dict(body=body, zones=zones, lines=lines, pts=pts, seg=seg, arcs=arcs, info=info, table=tab,
                highs=massifs, cirques=[], LA=LA, LO=LO, clip_pts=None, centre=(cy, cx), extra_circles=[])


def zone_table(zones, area, body):
    tot = float(area[body].sum())
    rows = []
    for code in sorted(set(np.unique(zones[body]).tolist())):
        a = float(area[(zones == code) & body].sum())
        rows.append(dict(code=int(code), zone=ZONE_STYLE[code][0], km2=round(a, 0), share=round(a / tot, 3)))
    return dict(total_km2=round(tot, 0), zones=rows)


# ================================================================ the bands (proposals) per zone, with the analogue
ANA = K07["windows"]
BANDS = {
    "W-ISL-01": {
        11: ("6,350-6,500 m rim; floor 100-200 m below", "summit caldera ~6 km (Mauna Loa's Moku'aweoweo ~5 x 3 km, ~180 m deep, USGS HVO)"),
        10: ("toe ~950-1,100 m -> summit 6,500 m (R15-5 datum, exact)", "Mauna Loa/Kea flanks: 6-10 deg upper, 2-5 deg mid (ETOPO rings)"),
        12: ("650-1,100 m (plateau 500 + 150-600 m), local relief 150-400 m", "R19 hill variance on the 500 m base (R45-5 impl 3)"),
        13: ("450-650 m (500 m +-3% R23-1, +-100 m R19); valleys 50-150 m deep", "R45-5 authored 500 m plateau"),
        14: ("500 -> 150 m over ~85 km (dissected, graded: R106-2)", "R45-5 'eases into broad plains'"),
        15: ("0-180 m (derivation 11 plains: 90 + 240(1-e^-D/450))", "R45-5 N/W plains + jungle; plains formula"),
        16: ("0-300 m, low central rise to ~350 m", "if the lobe is part of Titha (ADQ-141)"),
    },
    "old": {
        20: ("summit band (see the per-island table)", "Kauai Kawaikini 1,598 m / Reunion Piton des Neiges 3,069 m"),
        21: ("floor 400-900 m below the rim; walls 30-60 deg", "Reunion cirques; ETOPO incision max 1,288 m (r 6 km)"),
        22: ("rises 0.5-2 deg toward the high; 150 m at the coast -> 60-75% of the summit near the high", "Kauai/Reunion uncut surface 0.55/0.63 (ETOPO r6 km)"),
        23: ("canyons 600-1,000 m deep near the high, 150-300 m at the mouths", "Waimea Canyon ~900 m; ETOPO Kauai incision p99 679 m"),
        24: ("0-80 m alluvial / delta plain", "valley-mouth plains (Hanalei, Waimea)"),
        25: ("0-150 m isthmus plain between the two shields", "Maui's isthmus between West Maui and Haleakala"),
    },
    "W-ISL-05": {
        30: ("2,200-2,700 m eroded central volcanoes (summits above the 2,000 m plateau class)", "Iceland central volcanoes; Ethiopian Simien shield on the traps"),
        31: ("1,300-1,900 m trap surface (R100-3 2,000 m class, max <= 2,000 m)", "Ethiopian plateau 1,800-2,700 m (ETOPO p50 1,805 m)"),
        32: ("600-1,300 m, 2-4 steps of 100-300 m (trap scarps)", "stepped trap benches; R99 caprock structure"),
        33: ("150-600 m, the margin escarpment; gorges 500-1,200 m deep", "Blue Nile gorge ~1,500 m; ETOPO Ethiopia incision max 1,182 m"),
        34: ("0-150 m", "embayment plains at the gorge mouths"),
    },
}

SHORT_LABEL = {
    "W-ISL-01": {10: "shield ~1,000 -> 6,500 m", 12: "moderate hills 650-1,100 m", 13: "plateau 450-650 m",
                 14: "graded edge 500 -> 150 m", 15: "broad plains 0-180 m (jungle)", 16: "north lobe 0-300 m"},
    "W-ISL-05": {30: "central volcano 2,200-2,700 m", 31: "high plateau 1,300-1,900 m", 32: "benches 600-1,300 m",
                 33: "escarpment + gorges 150-600 m", 34: "lowland 0-150 m"},
    "W-ISL-06": {20: "central high 2,400-2,800 m", 21: "cirques", 22: "planeze 150 -> ~1,700 m",
                 23: "canyon country (700-1,100 m deep near the high)", 24: "valley-mouth plain 0-80 m"},
    "W-ISL-02": {20: "central high 1,900-2,300 m", 21: "cirques", 22: "planeze 150 -> ~1,400 m",
                 23: "canyon country (600-1,000 m deep near the high)", 24: "valley-mouth plain 0-80 m"},
    "W-ISL-03": {20: "central high 1,500-1,900 m", 21: "cirques", 22: "planeze 150 -> ~1,150 m",
                 23: "canyon country (500-900 m deep near the highs)", 24: "valley-mouth plain 0-80 m",
                 25: "isthmus plain 0-150 m"},
}
SHORT_LABEL["old"] = SHORT_LABEL["W-ISL-02"]
PER_ISLAND_CANYON = {
    "W-ISL-06": "700-1,100 m deep near the high, 150-300 m at the mouths; wet E side deeper",
    "W-ISL-02": "600-1,000 m deep near the high, 150-300 m at the mouths; wet E side deeper",
    "W-ISL-03": "500-900 m deep near the highs, 100-250 m at the mouths; wet E side deeper",
}

PER_ISLAND_HIGH = {
    "W-ISL-06": ("2,400-2,800 m", "older shield, Reunion stage (Piton des Neiges 3,069 m, ~2 Ma; ETOPO 2,903 m)"),
    "W-ISL-02": ("1,900-2,300 m", "old eroded shield, Kauai stage (Kawaikini 1,598 m, ~5 Ma; ETOPO 1,484 m)"),
    "W-ISL-03": ("N 1,500-1,900 m / S 1,500-1,900 m", "two old shields joined by an isthmus (Maui / Oahu form), Kauai-Oahu stage"),
}


# ================================================================ rendering
def hillshade(z, dy, dx):
    gy, gx = np.gradient(z, dy, dx)
    slope = np.arctan(np.hypot(gx, gy))
    asp = np.arctan2(-gx, gy)
    az, alt = np.radians(315), np.radians(45)
    hs = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - asp)
    return np.clip(hs, 0, 1)


def analogue_tile(name, km_px, label, enlarge=1):
    z = np.load(WIN / f"{name}.npz")
    Z = z["z"].astype(np.float64)
    lat = z["lat"]
    if lat[0] < lat[-1]:
        Z = Z[::-1]
    dy = 111.195 / 120.0
    dx = dy * np.cos(np.radians(float(np.mean(lat))))
    hs = hillshade(Z * 2.0, dy * 1000, dx * 1000)
    rgb = np.zeros(Z.shape + (3,), np.float64)
    landc = np.array([200, 180, 140]) / 255.0
    rgb[:] = np.array([205, 226, 240]) / 255.0
    land = Z > 0
    shade = (0.35 + 0.65 * hs)[..., None]
    t = np.clip(Z / max(Z.max(), 1), 0, 1)[..., None]
    col = (1 - t) * np.array([150, 196, 122]) / 255 + t * np.array([170, 120, 90]) / 255
    rgb[land] = (col * shade)[land]
    im = Image.fromarray((rgb * 255).astype(np.uint8))
    s = km_px / enlarge
    im = im.resize((max(1, int(Z.shape[1] * dx / s)), max(1, int(Z.shape[0] * dy / s))), Image.LANCZOS)
    return im, label


def draw_poly(d, ln, scale, col, width, dash=None):
    p = [(float(x) / scale, float(y) / scale) for (y, x) in ln]
    if len(p) < 2:
        return
    if dash is None:
        d.line(p, fill=col, width=width, joint="curve")
        return
    acc = 0.0; on = True
    for i in range(len(p) - 1):
        seglen = np.hypot(p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1])
        if on:
            d.line([p[i], p[i + 1]], fill=col, width=width)
        acc += seglen
        if acc > dash:
            acc = 0.0; on = not on


def label_at(d, x, y, text, font, fill=(0, 0, 0), bg=(255, 255, 250)):
    bb = d.textbbox((x, y), text, font=font)
    d.rectangle([bb[0] - 3, bb[1] - 2, bb[2] + 3, bb[3] + 2], fill=bg, outline=(90, 90, 90))
    d.text((x, y), text, font=font, fill=fill)


def render_map(fr, L, s, title_tag):
    zones = L["zones"]
    rgb = np.zeros(zones.shape + (3,), np.uint8)
    for code, (_, col) in ZONE_STYLE.items():
        rgb[zones == code] = col
    # downsample by s (km per px) with nearest
    H, W = zones.shape
    ys = (np.arange(int(H / s)) * s).astype(int)
    xs = (np.arange(int(W / s)) * s).astype(int)
    im = Image.fromarray(rgb[ys][:, xs]).convert("RGB")
    d = ImageDraw.Draw(im)
    # graticule
    for la in range(int(np.floor(fr["lat_s"])), int(np.ceil(fr["lat_n"])) + 1):
        r, _ = rc_of(fr, la, fr["lon_w"])
        if 0 <= r < H:
            d.line([(0, r / s), (W / s, r / s)], fill=(160, 175, 190), width=1)
            d.text((3, r / s + 1), f"{abs(la)}°{'S' if la < 0 else ('N' if la > 0 else '')}", font=F[12], fill=(70, 80, 90))
    for lo in range(int(np.floor(fr["lon_w"])), int(np.ceil(fr["lon_e"])) + 1):
        _, c = rc_of(fr, fr["lat_n"], lo)
        if 0 <= c < W:
            d.line([(c / s, 0), (c / s, H / s)], fill=(160, 175, 190), width=1)
            d.text((c / s + 2, 3), f"{lo}°E", font=F[12], fill=(70, 80, 90))
    # outline
    edge = L["body"] & ~ndimage.binary_erosion(L["body"])
    ey, ex = np.nonzero(edge)
    for y, x in zip(ey[::2], ex[::2]):
        d.point((x / s, y / s), fill=(60, 60, 60))
    return im, d


def finish_plate(bid, name, fr, L, s, analogues, table_rows, notes, out_png):
    im, d = render_map(fr, L, s, bid)
    pts = L["pts"]
    # lines
    for key, col, wdt in (("gully", (120, 70, 50), 1), ("river", (40, 100, 210), 2), ("canyon2", (60, 90, 170), 1),
                          ("canyon", (30, 60, 150), 2), ("gorge", (30, 60, 150), 3)):
        for ln in L["lines"].get(key, []):
            draw_poly(d, ln, s, col, wdt)
    for ln in L["lines"].get("scarp", []):
        for (y, x) in ln[::9]:
            d.point((x / s, y / s), fill=(95, 60, 40))
    # cliffs + graded patches
    for a in L["arcs"]:
        ap = arc_points(pts, a)
        draw_poly(d, ap, s, (190, 25, 25), 5 if a["kind"] == "authored" else 4)
        for (g0, g1, km) in a["graded"]:
            draw_poly(d, sub_points(pts, g0, g1), s, (250, 215, 30), 5)
    if L.get("reef_pts") is not None and len(L["reef_pts"]):
        rp = L["reef_pts"]
        for (y, x) in rp[::3]:
            d.ellipse([x / s - 2.5, y / s - 2.5, x / s + 2.5, y / s + 2.5], outline=(0, 170, 200), width=2)
    if L.get("clip_pts") is not None and len(L["clip_pts"]):
        for (y, x) in L["clip_pts"][::2]:
            d.ellipse([x / s - 2, y / s - 2, x / s + 2, y / s + 2], fill=(220, 0, 200))
    for (cy, cx, rad, lab) in L.get("extra_circles", []):
        n = 120
        circ = [(cy + rad * np.sin(t), cx + rad * np.cos(t)) for t in np.linspace(0, 2 * np.pi, n)]
        draw_poly(d, circ, s, (90, 40, 30), 2, dash=6)
    # markers (summit candidates etc.): their label boxes are reserved first, drawn last
    zones = L["zones"]
    placed = []
    mk = []
    for (my, mx, mlab, mcol) in L.get("markers", []):
        x, y = mx / s, my / s
        tb = d.textbbox((0, 0), mlab, font=F[12])
        lx, ly = x + 12, y + 14
        placed.append((x - 10, y - 12, lx + tb[2] - tb[0] + 6, ly + tb[3] - tb[1] + 6))
        mk.append((x, y, lx, ly, mlab, mcol))
    short = SHORT_LABEL.get(bid, SHORT_LABEL["old"])
    for code in sorted(set(np.unique(zones[L["body"]]).tolist())):
        if code in (0, 1, 11) or code not in short:
            continue
        zm = zones == code
        lab, nlab = ndimage.label(zm)
        if nlab == 0:
            continue
        sizes = ndimage.sum(zm, lab, range(1, nlab + 1))
        big = lab == (int(np.argmax(sizes)) + 1)
        dt = ndimage.distance_transform_edt(big)
        y, x = np.unravel_index(np.argmax(dt), dt.shape)
        txt = short[code]
        tw = d.textbbox((0, 0), txt, font=F[13])
        w_, h_ = tw[2] - tw[0], tw[3] - tw[1]
        bx, by = x / s - w_ / 2, y / s - h_ / 2
        for dy_ in (0, 22, -22, 44, -44, 66, -66, 88, -88):
            box = (bx - 4, by + dy_ - 3, bx + w_ + 4, by + dy_ + h_ + 3)
            if all(box[2] < p[0] or box[0] > p[2] or box[3] < p[1] or box[1] > p[3] for p in placed):
                by = by + dy_
                break
        placed.append((bx - 4, by - 3, bx + w_ + 4, by + h_ + 3))
        label_at(d, bx, by, txt, F[13])
    for (x, y, lx, ly, mlab, mcol) in mk:
        d.polygon([(x, y - 9), (x - 8, y + 6), (x + 8, y + 6)], fill=mcol, outline=(255, 255, 255))
        label_at(d, lx, ly, mlab, F[12], fill=mcol)
    # scale bar
    W_, H_ = im.size
    bar = 200 if fr["W"] > 900 else 100
    x0, y0 = 20, H_ - 30
    d.rectangle([x0 - 6, y0 - 22, x0 + bar / s + 60, y0 + 12], fill=(255, 255, 250))
    d.line([(x0, y0), (x0 + bar / s, y0)], fill=(0, 0, 0), width=4)
    d.text((x0, y0 - 20), f"{bar} km (frame 1.0 km/px; plate {s:g} km/px)", font=F[12], fill=(0, 0, 0))
    # compose the plate
    right_w = 860
    head = 74
    Hp = max(im.size[1] + head + 20, 1200)
    plate = Image.new("RGB", (im.size[0] + right_w + 30, Hp), (248, 246, 240))
    plate.paste(im, (10, head))
    dp = ImageDraw.Draw(plate)
    dp.text((10, 8), f"STAGE H PROPOSAL (Agent K) — {bid} {name}: frame + interior layout FOR CORRECTION "
                     f"(R85-1: no heights before the author corrects it)", font=FBD[18], fill=(0, 0, 0))
    dp.text((10, 34), f"frame: local equirectangular, 1.0 km/px at {fr['phi_c']:.2f}°, H x W = {fr['H']} x {fr['W']} "
                      f"({fr['cells'] / 1e6:.2f} M cells), lat {fr['lat_n']:.2f}..{fr['lat_s']:.2f}, "
                      f"lon {fr['lon_w']:.2f}..{fr['lon_e']:.2f}E; E-W step {fr['ew_step_km_range'][0]:.4f}-"
                      f"{fr['ew_step_km_range'][1]:.4f} km; outline = the world art (8 km px) at 1 km, BEFORE the Stage G "
                      f"feather", font=F[13], fill=(40, 40, 40))
    dp.text((10, 52), "zones, lines and bands are PROPOSALS; lines are schematic (the LEM earns the real network); "
                      "red = cliffed coast (thick = authored), yellow = graded patch (R106-4), cyan = reef, magenta = "
                      "clipped art edge", font=F[13], fill=(40, 40, 40))
    X = im.size[0] + 25
    y = head
    dp.text((X, y), "Legend", font=FBD[16], fill=(0, 0, 0)); y += 22
    codes = [c for c in sorted(set(np.unique(zones).tolist()))]
    for c in codes:
        dp.rectangle([X, y + 2, X + 18, y + 16], fill=ZONE_STYLE[c][1], outline=(80, 80, 80))
        dp.text((X + 26, y), ZONE_STYLE[c][0], font=F[13], fill=(0, 0, 0)); y += 19
    for col, txt in (((190, 25, 25), "cliffed coast (R96 20% share; thick = authored)"),
                     ((250, 215, 30), "graded patch in a long cliff (R106-4: 5% / 10%)"),
                     ((40, 100, 210), "river (schematic)"), ((30, 60, 150), "canyon / gorge (schematic)")):
        dp.line([(X, y + 9), (X + 18, y + 9)], fill=col, width=4)
        dp.text((X + 26, y), txt, font=F[13], fill=(0, 0, 0)); y += 19
    y += 8
    dp.text((X, y), "Proposed zones (areas on the 1-km pre-feather outline)", font=FBD[15], fill=(0, 0, 0)); y += 22
    for row in table_rows:
        dp.text((X, y), row, font=F[13], fill=(0, 0, 0)); y += 18
    y += 8
    dp.text((X, y), "Notes / open questions", font=FBD[15], fill=(0, 0, 0)); y += 20
    for nt in notes:
        for k in range(0, len(nt), 112):
            dp.text((X, y), nt[k:k + 112], font=F[12], fill=(30, 30, 30)); y += 16
        y += 2
    y += 8
    dp.text((X, y), f"Earth analogues at the SAME scale ({s:g} km/px; ETOPO 2022 30\", NOAA NCEI doi:10.25921/fd45-gt74)",
            font=FBD[14], fill=(0, 0, 0)); y += 20
    xa = X
    rowh = 0
    for (nm, lab) in analogues:
        tile, _ = analogue_tile(nm, s, lab)
        if xa + tile.size[0] > plate.size[0] - 10:
            xa = X; y += rowh + 22; rowh = 0
        plate.paste(tile, (xa, y))
        dp.text((xa, y + tile.size[1] + 2), lab, font=F[12], fill=(0, 0, 0))
        xa += tile.size[0] + 30
        rowh = max(rowh, tile.size[1])
    plate.save(out_png)
    return out_png


def fmt_rows(L, bid):
    rows = []
    bands = BANDS["W-ISL-01"] if bid == "W-ISL-01" else (BANDS["W-ISL-05"] if bid == "W-ISL-05" else BANDS["old"])
    for z in L["table"]["zones"]:
        if z["code"] in (0, 1):
            continue
        band = bands.get(z["code"], ("", ""))[0]
        if z["code"] == 20 and bid in PER_ISLAND_HIGH:
            band = PER_ISLAND_HIGH[bid][0] + " summit; eroded"
        if z["code"] == 23 and bid in PER_ISLAND_CANYON:
            band = PER_ISLAND_CANYON[bid]
        if z["code"] == 22 and bid in SHORT_LABEL and 22 in SHORT_LABEL[bid]:
            band = SHORT_LABEL[bid][22].replace("planeze ", "") + " (0.5-2 deg outward slope)"
        rows.append(f"{z['zone'][:40]:40s} {z['km2']:>10,.0f} km2 {100 * z['share']:5.1f}%  {band[:60]}")
    rows.append(f"{'TOTAL land (pre-feather)':40s} {L['table']['total_km2']:>10,.0f} km2")
    ck = sum(a["km"] for a in L["arcs"])
    rows.append(f"coast {L['info']['coast_km']:,.0f} km (8-conn contour, 1 km); cliffs {ck:,.0f} km = "
                f"{100 * ck / L['info']['coast_km']:.1f}% in {len(L['arcs'])} arcs; graded patches "
                f"{sum(g[2] for a in L['arcs'] for g in a['graded']):,.0f} km")
    return rows


# ================================================================ main
def main():
    res = dict(producer="agent_K/k08_stageH_layouts.py (scratch; a PROPOSAL, no heights)", seed=SEED,
               seed_keys=[SKEY, "<id>", "layout"], margin_km=MARGIN_KM, frames={}, layouts={})
    # per-body frames (W-03/04 one body)
    specs = {"W-ISL-01": BOD["W-ISL-01"]["bbox_latlon"], "W-ISL-05": BOD["W-ISL-05"]["bbox_latlon"],
             "W-ISL-02": BOD["W-ISL-02"]["bbox_latlon"], "W-ISL-03": BOD["W-ISL-03"]["bbox_latlon"],
             "W-ISL-06": BOD["W-ISL-06"]["bbox_latlon"]}
    frames = {}
    for bid, bb in specs.items():
        fr = make_frame(bb["lat_max"], bb["lat_min"], bb["lon_min"], bb["lon_max"])
        frames[bid] = fr
        res["frames"][bid] = frame_public(fr)
    # the group frame (option B)
    allb = list(specs.values())
    frg = make_frame(max(b["lat_max"] for b in allb), min(b["lat_min"] for b in allb),
                     min(b["lon_min"] for b in allb), max(b["lon_max"] for b in allb))
    res["frames"]["GROUP"] = frame_public(frg)
    res["frames_total_cells_per_body"] = int(sum(frames[k]["cells"] for k in frames))
    for k, v in res["frames"].items():
        print("frame", k, {kk: v[kk] for kk in ("H", "W", "cells", "phi_c", "anisotropy_max_pct")})

    # ---- Titha
    fr = frames["W-ISL-01"]
    L = titha_layout(fr)
    res["layouts"]["W-ISL-01"] = dict(info=L["info"], table=L["table"],
                                      cliff_arcs=[{k: a[k] for k in ("km", "kind", "graded_share", "graded")} for a in L["arcs"]],
                                      n_gullies=len(L["lines"]["gully"]), n_rivers=len(L["lines"]["river"]),
                                      river_lengths_km=[round(line_len_km(x), 0) for x in L["lines"]["river"]])
    rows = fmt_rows(L, "W-ISL-01")
    inf = L["info"]
    notes = [f"Summit proposed at {inf['summit_latlon'][0]}°, {inf['summit_latlon'][1]}°E = the centroid of the main body's "
             f"southern half ('southern center', R45-5). The author's R16 red dot sits at {inf['red_dot_latlon'][0]}°, "
             f"{inf['red_dot_latlon'][1]}°E (the label position?) -> ADQ-142.",
             f"Shield: 6,500 m datum (R15-5) exact; base radius 90 km (mean flank 3.5°, 5-6° near the summit, a toe break "
             f"at ~1,000 m: 'rises sharply above moderate hills'); dashed = alternative (b) 140 km.",
             f"North lobe ({inf['lobe_km2']:,.0f} km2) joins the main body across a faint 1-px seam line in the art "
             f"(attached at 1 km: {inf['north_lobe_attached_at_1km']}) -> ADQ-141: one island or a strait.",
             f"Southern tip cliffs (authored) = the plateau edge: ~450-650 m drops (> R23-3's 300 m: authored); east-coast "
             f"plateau cliffs proposed to reach R96's 20% -> ADQ-145.",
             f"NW bay fringing reef along {inf['reef_km']:,.0f} km of the bay shore (bathymetry: reef flat 0-2 m, "
             f"0.5-3 km wide; Stage I / the marine annex). Black-sand beaches: a render/material attribute.",
             f"Wet side (L8 pass-2 P by quadrant): {inf['P_by_quadrant']}.",
             "Rivers: young shallow gullies on the shield (R45-5 impl 6); plateau rivers run out radially, N/W ones "
             "cross the graded edge into the plains; S ones end as waterfalls at the cliffs except the graded patches."]
    finish_plate("W-ISL-01", "Titha", fr, L, 1.6,
                 [("hawaii_big_island", "Hawaii Big Island (young shields)"), ("reunion", "Reunion")], rows, notes,
                 PLATES / "stageH_W-ISL-01_titha_layout.png")
    keepL = {"W-ISL-01": L}

    # ---- the older shields
    PAR = {
        # planeze_target: the ETOPO uncut-surface share of the stage analogue (r 6 km, land >= 200 m): Reunion 0.632
        # (the younger, Reunion-stage W-ISL-06), Kauai 0.545 (the Kauai-stage W-ISL-02 and W-ISL-03/04)
        "W-ISL-06": dict(high_radius_km=[32.0], n_canyons=[10], n_cirques=2, cirque_offset_km=14, cirque_radius_km=(8, 12),
                         canyon_halfwidth_km=(9.0, 4.0), canyon_decay_km=60.0, mouth_plain_km=9.0,
                         planeze_target=0.60, max_arc_km=110, secondary_at=(0.45,)),   # Reunion 0.632 capped at R100-3's 60%
        "W-ISL-02": dict(high_radius_km=[45.0], n_canyons=[14], n_cirques=3, cirque_offset_km=20, cirque_radius_km=(9, 14),
                         canyon_halfwidth_km=(12.0, 5.0), canyon_decay_km=110.0, mouth_plain_km=14.0,
                         planeze_target=0.545, max_arc_km=180, secondary_at=(0.35, 0.6)),
        "W-ISL-03": dict(high_radius_km=[30.0, 28.0], n_canyons=[8, 8], n_cirques=2, cirque_offset_km=12,
                         cirque_radius_km=(7, 11), canyon_halfwidth_km=(9.0, 4.0), canyon_decay_km=60.0,
                         mouth_plain_km=9.0, isthmus_t_half=0.07, planeze_target=0.545, max_arc_km=130,
                         secondary_at=(0.45,)),
    }
    meta = {"W-ISL-06": ("(unnamed; UNLEDGERED-B)", [(-3.2, 16.75)], False,
                         dict(edge="east", lon=BOD["W-ISL-06"]["bbox_latlon"]["lon_max"])),
            "W-ISL-02": ("(unnamed)", [(-9.1, 8.8)], False,
                         dict(edge="south", lat=BOD["W-ISL-02"]["bbox_latlon"]["lat_min"])),
            "W-ISL-03": ("+ W-ISL-04 (one body on the art)", [(-1.1, 8.75), (-3.05, 8.25)], True, None)}
    ana = {"W-ISL-06": [("reunion", "Reunion (older shield, cirques)"), ("kauai", "Kauai")],
           "W-ISL-02": [("kauai", "Kauai (old eroded shield)"), ("reunion", "Reunion")],
           "W-ISL-03": [("kauai", "Kauai"), ("reunion", "Reunion")]}
    scale = {"W-ISL-06": 0.6, "W-ISL-02": 1.0, "W-ISL-03": 0.8}
    for bid in ("W-ISL-06", "W-ISL-02", "W-ISL-03"):
        fr = frames[bid]
        nm, hints, ist, clip = meta[bid]
        par = dict(PAR[bid])
        if ist:
            # the neck: the latitude row between the lobes with the least land width
            LA, LO = grids(fr)
            body0, _, _, _, _ = body_mask(fr, [(BOD[bid]["centroid_art"][0], BOD[bid]["centroid_art"][1])])
            widths = body0.sum(1)
            r1, _ = rc_of(fr, -1.4, 8.7); r2, _ = rc_of(fr, -2.7, 8.3)
            rr = np.arange(int(r1), int(r2))
            par["neck_row"] = int(rr[np.argmin(widths[rr])])
            par["neck_width_km"] = int(widths[par["neck_row"]])
            par["neck_lat"] = float(fr["lat"][par["neck_row"]])
        L = old_shield_layout(fr, bid, hints, par, isthmus=ist, clip=clip)
        if ist:
            L["info"]["neck_lat"] = round(par["neck_lat"], 3)
            L["info"]["neck_width_km"] = par["neck_width_km"]
        res["layouts"][bid] = dict(info=L["info"], table=L["table"], params={k: v for k, v in par.items()},
                                   cliff_arcs=[{k: a[k] for k in ("km", "kind", "graded_share", "graded")} for a in L["arcs"]])
        rows = fmt_rows(L, bid)
        inf = L["info"]
        notes = [f"Central eroded high(s) at {inf['highs_latlon']} (the most interior point near the centroid): "
                 f"{PER_ISLAND_HIGH[bid][0]} -- {PER_ISLAND_HIGH[bid][1]}.",
                 f"{inf['n_canyons']} primary radial canyons (lengths {min(inf['canyon_lengths_km']):.0f}-"
                 f"{max(inf['canyon_lengths_km']):.0f} km) + {inf['n_secondary']} secondary; canyon-country half-width "
                 f"{inf['canyon_halfwidth_solved_km'][0]}->{inf['canyon_halfwidth_solved_km'][1]} km solved for the "
                 f"planeze share; {len(inf['cirques_km'])} cirque amphitheatres "
                 f"({', '.join(f'{a:.0f}x{b:.0f}' for a, b in inf['cirques_km'])} km) at the heads on the wet side "
                 f"({inf['wet_quadrant']}; L8 pass-2 P by quadrant {inf['P_by_quadrant']}).",
                 "Planeze = the surviving original shield surface between the canyons (Kauai 0.55, Reunion 0.63 of "
                 "land >= 200 m uncut at r 6 km, ETOPO) -- reads as R100-3's 'surviving plateau' share (30-60%).",
                 "Sea cliffs: R96 20% on the headlands, weighted to the wet side; 150-300 m (R23-3) unless ADQ-146 "
                 "allows Na Pali / Molokai-scale (~900 m) walls on the old shields."]
        if ist:
            notes.append(f"The art joins W-ISL-03 and W-ISL-04 across a neck ~{inf['neck_width_km']} km wide at "
                         f"{inf['neck_lat']}° -- ONE island at 8 km; the 64-km raster split it (ADQ-139).")
        if clip is not None:
            notes.append(f"Magenta: the straight clipped coast ({clip['edge']}, "
                         f"{'lat ' + format(clip.get('lat', 0), '.2f') if clip['edge'] == 'south' else 'lon ' + format(clip.get('lon', 0), '.2f') + 'E'}) "
                         f"= the edge of the {'Arisca-Ulthwain' if clip['edge'] == 'south' else 'LP'} sheet inset in "
                         f"the world art, not a drawn coast; NOT counted in the cliffs -> ADQ-140.")
        finish_plate(bid, nm, fr, L, scale[bid], ana[bid], rows, notes,
                     PLATES / f"stageH_{bid}_layout.png")
        keepL[bid] = L
        print(bid, json.dumps(L["info"])[:600])

    # ---- Mon Alar
    fr = frames["W-ISL-05"]
    L = mon_alar_layout(fr)
    res["layouts"]["W-ISL-05"] = dict(info=L["info"], table=L["table"],
                                      cliff_arcs=[{k: a[k] for k in ("km", "kind", "graded_share", "graded")} for a in L["arcs"]])
    rows = fmt_rows(L, "W-ISL-05")
    inf = L["info"]
    notes = [f"Volcanic plateau (R85-1): three eroded central volcanoes along the long axis at {inf['massifs_latlon']}, "
             f"2,200-2,700 m; high trap plateau 1,300-1,900 m; stepped benches 600-1,300 m; margin escarpment 150-600 m "
             f"with gorges; embayment lowlands 0-150 m. Bands follow the distance inland, perturbed by smooth noise and "
             f"pulled inland along the gorges (scarp re-entrants); thresholds solved for the shares.",
             f"Plateau cover (high + benches + massifs) {100 * inf['plateau_cover_high_plus_benches']:.0f}% -- inside "
             f"R100-3's 30-60%; plateau surface max <= 2,000 m (the majority class).",
             f"Gorge mouths at the seven most embayed coast points (the drawn notches): {inf['gorge_mouths_latlon']}.",
             f"Wet side (L8 pass-2 P by quadrant): {inf['P_by_quadrant']}; tropical (2.6°N): fluvial, not glacial, "
             "dissection -- Iceland for the form, the Ethiopian traps for the dissection.",
             "ADQ-147: an extinct plume-built plateau (recommended) or an Iceland-type plateau astride a spreading "
             "ridge with an active rift (B4 Median Ridge geometry is not built)."]
    finish_plate("W-ISL-05", "Mon Alar", fr, L, 1.6, [("iceland", "Iceland (volcanic plateau)"),
                                                     ("hawaii_big_island", "Hawaii Big Island")], rows, notes,
                 PLATES / "stageH_W-ISL-05_mon_alar_layout.png")
    keepL["W-ISL-05"] = L
    print("W-ISL-05", json.dumps(L["info"])[:600])
    for bid in res["layouts"]:
        res["layouts"][bid]["table_rows"] = fmt_rows(keepL[bid], bid)
    (OUT / "k08_layouts.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
    np.savez_compressed(OUT / "k08_masks_1km.npz", **{bid.replace("-", "_") + "_body": keepL[bid]["body"]
                                                      for bid in keepL},
                        **{bid.replace("-", "_") + "_zones": keepL[bid]["zones"] for bid in keepL})
    print("done")


if __name__ == "__main__":
    main()
