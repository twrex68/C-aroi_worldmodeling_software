"""Cëaroi render engine — STYLE stage. Three candidate high-realism styles on a shared terrain cache.

  A  natural   "Natural-Colour Satellite Relief"  land cover from L7 Köppen + L6 precip + lapse-rate
               treeline/snowline, soft multi-directional relief + ambient occlusion, natural sea colour.
  B  hypso     "Hypsometric Relief Model"         elevation-tinted DEM print (USA / Alabama references):
               non-linear tints, strong exaggeration, cast shadows, gloss, carved bright rivers,
               saturated bathymetry with full seafloor relief.
  C  atlas     "Survey Atlas (Swiss relief)"      Imhof-style muted hypsometry with warm light / cool
               shadow, aerial perspective, contours + stepped isobath tints, graticule, paper grain.
"""
import numpy as np, cv2
from engine import gblur, smoothstep, sphere_xyz, fbm, log

# ------------------------------------------------------------------------ shading primitives
def normals(E, km, xscale, z):
    Ez = np.asarray(E, np.float32) * z
    gx = cv2.Sobel(Ez, cv2.CV_32F, 1, 0, ksize=3) / (8.0 * km * 1000.0) / xscale[:, None]
    gy = cv2.Sobel(Ez, cv2.CV_32F, 0, 1, ksize=3) / (8.0 * km * 1000.0)
    n = np.sqrt(gx * gx + gy * gy + 1.0)
    return -gx / n, -gy / n, 1.0 / n          # image frame: +x east, +y south

def light(az_deg, alt_deg):
    a, h = np.radians(az_deg), np.radians(alt_deg)
    return np.array([np.sin(a) * np.cos(h), -np.cos(a) * np.cos(h), np.sin(h)], np.float32)

def lambert(N, L):
    return np.clip(N[0] * L[0] + N[1] * L[1] + N[2] * L[2], 0, 1)

def multidir(N, alt=40.0, weights=((315, .55), (270, .15), (0, .15), (225, .15))):
    return sum(w * lambert(N, light(az, alt)) for az, w in weights)

def ambient_occlusion(E, km, radii_km=(6, 25, 90), z=1.0):
    ao = np.zeros(E.shape, np.float32)
    for r in radii_km:
        s = max(0.8, r / km)
        lr = (np.asarray(E, np.float32) - gblur(E, s)) * z / (r * 1000.0)
        ao += np.tanh(lr * 6.0)
    return ao / len(radii_km)                   # + ridge/crest, - valley/hollow

