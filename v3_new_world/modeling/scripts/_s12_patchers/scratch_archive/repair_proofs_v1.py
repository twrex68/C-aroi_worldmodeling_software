#!/usr/bin/env python3
r"""repair_proofs_v1.py -- Worker B: window proofs for the four repair tiers.

  tier-1 (fit-only): at the KT/Kethara fjord sites, show the production envelope FIT raises axis_lock / drops
     orientation entropy / injects a periodic peak on an already-dendritic D_raw, and a TEXTURE-PRESERVING re-fit
     (rescale the raw normalised high-pass about the same fitted low-pass envelope) recovers the dendritic metrics
     while still meeting the envelope (|mean(fit)-mean(tex)| small). Decides fit-only is enough where raw is good.
  tier-3 (less-directional routing): on the LP-volcanic D_raw window (comb already in the raw skeleton), compare
     D8 steepest-descent flow directions to a D-infinity (Tarboton 1997) continuous angle: report direction
     entropy and the share of flow within +-AX of a RASTER cardinal. D8 quantises to 8 lattice angles and locks to
     the raster; D-inf is continuous. (Mechanism proof for re-evolving with a less directionally constrained method.)
  boundary regularity: straight-axis-run fraction along a class boundary (ET canyon rim; a plain-upland join),
     and that a short morphological taper of the support reduces it. (Metric + principle for the tier-2 support fix.)

ONLY READS rf1. Writes out/repair_proofs_v1.json.
"""
from __future__ import annotations
import glob, json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cearoi_comb_metrics_v1 as CM
A1 = HERE.parent / "worker_A1" / "out"
RF = CM.RF
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)
SCAN = json.loads((A1 / "gate_table_scan_raw_v1.json").read_text(encoding="utf-8"))
GEN = {r["slug"]: {k: v.get("generation") for k, v in r["stages"].items()} for r in SCAN["rows"]}


def load_iso(path, slug, cy, cx, footprint=CM.FOOTPRINT_KM):
    z = np.load(path, mmap_mode="r")
    dy, dx = CM.model_step_km(slug, cy, cx)
    s = max(dy, dx)
    hy = max(16, int(round(footprint / dy / 2))); hx = max(16, int(round(footprint / dx / 2)))
    y0, y1 = max(0, cy - hy), min(z.shape[0], cy + hy)
    x0, x1 = max(0, cx - hx), min(z.shape[1], cx + hx)
    zc = np.asarray(z[y0:y1, x0:x1], np.float64)
    zi = CM.iso_resample(zc, dy, dx, s)
    return zi, s


def metrics(zi, s, rel_min):
    m, rel = CM._rough_mask(zi, s, rel_min)
    if m.sum() < 150:
        m, rel = CM._rough_mask(zi, s, rel_min * 0.5)
    cs = CM.comb_spectral(zi, s, m)
    return dict(axis_lock=CM.axis_lock(zi, s, m), coh50=(CM.coherence(zi, s, m) or [None, None, None])[1],
                orient_entropy=CM.orient_entropy(zi, s, m),
                comb_prom=(cs or {}).get("prominence"), comb_lam=(cs or {}).get("spacing_km"),
                comb_ang=(cs or {}).get("angle_from_raster_deg"), n=int(m.sum()))


# ---------------- tier 1: texture-preserving fit ----------------
def texture_preserving_fit(z_raw, z_fit, env_km, s):
    """Keep the fitted LOW-pass envelope (amplitude/height already correct per the production fit & height rules),
    but restore the RAW normalised high-pass texture at the fitted local amplitude. This is a FIT-ONLY operation on
    saved raw+fitted fields (no re-evolution)."""
    lp_fit = ndimage.gaussian_filter(z_fit, env_km / s)
    lp_raw = ndimage.gaussian_filter(z_raw, env_km / s)
    hp_raw = z_raw - lp_raw
    hp_fit = z_fit - ndimage.gaussian_filter(z_fit, env_km / s)
    # match local amplitude of the raw texture to the fitted texture (so heights/relief envelope unchanged)
    aw = max(env_km, 12.0) / s
    amp_raw = np.sqrt(ndimage.gaussian_filter(hp_raw * hp_raw, aw)) + 1e-6
    amp_fit = np.sqrt(ndimage.gaussian_filter(hp_fit * hp_fit, aw)) + 1e-6
    return lp_fit + hp_raw * (amp_fit / amp_raw)


def tier1():
    out = {}
    for key, slug, cy, cx in [("kt_fjord", "kal_torith", 1959, 706), ("kethara_fjord", "kethara", 986, 4372)]:
        g = GEN[slug]
        raw, s = load_iso(RF / g["stage_d"] / f"{slug}_lem_raw.npy", slug, cy, cx)
        fit, _ = load_iso(RF / g["stage_d"] / f"{slug}_lem.npy", slug, cy, cx)
        tex = texture_preserving_fit(raw, fit, env_km=10.0, s=s)
        rel_min = 250
        mr = metrics(raw, s, rel_min); mf = metrics(fit, s, rel_min); mt = metrics(tex, s, rel_min)
        # envelope preservation: low-pass means should match the production fit (height rule kept)
        lp_fit = ndimage.gaussian_filter(fit, 10.0 / s); lp_tex = ndimage.gaussian_filter(tex, 10.0 / s)
        env_err = float(np.mean(np.abs(lp_fit - lp_tex)))
        out[key] = dict(s_km=round(s, 3), raw=mr, production_fit=mf, texture_preserving_fit=mt,
                        envelope_mean_abs_err_m=round(env_err, 2))
    return out


