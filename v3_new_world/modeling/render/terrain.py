"""Cëaroi render engine v2 — TERRAIN stage (strip-tiled, memory-bounded, cached).

Stages
  G1 coast     strips: drawn world map (B-R>15 water) + fractal threshold -> LAND; half-res coast noise
  G2 water     lakes vs specks (connected components), SOLID/OCEAN, half-res distance fields
  S1 land      strips: DEM macro + peak envelope, mean-preserving ridged multifractal, rolling/fine fBm,
               slope-aligned gullies, Riftlands (model value)
  P  passes    per-pass bbox: cone notch at the L3 col height; carve-protection mask
  H  drainage  half res: L8 contract if present, else precip-weighted fill/D8/accumulation; incision;
               anti-aliased rivers at full res; lake surfaces
Every stage is a resumable unit (strips are units): with a time budget the build checkpoints and a later
call continues (needed where a shell call is time-limited). Arrays are written to memory-mapped .npy.
360° windows wrap: water bodies, drainage, distances, filters and gully lattices join across 0/360.
  S2 ocean     strips: shelf from true coast distance, DEM bathymetry beyond, abyssal hills, slope canyons
Cache: <cache>/terrain_<region>_<W>_<key>/  (*.npy, meta.json)  — memory-mapped by the style stage.
"""
import os, json, time
import numpy as np, cv2
from PIL import Image
from core import (CONFIG as C, ENGINE_VERSION, R_KM, LAT_SPAN, log, paths, cache_key, Window, strips, sample,
                  up_rows, down2_rows, gblur, smoothstep, grad, dist_px, fbm, sphere_xyz, gully_octave,
                  random_sphere_points, save_cache, load_cache, wrap_pad)
import hydrology as hy

REGIONS = {
    "lp_heart": (24.0, 94.0, 6.0, 62.0),
    "lp_zoom":  (54.0, 76.0, 24.0, 42.0),
    "lp":       (8.0, 118.0, -14.0, 82.0),
    "world":    (0.0, 360.0, -84.375, 84.375),
}
INPUT_KEYS = ["dem", "land", "lake", "feat", "passes", "polmask", "koppen", "T2d", "precip", "worldmap", "l8"]

def region_bounds(region):
    if region in REGIONS:
        return REGIONS[region]
    b = [float(v) for v in region.split(",")]
    if len(b) != 4 or not (b[0] < b[1] and b[2] < b[3]):
        raise SystemExit("region must be a preset or 'lon0,lon1,lat0,lat1'")
    return tuple(b)

def ridged_stats(cell_km):
    """Fixed normalisation of the ridged field from 200k random sphere points (window-independent:
    v1 normalised by per-window percentiles, so two crops of the same range got different heights)."""
    X = random_sphere_points(200_000, C["seed"] + 999)
    warp = np.stack([fbm(X, C["warp_km"], 3, C["seed"] + 11 + i) for i in range(3)], -1) * C["warp_amp_km"]
    r = fbm(X, C["ridged_base_km"], C["ridged_octaves"], C["seed"] + 21, gain=C["ridged_gain"], ridged=True,
            warp=warp, min_km=2.0)
    return float(np.percentile(r, 2)), float(np.percentile(r, 99.5))

def _ridged_norm(X, warp, km, lo, hi, min_km):
    r = fbm(X, C["ridged_base_km"], C["ridged_octaves"], C["seed"] + 21, gain=C["ridged_gain"], ridged=True,
            warp=warp, min_km=min_km)
    rn = np.clip((r - lo) / (hi - lo + 1e-6), 0, 1.15)
    return rn

class Budget(Exception):
    """Raised when --time-budget is exhausted; the build is checkpointed and resumes on the next call."""

class Ckpt:
    """Resumable work directory: unit completion list + memory-mapped arrays written in place."""
    def __init__(self, d, budget_s):
        self.d = d; os.makedirs(d, exist_ok=True)
        self.t0 = time.time(); self.budget = budget_s; self.units_this_call = 0
        self.sp = os.path.join(d, "state.json")
        self.state = json.load(open(self.sp)) if os.path.exists(self.sp) else {"done": []}
    @property
    def deadline(self):
        return None if not self.budget else self.t0 + self.budget
    def done(self, u):
        return u in self.state["done"]
    def mark(self, u):
        self.state["done"].append(u); self.units_this_call += 1
        tmp = self.sp + ".tmp"; json.dump(self.state, open(tmp, "w")); os.replace(tmp, self.sp)
        if self.budget and time.time() - self.t0 > self.budget:
            raise Budget(f"time budget reached after unit {u}")
    def path(self, name):
        return os.path.join(self.d, name + ".npy")
    def has(self, name):
        return os.path.exists(self.path(name))
    def save(self, name, arr):
        tmp = os.path.join(self.d, name + ".tmp.npy"); np.save(tmp, arr); os.replace(tmp, self.path(name))
    def load(self, name, mmap=None):
        return np.load(self.path(name), mmap_mode=mmap)
    def mm(self, name, shape, dtype):
        p = self.path(name)
        if os.path.exists(p):
            return np.load(p, mmap_mode="r+")
        return np.lib.format.open_memmap(p, mode="w+", dtype=dtype, shape=shape)
    def setj(self, k, v):
        self.state[k] = v; tmp = self.sp + ".tmp"; json.dump(self.state, open(tmp, "w")); os.replace(tmp, self.sp)

