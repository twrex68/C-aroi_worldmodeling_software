"""Cëaroi render engine v2 — STYLE stage (strip-tiled).

House style (author choice 2026-09-16): C "Survey Atlas (Swiss relief)". A and B kept as alternates.
Every style function takes (T, sw, ctx): T = terrain arrays sliced to rows [sw.r0, sw.r1), sw = row
sub-window, ctx = per-render constants prepared once by `prepare_ctx`. They must use only local filters
whose reach is <= style_margin(); render.py crops the margin, so strips join without seams.
"""
import numpy as np, cv2
from core import gblur, smoothstep, sphere_xyz, fbm, sample, CONFIG

# ------------------------------------------------------------------------ primitives
def normals(E, km, xscale, z):
    Ez = np.asarray(E, np.float32) * z
    s = 8.0 * km * 1000.0
    gx = cv2.Sobel(Ez, cv2.CV_32F, 1, 0, ksize=3) / s / xscale[:, None]
    gy = cv2.Sobel(Ez, cv2.CV_32F, 0, 1, ksize=3) / s
    n = np.sqrt(gx * gx + gy * gy + 1.0)
    return -gx / n, -gy / n, 1.0 / n

def light(az_deg, alt_deg):
    a, h = np.radians(az_deg), np.radians(alt_deg)
    return np.array([np.sin(a) * np.cos(h), -np.cos(a) * np.cos(h), np.sin(h)], np.float32)

def lambert(N, L):
    return np.clip(N[0] * L[0] + N[1] * L[1] + N[2] * L[2], 0, 1)

def multidir(N, alt=40.0, weights=((315, .55), (270, .15), (0, .15), (225, .15))):
    return sum(w * lambert(N, light(az, alt)) for az, w in weights)

def ambient_occlusion(E, km, radii_km=(6, 25, 90), z=1.0):
    ao = np.zeros(np.shape(E), np.float32)
    for r in radii_km:
        lr = (np.asarray(E, np.float32) - gblur(E, max(0.8, r / km))) * z / (r * 1000.0)
        ao += np.tanh(lr * 6.0)
    return ao / len(radii_km)

def shadow_len_px(km, z, alt, ceiling):
    return int(np.ceil(ceiling * z / (np.tan(np.radians(alt)) * km * 1000.0))) + 2