# ---------------- tier 3: D8 vs D-infinity flow direction ----------------
_D8 = [(0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0), (1, 1)]  # E,NE,N,NW,W,SW,S,SE (dy,dx)

def d8_dirs(z, s):
    H, W = z.shape
    best = np.full((H, W), -1, int); bs = np.full((H, W), -1e9)
    for k, (dy, dx) in enumerate(_D8):
        dist = s * (np.sqrt(2) if (dy and dx) else 1.0)
        zn = np.roll(np.roll(z, -dy, 0), -dx, 1)
        slope = (z - zn) / dist
        upd = slope > bs
        bs = np.where(upd, slope, bs); best = np.where(upd, k, best)
    ang = np.array([np.degrees(np.arctan2(-dy, dx)) % 360.0 for (dy, dx) in _D8])
    out_ang = np.where(best >= 0, ang[np.clip(best, 0, 7)], np.nan)
    downhill = bs > 1e-9
    return out_ang[1:-1, 1:-1], downhill[1:-1, 1:-1], bs[1:-1, 1:-1]


def dinf_dirs(z, s):
    """Tarboton 1997 D-infinity angle (deg, 0..360) over 8 facets on a square isotropic grid of spacing s."""
    H, W = z.shape
    # facet table: each facet = (cardinal (dy,dx), diagonal (dy,dx), base_angle_deg, sign)
    facets = [
        ((0, 1), (-1, 1), 0, +1), ((-1, 0), (-1, 1), 90, -1),
        ((-1, 0), (-1, -1), 90, +1), ((0, -1), (-1, -1), 180, -1),
        ((0, -1), (1, -1), 180, +1), ((1, 0), (1, -1), 270, -1),
        ((1, 0), (1, 1), 270, +1), ((0, 1), (1, 1), 0, -1),
    ]
    best_s = np.full((H, W), -1e9); best_a = np.full((H, W), np.nan)
    for (c, d, base, sign) in facets:
        z1 = np.roll(np.roll(z, -c[0], 0), -c[1], 1)
        z2 = np.roll(np.roll(z, -d[0], 0), -d[1], 1)
        s1 = (z - z1) / s
        s2 = (z1 - z2) / s
        r = np.arctan2(s2, np.maximum(s1, 1e-12))
        r = np.clip(r, 0.0, np.pi / 4)
        sl = s1 / np.cos(r)
        # if the steepest is along the diagonal edge
        diag = s1 <= 0
        rr = np.where(diag, np.pi / 4, r)
        sll = np.where(s1 <= 0, (z - z2) / (s * np.sqrt(2)), sl)
        ang = (base + sign * np.degrees(rr)) % 360.0
        upd = sll > best_s
        best_s = np.where(upd, sll, best_s); best_a = np.where(upd, ang, best_a)
    downhill = best_s > 1e-9
    return best_a[1:-1, 1:-1], downhill[1:-1, 1:-1], best_s[1:-1, 1:-1]


def dir_stats(ang, downhill, weight, nbins=36, ax_tol=8.0):
    m = downhill & np.isfinite(ang)
    if m.sum() < 100:
        return None
    a = ang[m]; w = np.maximum(weight[m], 0.0)
    h, _ = np.histogram(a, bins=nbins, range=(0, 360), weights=w)
    p = h / max(h.sum(), 1e-12); p2 = p[p > 0]
    ent = float(-(p2 * np.log(p2)).sum() / np.log(nbins))
    # share of flow within +-ax_tol of a CARDINAL (0/90/180/270) -- raster lock
    dcard = np.minimum((a % 90.0), 90.0 - (a % 90.0))
    lock = float((w[dcard <= ax_tol]).sum() / max(w.sum(), 1e-9))
    # uniform expectation of that share:
    unif = (2 * ax_tol * 4) / 360.0
    return dict(dir_entropy=round(ent, 3), cardinal_lock_share=round(lock, 3),
                cardinal_lock_over_uniform=round(lock / unif, 3), n=int(m.sum()))


def tier3():
    out = {}
    for key, slug, cy, cx in [("lp_volcanic", "lp", 5627, 7981), ("maris_oldglac", "maris", None, None)]:
        if cy is None:
            # resolve maris old-glaciated-range centre from its review.json
            import re
            cands = [c for c in glob.glob(str(RF / f"plates_review_*_{slug}")) if (Path(c) / "review.json").exists()]
            rev = sorted(cands)[-1]
            for c in json.loads((Path(rev) / "review.json").read_text(encoding="utf-8"))["crops"]:
                if "old glaciated range" in c:
                    _, cy, cx = c.split("|")[0], int(c.split("|")[1]), int(c.split("|")[2]); break
        raw, s = load_iso(RF / GEN[slug]["stage_d"] / f"{slug}_lem_raw.npy", slug, cy, cx)
        a8, dh8, s8 = d8_dirs(raw, s)
        ai, dhi, si = dinf_dirs(raw, s)
        out[key] = dict(slug=slug, cy=cy, cx=cx, s_km=round(s, 3),
                        d8=dir_stats(a8, dh8, s8), dinf=dir_stats(ai, dhi, si))
    return out


