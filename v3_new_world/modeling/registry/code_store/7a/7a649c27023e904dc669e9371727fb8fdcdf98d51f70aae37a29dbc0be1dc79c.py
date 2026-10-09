#!/usr/bin/env python3
"""
l3_carve_windows_v5.py -- v4 + the Riftlands FLOOR RELEASE corrected: the R35-1 canyon mask is the region INSIDE the
hard-wall contour, not the walls, so v1-v4 kept the canyon floor protected. v5 protects the wall ring (8 px inside the
canyon boundary), the R78-2 authored rim band (v16 != v15), steep rift cells (|grad z| > 0.08) and the craters; the
rest of the rift class is the floor and is carved.

l3_carve_windows_v4.py -- v3 + (1) NaN-safe runoff weights (undefined runoff no longer zeroes a basin's accumulation:
the Riftlands floor carried NaN on its aquifer-destination cells and never carved in v1-v3); (2) --plains-factor B, a
separate amplitude lever for the quiet classes (pre-relief and trunk depth x a x B; mountains x a), for ADQ-55.

l3_carve_windows_v3.py -- v2 + (1) SOFT mean conservation (only |block-mean dz| beyond 25 m is redistributed; the
hard rule erased the 120-km plains pre-relief); (2) the Riftlands FLOOR recipe by partition class + its v13 lattice
bumps smoothed on released cells; (3) PLAINS RE-DETAILED FROM THE v13 BASE (unprotected cls 12 outside the R78-2
band); (4) a fourth micro scale + full fabric inside mountain classes; (5) network overlay at 150 km2.

l3_carve_windows_v2.py -- v1 + (1) MEAN-CONSERVING carve: the 64-km block-mean change is redistributed back onto the
unprotected cells of each block (smoothed one block), then the authored ceilings clamp, so the climate grid sees the
approved cell means (R82-1); residual reported. (2) plains pre-relief 120-km base wavelength + families v2 amplitudes.
(3) the reference tile follows the 1:1 crop's dominant class. --no-conserve reproduces v1's free carve.

l3_carve_windows_v1.py -- the S11 CARVE PILOT on frozen windows (R82-1..4; ADQ-55): three amplitude candidates on the
same 2048 px windows of LP (v16_v12) and Ela Tarem (v14_v2), each fully gated, with plates beside the reference crops.

THE CARVE (per window, per candidate a in {C1 0.5, C2 1.0, C3 1.6}):
  0. inputs frozen: heights of record, partition, v13 aux protection (+ Riftlands floor RELEASED inside the R78-2 band,
     canyon walls and Sil craters kept, declared), districts (loader chain, purpose terrain), the p2d L8 native runoff and
     river classes, ranges/envelopes (the v14 clamp), the per-cell affine frame (DT-03 exact).
  1. PRE-RELIEF (R82-3): seeded mean-zero multi-octave fractal on quiet classes (plain, rift floor, 60% on hills),
     amplitude by district family x a, tapered to zero within 6 px of protected/water cells.
  2. MULTI-SCALE DISSECTION: three scales (acc0 4000 / 400 / 40 km2); at each, fill -> steepest receivers ->
     accumulation WEIGHTED BY THE L8 RUNOFF (drier land drains sparser), channel depth = family depth x a x share_s x
     (acc/acc0)^0.35 with feathered heads, VALLEY CROSS-SECTIONS from the distance to the nearest channel (V in mountains,
     flat-floored trough on plains, width ~ acc^0.25), bed-order guard (never below the receiver, never above the
     original), never on protected cells, never below +1 m outside the rift floor. Receivers are re-derived at every
     scale, so tributaries organise toward the new trunks.
  3. FANS at mountain-to-plain exits of trunk channels (declared lift <= 25 m x a at the apex), before the fine scale.
  4. FABRIC (S1) and RIDGE COHERENCE (S5) by family x a; VALLEY FLOORS (op_floor) on the fine network.
  5. LOOPING MEANDERS (R82-3) on low-gradient plain trunks: each reach's D8 path is re-drawn as a natural S-curved
     course (cearoi_channels_v1.meander_course, the R25-4 machinery) and carved as a small channel with oxbow
     crescents beside it (seeded, ~1 per 60 km).
  6. RIFTLANDS FLOOR (LP): the floor's own pre-relief + dissection toward the four Sil windows (the aquifer outlets), so
     the derivation-43 straight lines become branching, meandering floor channels; the R80 falls notches at sites
     1/2/4 are REPORTED (protected wall cells; exception-ledger candidates), not cut.
  7. LAKE BEDS as a SEPARATE FIELD (R82-4): max depth 0.8*sqrt(A_km2) m (Earth great-lake order, +/-3% seeded),
     shelving parabolic bowl; valley lakes shallow (<= 20 m); terminal lakes flat 2 m.
  8. GATES: protection bit-exact; envelope zero exceedance (v14 clamp); lifts only from floors (<= 8 m) and fans;
     no bed above its original; 64-km block-mean |dz| reported; F5 band relief per province; network stats;
     sinuosity of the meandered reaches; pits.
Outputs: rf1/carve_windows_20260924_v1/<window>/{C1,C2,C3}.npy (+ lake_bed.npy), report.json, plates.
"""
import argparse
import json
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_carve_families_v2 as FAM        # noqa: E402
import cearoi_channels_v1 as CH               # noqa: E402
import cearoi_districts_loader_v1 as DL       # noqa: E402
import cearoi_erosion_v4 as E4                # noqa: E402
import cearoi_f5_metrics_v1 as F5             # noqa: E402
import cearoi_metric_v1 as M                  # noqa: E402
import cearoi_native_geom_v1 as G             # noqa: E402
import cearoi_noise_v1 as NZ                  # noqa: E402  (NZ: the module; N below is the window size)
import cearoi_operators_v1 as OPS             # noqa: E402
import cearoi_render_v1 as RD                 # noqa: E402
import cearoi_seeds_v1 as SS                  # noqa: E402
import cearoi_sheet_geom_v2 as SG             # noqa: E402

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
PUB = PROJECT / "Review/overlays and ai output"
REFDIR = PROJECT / "Review/3rd party Reference images/topography and bathymetry"
PROJECT_SEED = 20260918
BLOCK = 96
N = 2048
CANDIDATES = {"C1": 0.5, "C2": 1.0, "C3": 1.6}
CONSERVE = True
CONSERVE_T_M = 25.0      # v3: climate-negligible block-mean tolerance (declared)
MICRO = ("micro", 12.0, 0.25, 0.15)   # v3: acc0 km2, depth share, width share -- mountain classes only
RIFT_FLOOR = dict(depth=40.0, prerelief=14.0, width=8.0, floor_frac=0.5, fabric=8.0, ridge=0.0)   # v3
PLAINS_FROM_V13 = True
PLAINS_FACTOR = 1.0     # v4: --plains-factor
SCALES = [("coarse", 4000.0, 0.55, 1.0), ("mid", 400.0, 0.30, 0.5), ("fine", 40.0, 0.15, 0.25)]   # acc0 km2, depth share, width share
CLS = dict(ocean=0, fjord=1, lake=2, channel=3, range=4, lone=5, hill=6, pass_authored=7, valley=8, pass_corridor=9,
           rift=10, margin=11, plain=12)