def cast_shadow(E, km, az, alt, z, soft=1.2):
    """Binary-marched cast shadow at half resolution (sun from az, elevation alt)."""
    h, w = E.shape
    e = cv2.resize(np.asarray(E, np.float32), (w // 2, h // 2), interpolation=cv2.INTER_AREA) * z
    pxm = km * 2 * 1000.0
    tanh_ = np.tan(np.radians(alt))
    L = light(az, alt)
    dx, dy = L[0] / np.hypot(L[0], L[1]), L[1] / np.hypot(L[0], L[1])
    kmax = int(min(400, np.ceil((np.nanmax(e) - max(np.nanmin(e), 0)) / (tanh_ * pxm)) + 1))
    horizon = np.full(e.shape, -1e9, np.float32)
    for k in range(1, kmax + 1):
        M = np.float32([[1, 0, -dx * k], [0, 1, -dy * k]])      # sample toward the sun
        sh = cv2.warpAffine(e, M, (e.shape[1], e.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        horizon = np.maximum(horizon, sh - k * pxm * tanh_)
    depth = np.clip((horizon - e) / 300.0, 0, 1)
    depth = gblur(depth, soft)
    return cv2.resize(depth, (w, h), interpolation=cv2.INTER_LINEAR)

def ramp(x, stops):
    """Piecewise-linear colour ramp. stops = [(value, (r,g,b)), ...] ascending."""
    v = np.array([s[0] for s in stops], np.float32); c = np.array([s[1] for s in stops], np.float32)
    out = np.empty(x.shape + (3,), np.float32)
    for i in range(3):
        out[..., i] = np.interp(x, v, c[:, i])
    return out

def contour_alpha(E, interval, km, width_px=0.7, smooth_px=1.5):
    Eb = gblur(E, smooth_px)
    gx = cv2.Sobel(Eb, cv2.CV_32F, 1, 0, ksize=3) / 8.0; gy = cv2.Sobel(Eb, cv2.CV_32F, 0, 1, ksize=3) / 8.0
    g = np.sqrt(gx * gx + gy * gy) + 1e-3                      # m per px
    f = Eb / interval; d = np.abs(f - np.round(f)) * interval / g      # px to nearest contour
    a = np.clip(1.0 - d / width_px, 0, 1)
    dens = interval / g                                         # px between successive contours
    return a * smoothstep(1.8, 5.0, dens)                       # fade where contours would merge

def to_u8(img):
    return np.clip(img, 0, 255).astype(np.uint8)

def srgb_mix(a, b, t):
    t = t[..., None] if np.ndim(t) == 2 else t
    return a * (1 - t) + b * t

# ------------------------------------------------------------------------ style A: natural colour
KOPPEN_RGB = {  # land-cover appearance from orbit, not Köppen map colours
    0: (34, 74, 30), 1: (44, 84, 34), 2: (118, 124, 62), 3: (206, 178, 132), 4: (182, 164, 130),
    5: (166, 148, 96), 6: (148, 138, 100), 7: (66, 100, 48), 8: (72, 106, 54), 9: (84, 104, 70),
    10: (128, 124, 82), 11: (108, 114, 72), 12: (82, 104, 50), 13: (92, 108, 60), 14: (82, 106, 58),
    15: (52, 80, 48), 16: (46, 68, 50), 17: (68, 74, 60), 18: (66, 88, 54), 19: (74, 82, 62),
    20: (122, 116, 98), 21: (232, 236, 242)}

def landcover_field(T, sample_fn):
    kop = T["kop"]
    rgb = np.zeros(kop.shape + (3,), np.float32); w = (kop >= 0).astype(np.float32)
    for k, c in KOPPEN_RGB.items():
        rgb[kop == k] = c
    for s in (1, 2, 4, 8):                                      # fill ocean cells with nearby land colour
        b = np.stack([gblur(rgb[..., i] * w, s) for i in range(3)], -1); bw = gblur(w, s)
        rgb = np.where(w[..., None] > 0, rgb, np.where(bw[..., None] > 1e-3, b / np.maximum(bw, 1e-3)[..., None], rgb))
        w = np.where(w > 0, w, (bw > 1e-3).astype(np.float32))
    rgb = np.stack([gblur(rgb[..., i], 0.7) for i in range(3)], -1)
    return np.stack([sample_fn(rgb[..., i]) for i in range(3)], -1)

def style_natural(T, win):
    E = T["E"].astype(np.float32); km = float(T["km"]); xs = T["xscale"]
    SOLID, LAKE, OCEAN = T["SOLID"], T["LAKE"], T["OCEAN"]
    Tloc = T["Tloc"].astype(np.float32); Pann = T["Pann"].astype(np.float32)
    X = sphere_xyz(win)
    # organic land-cover boundaries: warp the climate sampling with noise (~1 climate cell)
    from engine import sample
    wx = fbm(X, 700.0, 5, 901) * 0.9; wy = fbm(X, 700.0, 5, 902) * 0.9
    def samp_warp(grid):
        mx, my = win.src_maps(grid.shape, 4)
        g = np.concatenate([grid[:, -4:], grid, grid[:, :4]], 1); g = np.concatenate([np.repeat(g[:1], 4, 0), g, np.repeat(g[-1:], 4, 0)], 0)
        return cv2.remap(g.astype(np.float32), mx + wx, my + wy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    base = landcover_field(T, samp_warp)
    mott = fbm(X, 40.0, 6, 903, gain=0.6, min_km=km * 0.8)
    base *= (1.0 + 0.10 * mott)[..., None]
    lum = base.mean(-1, keepdims=True); base = lum + (base - lum) * 1.25; base = base * 1.18 + 6
    wet = smoothstep(400, 2200, Pann)
    base = srgb_mix(base, base * np.array([0.86, 1.0, 0.84], np.float32), wet * 0.5)
    # slope and altitude: forest thins to alpine meadow, scree, rock, snow
    Ns = normals(E, km, xs, 1.0)
    slope = np.degrees(np.arccos(np.clip(Ns[2], 0, 1)))
    alpine = smoothstep(3.0, -6.0, Tloc + 2.0 * mott)                     # annual-mean treeline proxy
    rock = np.clip(smoothstep(-4.0, -12.0, Tloc) * 0.7 + smoothstep(25, 45, slope) * 0.5, 0, 1)
    meadow = np.array([128, 124, 96], np.float32); rockc = np.array([122, 112, 102], np.float32)
    col = srgb_mix(base, meadow, alpine * 0.6)
    col = srgb_mix(col, rockc * (1 + 0.12 * mott)[..., None], rock * 0.85)
    aoS = ambient_occlusion(E, km, (4, 15), z=2.0)
    snow = smoothstep(-13.0, -21.0, Tloc + 3.0 * gblur(mott, 2.0) - 9.0 * aoS) * (1 - smoothstep(32, 55, slope) * 0.75)
    col = srgb_mix(col, np.array([238, 241, 246], np.float32), np.clip(snow, 0, 1))
    RIFT = T["RIFT"]
    col = np.where(RIFT[..., None], srgb_mix(col, np.array([176, 160, 132], np.float32), np.full(E.shape, 0.55, np.float32)), col)
    # rivers + riparian
    riv = T["riv"].astype(np.float32)
    rip = gblur(riv, 3.0)
    col = srgb_mix(col, col * 0.88, np.clip(rip * 1.2, 0, 0.4))
    # relief shading
    z = float(np.clip(3.4 * km ** 0.4, 2.5, 9))
    N = normals(E, km, xs, z)
    hs = multidir(N, alt=40)
    ao = ambient_occlusion(E, km, (5, 20, 80), z=z * 0.6)
    flat = lambert((0, 0, 1), light(315, 42))
    flat = lambert((0, 0, 1), light(315, 40))
    shade = 0.70 + 1.05 * (hs - flat * 0.93) + 0.30 * ao
    land = col * shade[..., None]
    land = srgb_mix(land, np.array([60, 88, 104], np.float32), np.clip(riv - 0.25, 0, 1) * 0.85)
    # lakes
    dl = cv2.distanceTransform((LAKE).astype(np.uint8), cv2.DIST_L2, 5) * km
    lakec = srgb_mix(np.array([48, 92, 104], np.float32)[None, None].repeat(E.shape[0], 0).repeat(E.shape[1], 1),
                     np.array([22, 48, 70], np.float32), smoothstep(0, 25, dl))
    # ocean: depth + latitude (warm shallow turquoise vs cold grey-green)
    depth = np.clip(-E, 0, 12000)
    lat = np.abs(win.lat)[:, None] * np.ones((1, E.shape[1]), np.float32)
    warm = smoothstep(38, 18, lat)
    shallow_w = np.array([70, 178, 176], np.float32); shallow_c = np.array([36, 84, 110], np.float32)
    sh = srgb_mix(shallow_c[None, None] * np.ones(E.shape + (1,), np.float32), shallow_w, warm)
    deep = ramp(depth, [(0, (34, 96, 124)), (60, (28, 84, 118)), (200, (24, 76, 114)), (1000, (18, 62, 104)),
                        (3000, (13, 42, 84)), (5500, (10, 30, 66)), (12000, (6, 18, 46))])
    t01 = (smoothstep(4.0, 70.0, depth) * warm + smoothstep(0.0, 25.0, depth) * (1 - warm))[..., None]
    ocean = sh * (1 - t01) + deep * t01
    No = normals(E, km, xs, z * 0.35)
    ocean *= (0.86 + 0.28 * (lambert(No, light(315, 45)) - flat))[..., None]
    img = np.where(SOLID[..., None], land, ocean)
    img = np.where(LAKE[..., None], lakec * (0.95 + 0.1 * (hs - flat))[..., None], img)
    # coastal surf/shoal glow
    coast = gblur((SOLID & ~LAKE).astype(np.float32), 1.2)
    img = srgb_mix(img, np.array([150, 190, 185], np.float32), np.clip(coast * (1 - SOLID) * 0.25, 0, 1) * warm + np.clip(coast * (1 - SOLID) * 0.12, 0, 1) * (1 - warm))
    # gentle atmosphere + tone
    img = img * 1.04 + 4
    return img

# ------------------------------------------------------------------------ style B: hypsometric relief model
HYPSO_LAND = [(-400, (70, 120, 60)), (0, (34, 118, 62)), (80, (58, 146, 70)), (250, (122, 180, 84)), (550, (196, 206, 108)),
              (950, (232, 202, 102)), (1600, (222, 150, 64)), (2500, (190, 104, 46)), (3600, (148, 78, 44)),
              (4800, (126, 98, 84)), (6000, (196, 190, 186)), (7200, (246, 246, 248)), (8500, (255, 255, 255))]
HYPSO_SEA = [(0, (138, 222, 232)), (60, (92, 196, 226)), (200, (52, 160, 214)), (800, (36, 118, 198)), (2000, (28, 84, 176)),
             (3500, (24, 58, 150)), (5000, (20, 38, 118)), (7000, (14, 22, 84)), (12000, (8, 8, 44))]

def style_hypso(T, win):
    E = T["E"].astype(np.float32); km = float(T["km"]); xs = T["xscale"]
    SOLID, LAKE, OCEAN = T["SOLID"], T["LAKE"], T["OCEAN"]
    X = sphere_xyz(win)
    z = float(np.clip(4.5 * km ** 0.4, 3, 14))
    N = normals(E, km, xs, z)
    L = light(315, 35)
    hs = lambert(N, L); flat = L[2]
    md = multidir(N, alt=35)
    ao = ambient_occlusion(E, km, (4, 15, 60), z=z * 0.5)
    shadow = cast_shadow(np.maximum(E, 0), km, 315, 22, z, soft=1.0) * SOLID
    # specular (Blinn-Phong, view straight down)
    Hh = L + np.array([0, 0, 1], np.float32); Hh /= np.linalg.norm(Hh)
    spec = np.clip(N[0] * Hh[0] + N[1] * Hh[1] + N[2] * Hh[2], 0, 1) ** 40
    land = ramp(E, HYPSO_LAND)
    grain = fbm(X, 12.0, 4, 777, min_km=km * 0.7)
    land *= (1 + 0.05 * grain)[..., None]
    shade = 0.50 + 0.85 * (0.65 * hs + 0.35 * md - flat * 0.95) + 0.25 * ao
    land = land * shade[..., None] * (1 - 0.45 * shadow)[..., None] + (255 * 0.22 * spec)[..., None]
    riv = T["riv"].astype(np.float32)
    rivc = np.array([40, 128, 226], np.float32)
    land = srgb_mix(land, land * 0.55, np.clip(gblur(riv, 1.6) * 1.2, 0, 0.45))   # carved bank shadow
    land = srgb_mix(land, rivc, np.clip(riv * 1.1, 0, 1))
    depth = np.clip(-E, 0, 12000)
    sea = ramp(depth, HYPSO_SEA)
    No = normals(E, km, xs, z * 0.55)
    hso = lambert(No, light(315, 40)); mdo = multidir(No, alt=40)
    aoo = ambient_occlusion(E, km, (8, 30, 120), z=z * 0.3)
    sea = sea * (0.62 + 0.8 * (0.6 * hso + 0.4 * mdo - light(315, 40)[2] * 0.95) + 0.3 * aoo)[..., None]
    lake = ramp(np.full(E.shape, 120.0, np.float32), HYPSO_SEA) * (0.95 + 0.1 * grain)[..., None]
    img = np.where(SOLID[..., None], land, sea)
    img = np.where(LAKE[..., None], lake, img)
    edge = cv2.morphologyEx(SOLID.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(np.float32)
    img = srgb_mix(img, img * 0.6, gblur(edge, 0.7) * 0.5)
    sat = img.mean(-1, keepdims=True); img = sat + (img - sat) * 1.12
    return img

# ------------------------------------------------------------------------ style C: survey atlas
ATLAS_LAND = [(-400, (190, 196, 160)), (0, (170, 192, 146)), (150, (184, 200, 152)), (400, (204, 208, 160)), (800, (222, 214, 170)),
              (1400, (228, 210, 172)), (2200, (220, 200, 172)), (3200, (206, 194, 180)), (4500, (214, 212, 210)),
              (6000, (238, 238, 238)), (8500, (252, 252, 250))]
ATLAS_SEA_BANDS = [(0, (214, 234, 240)), (200, (190, 220, 234)), (1000, (166, 204, 226)), (2000, (144, 188, 218)),
                   (3000, (124, 172, 210)), (4000, (106, 156, 200)), (5000, (90, 140, 190)), (6000, (74, 122, 178)), (8000, (58, 104, 164))]

def style_atlas(T, win):
    E = T["E"].astype(np.float32); km = float(T["km"]); xs = T["xscale"]
    SOLID, LAKE, OCEAN = T["SOLID"], T["LAKE"], T["OCEAN"]
    X = sphere_xyz(win)
    z = float(np.clip(3.2 * km ** 0.35, 2.5, 8))
    N = normals(E, km, xs, z)
    hs = multidir(N, alt=38, weights=((315, .7), (0, .15), (270, .15))); flat = light(315, 38)[2]
    ao = ambient_occlusion(E, km, (5, 20, 70), z=z * 0.5)
    # Imhof: contrast grows with elevation; shadows cool, lights warm; aerial perspective at low ground
    k = 0.45 + 0.75 * smoothstep(0, 3500, E)
    d = (hs - flat * 0.92) * k + 0.14 * ao
    base = ramp(E, ATLAS_LAND)
    warm = np.array([255, 246, 220], np.float32); cool = np.array([96, 104, 138], np.float32)
    land = base * (1 + 0.55 * np.clip(d, 0, None))[..., None]
    land = srgb_mix(land, warm, np.clip(d * 0.6, 0, 0.35))
    land = srgb_mix(land, base * cool / 160.0, np.clip(-d * 1.6, 0, 0.85))
    haze = smoothstep(1500, 0, E) * 0.10
    land = srgb_mix(land, np.array([200, 212, 214], np.float32), haze)
    ca = contour_alpha(np.maximum(E, 0), 500.0, km, 0.6, 1.8)
    ci = contour_alpha(np.maximum(E, 0), 2500.0, km, 0.9, 1.8)
    land = srgb_mix(land, np.array([150, 112, 76], np.float32), np.clip(ca * 0.45 + ci * 0.35, 0, 0.7) * SOLID)
    riv = T["riv"].astype(np.float32)
    land = srgb_mix(land, np.array([70, 128, 176], np.float32), np.clip(riv * 0.95, 0, 1))
    depth = np.clip(-E, 0, 12000)
    vals = np.array([b[0] for b in ATLAS_SEA_BANDS], np.float32); cols = np.array([b[1] for b in ATLAS_SEA_BANDS], np.float32)
    bi = np.clip(np.searchsorted(vals, depth, side="right") - 1, 0, len(vals) - 1)
    sea = cols[bi]
    No = normals(E, km, xs, z * 0.4)
    sea = sea * (0.93 + 0.22 * (lambert(No, light(315, 45)) - light(315, 45)[2]))[..., None]
    iso = np.zeros(E.shape, np.float32)
    for v in vals[1:]:
        Db = gblur(depth, 1.2); gxy = np.sqrt(cv2.Sobel(Db, cv2.CV_32F, 1, 0) ** 2 + cv2.Sobel(Db, cv2.CV_32F, 0, 1) ** 2) / 8.0 + 1e-3
        iso = np.maximum(iso, np.clip(1 - np.abs(Db - v) / gxy / 0.6, 0, 1))
    sea = srgb_mix(sea, np.array([70, 110, 150], np.float32), iso * 0.35 * OCEAN)
    # water-lining (vignette rings) off the coast, classic atlas
    dcoast = cv2.distanceTransform(OCEAN.astype(np.uint8), cv2.DIST_L2, 5)
    rings = np.zeros(E.shape, np.float32)
    for r_px, a in ((3, .35), (7, .22), (12, .14)):
        rings = np.maximum(rings, np.clip(1 - np.abs(dcoast - r_px * max(1, E.shape[1] / 3200)) / 0.8, 0, 1) * a)
    sea = srgb_mix(sea, np.array([92, 132, 168], np.float32), rings * OCEAN)
    lake = np.array([176, 208, 226], np.float32) * np.ones(E.shape + (1,), np.float32)
    img = np.where(SOLID[..., None], land, sea)
    img = np.where(LAKE[..., None], lake, img)
    edge = cv2.morphologyEx((SOLID & ~LAKE).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((2, 2), np.uint8)).astype(np.float32)
    lk_e = cv2.morphologyEx(LAKE.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((2, 2), np.uint8)).astype(np.float32)
    img = srgb_mix(img, np.array([58, 84, 108], np.float32), gblur(np.maximum(edge, lk_e), 0.6) * 0.85)
    # graticule every 5°
    lat = win.lat; lon = win.lon
    gl = np.zeros(E.shape, np.float32)
    for v in np.arange(-85, 90, 5.0):
        r = np.argmin(np.abs(lat - v))
        if abs(lat[r] - v) < (lat[0] - lat[1]): gl[r, :] = 1
    for v in np.arange(0, 365, 5.0):
        c = np.argmin(np.abs(lon - v))
        if abs(lon[c] - v) < (lon[1] - lon[0]): gl[:, c] = 1
    img = srgb_mix(img, np.array([96, 90, 80], np.float32), gblur(gl, 0.5) * 0.35)
    # paper grain
    g = fbm(X, 3.0, 3, 555, min_km=0) if km < 2 else np.random.default_rng(5).normal(0, 1, E.shape).astype(np.float32)
    img = img * (1 + 0.018 * gblur(g, 0.6))[..., None]
    return img

STYLES = {"A": ("Natural-Colour Satellite Relief", style_natural),
          "B": ("Hypsometric Relief Model", style_hypso),
          "C": ("Survey Atlas (Swiss Relief)", style_atlas)}