# ---------------- boundary regularity ----------------
def latest_partition(slug):
    d = sorted(glob.glob(str(RF / f"partition_*_{slug}")))[-1]
    npz = list(Path(d).glob("*_partition.npz")) or list(Path(d).glob("*.npz"))
    return str(npz[0])

def boundary_normal_lock(rough, smooth_px, ax_tol=12.0):
    """Cardinal-lock of the boundary NORMAL direction: build a signed distance field, take its gradient direction on
    the zero-contour band, histogram the normal angles and report the share within +-ax_tol of a raster axis over the
    uniform expectation. 1 = natural (no axis preference); >1 = a stair-stepped / axis-locked / geometric edge.
    `smooth_px`>0 first smooths the SDF (a taper proxy) before measuring -- the tier-2 support/taper principle."""
    inside = rough.astype(bool)
    d_in = ndimage.distance_transform_edt(inside)
    d_out = ndimage.distance_transform_edt(~inside)
    sdf = d_in - d_out
    if smooth_px > 0:
        sdf = ndimage.gaussian_filter(sdf, smooth_px)
    band = np.abs(sdf) <= 2.5
    gy, gx = np.gradient(sdf)
    ang = np.degrees(np.arctan2(gy, gx)) % 180.0
    m = band & (np.hypot(gy, gx) > 1e-6)
    if m.sum() < 60:
        return None, int(m.sum())
    a = ang[m]
    dax = np.minimum((a % 90.0), 90.0 - (a % 90.0))
    lock = float((dax <= ax_tol).mean())
    unif = (2 * ax_tol * 2) / 180.0
    return round(lock / unif, 3), int(m.sum())

def boundaryreg():
    out = {}
    # start near a flagged texture site, then auto-search a +-offset grid for the sub-window with a real, balanced
    # upland/plain contact (upland = 10-km relief >= 500 m; fraction nearest 0.5), on the integrity HEIGHTS so the
    # measure is class-agnostic. Then measure the relief-boundary NORMAL cardinal-lock before/after an 8-km taper.
    for key, slug, cy0, cx0, footprint in [
        ("et_canyon_rim", "ela_tarem", 1535, 2326, 100.0),
        ("lp_range_front", "lp", 2669, 5802, 130.0),
        ("sironia_join", "sironia", 2608, 5040, 90.0),
    ]:
        hpath = RF / GEN[slug]["integrity"] / f"{slug}_elev_integrity.npy"
        z = np.load(hpath, mmap_mode="r")
        dy, dx = CM.model_step_km(slug, cy0, cx0)
        s = max(dy, dx)
        hy = int(round(footprint / dy / 2)); hx = int(round(footprint / dx / 2))
        best = None
        for oy in range(-3, 4):
            for ox in range(-3, 4):
                cy = cy0 + oy * hy; cx = cx0 + ox * hx
                y0, y1 = max(0, cy - hy), min(z.shape[0], cy + hy); x0, x1 = max(0, cx - hx), min(z.shape[1], cx + hx)
                zc = CM.iso_resample(np.asarray(z[y0:y1, x0:x1], np.float64), dy, dx, s)
                n = max(3, int(round(10.0 / s)))
                rel = ndimage.maximum_filter(zc, n) - ndimage.minimum_filter(zc, n)
                rough = (zc > 0) & (rel >= 500.0)
                rf = rough.mean()
                if rf < 0.08 or rf > 0.92:
                    continue
                score = -abs(rf - 0.5)
                if best is None or score > best[0]:
                    best = (score, cy, cx, rough.copy(), rf)
        if best is None:
            out[key] = dict(slug=slug, note="no balanced upland/plain contact window found near this centre"); continue
        _, cy, cx, rough, rf = best
        rough = ndimage.binary_closing(ndimage.binary_opening(rough, iterations=1), iterations=1)
        tap_px = max(2.0, 8.0 / s)
        lock0, npx = boundary_normal_lock(rough, smooth_px=0.0)
        lockt, _ = boundary_normal_lock(rough, smooth_px=tap_px)
        out[key] = dict(slug=slug, cy=cy, cx=cx, rough_frac=round(float(rf), 3), band_px=int(npx),
                        step_km=[round(dy, 3), round(dx, 3)],
                        normal_cardinal_lock=lock0, normal_cardinal_lock_after_taper=lockt,
                        reduction=round((lock0 - lockt) / max(lock0, 1e-6), 3) if (lock0 and lockt) else None)
    return out


if __name__ == "__main__":
    res = dict(tier1_fit=tier1(), tier3_routing=tier3(), boundary=boundaryreg())
    (OUT / "repair_proofs_v1.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))