WINDOWS = {
    "lp_mountain": ("lp", 3300, 2600), "lp_plain": ("lp", 4800, 5200), "lp_rift_floor": ("lp", 2900, 5350),
    "et_mountain": ("ela_tarem", 5200, 3890), "et_plain": ("ela_tarem", 2600, 2000), "et_coast": ("ela_tarem", 1200, 1400),
}
REF_FILES = {
    "R04": "alps-mountain-range-3d-render-topographic-map-neutral-frank-ramspott-1471623316.jpg",
    "R41": "washington-topographic-map-1302098401.jpg", "R11": "comprehensive-alabama-rivers-shaded-relief-indepth-exploration-explore-370982632-2775876907.jpg",
    "R23": "kansas-topographic-map-476027560.jpg", "R32": "pennsylvania-topographic-map-1035363651.jpg",
    "R02": "4634cbb5eec42e88fe616a261ffa4d83-127144317.jpg", "R16": "georgia-topographic-map-5079627.jpg",
    "R20": "Himalayas.jpg", "R31": "oregon-topographic-map-2125286703.jpg",
}
F13 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
F18 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)


# ---------------------------------------------------------------------------
# inputs
# ---------------------------------------------------------------------------

def load_window(slug, cy, cx):
    z_full = np.load(SG.elev_path(slug), mmap_mode="r")
    Hf, Wf = z_full.shape
    cy = int(np.clip(cy, N // 2, Hf - N // 2)); cx = int(np.clip(cx, N // 2, Wf - N // 2))
    y0, x0 = cy - N // 2, cx - N // 2
    sl = (slice(y0, y0 + N), slice(x0, x0 + N))
    z0 = np.asarray(z_full[sl], np.float32)
    pz = np.load(SG.partition_path(slug), allow_pickle=False)
    cls, lake_id = pz["cls"][sl], pz["lake_id"][sl]
    hts13 = RF / ("heights_v13_20260920_v4" if slug == "polnaria" else "heights_v13_20260920_v3")
    aux = np.load(hts13 / f"{slug}_elev_v13_aux.npz", allow_pickle=False)
    protect0 = (aux["protect"][sl] > 0) | np.isin(cls, (0, 1, 2, 3)) | (lake_id > 0)
    chan_mask = aux["chan_mask"][sl]
    treat = aux["treat"][sl]
    released = np.zeros(z0.shape, bool)
    if slug == "lp":                                        # R82-4 / handoff §1.3: the Riftlands floor is carved
        cz = np.load(SG.canyon_path(), allow_pickle=False)
        cshape = tuple(int(v) for v in cz["shape"])                       # the canyon mask is bit-packed
        canyon = np.unpackbits(cz["canyon"])[: cshape[0] * cshape[1]].reshape(cshape).astype(bool)[sl]
        crat = json.loads(SG.elev_path("lp").with_suffix(".json").read_text(encoding="utf-8"))["craters"]
        crater = np.zeros(z0.shape, bool)
        for c in crat:
            a, b, c2, d = c["window"]
            crater[max(a - y0 - 6, 0):max(c2 - y0 + 7, 0), max(b - x0 - 6, 0):max(d - x0 + 7, 0)] = True
        # v5: walls = the ring just inside the canyon boundary + the R78-2 rim band + steep cells; the rest is floor
        wall_ring = canyon & ~ndimage.binary_erosion(canyon, iterations=8)
        z15w = np.asarray(np.load(RF / "heights_v15_20260921_v1/lp_elev_v15.npy", mmap_mode="r")[sl], np.float32)
        rim_band = z15w != z0
        gy_, gx_ = np.gradient(z0.astype(np.float64))
        steep = np.hypot(gy_, gx_) > (0.08 * 2000.0)
        released = (cls == CLS["rift"]) & protect0 & ~wall_ring & ~rim_band & ~steep & ~crater & ~chan_mask
    protect = protect0 & ~released
    # v3: plains re-detailed from the v13 base (unprotected plain cells outside the R78-2 band)
    z13 = np.asarray(np.load(hts13.parent / ("heights_v13_20260921_v5" if slug == "ela_tarem" else hts13.name) /
                             f"{slug}_elev_v13.npy", mmap_mode="r")[sl], np.float32)
    from_v13 = (cls == CLS["plain"]) & ~protect
    if slug == "lp":
        z15 = np.asarray(np.load(RF / "heights_v15_20260921_v1/lp_elev_v15.npy", mmap_mode="r")[sl], np.float32)
        from_v13 &= (z15 == z0)
    z_start = np.where(from_v13, z13, z0) if PLAINS_FROM_V13 else z0
    # districts (loader chain; LP resolves to v9)
    dl = DL.load_districts(slug, purpose="terrain")
    dist_px = np.kron(dl["district"], np.ones((BLOCK, BLOCK), np.uint8))
    dist_px = np.pad(dist_px, ((0, max(0, Hf - dist_px.shape[0])), (0, max(0, Wf - dist_px.shape[1]))), mode="edge")[sl]
    # L8 p2d native products
    l8 = np.load(RF / f"l8_routing_20260924_v16_p2d_{slug}/{slug}_l8.npz", mmap_mode="r")
    runoff = np.asarray(l8["runoff_mm_yr"][sl], np.float64)
    rclass = np.asarray(l8["river_class"][sl])
    valley_lake = np.asarray(l8["valley_lake"][sl]); terminal_lake = np.asarray(l8["terminal_lake"][sl])
    # geometry (DT-03 exact frame)
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    c0, cyl, cxl = nt.lat_affine()
    lat = c0 + np.add.outer(cyl * (np.arange(N) + y0), cxl * (np.arange(N) + x0))
    J = nt.jacobian(); WH, WW = nt.world_shape
    geom = E4.geom_from_affine(J, (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat)
    step = float(np.mean(nt.mean_step_km()))
    # envelopes (v14 clamp)
    rz = np.load(RF / f"ranges_20260918_v3/{slug}_ranges.npz", allow_pickle=False)
    owner = rz["owner"][sl]
    v13rep = json.loads((hts13 / f"{slug}_elev_v13.json").read_text(encoding="utf-8"))
    cap = np.full(z0.shape, np.inf, np.float32)
    for rid_s, e in v13rep.get("envelopes", {}).items():
        cap[owner == int(rid_s)] = np.float32(e)
    cap = np.minimum(cap, np.where(treat == 5, z0, np.float32(np.inf)))
    return dict(slug=slug, y0=y0, x0=x0, z0=z0, z_start=z_start, from_v13_px=int(from_v13.sum()), cls=cls, lake_id=lake_id,
                protect=protect, protect0=protect0, released=released, chan_mask=chan_mask, dist_px=dist_px, runoff=runoff, rclass=rclass,
                valley_lake=valley_lake, terminal_lake=terminal_lake, geom=geom, step=step, cap=cap, lat=lat)


# ---------------------------------------------------------------------------
# fields from the recipes
# ---------------------------------------------------------------------------

def recipe_fields(dist_px, cls, protect):
    H, W = cls.shape
    keys = ("depth", "prerelief", "fabric", "ridge", "width", "floor_frac")
    luts = {k: np.zeros(17, np.float64) for k in keys}
    mean_lut = np.zeros(17, bool)
    for code in range(17):
        r = FAM.recipe_for(code)
        for k in keys:
            luts[k][code] = float(r[k])
        mean_lut[code] = bool(r["meander"])
    fields = {k: ndimage.gaussian_filter(luts[k][dist_px], 24) for k in keys}
    meander = mean_lut[dist_px]
    # partition caps / shares (per pixel)
    capd = np.full((H, W), 1e9)
    for c, v in FAM.PARTITION_DEPTH_CAP.items():
        capd[cls == c] = v
    fields["depth"] = np.minimum(fields["depth"], capd)
    rift = cls == 10                                    # v3: the floor recipe overrides the district block
    for k in ("depth", "prerelief", "width", "floor_frac", "fabric", "ridge"):
        fields[k] = np.where(rift, RIFT_FLOOR[k], fields[k])
    meander = meander | rift
    pre_share = np.zeros((H, W))
    for c, v in FAM.PARTITION_PRERELIEF.items():
        pre_share[cls == c] = v
    fields["prerelief"] = np.where(rift, fields["prerelief"], fields["prerelief"] * pre_share)
    mountain = np.isin(cls, FAM.MOUNTAIN_CLS) & ~protect
    quiet = np.isin(cls, FAM.QUIET_CLS) & ~protect
    if PLAINS_FACTOR != 1.0:                                   # v4: the plains lever (quiet partition classes)
        qm = np.isin(cls, FAM.QUIET_CLS)
        fields["prerelief"] = np.where(qm, fields["prerelief"] * PLAINS_FACTOR, fields["prerelief"])
        fields["depth"] = np.where(qm, fields["depth"] * PLAINS_FACTOR, fields["depth"])
    return fields, meander, mountain, quiet


# ---------------------------------------------------------------------------
# operators
# ---------------------------------------------------------------------------

def prerelief(z, amp_field, protect, water, step, *keys):
    H, W = z.shape
    n = N_octaves(H, W, step, *keys)
    d = ndimage.distance_transform_edt(~(protect | water))
    taper = np.clip(d / 6.0, 0.0, 1.0)
    dz = amp_field * n * taper
    dz[protect] = 0.0
    return (z.astype(np.float64) + dz).astype(np.float32), float(np.abs(dz).max())


def N_octaves(H, W, step, *keys):
    scale_px = max(4.0, 120.0 / step)                     # v2: 120 km down to ~4 px over 5 octaves
    f = NZ.value_noise((H, W), scale_px, *keys, "prerelief", octaves=5, persistence=0.55)
    f = f - f.mean()
    return f / max(f.std() * 2.5, 1e-9)                   # ~unit amplitude (2.5 sigma)


def network(z, geom, outlets, weights):
    H, W = z.shape
    gyy = np.ascontiguousarray(geom["gyy"], np.float32).ravel(); gxy = np.ascontiguousarray(geom["gxy"], np.float32).ravel()
    gyx = np.ascontiguousarray(geom["gyx"], np.float32).ravel(); gxx = np.ascontiguousarray(geom["gxx"], np.float32).ravel()
    area = np.ascontiguousarray(geom["area_km2"], np.float64).ravel()
    z64 = z.astype(np.float64)
    seeds = np.ascontiguousarray(outlets)
    zf = E4.fill_epsilon(z64, seeds, 1e-4, np.ones(8, np.float64), False)
    recv, dist = E4.steepest_receivers(zf, seeds.ravel(), gyy, gxy, gyx, gxx, H, W, False)
    order = np.argsort(zf, kind="stable").astype(np.int32)
    acc = np.zeros(H * W, np.float64)
    E4.accumulate_area(order, recv, (area * weights.ravel()), acc)
    return zf, recv, np.asarray(dist), acc.reshape(H, W)


def dissect(z, z_orig, acc, recv, depth_field, width_field, floor_frac, acc0, dshare, wshare, protect, land_floor, a):
    """Valley cross-sections around the channel set acc >= acc0."""
    H, W = z.shape
    rel = acc / acc0
    chan = (rel >= 1.0) & ~protect
    if not chan.any():
        return z, chan, 0.0
    dch = depth_field * a * dshare * np.clip(rel ** 0.35, 0, 1)
    dch[rel < 1.0] *= rel[rel < 1.0]
    wch = np.maximum(1.0, width_field * wshare * np.clip(rel, 1, 64) ** 0.25)
    dist, (iy, ix) = ndimage.distance_transform_edt(~chan, return_indices=True)
    d_near = dch[iy, ix]; w_near = wch[iy, ix]; ff = floor_frac[iy, ix]
    t = np.clip(dist / np.maximum(w_near, 1e-6), 0, 1)
    prof = np.where(t < ff, 1.0, ((1.0 - t) / np.maximum(1.0 - ff, 1e-6)) ** 1.6)
    cut = np.where(dist <= w_near, d_near * prof, 0.0)
    cut[protect] = 0.0
    z64 = z.astype(np.float64)
    out = z64 - cut
    # floors: never below +1 m outside the rift floor; never above the original
    out = np.where(land_floor & (out < 1.0), np.minimum(z64, 1.0), out)
    # bed-order guard against the receiver, never above the original bed
    rr = recv.reshape(H, W); valid = rr >= 0
    flat = out.ravel()
    rz = np.where(valid.ravel(), flat[np.clip(rr.ravel(), 0, H * W - 1)], -1e9)
    lim = np.minimum(rz - 0.1, z64.ravel())
    m = (~protect.ravel()) & (flat < lim) & (cut.ravel() > 0)
    flat[m] = lim[m]
    out = np.minimum(flat.reshape(H, W), z_orig.astype(np.float64) + 1e-6 + 1e9 * 0)   # (no lift here)
    return out.astype(np.float32), chan, float(cut.max())


def fans(z, cls, acc, recv, protect, acc_mid, a, *keys):
    """Alluvial fans at trunk exits from mountain/hill classes onto plain: a declared lift <= 25 m x a."""
    H, W = z.shape
    upstream_mtn = np.zeros(H * W, bool)
    rr = recv.ravel()
    mtn = np.isin(cls, (CLS["range"], CLS["lone"], CLS["hill"])).ravel()
    ok = rr >= 0
    # a plain cell whose donor (any cell that drains to it) is a mountain cell with trunk accumulation
    donors_mtn = np.zeros(H * W, bool)
    src = np.nonzero(ok & mtn & (acc.ravel() >= acc_mid))[0]
    donors_mtn[rr[src]] = True
    apex = donors_mtn.reshape(H, W) & (cls == CLS["plain"]) & ~protect
    ys, xs = np.nonzero(apex)
    if ys.size == 0:
        return z, 0
    rng = SS.rng(PROJECT_SEED, "carve-fans", *keys)
    z64 = z.astype(np.float64); lift = np.zeros((H, W))
    n = 0
    for y, x in zip(ys, xs):
        r = float(np.clip(8 + 4 * np.log2(max(acc[y, x] / acc_mid, 1.0)), 8, 40)) * float(rng.uniform(0.97, 1.03))
        h0 = 25.0 * a * float(rng.uniform(0.97, 1.03))
        ya, yb = max(0, int(y - r)), min(H, int(y + r + 1)); xa, xb = max(0, int(x - r)), min(W, int(x + r + 1))
        yy, xx = np.mgrid[ya:yb, xa:xb]
        d = np.hypot(yy - y, xx - x) / r
        f = np.where(d < 1, h0 * (1 - d) ** 2, 0.0)
        sub = lift[ya:yb, xa:xb]
        np.maximum(sub, f, out=sub)
        n += 1
    lift[protect | (cls != CLS["plain"])] = 0.0
    return (z64 + lift).astype(np.float32), n


def meander_loops(z, chan_mid, cls, zf, recv, dist_m, protect, meander_ok, step, a, *keys):
    """Re-draw low-gradient plain trunks as looping courses and carve them (R82-3)."""
    H, W = z.shape
    rr = recv.reshape(H, W)
    slope = np.zeros((H, W))
    ok = rr >= 0
    zfl = zf.ravel()
    slope.ravel()[ok.ravel()] = (zfl[ok.ravel()] - zfl[rr.ravel()[ok.ravel()]]) / np.maximum(dist_m.ravel()[ok.ravel()], 1.0)
    low = chan_mid & meander_ok & np.isin(cls, (CLS["plain"], CLS["rift"])) & (slope < 0.0008) & ~protect
    lab, n = ndimage.label(low, np.ones((3, 3), bool))
    out = z.astype(np.float64)
    reaches = []
    rng = SS.rng(PROJECT_SEED, "carve-meander", *keys)
    valid = ~protect & ~np.isin(cls, (0, 1, 2, 3))
    sizes = ndimage.sum(low, lab, range(1, n + 1)) if n else []
    for i in range(1, n + 1):
        if sizes[i - 1] < 60:                      # short fragments are not reaches
            continue
        comp = lab == i
        try:
            path = CH._farthest_pair_path(comp)
        except Exception:
            continue
        if path is None or len(path) < 12:
            continue
        path = np.asarray(path, np.float64)
        L = float(np.sum(np.hypot(*np.diff(path, axis=0).T)))
        width_px = max(1.0, 1.5 * a)
        corridor = float(np.clip(0.06 * L, 4.0, 18.0))
        course = CH.meander_course(path, PROJECT_SEED, (*keys, "reach", i), corridor, width_px, terrain=out, valid=valid,
                                   h=3.0, n_waves=7)
        yy = np.clip(np.rint(course[:, 0]).astype(int), 0, H - 1); xx = np.clip(np.rint(course[:, 1]).astype(int), 0, W - 1)
        # channel bed along the course: monotone running minimum of the local surface minus a small incision
        prof = out[yy, xx] - (3.0 + 4.0 * a)
        prof = np.minimum.accumulate(prof) if out[yy[0], xx[0]] >= out[yy[-1], xx[-1]] else np.minimum.accumulate(prof[::-1])[::-1]
        okc = ~protect[yy, xx]
        np.minimum.at(out, (yy[okc], xx[okc]), prof[okc])
        cm = np.zeros((H, W), bool); cm[yy[okc], xx[okc]] = True
        # widen to width_px with a shallow bank, on the reach's own bounding box (never a whole-window transform)
        wid = int(round(width_px - 1))
        if wid >= 1:
            ya, yb = max(0, yy.min() - wid - 2), min(H, yy.max() + wid + 3)
            xa, xb = max(0, xx.min() - wid - 2), min(W, xx.max() + wid + 3)
            sub_cm = cm[ya:yb, xa:xb]
            dil = ndimage.binary_dilation(sub_cm, iterations=wid)
            bank = dil & ~sub_cm & ~protect[ya:yb, xa:xb]
            dd, (iy, ix) = ndimage.distance_transform_edt(~sub_cm, return_indices=True)
            sub = out[ya:yb, xa:xb]
            sub[bank] = np.minimum(sub[bank], sub[iy, ix][bank] + 1.0)
        # oxbow crescents: ~1 per 60 km of reach, 2 m deep, offset by 1.5 corridors
        n_ox = int(rng.poisson(L * step / 60.0)) if len(yy) >= 12 else 0
        for _ in range(n_ox):
            k = int(rng.integers(3, len(yy) - 3))
            t = course[k + 2] - course[k - 2]; t /= max(np.hypot(*t), 1e-9)
            nrm = np.array([-t[1], t[0]]) * (1 if rng.random() < 0.5 else -1)
            c = course[k] + nrm * corridor * 1.4
            r = corridor * 0.9
            ang0 = np.arctan2(-nrm[0], -nrm[1])
            for ang in np.linspace(ang0 - 1.2, ang0 + 1.2, int(6 * r)):
                py, px = int(round(c[0] + r * np.sin(ang))), int(round(c[1] + r * np.cos(ang)))
                if 0 <= py < H and 0 <= px < W and not protect[py, px] and valid[py, px]:
                    out[py, px] = min(out[py, px], out[py, px] - 2.0)
        sinu = L / max(float(np.hypot(*(path[-1] - path[0]))), 1.0)
        L2 = float(np.sum(np.hypot(*np.diff(course, axis=0).T)))
        reaches.append(dict(reach=i, px=int(comp.sum()), sinuosity_d8=round(sinu, 3),
                            sinuosity_meandered=round(L2 / max(float(np.hypot(*(course[-1] - course[0]))), 1.0), 3), oxbows=n_ox))
    return out.astype(np.float32), reaches


def conserve_block_means(z, z0, protect, step, block_km=64.0):
    """v2: add back each 64-km block's mean change (unprotected cells) so the climate cell means are conserved;
    the per-block correction is smoothed one block and interpolated, so no seams. Returns (z, max |block mean dz| before)."""
    H, W = z.shape
    b = max(4, int(round(block_km / step)))
    dz = np.where(protect, 0.0, z.astype(np.float64) - z0)
    cnt = (~protect).astype(np.float64)
    hb, wb = -(-H // b), -(-W // b)
    S = np.zeros((hb, wb)); C = np.zeros((hb, wb))
    for i in range(hb):
        for j in range(wb):
            S[i, j] = dz[i * b:(i + 1) * b, j * b:(j + 1) * b].sum(); C[i, j] = cnt[i * b:(i + 1) * b, j * b:(j + 1) * b].sum()
    mean_b = np.where(C > 0, S / np.maximum(C, 1), 0.0)
    before = float(np.abs(mean_b).max())
    mean_b = np.sign(mean_b) * np.maximum(np.abs(mean_b) - CONSERVE_T_M, 0.0)      # v3: soft, beyond the tolerance
    sm = ndimage.gaussian_filter(mean_b, 1.0)
    corr = ndimage.zoom(sm, (H / hb, W / wb), order=1)[:H, :W]
    out = np.where(protect, z.astype(np.float64), z.astype(np.float64) - corr)
    return out.astype(np.float32), before


def lake_beds(cls, lake_id, valley_lake, terminal_lake, area_km2, *keys):
    """Separate render field: depth below the ruled surface (m), 0 outside water bodies."""
    H, W = cls.shape
    depth = np.zeros((H, W), np.float32)
    bodies = (lake_id > 0) | (cls == CLS["lake"])
    lab, n = ndimage.label(bodies)
    rng = SS.rng(PROJECT_SEED, "lake-beds", *keys)
    for i in range(1, n + 1):
        m = lab == i
        A = float(area_km2[m].sum())
        d = ndimage.distance_transform_edt(m)
        R = max(float(d.max()), 1.0)
        bowl = np.clip(1.0 - ((R - d) / R) ** 2, 0.0, 1.0)
        if terminal_lake[m].mean() > 0.5:
            dmax = 2.0
            bowl = np.ones_like(bowl)
        elif valley_lake[m].mean() > 0.5:
            dmax = min(20.0, 0.8 * np.sqrt(A))
        else:
            dmax = 0.8 * np.sqrt(A) * float(rng.uniform(0.97, 1.03))
        depth[m] = (dmax * bowl)[m]
    return depth, n


# ---------------------------------------------------------------------------
# the candidate pipeline
# ---------------------------------------------------------------------------

def run_candidate(win, name, a, cand, log):
    z0, cls, protect = win["z0"], win["cls"], win["protect"]
    geom, step = win["geom"], win["step"]
    H, W = z0.shape
    fields, meander_ok, mountain, quiet = recipe_fields(win["dist_px"], cls, protect)
    water = np.isin(cls, (0, 1, 2))
    outlets = water.copy(); outlets[0] = outlets[-1] = True; outlets[:, 0] = outlets[:, -1] = True
    outlets &= ~(protect & ~water)
    if win["slug"] == "lp" and win["released"].any():         # the Sil windows are the floor's outlets (aquifers)
        crat = json.loads(SG.elev_path("lp").with_suffix(".json").read_text(encoding="utf-8"))["craters"]
        for c in crat:
            a_, b_, c2, d_ = c["window"]; y0, x0 = win["y0"], win["x0"]
            ya, yb, xa, xb = a_ - y0, c2 - y0, b_ - x0, d_ - x0
            if 0 <= ya < H and 0 <= xa < W:
                outlets[max(ya, 0):min(yb + 1, H), max(xa, 0):min(xb + 1, W)] = True
    rf = np.nan_to_num(win["runoff"], nan=np.nan)
    rmean = max(float(np.nanmean(rf[~water])), 1e-6)
    weights = np.where(np.isnan(rf), 1.0, np.clip(rf / rmean, 0.1, 3.0))          # v4: NaN-safe
    land_floor = ~(cls == CLS["rift"])
    keys = (name, cand)
    t0 = time.perf_counter(); rep = dict(candidate=cand, amplitude_factor=a)
    # 1 pre-relief, then the S1 slope fabric as the SEED (the v14 order: fabric seed -> organised by the carve),
    #   at the v14 amplitude (0.6 x family) x a, with its positive part capped at half the amplitude (declared)
    zs = win["z_start"].copy()
    if win["released"].any():                       # v3 (2): replace the floor's lattice bump texture
        m = win["released"].astype(np.float64)
        num = ndimage.gaussian_filter(zs.astype(np.float64) * m, 3.0)
        den = ndimage.gaussian_filter(m, 3.0)
        sm = np.where(den > 1e-3, num / np.maximum(den, 1e-3), zs)
        zs = np.where(win["released"], sm, zs).astype(np.float32)          # v4: masked (floor-only) smoothing
    z1, pmax = prerelief(zs, fields["prerelief"] * a, protect, water, step, *keys)
    rep["prerelief_max_m"] = round(pmax, 2)
    fab_amp = np.where(mountain, 1.0, 0.6) * fields["fabric"] * a       # v3 (4): full S1 fabric inside mountains
    zfab, repf = OPS.op_fabric(z1, fab_amp, 8.0, step, *keys, protect=protect)
    z1 = np.minimum(zfab, z1 + (0.5 * fab_amp).astype(np.float32)).astype(np.float32)
    rep["fabric_rms_m"] = repf["rms_added"]
    z = z1
    chan_mid = None
    cuts = []
    # 2 multi-scale dissection (+ 3 fans before the fine scale)
    for si, (sname, acc0, dshare, wshare) in enumerate(SCALES):
        zf, recv, dist_m, acc = network(z, geom, outlets, weights)
        if sname == "fine":
            z, nf = fans(z, cls, acc, recv, protect, SCALES[1][1], a, *keys)
            rep["fans"] = nf
            zf, recv, dist_m, acc = network(z, geom, outlets, weights)
        z, chan, cmax = dissect(z, z1, acc, recv, fields["depth"], fields["width"], fields["floor_frac"], acc0, dshare, wshare,
                                protect, land_floor, a)
        cuts.append(dict(scale=sname, acc0_km2=acc0, channel_px=int(chan.sum()), max_cut_m=round(cmax, 1)))
        if sname == "mid":
            chan_mid = chan.copy(); zf_mid, recv_mid, dist_mid = zf, recv, dist_m
        if sname == "fine":
            chan_fine = chan.copy()
    # v3 (4): a fourth, micro scale INSIDE mountain classes only
    zf, recv, dist_m, acc = network(z, geom, outlets, weights)
    mdepth = np.where(mountain, fields["depth"], 0.0)
    z, chan_micro, cmax = dissect(z, z1, acc, recv, mdepth, fields["width"], fields["floor_frac"], MICRO[1], MICRO[2], MICRO[3],
                                  protect, land_floor, a)
    cuts.append(dict(scale=MICRO[0], acc0_km2=MICRO[1], channel_px=int(chan_micro.sum()), max_cut_m=round(cmax, 1)))
    rep["dissection"] = cuts
    # 4 ridge coherence, floors (the fabric was the seed, step 1)
    z, repr_ = OPS.op_ridge(z, float(fields["ridge"].max() * a), protect, mountain, *keys)
    z, repfl = OPS.op_floor(z, chan_fine, protect, 3.0, 8.0, 1.5, *keys)
    rep["ridge_px"] = repr_["crest_px"]
    # 5 meanders on plain trunks (mid network on the pre-fabric surface's receivers)
    z, reaches = meander_loops(z, chan_mid, cls, zf_mid, recv_mid, dist_mid, protect, meander_ok, step, a, *keys)
    rep["meander_reaches"] = len(reaches)
    rep["sinuosity_meandered_p50"] = (float(np.median([r["sinuosity_meandered"] for r in reaches])) if reaches else None)
    rep["sinuosity_d8_p50"] = (float(np.median([r["sinuosity_d8"] for r in reaches])) if reaches else None)
    rep["oxbows"] = int(sum(r["oxbows"] for r in reaches))
    # v2: conserve the climate-cell means (R82-1), then clamp: envelopes and lone stamps (v14 rule)
    if CONSERVE:
        z, bm_before = conserve_block_means(z, z0, protect, step)
        rep["block64_mean_dz_max_before_conservation_m"] = round(bm_before, 2)
    pre = int(((z > win["cap"]) & ~protect).sum())
    z = np.minimum(z, win["cap"]).astype(np.float32)
    rep["envelope_pre_clamp_px"] = pre
    # protection restore (bit-exact by construction; asserted)
    z[protect] = z0[protect]
    # gates
    dz = z.astype(np.float64) - z0
    lifts = dz[~protect]
    rep["gates"] = dict(
        protected_bitexact=bool(np.array_equal(z[protect], z0[protect])),
        max_lift_unprotected_m=round(float(lifts.max()), 2), max_cut_m=round(float(-lifts.min()), 2),
        mean_dz_window_m=round(float(dz[~water].mean()), 3),
        block64_mean_abs_dz_max_m=round(float(np.abs(ndimage.uniform_filter(dz, int(round(64.0 / step)))).max()), 2),
        chan_bed_bitexact=bool(np.array_equal(z[win["chan_mask"]], z0[win["chan_mask"]])),
    )
    masks = dict(mountain=mountain, quiet=quiet, all_land=~water & ~protect)
    rep["band_relief_m"] = {k: F5.band_rms(z, step, ((2, 6), (6, 15), (15, 40)), m) for k, m in masks.items() if m.any()}
    rep["band_relief_base_m"] = {k: F5.band_rms(z0, step, ((2, 6), (6, 15), (15, 40)), m) for k, m in masks.items() if m.any()}
    net, chanmask = F5.network_stats(z, geom, outlets, 40.0)
    rep["network"] = net
    _, chanmask = F5.network_stats(z, geom, outlets, 150.0)          # v3 (5): the overlay at 150 km2
    rep["hygiene"] = F5.pits_and_protection(z0, z, protect, outlets)
    rep["seconds"] = round(time.perf_counter() - t0, 1)
    log(f"  {name} {cand}: cuts {[c['max_cut_m'] for c in cuts]} m, fabric rms {repf['rms_added']}, reaches {len(reaches)}, "
        f"sinu {rep['sinuosity_meandered_p50']}, lift max {rep['gates']['max_lift_unprotected_m']}, prot {rep['gates']['protected_bitexact']}, "
        f"{rep['seconds']} s")
    return z, chanmask & ~protect, rep


# ---------------------------------------------------------------------------
# plates
# ---------------------------------------------------------------------------

def ref_tile(dist_px, cls, koppen_hint=None, crop=None):
    """The dominant family's prime reference (of the 1:1 crop when given), native centre crop."""
    if crop is not None:
        dist_px, cls = dist_px[crop], cls[crop]
    codes, cnt = np.unique(dist_px[np.isin(cls, (4, 5, 6, 10, 11, 12))], return_counts=True)
    code = int(codes[np.argmax(cnt)]) if codes.size else 6
    fam = FAM.recipe_for(code)["family"]
    rid = FAM.FAMILIES[fam]["refs"][0]
    if rid not in REF_FILES:
        rid = FAM.FAMILIES[fam]["refs"][-1] if FAM.FAMILIES[fam]["refs"][-1] in REF_FILES else "R41"
    im = Image.open(REFDIR / REF_FILES[rid]).convert("RGB"); w, h = im.size
    return im.crop((w // 2 - 256, h // 2 - 256, w // 2 + 256, h // 2 + 256)), fam, rid


def long_profile(z, chanmask, geom, outlets, weights):
    zf, recv, dist_m, acc = network(z, geom, outlets, weights)
    H, W = z.shape
    start = int(np.argmax(np.where(chanmask.ravel(), acc.ravel(), -1)))
    # walk upstream is expensive; walk DOWNstream from the highest-acc head cell of the trunk instead:
    # take the channel cell with acc >= 5% of max that is farthest from the outlet by following receivers
    rr = recv.ravel()
    heads = np.nonzero(chanmask.ravel() & (acc.ravel() >= 0.02 * acc.ravel().max()))[0]
    best, bestlen = None, -1
    for h in heads[:: max(1, len(heads) // 200)]:
        cur, n = int(h), 0
        while cur >= 0 and n < 6000:
            cur = int(rr[cur]); n += 1
        if n > bestlen:
            best, bestlen = int(h), n
    cur, path = best, []
    while cur is not None and cur >= 0 and len(path) < 6000:
        path.append(cur); cur = int(rr[cur])
    ys, xs = np.unravel_index(np.asarray(path), (H, W))
    return ys, xs


def make_plate(win, name, results, chans, reps, out_png):
    z0, cls, lake, step, protect = win["z0"], win["cls"], win["lake_id"], win["step"], win["protect"]
    H, W = z0.shape
    tile = 512
    # 1:1 crop: the WINDOW CENTRE (v2) -- each window was chosen for the feature at its centre (the v1 busiest-patch
    # rule always landed on a mountain ring, hiding the plain / floor the window is about)
    cy, cx = H // 2, W // 2
    crop = (slice(cy - 256, cy + 256), slice(cx - 256, cx + 256))
    rows = [("base", z0, None)] + [(c, results[c], chans[c]) for c in ("C1", "C2", "C3")]
    cols = 4
    plate = Image.new("RGB", (8 + cols * (tile + 8) + tile + 24, 40 + len(rows) * (tile + 30) + 220), (248, 246, 240))
    d = ImageDraw.Draw(plate)
    d.text((10, 8), f"CARVE PILOT {name} ({win['slug']}, origin {win['y0']},{win['x0']}, {step:.2f} km/px): 4x window | 1:1 crop | 1:1 + network | "
           f"1:1 base-vs-candidate diff; right: reference crop", font=F18, fill=(0, 0, 0))
    rf = win["runoff"]; rmean = max(float(np.nanmean(rf[~np.isin(cls, (0, 1, 2))])), 1e-6)
    weights = np.where(np.isnan(rf), 1.0, np.clip(rf / rmean, 0.1, 3.0))          # v4: NaN-safe
    water = np.isin(cls, (0, 1, 2)); outlets = water.copy(); outlets[0] = outlets[-1] = True; outlets[:, 0] = outlets[:, -1] = True
    for ri, (nm, zz, chm) in enumerate(rows):
        y = 40 + ri * (tile + 30)
        ov = RD.render(zz, step, cls, lake)[::4, ::4]
        plate.paste(Image.fromarray(ov), (8, y))
        c1 = RD.render(zz[crop], step, cls[crop], lake[crop])
        plate.paste(Image.fromarray(c1), (8 + (tile + 8), y))
        c2 = c1.copy()
        if chm is not None:
            c2[chm[crop]] = (30, 90, 220)
        plate.paste(Image.fromarray(c2), (8 + 2 * (tile + 8), y))
        dd = (zz.astype(np.float64) - z0)[crop]
        di = np.zeros((tile, tile, 3), np.uint8)
        amp = max(float(np.percentile(np.abs(dd), 95)), 1.0)
        di[..., 0] = np.clip(127 + dd / amp * 120, 0, 255); di[..., 2] = np.clip(127 - dd / amp * 120, 0, 255); di[..., 1] = 127
        plate.paste(Image.fromarray(di), (8 + 3 * (tile + 8), y))
        lab = nm if nm == "base" else f"{nm} (a={CANDIDATES[nm]}, plains x{PLAINS_FACTOR}): cuts {[c['max_cut_m'] for c in reps[nm]['dissection']]} m, band 2-6/6-15/15-40 km " \
            f"{[round(v, 1) for v in reps[nm]['band_relief_m'].get('all_land', {}).values()]} m, sinu {reps[nm]['sinuosity_meandered_p50']}, " \
            f"prot {'OK' if reps[nm]['gates']['protected_bitexact'] else 'FAIL'}, diff scale +/-{amp:.0f} m"
        d.text((8, y + tile + 4), lab, font=F13, fill=(0, 0, 0))
    # reference crop + long profiles at right
    rx = 8 + cols * (tile + 8) + 8
    rt, fam, rid = ref_tile(win["dist_px"], cls, crop=crop)
    plate.paste(rt, (rx, 40)); d.text((rx, 40 + tile + 4), f"reference {rid} ({fam})", font=F13, fill=(0, 0, 0))
    py = 40 + tile + 40
    d.text((rx, py), "trunk long profile (C2 trunk path): base grey, C1 red, C2 blue, C3 green", font=F13, fill=(0, 0, 0))
    ys, xs = long_profile(results["C2"], chans["C2"], win["geom"], outlets, weights)
    pw, ph = tile, 200
    allz = np.concatenate([zz[ys, xs] for _, zz, _ in rows])
    lo, hi = float(allz.min()), float(allz.max())
    for i, (nm, zz, _) in enumerate(rows):
        prof = zz[ys, xs]
        pts = [(rx + int(j / max(len(prof) - 1, 1) * pw), py + 16 + ph - int((prof[j] - lo) / max(hi - lo, 1e-9) * (ph - 10))) for j in range(len(prof))]
        col = [(120, 120, 120), (200, 60, 40), (40, 110, 200), (40, 160, 60)][i]
        if len(pts) > 1:
            d.line(pts, fill=col, width=1)
    d.text((rx, py + ph + 20), f"profile {len(ys)} px = {len(ys) * step:.0f} km; z {lo:.0f}..{hi:.0f} m", font=F13, fill=(0, 0, 0))
    # cross-section at the crop midline
    cy2 = py + ph + 44
    d.text((rx, cy2), "cross-section (crop midline)", font=F13, fill=(0, 0, 0))
    seg = [zz[crop][256, :] for _, zz, _ in rows]
    lo2, hi2 = float(min(s.min() for s in seg)), float(max(s.max() for s in seg))
    for i, prof in enumerate(seg):
        pts = [(rx + int(j / 511 * pw), cy2 + 16 + 120 - int((prof[j] - lo2) / max(hi2 - lo2, 1e-9) * 110)) for j in range(0, 512, 2)]
        col = [(120, 120, 120), (200, 60, 40), (40, 110, 200), (40, 160, 60)][i]
        d.line(pts, fill=col, width=1)
    plate.save(out_png)


def lake_plate(win, name, depth, out_png):
    z0, cls, lake, step = win["z0"], win["cls"], win["lake_id"], win["step"]
    img = RD.render(z0, step, cls, lake).copy()
    m = depth > 0
    bathy = RD.render_bathy(np.where(m, -depth, z0), step, eta=0.0, land_mask=~m, exag=6.0)
    img[m] = bathy[m]
    im = Image.fromarray(img[::4, ::4]); d = ImageDraw.Draw(im)
    d.text((6, 6), f"{name}: lake beds (separate field): max depth {float(depth.max()):.0f} m", font=F13, fill=(0, 0, 0))
    im.save(out_png)


# ---------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--windows", default=",".join(WINDOWS))
    ap.add_argument("--tag", default="v5")
    ap.add_argument("--no-conserve", action="store_true", help="v1 behaviour: free carve (block means fall)")
    ap.add_argument("--plains-factor", type=float, default=1.0, help="v4: quiet-class amplitude lever B (pre-relief, depth)")
    a = ap.parse_args()
    global CONSERVE, PLAINS_FACTOR
    CONSERVE = not a.no_conserve
    PLAINS_FACTOR = a.plains_factor
    OUT = RF / f"carve_windows_20260924_{a.tag}"
    if OUT.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    OUT.mkdir(parents=True)
    (PUB / "S11_carve_pilot").mkdir(exist_ok=True)
    logf = open(OUT / "run.log", "w", encoding="utf-8")

    def log(s):
        print(s, flush=True); logf.write(s + "\n"); logf.flush()
    report = dict(producer=Path(__file__).name, date=str(date.today()), tag=a.tag,
                  authority="R82-1..4 (physical carve; per-district targets; pre-relief + looping meanders; lake beds separate; fans); "
                            "R83 (carve before the wind decisions); ADQ-55 amplitude candidates",
                  candidates=CANDIDATES, scales=SCALES, families=FAM.CLASS_RECIPE, partition_caps=FAM.PARTITION_DEPTH_CAP,
                  conserve_block_means=CONSERVE, conserve_tolerance_m=CONSERVE_T_M, micro_scale=MICRO, rift_floor=RIFT_FLOOR,
                  plains_from_v13=PLAINS_FROM_V13, plains_factor=PLAINS_FACTOR, families_module="cearoi_carve_families_v2",
                  seed_schema="cearoi-seeds-v1", project_seed=PROJECT_SEED, windows={})
    for name in a.windows.split(","):
        slug, cy, cx = WINDOWS[name]
        log(f"== {name} ({slug} @ {cy},{cx})")
        win = load_window(slug, cy, cx)
        wdir = OUT / name; wdir.mkdir()
        wrep = dict(slug=slug, origin_yx=[win["y0"], win["x0"]], step_km=win["step"],
                    released_rift_floor_px=int(win["released"].sum()), protected_px=int(win["protect"].sum()),
                    plains_from_v13_px=win["from_v13_px"],
                    district_codes={int(c): int(n) for c, n in zip(*np.unique(win["dist_px"], return_counts=True))},
                    partition_px={int(c): int(n) for c, n in zip(*np.unique(win["cls"], return_counts=True))}, candidates={})
        results, chans, reps = {}, {}, {}
        for cand, af in CANDIDATES.items():
            z, ch, rep = run_candidate(win, name, af, cand, log)
            results[cand], chans[cand], reps[cand] = z, ch, rep
            np.save(wdir / f"{cand}.npy", z)
            wrep["candidates"][cand] = rep
        depth, nb = lake_beds(win["cls"], win["lake_id"], win["valley_lake"], win["terminal_lake"], win["geom"]["area_km2"], name)
        np.save(wdir / "lake_bed_depth.npy", depth)
        wrep["lake_beds"] = dict(bodies=nb, max_depth_m=round(float(depth.max()), 1))
        if slug == "lp" and win["released"].any():
            falls = json.loads((RF / "l8_routing_20260924_v16_p2d_lp/lp_l8_report.json").read_text(encoding="utf-8"))["riftlands_falls_r80_3"]
            inwin = [f for f in falls if win["y0"] <= f["crest_yx"][0] < win["y0"] + N and win["x0"] <= f["crest_yx"][1] < win["x0"] + N]
            wrep["falls_notch_candidates_in_window"] = [dict(site=f["site"], crest_yx=f["crest_yx"],
                                                             crest_protected=bool(win["protect"][f["crest_yx"][0] - win["y0"], f["crest_yx"][1] - win["x0"]])) for f in inwin]
        plate_png = wdir / f"{name}_carve_plate.png"
        make_plate(win, name, results, chans, reps, plate_png)
        Image.open(plate_png).save(PUB / "S11_carve_pilot" / plate_png.name)
        if nb:
            lp = wdir / f"{name}_lake_beds.png"; lake_plate(win, name, depth, lp); Image.open(lp).save(PUB / "S11_carve_pilot" / lp.name)
        report["windows"][name] = wrep
        (OUT / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    log("CARVE_WINDOWS_DONE")


if __name__ == "__main__":
    main()