def cast_shadow(E, km, az, alt, z, ceiling, soft=1.0):
    h, w = E.shape
    e = cv2.resize(np.asarray(E, np.float32), (w // 2, h // 2), interpolation=cv2.INTER_AREA) * z
    pxm = km * 2000.0; t = np.tan(np.radians(alt))
    L = light(az, alt); n = np.hypot(L[0], L[1]); dx, dy = L[0] / n, L[1] / n
    kmax = min(400, shadow_len_px(km * 2, z, alt, ceiling))
    hor = np.full(e.shape, -1e9, np.float32)
    for k in range(1, kmax + 1):
        M = np.float32([[1, 0, -dx * k], [0, 1, -dy * k]])
        hor = np.maximum(hor, cv2.warpAffine(e, M, (e.shape[1], e.shape[0]), flags=cv2.INTER_LINEAR,
                                             borderMode=cv2.BORDER_REPLICATE) - k * pxm * t)
    d = gblur(np.clip((hor - e) / 300.0, 0, 1), soft)
    return cv2.resize(d, (w, h), interpolation=cv2.INTER_LINEAR)

def ramp(x, stops):
    v = np.array([s[0] for s in stops], np.float32); c = np.array([s[1] for s in stops], np.float32)
    out = np.empty(np.shape(x) + (3,), np.float32)
    for i in range(3):
        out[..., i] = np.interp(x, v, c[:, i])
    return out

def mix(a, b, t):
    t = np.asarray(t, np.float32)
    return a * (1 - t[..., None]) + b * t[..., None] if t.ndim == 2 else a * (1 - t) + b * t

def line_alpha(field, levels_every, width_px, smooth_px, min_spacing_px=(1.8, 5.0)):
    """Anti-aliased iso-lines of `field` every `levels_every` units, faded where they would merge."""
    Fb = gblur(field, smooth_px)
    g = np.sqrt((cv2.Sobel(Fb, cv2.CV_32F, 1, 0, ksize=3) / 8.0) ** 2 + (cv2.Sobel(Fb, cv2.CV_32F, 0, 1, ksize=3) / 8.0) ** 2) + 1e-3
    f = Fb / levels_every
    d = np.abs(f - np.round(f)) * levels_every / g
    return np.clip(1.0 - d / width_px, 0, 1) * smoothstep(min_spacing_px[0], min_spacing_px[1], levels_every / g)

def to_u8(img):
    return np.clip(img, 0, 255).astype(np.uint8)

# ------------------------------------------------------------------------ context & margins
KOPPEN_RGB = {0: (34, 74, 30), 1: (44, 84, 34), 2: (118, 124, 62), 3: (206, 178, 132), 4: (182, 164, 130),
              5: (166, 148, 96), 6: (148, 138, 100), 7: (66, 100, 48), 8: (72, 106, 54), 9: (84, 104, 70),
              10: (128, 124, 82), 11: (108, 114, 72), 12: (82, 104, 50), 13: (92, 108, 60), 14: (82, 106, 58),
              15: (52, 80, 48), 16: (46, 68, 50), 17: (68, 74, 60), 18: (66, 88, 54), 19: (74, 82, 62),
              20: (122, 116, 98), 21: (232, 236, 242)}

def prepare_ctx(P, meta, dem):
    """Per-render constants (small global grids). Loaded once, shared by all strips."""
    ctx = dict(km=float(meta["km"]), ceiling=float(meta["ceiling_m"]), W=int(meta["width"]), H=int(meta["height"]))
    try:
        kop = np.load(P["koppen"]); T2d = np.load(P["T2d"]).astype(np.float32); Pr = np.load(P["precip"]).astype(np.float32)
        dem_c = cv2.resize(np.maximum(dem, 0).astype(np.float32), (kop.shape[1], kop.shape[0]), interpolation=cv2.INTER_AREA)
        ctx["T0"] = T2d + 0.0065 * dem_c                     # reduced to sea level; re-lapsed to render elevation
        ctx["Pann"] = Pr
        rgb = np.zeros(kop.shape + (3,), np.float32); w = (kop >= 0).astype(np.float32)
        for k, c in KOPPEN_RGB.items():
            rgb[kop == k] = c
        for s in (1, 2, 4, 8):
            b = np.stack([gblur(rgb[..., i] * w, s) for i in range(3)], -1); bw = gblur(w, s)
            rgb = np.where(w[..., None] > 0, rgb, np.where(bw[..., None] > 1e-3, b / np.maximum(bw, 1e-3)[..., None], rgb))
            w = np.where(w > 0, w, (bw > 1e-3).astype(np.float32))
        ctx["landcover"] = np.stack([gblur(rgb[..., i], 0.7) for i in range(3)], -1)
    except FileNotFoundError:
        ctx["landcover"] = None
    return ctx

def z_factor(style, km):
    return {"A": float(np.clip(3.4 * km ** 0.4, 2.5, 9)), "B": float(np.clip(4.5 * km ** 0.4, 3, 14)),
            "C": float(np.clip(3.2 * km ** 0.35, 2.5, 8))}[style]

def style_margin(style, km, ceiling):
    ao_r = {"A": 80.0, "B": 60.0, "C": 70.0}[style]
    m = 3.0 * ao_r / km + 16
    if style == "B":
        m = max(m, shadow_len_px(km, z_factor("B", km), 22, ceiling) + 16)
    if style == "A":
        m = max(m, 3.0 * 3.0 + 16)
    return int(m)

# ------------------------------------------------------------------------ A natural colour
def style_natural(T, sw, ctx):
    km = ctx["km"]; E = T["E"]; xs = sw.xscale
    SOLID, LAKE = T["SOLID"], T["LAKE"]; OCEAN = ~SOLID
    X = sphere_xyz(sw)
    if ctx.get("landcover") is not None:
        wx = fbm(X, 700.0, 5, 901) * 0.9; wy = fbm(X, 700.0, 5, 902) * 0.9
        lc = ctx["landcover"]
        base = np.stack([sample(lc[..., i], sw, cv2.INTER_LINEAR, offset=(wx, wy)) for i in range(3)], -1)
        Tloc = sample(ctx["T0"], sw, cv2.INTER_LINEAR) - 0.0065 * np.maximum(E, 0)
        Pann = sample(ctx["Pann"], sw, cv2.INTER_LINEAR)
    else:
        base = np.full(E.shape + (3,), (80, 104, 60), np.float32); Tloc = 12.0 - 0.0065 * np.maximum(E, 0); Pann = np.full(E.shape, 900.0, np.float32)
    mott = fbm(X, 40.0, 6, 903, gain=0.6, min_km=km * 0.8)
    base = base * (1.0 + 0.10 * mott)[..., None]
    lum = base.mean(-1, keepdims=True); base = (lum + (base - lum) * 1.25) * 1.18 + 6
    base = mix(base, base * np.array([0.86, 1.0, 0.84], np.float32), smoothstep(400, 2200, Pann) * 0.5)
    Ns = normals(E, km, xs, 1.0)
    slope = np.degrees(np.arccos(np.clip(Ns[2], 0, 1)))
    alpine = smoothstep(3.0, -6.0, Tloc + 2.0 * mott)
    rock = np.clip(smoothstep(-4.0, -12.0, Tloc) * 0.7 + smoothstep(25, 45, slope) * 0.5, 0, 1)
    col = mix(base, np.array([128, 124, 96], np.float32), alpine * 0.6)
    col = mix(col, np.array([122, 112, 102], np.float32) * (1 + 0.12 * mott)[..., None], rock * 0.85)
    aoS = ambient_occlusion(E, km, (4, 15), z=2.0)
    snow = smoothstep(-13.0, -21.0, Tloc + 3.0 * gblur(mott, 2.0) - 9.0 * aoS) * (1 - smoothstep(32, 55, slope) * 0.75)
    col = mix(col, np.array([238, 241, 246], np.float32), np.clip(snow, 0, 1))
    col = np.where(T["RIFT"][..., None], mix(col, np.array([176, 160, 132], np.float32), np.full(E.shape, 0.55, np.float32)), col)
    riv = T["RIV"].astype(np.float32) / 255.0
    col = mix(col, col * 0.88, np.clip(gblur(riv, 3.0) * 1.2, 0, 0.4))
    z = z_factor("A", km); N = normals(E, km, xs, z)
    hs = multidir(N, alt=40); ao = ambient_occlusion(E, km, (5, 20, 80), z=z * 0.6)
    flat = light(315, 40)[2]
    land = col * (0.70 + 1.05 * (hs - flat * 0.93) + 0.30 * ao)[..., None]
    land = mix(land, np.array([60, 88, 104], np.float32), np.clip(riv - 0.25, 0, 1) * 0.85)
    dl = cv2.distanceTransform(LAKE.astype(np.uint8), cv2.DIST_L2, 5) * km
    lakec = mix(np.broadcast_to(np.array([48, 92, 104], np.float32), E.shape + (3,)), np.array([22, 48, 70], np.float32), smoothstep(0, 25, dl))
    depth = np.clip(-E, 0, 12000)
    warm = smoothstep(38, 18, np.abs(sw.lat))[:, None] * np.ones((1, E.shape[1]), np.float32)
    sh = mix(np.broadcast_to(np.array([36, 84, 110], np.float32), E.shape + (3,)), np.array([70, 178, 176], np.float32), warm)
    deep = ramp(depth, [(0, (34, 96, 124)), (60, (28, 84, 118)), (200, (24, 76, 114)), (1000, (18, 62, 104)),
                        (3000, (13, 42, 84)), (5500, (10, 30, 66)), (12000, (6, 18, 46))])
    t01 = smoothstep(4.0, 70.0, depth) * warm + smoothstep(0.0, 25.0, depth) * (1 - warm)
    ocean = mix(sh, deep, t01)
    No = normals(E, km, xs, z * 0.35)
    ocean = ocean * (0.86 + 0.28 * (lambert(No, light(315, 45)) - flat))[..., None]
    img = np.where(SOLID[..., None], land, ocean)
    img = np.where(LAKE[..., None], lakec * (0.95 + 0.1 * (hs - flat))[..., None], img)
    coast = gblur((SOLID & ~LAKE).astype(np.float32), 1.2) * OCEAN
    img = mix(img, np.array([150, 190, 185], np.float32), np.clip(coast * 0.25, 0, 1) * warm + np.clip(coast * 0.12, 0, 1) * (1 - warm))
    return img * 1.04 + 4

# ------------------------------------------------------------------------ B hypsometric relief model
HYPSO_LAND = [(-400, (70, 120, 60)), (0, (34, 118, 62)), (80, (58, 146, 70)), (250, (122, 180, 84)), (550, (196, 206, 108)),
              (950, (232, 202, 102)), (1600, (222, 150, 64)), (2500, (190, 104, 46)), (3600, (148, 78, 44)),
              (4800, (126, 98, 84)), (6000, (196, 190, 186)), (7200, (246, 246, 248)), (8500, (255, 255, 255))]
HYPSO_SEA = [(0, (138, 222, 232)), (60, (92, 196, 226)), (200, (52, 160, 214)), (800, (36, 118, 198)), (2000, (28, 84, 176)),
             (3500, (24, 58, 150)), (5000, (20, 38, 118)), (7000, (14, 22, 84)), (12000, (8, 8, 44))]

def style_hypso(T, sw, ctx):
    km = ctx["km"]; E = T["E"]; xs = sw.xscale; SOLID, LAKE = T["SOLID"], T["LAKE"]
    X = sphere_xyz(sw)
    z = z_factor("B", km); N = normals(E, km, xs, z); L = light(315, 35)
    hs = lambert(N, L); md = multidir(N, alt=35); ao = ambient_occlusion(E, km, (4, 15, 60), z=z * 0.5)
    shadow = cast_shadow(np.maximum(E, 0), km, 315, 22, z, ctx["ceiling"]) * SOLID
    Hh = L + np.array([0, 0, 1], np.float32); Hh /= np.linalg.norm(Hh)
    spec = np.clip(N[0] * Hh[0] + N[1] * Hh[1] + N[2] * Hh[2], 0, 1) ** 40
    grain = fbm(X, 12.0, 4, 777, min_km=km * 0.7)
    land = ramp(E, HYPSO_LAND) * (1 + 0.05 * grain)[..., None]
    land = land * (0.50 + 0.85 * (0.65 * hs + 0.35 * md - L[2] * 0.95) + 0.25 * ao)[..., None] * (1 - 0.45 * shadow)[..., None] + (255 * 0.22 * spec)[..., None]
    riv = T["RIV"].astype(np.float32) / 255.0
    land = mix(land, land * 0.55, np.clip(gblur(riv, 1.6) * 1.2, 0, 0.45))
    land = mix(land, np.array([40, 128, 226], np.float32), np.clip(riv * 1.1, 0, 1))
    depth = np.clip(-E, 0, 12000)
    No = normals(E, km, xs, z * 0.55); Lo = light(315, 40)
    sea = ramp(depth, HYPSO_SEA) * (0.62 + 0.8 * (0.6 * lambert(No, Lo) + 0.4 * multidir(No, alt=40) - Lo[2] * 0.95)
                                    + 0.3 * ambient_occlusion(E, km, (8, 30, 120), z=z * 0.3))[..., None]
    lake = ramp(np.full(E.shape, 120.0, np.float32), HYPSO_SEA) * (0.95 + 0.1 * grain)[..., None]
    img = np.where(SOLID[..., None], land, sea); img = np.where(LAKE[..., None], lake, img)
    edge = cv2.morphologyEx(SOLID.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(np.float32)
    img = mix(img, img * 0.6, gblur(edge, 0.7) * 0.5)
    lum = img.mean(-1, keepdims=True)
    return lum + (img - lum) * 1.12

# ------------------------------------------------------------------------ C survey atlas (HOUSE STYLE)
ATLAS_LAND = [(-400, (190, 196, 160)), (0, (170, 192, 146)), (150, (184, 200, 152)), (400, (204, 208, 160)), (800, (222, 214, 170)),
              (1400, (228, 210, 172)), (2200, (220, 200, 172)), (3200, (206, 194, 180)), (4500, (214, 212, 210)),
              (6000, (238, 238, 238)), (8500, (252, 252, 250))]
ATLAS_SEA_BANDS = [(0, (214, 234, 240)), (200, (190, 220, 234)), (1000, (166, 204, 226)), (2000, (144, 188, 218)),
                   (3000, (124, 172, 210)), (4000, (106, 156, 200)), (5000, (90, 140, 190)), (6000, (74, 122, 178)), (8000, (58, 104, 164))]

def style_atlas(T, sw, ctx):
    km = ctx["km"]; E = T["E"]; xs = sw.xscale; SOLID, LAKE = T["SOLID"], T["LAKE"]; OCEAN = ~SOLID
    z = z_factor("C", km); N = normals(E, km, xs, z)
    hs = multidir(N, alt=38, weights=((315, .7), (0, .15), (270, .15))); flat = light(315, 38)[2]
    ao = ambient_occlusion(E, km, (5, 20, 70), z=z * 0.5)
    d = (hs - flat * 0.92) * (0.45 + 0.75 * smoothstep(0, 3500, E)) + 0.14 * ao
    base = ramp(E, ATLAS_LAND)
    land = base * (1 + 0.55 * np.clip(d, 0, None))[..., None]
    land = mix(land, np.array([255, 246, 220], np.float32), np.clip(d * 0.6, 0, 0.35))
    land = mix(land, base * np.array([96, 104, 138], np.float32) / 160.0, np.clip(-d * 1.6, 0, 0.85))
    land = mix(land, np.array([200, 212, 214], np.float32), smoothstep(1500, 0, E) * 0.10)
    Ep = np.maximum(E, 0)
    above = smoothstep(200.0, 300.0, E)                     # no "0 m contour" on land at/below sea level (Riftlands at -250 m)
    ca = line_alpha(Ep, 500.0, 0.6, 1.8) * above; ci = line_alpha(Ep, 2500.0, 0.9, 1.8) * above
    land = mix(land, np.array([150, 112, 76], np.float32), np.clip(ca * 0.45 + ci * 0.35, 0, 0.7) * SOLID)
    riv = T["RIV"].astype(np.float32) / 255.0
    land = mix(land, np.array([70, 128, 176], np.float32), np.clip(riv * 0.95, 0, 1))
    # pass marks: thin dark ring around each preserved col (toggle ctx["mark_passes"])
    if ctx.get("mark_passes", True) and T.get("PASSCORE") is not None and T["PASSCORE"].any():
        pc = T["PASSCORE"].astype(np.uint8)
        ring = cv2.morphologyEx(pc, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(np.float32)
        land = mix(land, np.array([92, 60, 40], np.float32), gblur(ring, 0.6) * 0.55)
    depth = np.clip(-E, 0, 12000)
    vals = np.array([b[0] for b in ATLAS_SEA_BANDS], np.float32); cols = np.array([b[1] for b in ATLAS_SEA_BANDS], np.float32)
    sea = cols[np.clip(np.searchsorted(vals, depth, side="right") - 1, 0, len(vals) - 1)]
    No = normals(E, km, xs, z * 0.4); Lo = light(315, 45)
    sea = sea * (0.93 + 0.22 * (lambert(No, Lo) - Lo[2]))[..., None]
    Db = gblur(depth, 1.2)
    gxy = np.sqrt(cv2.Sobel(Db, cv2.CV_32F, 1, 0) ** 2 + cv2.Sobel(Db, cv2.CV_32F, 0, 1) ** 2) / 8.0 + 1e-3
    iso = np.zeros(E.shape, np.float32)
    for v in vals[1:]:
        iso = np.maximum(iso, np.clip(1 - np.abs(Db - v) / gxy / 0.6, 0, 1))
    sea = mix(sea, np.array([70, 110, 150], np.float32), iso * 0.35 * OCEAN)
    dcoast = cv2.distanceTransform(OCEAN.astype(np.uint8), cv2.DIST_L2, 5)
    sc = max(1.0, ctx["W"] / 3200.0)
    rings = np.zeros(E.shape, np.float32)
    for r_px, a in ((3, .35), (7, .22), (12, .14)):
        rings = np.maximum(rings, np.clip(1 - np.abs(dcoast - r_px * sc) / 0.8, 0, 1) * a)
    sea = mix(sea, np.array([92, 132, 168], np.float32), rings * OCEAN)
    img = np.where(SOLID[..., None], land, sea)
    img = np.where(LAKE[..., None], np.array([176, 208, 226], np.float32), img)
    edge = cv2.morphologyEx((SOLID & ~LAKE).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((2, 2), np.uint8)).astype(np.float32)
    lk_e = cv2.morphologyEx(LAKE.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((2, 2), np.uint8)).astype(np.float32)
    img = mix(img, np.array([58, 84, 108], np.float32), gblur(np.maximum(edge, lk_e), 0.6) * 0.85)
    # graticule every 5 degrees (exact pixel rows/cols in the FULL window, so strips agree)
    gl = np.zeros(E.shape, np.float32)
    latf = sw.lat_full; dlat = abs(float(latf[0] - latf[1])) if latf.size > 1 else 1.0
    for v in np.arange(-85, 90, 5.0):
        r = int(np.argmin(np.abs(latf - v)))
        if abs(latf[r] - v) < dlat and sw.r0 <= r < sw.r1:
            gl[r - sw.r0, :] = 1
    lon = sw.lon; dlon = float(lon[1] - lon[0])
    for v in np.arange(0, 720, 5.0):
        c = int(np.argmin(np.abs(lon - v)))
        if abs(lon[c] - v) < dlon:
            gl[:, c] = 1
    img = mix(img, np.array([96, 90, 80], np.float32), gblur(gl, 0.5) * 0.35)
    # paper grain: sphere-anchored so it does not change between strips/crops
    X = sphere_xyz(sw)
    g = fbm(X, max(km * 1.5, 0.5), 2, 555)
    return img * (1 + 0.02 * g)[..., None]

STYLES = {"A": ("Natural-Colour Satellite Relief", style_natural),
          "B": ("Hypsometric Relief Model", style_hypso),
          "C": ("Survey Atlas (Swiss Relief)", style_atlas)}
HOUSE_STYLE = "C"