def build_terrain(root, region, width, cache=True, cache_dir=None, export_drainage=False, l8_path=None, time_budget=None):
    """Returns (arrays, meta); arrays are memory-mapped when cached. Raises Budget if time_budget expires
    (all progress is kept; call again to continue)."""
    P = paths(root, cache=cache_dir)
    if l8_path:
        P["l8"] = l8_path
    bounds = region_bounds(region)
    lat_ts = 0.0 if region == "world" else 0.5 * (bounds[2] + bounds[3])
    win = Window(*bounds, width, lat_ts=lat_ts)
    H, W, km = win.H, win.W, win.km
    wrap = win.wraps
    key = cache_key(bounds, width, lat_ts, P, INPUT_KEYS)
    rname = region if region in REGIONS else "custom_" + "_".join(f"{v:g}" for v in bounds)
    cdir = os.path.join(P["cache"], f"terrain_{rname}_{W}_{key}")
    if cache and os.path.exists(os.path.join(cdir, "meta.json")):
        log("terrain cache hit", cdir)
        arrs, meta = load_cache(cdir)
        if export_drainage:
            _export_drainage(P, cdir, rname, W, bounds, meta)
        return arrs, meta
    work = os.path.join(P["cache"], f"terrain_{rname}_{W}_{key}.partial")
    ck = Ckpt(work, time_budget)
    t_start = time.time()
    log(f"terrain build {rname} {W}x{H} {km:.3f} km/px key {key} wrap={wrap} (resuming {len(ck.state['done'])} units)")

    dem = np.load(P["dem"]).astype(np.float32)
    dl = np.load(P["land"]); lk = np.load(P["lake"]); ft = np.load(P["feat"])
    pol = np.load(P["polmask"]) if os.path.exists(P["polmask"]) else None
    if pol is not None:
        dl = dl | pol
    ceiling = float(dem.max())                                    # from the data, not a constant
    cell_km = R_KM * np.radians(LAT_SPAN / dem.shape[0])
    cpx = cell_km / km
    seed = C["seed"]
    ds = C["hydro_ds"]; Hh, Wh = (H + ds - 1) // ds, (W + ds - 1) // ds
    l8 = hy.load_l8(P)
    m = 64 if wrap else 0                                          # column wrap padding for 360° windows

    # ------------------------------------------------------------------ G1 coast (strip units)
    LANDm = ck.mm("LAND", (H, W), np.uint8); cn_h = ck.mm("cn_h", (Hh, Wh), np.float32); cn2_h = ck.mm("cn2_h", (Hh, Wh), np.float32)
    if not all(ck.done(f"G1:{r0}") for _, _, r0, _ in strips(H, margin=0)):
        wm = Image.open(P["worldmap"]).convert("RGB")
        rch, _, bch = wm.split(); del wm
        water = np.asarray(bch, np.float32) - np.asarray(rch, np.float32); del rch, bch
        water = gblur(water, C["coast_smooth_px"])
        polf = gblur(pol.astype(np.float32), 0.6) if pol is not None else None
        for a, b, r0, r1 in strips(H, margin=0):
            if ck.done(f"G1:{r0}"):
                continue
            sw = win.rows(a, b); X = sphere_xyz(sw)
            cn = fbm(X, 90.0, 7, seed + 1, gain=0.6, min_km=km * 0.7)
            land = (sample(water, sw, cv2.INTER_LINEAR, pad=2) + C["coast_noise_amp"] * cn) <= 15.0
            if polf is not None:
                land |= sample(polf, sw, cv2.INTER_LINEAR) > 0.5
            LANDm[r0:r1] = land
            cn2 = fbm(X, 35.0, 3, seed + 81)
            hr0, hr1 = r0 // ds, min(Hh, (r1 + ds - 1) // ds)
            cn_h[hr0:hr1] = cv2.resize(cn, (Wh, hr1 - hr0), interpolation=cv2.INTER_AREA)
            cn2_h[hr0:hr1] = cv2.resize(cn2, (Wh, hr1 - hr0), interpolation=cv2.INTER_AREA)
            LANDm.flush(); cn_h.flush(); cn2_h.flush()
            ck.mark(f"G1:{r0}")
        del water
        log("G1 coast")

    # ------------------------------------------------------------------ G2 lakes / specks / distances / passes
    if not ck.done("G2"):
        LAND = np.asarray(LANDm).astype(bool)
        LAND = cv2.morphologyEx(LAND.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)).astype(bool)
        lk_model = cv2.dilate(lk.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
        if l8 is not None and "lake_mask" in l8:
            lk_model = np.maximum(lk_model, np.asarray(l8["lake_mask"], np.float32))
        lakedem = sample_bool(lk_model, win, 0.2)
        ncc, lab, stats, _ = cv2.connectedComponentsWithStats((~LAND).astype(np.uint8), connectivity=4)
        root_of = np.arange(ncc)
        if wrap:                                                   # join water bodies across the 0/360 seam
            pairs = np.unique(np.stack([lab[:, 0], lab[:, -1]], 1), axis=0)
            for p_, q_ in pairs:
                if p_ and q_:
                    rp, rq = _find(root_of, p_), _find(root_of, q_)
                    if rp != rq: root_of[max(rp, rq)] = min(rp, rq)
            root_of = np.array([_find(root_of, i) for i in range(ncc)])
        area = np.bincount(root_of, weights=stats[:, cv2.CC_STAT_AREA].astype(np.float64), minlength=ncc)
        hit = np.bincount(root_of[lab[lakedem]], minlength=ncc).astype(np.float64)
        touches = np.zeros(ncc, bool)
        edges = (lab[0], lab[-1]) if wrap else (lab[0], lab[-1], lab[:, 0], lab[:, -1])
        for edge in edges:
            touches[root_of[np.unique(edge)]] = True
        islake = hit > 0.35 * np.maximum(area, 1)
        speck = (area < (C["speck_km"] / km) ** 2) & ~islake & ~touches
        islake[0] = False; speck[0] = False
        LAKE = islake[root_of][lab]; LAND |= speck[root_of][lab]
        del lab, lakedem
        SOLID = LAND | LAKE; del LAND
        solid_h = cv2.resize(SOLID.astype(np.uint8), (Wh, Hh), interpolation=cv2.INTER_NEAREST).astype(bool)
        ocean_any_h = cv2.resize((~SOLID).astype(np.uint8) * 255, (Wh, Hh), interpolation=cv2.INTER_AREA) > 0
        mh = min(Wh, 512) if wrap else 0
        d2sea_h = dist_px(wrap_pad(ocean_any_h, mh))[:, mh:mh + Wh] * (km * ds)
        d2land_h = dist_px(wrap_pad(solid_h, mh))[:, mh:mh + Wh] * (km * ds)
        passes = find_passes(P, dem, win, SOLID)
        ck.save("SOLID", SOLID); ck.save("LAKE", LAKE); ck.save("d2sea_h", d2sea_h); ck.save("d2land_h", d2land_h)
        ck.setj("passes", passes)
        log(f"G2 water: land {SOLID.mean()*100:.1f}% lakes {LAKE.mean()*100:.2f}%, passes {len(passes)}")
        del SOLID, LAKE, solid_h, ocean_any_h
        ck.mark("G2")
    SOLID = ck.load("SOLID", "r"); LAKE = ck.load("LAKE", "r")
    d2sea_h = ck.load("d2sea_h"); d2land_h = ck.load("d2land_h")
    passes = ck.state["passes"]
    pk = [(p["px"][0], p["px"][1]) for p in passes if "skipped" not in p]

    # ------------------------------------------------------------------ macro fields (cheap; recomputed per call)
    def gapfill(v, valid, sigmas=(1, 2, 4, 8)):
        f = np.where(valid, v, 0).astype(np.float32); w = valid.astype(np.float32)
        for s in sigmas:
            bb = gblur(f, s); bw = gblur(w, s)
            f = np.where(w > 0, f, np.where(bw > 1e-3, bb / np.maximum(bw, 1e-3), f))
            w = np.where(w > 0, w, (bw > 1e-3).astype(np.float32))
        return f
    fillL = np.where(dl, dem, np.maximum(gapfill(dem, dl), 5.0))
    raw_c = fillL
    macro_c = gblur(fillL, C["macro_sigma_cells"])
    env_c = gblur(cv2.dilate(fillL, np.ones((3, 3), np.uint8)), C["env_sigma_cells"])
    featR_c = gblur((ft == 3).astype(np.float32), 0.9); featF_c = gblur((ft == 2).astype(np.float32), 1.8)
    rift_c = gblur((ft == 5).astype(np.float32), 1.2)
    fo = np.where(~dl, dem, np.minimum(gapfill(dem, ~dl, (1, 2, 4)), -40.0))
    ocean_c = gblur(fo, C["ocean_sigma_cells"]); ocean_raw_c = fo

    # ------------------------------------------------------------------ S1 land detail (strip units)
    E1 = ck.mm("E_s1", (H, W), np.float32); RANG = ck.mm("RANG", (H, W), np.float16); RIFT = ck.mm("RIFT", (H, W), np.uint8)
    if not all(ck.done(f"S1:{r0}") for _, _, r0, _ in strips(H)):
        lo, hi = ridged_stats(cell_km)
        Wc = max(64, int(np.ceil(W / max(1.0, cpx / 3.0)))); winc = Window(*bounds, Wc, lat_ts=lat_ts)
        Xc = sphere_xyz(winc)
        warpc = np.stack([fbm(Xc, C["warp_km"], 3, seed + 11 + i) for i in range(3)], -1) * C["warp_amp_km"]
        rnc = _ridged_norm(Xc, warpc, winc.km, lo, hi, min_km=max(2.0, winc.km * 1.2))
        sig_c = 1.2 * cell_km / winc.km
        rp_mean_c = gblur(rnc ** C["ridged_exp"], sig_c); rn_mean_c = gblur(rnc, sig_c)
        del Xc, warpc, rnc
        for a, b, r0, r1 in strips(H, margin=64):
            if ck.done(f"S1:{r0}"):
                continue
            sw = win.rows(a, b); swp = sw.pad_cols(m) if m else sw; k0, k1 = r0 - a, r1 - a
            upr = lambda g: wrap_pad(up_rows(g, H, W, a, b), m)
            X = sphere_xyz(swp)
            Emac = sample(macro_c, swp); Eenv = np.maximum(sample(env_c, swp), Emac)
            if pk:
                pw = pass_weight([(x + m, y) for x, y in pk], a, b, W + 2 * m, C["pass_sharpen_cells"] * cpx)
                if pw is not None:
                    Eraw = sample(raw_c, swp)
                    Emac = Emac * (1 - pw) + Eraw * pw                 # keep L3's gap + flank shape near passes
                    Eenv = np.maximum(Eenv, Eraw * pw + Eenv * (1 - pw))
            featR = sample(featR_c, swp, cv2.INTER_LINEAR); featF = sample(featF_c, swp, cv2.INTER_LINEAR)
            d2sea = upr(d2sea_h)
            cn = fbm(X, 90.0, 7, seed + 1, gain=0.6, min_km=km * 0.7)
            warp = np.stack([fbm(X, C["warp_km"], 3, seed + 11 + i) for i in range(3)], -1) * C["warp_amp_km"]
            rang = np.clip(np.maximum(featR, smoothstep(600, 2500, Eenv)), 0, 1)
            amp_rel = np.clip(Eenv - Emac, 0, None) * (C["foothill_floor"] + (1 - C["foothill_floor"]) * rang)
            hill = np.clip(featF + smoothstep(250, 900, Emac) * 0.6, 0, 1)
            base = np.maximum(Emac, 3.0 + 70.0 * (1 - np.exp(-d2sea / 90.0))).astype(np.float32)
            rn = _ridged_norm(X, warp, km, lo, hi, min_km=km * 1.2)
            rp = rn ** C["ridged_exp"]
            mtn = amp_rel * C["mtn_amp"] * (rp - upr(rp_mean_c)) + amp_rel * C["mtn_bias"] + \
                  (Emac * C["mtn_texture"] + 120.0) * (rn - upr(rn_mean_c))
            e = np.maximum(base + mtn * np.clip(rang + hill * 0.55, 0.0, 1.0), base * 0.55 + 20.0)
            roll = fbm(X, C["roll_base_km"], 8, seed + 31, gain=0.55, warp=warp * 0.5, min_km=km * 1.2)
            fine = fbm(X, C["fine_base_km"], 5, seed + 41, gain=0.55, min_km=km * 0.8)
            e = (e + (25.0 + 0.22 * Emac) * roll * 2.0 + (8.0 + 0.03 * Emac) * fine).astype(np.float32)
            del warp, roll, fine, rn, rp
            gx, gy = grad(gblur(e, 1.0), swp)
            xx = np.arange(-m, W + m, dtype=np.float32); yy = np.arange(a, b, dtype=np.float32)
            ga = np.zeros_like(e); cg = C["gully_base_km"]; amp = 1.0
            for o in range(C["gully_octaves"]):
                cp = cg / km
                if cp < 2.2:
                    break
                ncell = None
                if wrap:
                    ncell = max(1, int(round(W / cp))); cp = W / ncell
                slope = np.sqrt(gx * gx + gy * gy)
                h_, hdx, hdy = gully_octave(xx, yy, gx, gy, cp, seed + 500 + o, wrap_cells=ncell)
                stg = np.clip(slope * 9.0, 0, 1) * amp
                ga += h_ * stg * (cg * 1000.0 * C["gully_amp"])
                gx = gx + hdx * stg * 0.35; gy = gy + hdy * stg * 0.35
                cg /= 2.0; amp *= 0.55
            e += ga * np.clip(0.25 + rang + hill * 0.6, 0, 1.3)
            e = np.minimum(np.minimum(e, np.maximum(Eenv * 1.02, 900.0)), ceiling)
            rift = (sample(rift_c, swp, cv2.INTER_CUBIC) + 0.12 * cn) > 0.5
            e = np.where(rift, Emac + 12.0 * cn, e)
            cs_ = slice(m, m + W)
            E1[r0:r1] = e[k0:k1, cs_]; RANG[r0:r1] = rang[k0:k1, cs_]; RIFT[r0:r1] = rift[k0:k1, cs_]
            E1.flush(); RANG.flush(); RIFT.flush()
            ck.mark(f"S1:{r0}")
        log("S1 land detail")

    # ------------------------------------------------------------------ P passes (idempotent clamps on E_s1)
    PASSCORE = ck.mm("PASSCORE", (H, W), np.uint8)
    if not ck.done("P"):
        rep = apply_pass_notches(E1, passes, km, PASSCORE)
        E1.flush(); PASSCORE.flush(); ck.setj("passes", rep)
        ck.mark("P")
    passes = ck.state["passes"]
    kmh = km * ds
    thr_km2 = max(C["river_thr_km2"], C["river_thr_px2"] * km * km)

    # ------------------------------------------------------------------ H1 half-res surface + fill / L8 rivers
    if not ck.done("H1"):
        solid_h = cv2.resize(np.asarray(SOLID, np.uint8), (Wh, Hh), interpolation=cv2.INTER_NEAREST).astype(bool)
        lake_h = cv2.resize(np.asarray(LAKE, np.uint8), (Wh, Hh), interpolation=cv2.INTER_NEAREST).astype(bool)
        if l8 is not None and ("rivers_lonlat" in l8 or ("flowdir_d8" in l8 and ("discharge_m3s" in l8 or "acc_km2" in l8))):
            seg, strength = hy.river_segments_l8(l8, win, ds, thr_km2)
            A = cv2.dilate(hy.strength_raster_half((Hh, Wh), seg, strength), np.ones((3, 3), np.uint8))
            ck.save("seg", seg); ck.save("strength", strength); ck.save("A_h", A); ck.setj("hydro_mode", "l8")
        else:
            Eh = ck.load("Eh") if ck.has("Eh") else None
            if Eh is None:
                Eh = np.zeros((Hh, Wh), np.float32)
                for a, b, r0, r1 in strips(H, margin=0):
                    blk = np.asarray(E1[r0:r1])
                    if blk.shape[0] % ds:
                        blk = np.concatenate([blk, blk[-1:]], 0)
                    Eh[r0 // ds:r0 // ds + blk.shape[0] // ds] = cv2.resize(blk, (Wh, blk.shape[0] // ds), interpolation=cv2.INTER_AREA)
                Eh = np.where(~solid_h, -10.0, Eh).astype(np.float32)
                ck.save("Eh", Eh)
            outlet = ~solid_h | lake_h
            bd = np.zeros_like(outlet); bd[0, :] = bd[-1, :] = True
            if not wrap:
                bd[:, 0] = bd[:, -1] = True
            outlet |= bd & solid_h
            if l8 is not None and "endorheic_mask" in l8:
                outlet |= sample_bool(np.asarray(l8["endorheic_mask"], np.float32), Window(*bounds, Wh, lat_ts=lat_ts, height=Hh), 0.5) & solid_h
            eps = (0.004 + 0.03 * np.clip(0.5 + np.asarray(cn_h) + 1.2 * np.asarray(cn2_h), 0, 1.5)).astype(np.float32)
            try:
                F, _ = hy.fill_depressions(Eh, outlet, eps, wrap=wrap, deadline=ck.deadline, ckpt=ck.path("fill_ckpt"))
            except hy.FillBudget as ex:
                raise Budget(str(ex))
            rec = hy.d8_receivers(F, outlet, wrap=wrap); del F
            ck.save("rec_h", rec); ck.save("outlet_h", outlet)
            ck.setj("hydro_mode", "provisional")
        ck.mark("H1")

    hydro_mode = ck.state.get("hydro_mode", "provisional")
    if not ck.done("H2"):
        solid_h = cv2.resize(np.asarray(SOLID, np.uint8), (Wh, Hh), interpolation=cv2.INTER_NEAREST).astype(bool)
        lake_h = cv2.resize(np.asarray(LAKE, np.uint8), (Wh, Hh), interpolation=cv2.INTER_NEAREST).astype(bool)
        if hydro_mode != "l8":
            rec = ck.load("rec_h")
            winh = Window(*bounds, Wh, lat_ts=lat_ts, height=Hh)
            if l8 is not None and "runoff_mm" in l8:
                wgt = np.maximum(sample(np.asarray(l8["runoff_mm"], np.float32), winh, cv2.INTER_LINEAR), 1.0) / 1000.0
                hydro_mode = "provisional+l8runoff"; ck.setj("hydro_mode", hydro_mode)
            elif C["runoff_from_precip"]:
                wgt = np.maximum(sample(np.load(P["precip"]).astype(np.float32), winh, cv2.INTER_LINEAR), C["runoff_min_mm"]) / 1000.0
            else:
                wgt = np.ones((Hh, Wh), np.float32)
            acc = (hy.flow_accumulation(rec, wgt) * kmh * kmh).astype(np.float32)   # runoff-weighted km2 (= km2 at 1000 mm/yr)
            log(f"H accumulation: max {acc.max():.0f} km2-eq")
            seg, strength = hy.river_segments_provisional(rec, acc, solid_h, np.asarray(cn_h), np.asarray(cn2_h), thr_km2)
            A = np.log10(np.maximum(acc, 1.0)).astype(np.float32)
            ck.save("acc_h", acc); ck.save("seg", seg); ck.save("strength", strength); ck.save("A_h", A)
            del rec, acc
        A = ck.load("A_h")
        rel_h = np.clip(relief_half(env_c, macro_c, win, Wh, Hh), 0, 4000)
        passcore_h = cv2.resize(np.asarray(PASSCORE), (Wh, Hh), interpolation=cv2.INTER_NEAREST).astype(bool)
        cs, cb = C["carve_small"], C["carve_big"]
        carve = gblur(np.clip(A - cs[0], 0, None) * (cs[1] + rel_h * cs[2]), 0.7) + \
                gblur(np.clip(A - cb[0], 0, None) * (cb[1] + rel_h * cb[2]), 2.2)
        carve = np.where(solid_h & ~lake_h & ~passcore_h, carve, 0).astype(np.float32)
        ck.save("carve_h", carve)
        ck.mark("H2")

    # ------------------------------------------------------------------ H3 incision -> E (strip units, idempotent: E = E_s1 − carve)
    E = ck.mm("E", (H, W), np.float32)
    carve = ck.load("carve_h")
    for a, b, r0, r1 in strips(H, margin=8):
        if ck.done(f"H3:{r0}"):
            continue
        cu = np.maximum(up_rows(carve, H, W, a, b, cv2.INTER_CUBIC)[r0 - a:r1 - a], 0.0)   # no cubic undershoot (would raise ground)
        mk = np.asarray(SOLID[r0:r1]) & ~np.asarray(RIFT[r0:r1], bool)
        e = np.asarray(E1[r0:r1]).copy()
        e = np.where(mk, e - cu, e)
        d2s = up_rows(d2sea_h, H, W, r0, r1)
        e = np.where(mk & ~np.asarray(LAKE[r0:r1]), np.maximum(e, 1.0 + np.minimum(d2s * 0.4, 5.0)), e)
        E[r0:r1] = e; E.flush()
        ck.mark(f"H3:{r0}")

    # ------------------------------------------------------------------ H4 rivers + lakes
    RIV = ck.mm("RIV", (H, W), np.uint8)
    if not ck.done("H4"):
        seg = ck.load("seg"); strength = ck.load("strength")
        riv = hy.draw_rivers((H, W), seg, strength, ds, thr_km2, km)
        for a, b, r0, r1 in strips(H, margin=4):
            lk_d = cv2.dilate(np.asarray(LAKE[a:b], np.uint8), np.ones((5, 5), np.uint8)).astype(bool)[r0 - a:r1 - a]
            blk = riv[r0:r1]; blk[~np.asarray(SOLID[r0:r1]) | lk_d] = 0
        RIV[:] = riv; RIV.flush(); del riv
        lvl_l8 = None
        if l8 is not None and "lake_level_m" in l8:
            lvl_l8 = np.nan_to_num(np.asarray(l8["lake_level_m"], np.float32), nan=-9999.0)
        LAKEa = np.asarray(LAKE)
        nl, ll, st_, _ = cv2.connectedComponentsWithStats(LAKEa.astype(np.uint8), connectivity=8)
        for i in range(1, nl):
            x, y, w_, h_ = st_[i, 0], st_[i, 1], st_[i, 2], st_[i, 3]
            y0, y1, x0, x1 = max(0, y - 4), min(H, y + h_ + 4), max(0, x - 4), min(W, x + w_ + 4)
            sub = ll[y0:y1, x0:x1] == i
            ring = cv2.dilate(sub.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & ~sub & ~LAKEa[y0:y1, x0:x1]
            Eb = np.asarray(E[y0:y1, x0:x1])
            lev = float(np.percentile(Eb[ring], 8)) if ring.any() else 50.0
            if lvl_l8 is not None:
                v = sample(lvl_l8, win.rows(y0, y1), cv2.INTER_NEAREST)[:, x0:x1][sub]; v = v[v > -9000]
                if v.size:
                    lev = float(np.median(v))
            dlk = cv2.distanceTransform(sub.astype(np.uint8), cv2.DIST_L2, 5) * km
            Eb = Eb.copy(); Eb[sub] = (lev - np.clip(dlk * 3.0, 2, 250))[sub]
            E[y0:y1, x0:x1] = Eb
        E.flush(); del ll
        ck.mark("H4")
        log(f"H drainage ({hydro_mode})")

    # ------------------------------------------------------------------ S2 ocean (strip units)
    for a, b, r0, r1 in strips(H, margin=64):
        if ck.done(f"S2:{r0}"):
            continue
        oc = ~np.asarray(SOLID[a:b])
        k0, k1 = r0 - a, r1 - a
        if oc[k0:k1].any():
            sw = win.rows(a, b); swp = sw.pad_cols(m) if m else sw
            X = sphere_xyz(swp)
            d2l = wrap_pad(up_rows(d2land_h, H, W, a, b), m)
            Eoc = sample(ocean_c, swp); Eraw = sample(ocean_raw_c, swp, cv2.INTER_LINEAR)
            dle = d2l / (0.45 + 1.1 * np.clip(fbm(X, 1400.0, 4, seed + 71) + 0.5, 0, 1))
            prof = -(8.0 + C["shelf_depth_m"] * (np.clip(dle, 0, C["shelf_km"]) / C["shelf_km"]) ** 1.25)
            wbl = smoothstep(C["shelf_blend_km"][0], C["shelf_blend_km"][1], dle)
            Eo = (1 - wbl) * np.minimum(prof, np.maximum(Eoc, prof * 3.0)) + wbl * Eoc
            cap = (dle < C["shelf_km"]) & (Eraw > C["shelf_cap_only_above_m"])       # keep arc trenches beside coasts
            Eo = np.minimum(np.where(cap, np.maximum(Eo, prof * 1.6), Eo), -3.0)
            depth = -Eo
            Eo = Eo + smoothstep(1500, 3500, depth) * (C["abyss_amp"][0] * fbm(X, 90.0, 6, seed + 61, gain=0.55, min_km=km * 1.2)
                                                       + C["abyss_amp"][1] * fbm(X, 18.0, 4, seed + 62, gain=0.6, min_km=km * 0.9))
            band = smoothstep(150, 700, depth) * (1 - smoothstep(2500, 4200, depth))
            gx, gy = grad(gblur(Eo, 1.5), swp)
            cp = max(3.0, C["canyon_km"] / km); ncell = None
            if wrap:
                ncell = max(1, int(round(W / cp))); cp = W / ncell
            hc, _, _ = gully_octave(np.arange(-m, W + m, dtype=np.float32), np.arange(a, b, dtype=np.float32), gx, gy, cp, seed + 700, wrap_cells=ncell)
            Eo = np.minimum(Eo + band * C["canyon_amp"] * hc, -2.0).astype(np.float32)[k0:k1, m:m + W]
            E[r0:r1] = np.where(oc[k0:k1], Eo, np.asarray(E[r0:r1])); E.flush()
        ck.mark(f"S2:{r0}")

    # ------------------------------------------------------------------ finalise
    Ea = np.asarray(E)
    passes = check_passes(Ea, passes, km, cell_km)
    SOLIDa = np.asarray(SOLID); LAKEa = np.asarray(LAKE)
    sl = SOLIDa & ~LAKEa; oc = ~SOLIDa
    stats = dict(land_max_m=round(float(Ea[sl].max()), 1) if sl.any() else None,
                 land_mean_m=round(float(Ea[sl].mean()), 1) if sl.any() else None,
                 ocean_min_m=round(float(Ea[oc].min()), 1) if oc.any() else None,
                 land_pct=round(float(SOLIDa.mean() * 100), 2), lake_pct=round(float(LAKEa.mean() * 100), 2))
    arrays = ["E", "SOLID", "LAKE", "RIFT", "RIV", "RANG", "PASSCORE"]
    npres = sum(p.get("preserved", False) for p in passes); nact = len([p for p in passes if "skipped" not in p])
    meta = dict(engine=ENGINE_VERSION, key=key, region=rname, bounds=list(bounds), width=W, height=H, km=km, lat_ts=lat_ts,
                wrap=wrap, ceiling_m=ceiling, hydro_mode=hydro_mode, river_thr_km2=thr_km2, passes=passes, stats=stats,
                arrays=arrays, config=C, build_seconds_last_call=round(time.time() - t_start, 1),
                _meta=(f"Cëaroi render terrain v{ENGINE_VERSION} | {rname} {W}x{H} {km:.3f} km/px | L3 honoured >= ~2 cells; "
                       f"sub-grid fBm/ridged/gully licence | coast: flat no-grid map, smooth {C['coast_smooth_px']} px | "
                       f"passes {npres}/{nact} preserved | drainage {hydro_mode.upper()}"))
    del Ea, SOLIDa, LAKEa, E, E1, RIV, RANG, RIFT, PASSCORE, SOLID, LAKE, LANDm, cn_h, cn2_h
    if not cache:
        arrs = {k: np.load(ck.path(k)) for k in arrays}
        return arrs, meta
    # promote: final cache holds the render arrays; everything else stays in <cdir>/_work (kept, not deleted)
    os.makedirs(cdir, exist_ok=True)
    for k in arrays:
        os.replace(ck.path(k), os.path.join(cdir, f"{k}.npy"))
    os.replace(work, os.path.join(cdir, "_work"))
    tmp = os.path.join(cdir, "meta.json.tmp"); json.dump(meta, open(tmp, "w"), indent=1); os.replace(tmp, os.path.join(cdir, "meta.json"))
    log("cached", cdir)
    arrs, meta = load_cache(cdir)
    if export_drainage:
        _export_drainage(P, cdir, rname, W, bounds, meta)
    return arrs, meta

def _find(parent, i):
    while parent[i] != i:
        parent[i] = parent[parent[i]]; i = parent[i]
    return i

def _export_drainage(P, cdir, rname, W, bounds, meta):
    src = os.path.join(cdir, "_work", "acc_h.npy")
    if not os.path.exists(src):
        log("export-drainage: no provisional accumulation in this cache (L8 mode or pruned work dir)"); return
    os.makedirs(P["exports"], exist_ok=True)
    out = os.path.join(P["exports"], f"provisional_drainage_{rname}_{W}.npz")
    np.savez_compressed(out, acc_km2eq=np.load(src), bounds=np.array(bounds), km_half=np.float32(meta["km"] * C["hydro_ds"]),
                        _meta=np.array(f"RENDER-PROVISIONAL drainage (runoff-weighted km2) — NOT L8, NOT CANON; terrain key {meta['key']}"))
    log("exported", out)

# ------------------------------------------------------------------ helpers
def sample_bool(grid, win, thr):
    out = np.zeros((win.H, win.W), bool)
    for a, b, r0, r1 in strips(win.H, margin=0):
        out[r0:r1] = sample(grid, win.rows(r0, r1), cv2.INTER_LINEAR) > thr
    return out

def relief_half(env_c, macro_c, win, Wh, Hh):
    """(peak envelope − macro) on the half-res drainage grid — feeds incision depth scaling only."""
    wh = Window(*win.bounds, Wh, lat_ts=win.lat_ts, height=Hh)
    return sample(env_c, wh) - sample(macro_c, wh)

def find_passes(P, dem, win, SOLID):
    """L2/L3 passes (global_passes_hires.npy components) that fall inside the window.
    Canon: drawn range gaps are passes = high cols above the flanking lowland; L3 set the col height
    (plain + 0.40·(flank crest − plain), l3_build_v3flat.py)."""
    if not os.path.exists(P["passes"]):
        return []
    pm = np.load(P["passes"]).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(pm, connectivity=8)
    h, w = pm.shape
    lon0, lon1, lat0, lat1 = win.bounds
    rep = []
    for i in range(1, n):
        cells = lab == i
        hcol = float(dem[cells].max())
        cx, cy = cen[i]
        lon = (cx + 0.5) / w * 360.0; lat = 84.375 - (cy + 0.5) / h * LAT_SPAN
        lon_w = lon + np.round((0.5 * (lon0 + lon1) - lon) / 360.0) * 360.0
        if not (lon0 <= lon_w <= lon1 and lat0 <= lat <= lat1):
            continue
        px = (lon_w - lon0) / (lon1 - lon0) * win.W; py = (lat1 - lat) / (lat1 - lat0) * win.H
        d = dict(id=i, lon=round(float(lon % 360), 3), lat=round(float(lat), 3), px=[round(float(px), 1), round(float(py), 1)],
                 col_m=round(hcol, 1), cells=int(cells.sum()))
        if not SOLID[min(win.H - 1, int(py)), min(win.W - 1, int(px))]:
            d["skipped"] = "centre is sea/lake on the drawn map"
        rep.append(d)
    return rep

def pass_weight(centres, a, b, W, radius_px):
    """Smooth 1 -> 0 weight around pass centres for rows [a,b); None if no pass reaches the strip."""
    near = [(x, y) for x, y in centres if a - radius_px <= y <= b + radius_px]
    if not near:
        return None
    wmap = np.zeros((b - a, W), np.float32)
    for x, y in near:
        x0, x1 = max(0, int(x - radius_px)), min(W, int(x + radius_px) + 1)
        y0, y1 = max(a, int(y - radius_px)), min(b, int(y + radius_px) + 1)
        if x0 >= x1 or y0 >= y1:
            continue
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        r = np.sqrt((xx + 0.5 - x) ** 2 + (yy + 0.5 - y) ** 2) / radius_px
        wmap[y0 - a:y1 - a, x0:x1] = np.maximum(wmap[y0 - a:y1 - a, x0:x1], 1 - smoothstep(0.35, 1.0, r))
    return wmap

def apply_pass_notches(E, rep, km, PASSCORE):
    """Cone ceiling E <= col + flank_slope·max(0, r − r_core) inside the influence radius, floor col − pass_floor
    in the core (the model's col height is honoured), and a core mask that valley incision may not cut."""
    rc = max(C["pass_core_km"] / km, 1.5); ri = max(C["pass_influence_km"] / km, rc + 2.0); slope = C["pass_flank_m_per_km"] * km
    H, W = E.shape
    for p in rep:
        if "skipped" in p:
            continue
        px, py = p["px"]; hcol = p["col_m"]
        R = min(int(np.ceil(ri)) + 2, 2048)                          # bounded work per pass at extreme zoom
        x0, x1 = max(0, int(px) - R), min(W, int(px) + R + 1); y0, y1 = max(0, int(py) - R), min(H, int(py) + R + 1)
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        r = np.sqrt((xx + 0.5 - px) ** 2 + (yy + 0.5 - py) ** 2)
        blk = E[y0:y1, x0:x1]
        core = r <= rc; infl = r <= ri
        p["core_max_before_m"] = round(float(blk[core].max()), 1) if core.any() else None
        blk[infl] = np.minimum(blk[infl], (hcol + slope * np.maximum(0.0, r - rc))[infl])
        blk[core] = np.maximum(blk[core], hcol - C["pass_floor_m"])
        PASSCORE[y0:y1, x0:x1] |= core
    return rep

def check_passes(E, rep, km, cell_km):
    """preserved = core never rises above col + 50 m after all later stages.
    flanked   = ground within pass_flank_check_cells DEM cells stands >= 200 m above the col, i.e. the
                col still reads as a gap between higher ground rather than a knob on a plain."""
    H, W = E.shape
    rc = max(C["pass_core_km"] / km, 1.5); rf = C["pass_flank_check_cells"] * cell_km / km
    for p in rep:
        if "skipped" in p:
            p["preserved"] = False; p["flanked"] = False; continue
        px, py = p["px"]; R = min(int(np.ceil(rf)) + 1, 4096)
        y0, y1, x0, x1 = max(0, int(py) - R), min(H, int(py) + R + 1), max(0, int(px) - R), min(W, int(px) + R + 1)
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        r = np.sqrt((xx + 0.5 - px) ** 2 + (yy + 0.5 - py) ** 2)
        blk = E[y0:y1, x0:x1]
        core = blk[r <= rc]; ring = blk[(r > rc) & (r <= rf)]
        p["core_max_after_m"] = round(float(core.max()), 1) if core.size else None
        p["flank_max_m"] = round(float(ring.max()), 1) if ring.size else None
        p["preserved"] = bool(core.size and core.max() <= p["col_m"] + 50.0)
        p["flanked"] = bool(ring.size and ring.max() >= p["col_m"] + 200.0)
    return rep
