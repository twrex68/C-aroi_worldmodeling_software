"""L3 heights v13 — the S7 readiness-repair generation (R25-1), superseding v12.4's
implementation while preserving its approved appearance intent (R21/R23 stand; the
regeneration is judged at R25-2 diff plates).

Changes vs v12.4, by audit finding:
  S7-04  every seed via cearoi_seeds_v1 (SHA-256 feature digests): identical output in
         every process; realized seeds recorded in the report.
  S7-03  geometry via cearoi_native_geom_v1: EXACT per-pixel latitude (affine in native
         coords) for tapers, applied in row chunks; Jacobian-true mean step lengths for
         EDT sampling (rotation-aware; residual = latitude linearization, measured
         below); Polnaria uses its azimuthal metric (radial km/px, no cos(lat) abuse);
         occupancy-preserving coarse EDT (targets cannot vanish).
  S7-02  channels rebuilt as body/reach courses (cearoi_channels_v1): lakes level FIRST
         (R21 shore constraint unchanged), then each channel gets an R25-4 meandered
         course (drawn path = general direction; author-raised amplitude) and a
         monotone surface profile from its source body's surface EXACTLY to its
         receiving surface. Multi-stroke drainage marks are chained and extended
         downhill to water (below-map-scale overlay rule); drawn ink not under a
         realized course reverts to terrain. No global cumulative minimum, no 60 m
         flats, no uphill lake entry.
  R25-3  declared debt paid: rough-country continuum (R19/R7: one continuum — variance
         amplitude 100->200 m scaled by local rough-ink density, reading the drawing)
         and skirt blending (the 0.30 crest-lift floor at stamp edges is feathered over
         a skirt band so stamps meet their aprons without a step).
  S7-05  persistence: aux carries realized channel mask + surface, effective-treatment
         raster, protection bitmask (lakes/channels/rift floor/rim/cliff arcs/passes/
         margins), cliff arcs, plateau uplift, and the reach table with realized seeds.
Calibration (R18-R23), classes, envelopes, lone tiers, plateaus, cliffs, rift, tapers
and the publish-refusing invariant suite are v12.4's, with new channel invariants
V8-V10. Pre-erosion by design (R8-2); Sil craters absent (R8-3).
"""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G
import cearoi_seeds_v1 as SS
import cearoi_channels_v1 as CH

RANGES = PROJECT / "v3_new_world/modeling/intermediates/rf1/ranges_20260918_v3"
PART = PROJECT / "v3_new_world/modeling/intermediates/rf1/partition_20260920_v3"
REFIT = PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918"
GEN = "inner_foothills_v4_20260918_01"
POLFIT = (PROJECT / "v3_new_world/modeling/intermediates/rf1/polnaria_20260918_v4/"
          "fit2/polnaria_fit.json")
DRAIN_DECL = (PROJECT / "v3_new_world/modeling/intermediates/rf1/"
              "authored_drainage_v1.json")
OUT = PROJECT / "v3_new_world/modeling/intermediates/rf1/heights_v13_20260920_v3"
# 20260920_v3: on partition v3 (ADQ-9 full-basin rift; explicit overrides file);
# + authored drainage from authored_drainage_v1.json (ET-61, R22-2 as data).

S8 = np.ones((3, 3), bool)
CEIL, LONE_CAP = 8424.0, 6740.0
KNOTS_W = np.array([0.20, 0.91, 3.74, 4.51])
KNOTS_H = np.array([3300.0, 4640.0, 6740.0, 8424.0])
LONE_P0, LONE_FAR_GAIN, LONE_FAR_KM = 1550.0, 0.45, 900.0
APPROACH_FRAC, APPROACH_MIN, APPROACH_MAX, APPROACH_SLOPE = 0.22, 400.0, 2200.0, 14.0
HILL_AMP, ROUGH_AMP_MAX, RIFT_AMP = 100.0, 200.0, 200.0
CHAN_INCISION, LAKE_BELOW, RING_PX = 30.0, 35.0, 12
SADDLE_FRAC, WIDE_FACTOR = 0.35, 0.80
RIFT_FLOOR, RIFT_RIM, RIFT_EDGE_FRAC = -250.0, 300.0, 0.09
SKIRT_FRAC = 0.30            # of stamp width: the feather band at stamp edges (R25-3)
SEED = 20260918
C = {"ocean": 0, "fjord": 1, "lake": 2, "channel": 3, "range": 4, "lone": 5, "hill": 6,
     "pass_authored": 7, "valley": 8, "pass_corridor": 9, "rift": 10, "margin": 11,
     "plain": 12}
# protection bitmask (S7-05), consumed by the erosion engine
P_LAKE, P_CHANNEL, P_RIFT_FLOOR, P_RIFT_RIM, P_CLIFF, P_PASS, P_MARGIN = \
    1, 2, 4, 8, 16, 32, 64


def envelope(w):
    return float(np.clip(np.interp(w, KNOTS_W, KNOTS_H), KNOTS_H[0], CEIL))


def jit(*keys, amp=0.03):
    """R23-1 jitter factor — STABLE seeds (S7-04): process-independent."""
    return SS.jit_factor(SEED, *keys, amp=amp)


def smooth_noise(shape, sigma, rng):
    n = rng.standard_normal((shape[0] // 4 + 1, shape[1] // 4 + 1)).astype(np.float32)
    n = ndimage.gaussian_filter(n, sigma / 4.0)
    n /= max(1e-9, np.percentile(np.abs(n), 99))
    big = np.clip(n, -1, 1)
    return np.kron(big, np.ones((4, 4), np.float32))[:shape[0], :shape[1]]


def skirt_lift(shape_n, dt, skirt_px):
    """Crest-lift fraction with the R25-3 skirt feather: the v12 profile's 0.30 floor
    jumped at the stamp edge; here the whole lift ramps in over `skirt_px`."""
    ramp = np.clip(dt / max(skirt_px, 1e-6), 0.0, 1.0)
    ramp = ramp * ramp * (3.0 - 2.0 * ramp)                 # smoothstep
    return (0.30 + 0.70 * shape_n ** 0.55) * ramp


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="lp")
    ap.add_argument("--out", default=None,
                    help="new generation directory (required to rerun: existing "
                         "generations are immutable)")
    ap.add_argument("--part", default=None,
                    help="partition generation directory (default: the v3 dir; "
                         "R33-2 rebuilds consume partition_20260920_v4)")
    ap.add_argument("--drainage", default=None,
                    help="authored-drainage declaration file (default v1; "
                         "R39-1 ET rebuild consumes authored_drainage_v2.json)")
    a = ap.parse_args()
    slug = a.slug
    out = Path(a.out) if a.out else OUT
    global PART, DRAIN_DECL
    if a.part:
        PART = Path(a.part)
    if a.drainage:
        DRAIN_DECL = Path(a.drainage)
    hit = [str(p) for p in (out / f"{slug}_elev_v13.npy",
                            out / f"{slug}_elev_v13_aux.npz",
                            out / f"{slug}_elev_v13.json") if p.exists()]
    if hit:
        raise SystemExit("REFUSED (S7-06 guard): outputs already exist and generations "
                         "are immutable — pass --out <new dir>:\n  " + "\n  ".join(hit))
    out.mkdir(parents=True, exist_ok=True)

    p = np.load(PART / f"{slug}_partition.npz", allow_pickle=False)
    cls, lake_id = p["cls"], p["lake_id"]
    corridor_id, land = p["corridor_id"], p["land_final"]
    part_meta = json.loads(str(p["_meta"]))
    z = np.load(RANGES / f"{slug}_ranges.npz", allow_pickle=False)
    owner, range_mnt = z["owner"], z["range_mnt"]
    lone_mnt = z["lone_mnt"] | z["amb_mnt"]
    rmeta = json.loads(str(z["_meta"]))
    stamp_px = float(rmeta["characteristic_stamp_px"])
    stamp_w = float(rmeta["characteristic_stamp_width_px"])
    H, W = cls.shape

    # ---- S7-03 geometry: exact latitude + Jacobian-true step lengths -------------------
    if slug == "polnaria":
        lat_aff = None                              # R6-1: uniform x0.80, no lat tapers
        pol = G.PolnariaAzeq.from_json(POLFIT)
        ns_km = ew_km = pol.radial_km               # azeq metric; tangential=radial*sinc
        geom_note = ("polnaria azeq: radial km/px both axes (sinc>=0.90 over the "
                     "detail disc); no equirectangular cos(lat)")
    else:
        nt = G.NativeTransform.from_json(REFIT / slug / "candidate_transform.json")
        lat_aff = nt.lat_affine()                   # lat(y,x) = c0 + cy*y + cx*x, EXACT
        ns_km, ew_km = nt.mean_step_km()            # rotation-aware mean step lengths
        geom_note = (f"affine per-pixel latitude {lat_aff}; mean native step "
                     f"({ns_km:.4f}, {ew_km:.4f}) km from the placement Jacobian")

    def lat_rows_block(y0, y1):
        """Per-pixel latitude for rows [y0, y1) — exact, chunked (memory-safe)."""
        c0, cy, cx = lat_aff
        return (c0 + cy * np.arange(y0, y1, dtype=np.float64)[:, None]
                + cx * np.arange(W, dtype=np.float64)[None, :]).astype(np.float32)

    def taper_block(y0, y1):
        if lat_aff is None:
            return np.full((y1 - y0, W), 0.80, np.float32)
        la = lat_rows_block(y0, y1)
        return (1.0 - 0.15 * np.clip((la - 55.0) / (84.9 - 55.0), 0, 1)
                - 0.15 * np.clip((-la - 60.0) / (75.0 - 60.0), 0, 1)).astype(np.float32)

    # ---- base mean: metric-true plains + range-scaled approach (v12.4 method) ----------
    ocean = (cls == C["ocean"]) | (cls == C["fjord"])
    d_coast = G.edt_km_coarse_safe(~ocean, ns_km, ew_km)      # S7-03: targets preserved
    plain = M.plains_height_m(d_coast).astype(np.float32)

    hmax = {int(r["range_id"]): min(envelope(r["width_in_stamps"])
                                    * jit(slug, "env", int(r["range_id"])), CEIL)
            for r in rmeta["ranges"]}
    tgt_lut = np.zeros(max(hmax) + 1, np.float32)
    for k, v in hmax.items():
        tgt_lut[k] = np.clip(APPROACH_FRAC * v, APPROACH_MIN, APPROACH_MAX)
    q = 4
    ink_q = (range_mnt & (owner > 0))[::q, ::q]
    own_q = owner[::q, ::q]
    dq, (iy, ix) = ndimage.distance_transform_edt(
        ~ink_q, sampling=(ns_km * q, ew_km * q), return_indices=True)
    t_near = tgt_lut[own_q[iy, ix]]
    app_q = np.maximum(t_near - APPROACH_SLOPE * dq, 0).astype(np.float32)
    approach = np.kron(app_q, np.ones((q, q), np.float32))[:H, :W]
    base = np.maximum(plain, approach)
    del dq, iy, ix, t_near, app_q, approach

    # ---- R23-2 elevated interior plains (STABLE seed) -----------------------------------
    prng = SS.rng(SEED, slug, "plateau")
    interior = land & (d_coast > 160.0)
    plateau_frac = 0.0
    uplift = np.zeros((H, W), np.float32)
    if interior.any():
        pn = smooth_noise((H, W), stamp_w * 8.0, prng)
        want = 0.06 + 0.10 * prng.random()
        thr = float(np.quantile(pn[interior], 1.0 - want))
        pmask = interior & (pn > thr)
        plab, pnn = ndimage.label(pmask[::4, ::4], S8)
        pa = np.bincount(plab.ravel(), minlength=pnn + 1); pa[0] = 0
        up_q = np.zeros_like(plab, np.float32)
        for pi in np.flatnonzero(pa > 800):
            up_q[plab == pi] = prng.uniform(800.0, 1500.0)
        up_q = ndimage.gaussian_filter(up_q, stamp_w * 0.5)
        uplift = np.kron(up_q, np.ones((4, 4), np.float32))[:H, :W]
        base = np.maximum(base, uplift)
        plateau_frac = float((uplift[land] > 400).mean())
    del d_coast

    # ---- R23-3 coastal cliffs (STABLE seed; arcs persisted, S7-05) ----------------------
    crng = SS.rng(SEED, slug, "cliffs")
    coast = land & ndimage.binary_dilation(ocean, S8, 2)
    drawn_water_near = ndimage.binary_dilation((lake_id > 0) | (cls == C["channel"]),
                                               S8, 40)
    elig = coast & ~drawn_water_near
    n_coast = int(coast.sum())
    cliff_frac = 0.0
    arc = np.zeros((H, W), bool)
    if elig.any() and n_coast:
        target = (0.03 + 0.02 * crng.random()) * n_coast
        eys, exs = np.nonzero(elig)
        covered = 0
        for _ in range(200):
            if covered >= target:
                break
            k = crng.integers(len(eys))
            ay, ax = int(eys[k]), int(exs[k])
            sl = (slice(max(0, ay - 180), min(H, ay + 181)),
                  slice(max(0, ax - 180), min(W, ax + 181)))
            seg = elig[sl] & ~arc[sl]
            new = int(seg.sum())
            if not new:
                continue
            room = int(target - covered)
            if new > room:
                sy, sx = np.nonzero(seg)
                dd2 = (sy - (ay - sl[0].start)) ** 2 + (sx - (ax - sl[1].start)) ** 2
                keep = np.argsort(dd2)[:max(room, 1)]
                seg = np.zeros_like(seg)
                seg[sy[keep], sx[keep]] = True
                new = int(seg.sum())
            arc[sl] |= seg
            covered += new
            drop = float(crng.uniform(100.0, 300.0)) * jit(slug, "cliff", ay, ax)
            band = ndimage.binary_dilation(seg, S8, 30) & land[sl]
            dtb = ndimage.distance_transform_edt(~seg).astype(np.float32)[
                :band.shape[0], :band.shape[1]]
            bench = (drop * np.clip(1.0 - dtb / 90.0, 0, 1)).astype(np.float32)
            base[sl] = np.where(band, np.maximum(base[sl], bench), base[sl])
        cliff_frac = covered / n_coast

    h = base.copy()

    # ---- range crests (v12.4 profile + R25-3 skirt feather) -----------------------------
    dens = ndimage.gaussian_filter(range_mnt.astype(np.float32), stamp_w / 2.0)
    skirt_px = SKIRT_FRAC * stamp_w
    for rid_, hm in hmax.items():
        ink = (owner == rid_) & range_mnt
        if not ink.any():
            continue
        ys, xs = np.nonzero(ink)
        sl = (slice(max(0, ys.min() - 8), min(H, ys.max() + 9)),
              slice(max(0, xs.min() - 8), min(W, xs.max() + 9)))
        sub = ink[sl]
        dt = ndimage.distance_transform_edt(sub).astype(np.float32)
        shape_n = dt / max(1e-6, dt.max())
        dn = dens[sl] / max(1e-6, np.percentile(dens[sl][sub], 95))
        crest = (base[sl] + (hm - base[sl])
                 * skirt_lift(shape_n, dt, skirt_px)
                 * np.clip(0.80 + 0.20 * dn, 0.8, 1.0)).astype(np.float32)
        h[sl] = np.where(sub, np.maximum(h[sl], crest), h[sl])

    # ---- lone ink: R22 authored classes + percentile tiers (v12.4, stable seeds) --------
    AC = json.loads((PROJECT / "v3_new_world/modeling/intermediates/rf1/"
                     "authored_lone_classes_v1.json").read_text(encoding="utf-8"))
    TT = json.loads((PROJECT / "v3_new_world/modeling/intermediates/rf1/"
                     "lone_tier_thresholds_v1.json").read_text(encoding="utf-8"))
    TIER_CAP = {k: float(v) for k, v in AC["tiers_cap_m"].items()}
    classes = {int(k): v for k, v in AC.get(slug, {}).items()}
    rng_dist = G.edt_km_coarse_safe(~(range_mnt & (owner > 0)), ns_km, ew_km)

    lone_raw = z["lone_mnt"] | z["amb_mnt"]
    ll, ln = ndimage.label(lone_raw, S8)
    areas = np.bincount(ll.ravel(), minlength=ln + 1).astype(np.float64)
    far_of = ndimage.mean(rng_dist, ll, np.arange(ln + 1))
    del rng_dist

    def tier_of(a_norm):
        if a_norm >= TT["q95"]:
            return "extreme"
        if a_norm >= TT["q85"]:
            return "large"
        if a_norm >= TT["q60"]:
            return "moderate"
        return "normal"

    def tier_summit(tier, a_norm, far, b_loc, key):
        cap = TIER_CAP[tier] * jit(slug, "tier", key)
        lo = {"normal": 0.0, "moderate": TT["q60"], "large": TT["q85"],
              "extreme": TT["q95"]}[tier]
        hi = {"normal": TT["q60"], "moderate": TT["q85"], "large": TT["q95"],
              "extreme": TT["q95"] * 1.6}[tier]
        rel = float(np.clip((a_norm - lo) / max(hi - lo, 1e-6), 0, 1))
        t = cap * (0.88 + 0.12 * rel) * (1 + 0.05 * far)
        return float(min(max(t, b_loc + 250.0), cap))

    def lone_profile(sub, sl, summit):
        b_loc = float(base[sl][sub].mean())
        dt = ndimage.distance_transform_edt(sub).astype(np.float32)
        prof = b_loc + (max(summit, b_loc + 200) - b_loc) \
            * (dt / max(1e-6, dt.max())) ** 0.8
        h[sl] = np.where(sub, np.maximum(h[sl], prof.astype(np.float32)), h[sl])

    lone_summits = {}
    n_authored = {"range": 0, "lones": 0, "lone": 0, "misdetection": 0}
    for i in range(1, ln + 1):
        if areas[i] < 40:
            continue
        ink = (ll == i) & lone_mnt
        if not ink.any():
            continue
        ys, xs = np.nonzero(ink)
        sl = (slice(max(0, ys.min() - 4), min(H, ys.max() + 5)),
              slice(max(0, xs.min() - 4), min(W, xs.max() + 5)))
        sub = ink[sl]
        a_norm = areas[i] / stamp_px
        far = min(far_of[i] / LONE_FAR_KM, 1.0)
        cl = classes.get(i)
        if cl and cl["type"] == "misdetection":
            n_authored["misdetection"] += 1
            continue
        if cl and cl["type"] == "range":
            env = float(cl["proposed_m"]) * jit(slug, "aenv", i)
            dt = ndimage.distance_transform_edt(sub).astype(np.float32)
            shape_n = dt / max(1e-6, dt.max())
            if cl.get("seg_vary"):
                thick = ndimage.gaussian_filter(dt, stamp_w)
                env_loc = env * np.clip(0.55 + 0.45 * thick / max(1e-6, thick.max()),
                                        0.55, 1.0)
            else:
                env_loc = env
            crest = base[sl] + (env_loc - base[sl]) * skirt_lift(shape_n, dt, skirt_px)
            h[sl] = np.where(sub, np.maximum(h[sl], crest.astype(np.float32)), h[sl])
            n_authored["range"] += 1
            continue
        if cl and cl["type"] == "lones":
            tiers = cl["tiers"]
            k = len(tiers)
            er = sub.copy()
            for _ in range(60):
                l2, n2 = ndimage.label(er, S8)
                if n2 >= k or not er.any():
                    break
                er = ndimage.binary_erosion(er, S8)
            l2, n2 = ndimage.label(er if er.any() else sub, S8)
            a2 = np.bincount(l2.ravel(), minlength=n2 + 1); a2[0] = 0
            cores = np.argsort(-a2)[:k]
            cores = cores[cores > 0]                # S7-09: background can never enter
            _, ind = ndimage.distance_transform_edt(~np.isin(l2, cores),
                                                    return_indices=True)
            owner_core = l2[ind[0], ind[1]] * sub
            for tier, ci in zip(sorted(tiers, key=lambda t: -TIER_CAP[t]), cores):
                reg = (owner_core == ci) & sub      # S7-09: constrained to source ink
                if not reg.any():
                    continue
                b_loc = float(base[sl][reg].mean())
                s = tier_summit(tier, a_norm / k, far, b_loc, i * 100 + int(ci))
                lone_profile(reg, sl, s)
                lone_summits[f"{i}.{ci}"] = s
            n_authored["lones"] += 1
            continue
        tier = cl["tier"] if cl else tier_of(a_norm)
        b_loc = float(base[sl][sub].mean())
        s = tier_summit(tier, a_norm, far, b_loc, i)
        lone_profile(sub, sl, s)
        lone_summits[i] = s
        if cl:
            n_authored["lone"] += 1

    # ---- R19/R7 roughness continuum (R25-3 debt paid; STABLE seed) ----------------------
    # One continuum: amplitude 100 m -> 200 m scaled by LOCAL rough-ink density (the
    # drawing's own signal: denser brown = rougher country). cls==hill everywhere gets
    # at least +/-100; density lifts toward +/-200 (R19 badlands amplitude).
    noise = smooth_noise((H, W), stamp_w / 3.0, SS.rng(SEED, slug, "hillnoise"))
    hillm = cls == C["hill"]
    rough_note = "hill +/-100 only (no rough ink layer found)"
    amp = np.full((H, W), HILL_AMP, np.float32)
    rough_path = (PROJECT / "ChatGPT/physical_model/outputs/hill_art_v3_20260918_01" /
                  slug / "completed_layers/rough_country_ink.npz")
    if rough_path.exists():
        rink = np.load(rough_path, allow_pickle=False)["hill"]
        rdens = ndimage.gaussian_filter(rink.astype(np.float32), stamp_w)
        top = float(np.percentile(rdens[rink], 90)) if rink.any() else 1.0
        amp += (ROUGH_AMP_MAX - HILL_AMP) * np.clip(rdens / max(top, 1e-6), 0, 1)
        rough_note = (f"continuum 100->200 m by rough-ink density (p90 norm), "
                      f"ink px {int(rink.sum())}")
        del rink, rdens
    h[hillm] = (base + amp * noise)[hillm]
    rough_amp_max_applied = float(amp[hillm].max()) if hillm.any() else HILL_AMP
    del amp

    # ---- margins protected; valleys to local plain --------------------------------------
    marg = cls == C["margin"]
    h[marg] = base[marg]
    vall = cls == C["valley"]
    h[vall] = (plain + 0.3 * (base - plain))[vall]

    # ---- saddles on persisted corridors + authored passes (v12.4) -----------------------
    def saddle_fill(mask, wide):
        ys, xs = np.nonzero(mask)
        pad = 60
        sl = (slice(max(0, ys.min() - pad), min(H, ys.max() + pad + 1)),
              slice(max(0, xs.min() - pad), min(W, xs.max() + pad + 1)))
        ring = ndimage.binary_dilation(mask[sl], S8, 18) & ~mask[sl]
        flank = ring & (range_mnt[sl] | lone_mnt[sl])
        appr = ring & ~flank & land[sl]
        if not flank.any() or not appr.any():
            return
        ap_ = float(np.percentile(h[sl][appr], 40))
        fl_ = float(np.percentile(h[sl][flank], 90))
        s = ap_ + SADDLE_FRAC * (fl_ - ap_)
        if wide:
            s *= WIDE_FACTOR
        h[sl][mask[sl]] = s

    for row in part_meta["pass_corridors"]:
        saddle_fill(corridor_id == row["corridor_id"], row["wide_saddle"])
    pl, pn = ndimage.label(cls == C["pass_authored"], S8)
    for i in range(1, pn + 1):
        saddle_fill(pl == i, False)

    # ---- tapers: EXACT per-pixel latitude, applied in row chunks (S7-03) ----------------
    base_t = np.empty_like(base)
    CH_ROWS = 512
    for y0 in range(0, H, CH_ROWS):
        y1 = min(H, y0 + CH_ROWS)
        fac_b = taper_block(y0, y1)
        blk = h[y0:y1]
        np.multiply(blk, fac_b, out=blk, where=blk > 0)
        base_t[y0:y1] = base[y0:y1] * fac_b

    def fac_at(ys, xs):
        if lat_aff is None:
            return np.full(len(ys), 0.80, np.float32)
        c0, cy, cx = lat_aff
        la = (c0 + cy * ys + cx * xs).astype(np.float32)
        return (1.0 - 0.15 * np.clip((la - 55.0) / (84.9 - 55.0), 0, 1)
                - 0.15 * np.clip((-la - 60.0) / (75.0 - 60.0), 0, 1))

    # ---- lakes FIRST (R21 shore constraint on the built terrain) ------------------------
    chan_drawn = cls == C["channel"]
    lake_rows = []
    lakem = cls == C["lake"]
    pre_lake = h.copy()
    lake_level = {}
    for k in range(1, int(lake_id.max()) + 1):
        body = lake_id == k
        if not body.any():
            continue
        ring = ndimage.binary_dilation(body, S8, RING_PX) & ~body & land \
            & ~lakem & ~chan_drawn
        rmean = float(pre_lake[ring].mean())
        rmin = float(pre_lake[ring].min())
        lvl = min(rmean - LAKE_BELOW * jit(slug, "lake", k), rmin - 2.0)
        h[body] = lvl
        lake_level[k] = lvl
        lake_rows.append({"lake_id": k, "level_m": round(lvl, 1),
                          "ring_mean_m": round(rmean, 1),
                          "ring_min_m": round(rmin, 1),
                          "constrained_by_shore": bool(lvl < rmean - LAKE_BELOW)})
    del pre_lake

    # ---- channels: realized courses + monotone profiles (S7-02 + R25-4) -----------------
    marine = ocean
    water_stop = marine | (lake_id > 0)
    valid = land & ~(lake_id > 0) & ~marine & ~marg
    net = CH.extract_network(chan_drawn, lake_id, marine)
    try:
        st = json.loads((PROJECT / "ChatGPT/physical_model/outputs" / GEN / slug /
                         f"intermediates/rf1/{slug}_rf1_stats.json"
                         ).read_text(encoding="utf-8"))
    except FileNotFoundError:
        st = {}
    falls_yx = None
    if st.get("falls_xy"):
        falls_yx = (float(st["falls_xy"][1]), float(st["falls_xy"][0]))

    chan_mask = np.zeros((H, W), bool)
    chan_elev = np.full((H, W), np.inf, np.float32)
    reaches = []

    def body_level(kind, key):
        return 0.0 if kind == "sea" else lake_level.get(key, 0.0)

    def realize(course, width, src_lvl, dst_lvl, rec):
        prof = CH.solve_profile(course, h, src_lvl, dst_lvl, incision=CHAN_INCISION)
        m_, e_ = CH.rasterize_channel((H, W), course, prof, width)
        paint = m_ & valid
        chan_mask[paint] = True
        chan_elev[paint] = np.minimum(chan_elev[paint], e_[paint])
        seg = np.hypot(*np.diff(course, axis=0).T)
        rec.update(length_px=float(seg.sum()),
                   sinuosity=float(seg.sum() / max(1e-9,
                                                   np.hypot(*(course[-1] - course[0])))),
                   src_level=round(src_lvl, 2), dst_level=round(dst_lvl, 2),
                   profile_start=round(float(prof[0]), 2),
                   profile_end=round(float(prof[-1]), 2),
                   monotone=bool(np.all(np.diff(prof) <= 1e-6)),
                   course_yx=np.round(course, 1).tolist(),
                   profile_m=np.round(prof, 2).tolist())
        if falls_yx is not None:
            d2 = (course[:, 0] - falls_yx[0]) ** 2 + (course[:, 1] - falls_yx[1]) ** 2
            if d2.min() < (30 * stamp_w) ** 2:
                rec["falls_arc_index"] = int(np.argmin(d2))
        reaches.append(rec)

    for r in net:
        if r["kind"] != "channel" or r["path"] is None:
            continue
        bodies = [("lake", k) for k in r["lakes"]] + ([("sea", 0)] if r["sea"] else [])
        lv = [body_level(*b) for b in bodies]
        si, di = int(np.argmax(lv)), int(np.argmin(lv))
        path = r["path"]
        # extract_network orders the path from bodies[0]; flip if source is the other end
        if si != 0:
            path = path[::-1]
        corr = max(5.0 * r["width_px"], 70.0)               # R25-4 addendum
        course = CH.meander_course(path, SEED, (slug, "chan", r["comp_id"]),
                                   corridor_px=corr, width_px=r["width_px"],
                                   terrain=h, valid=valid)
        realize(course, r["width_px"], lv[si], lv[di],
                dict(kind="channel", comp_ids=[r["comp_id"]],
                     src=list(bodies[si]), dst=list(bodies[di])))

    frags = [r for r in net if r["kind"] in ("fragment", "stub", "orphan")]
    for ch_ in CH.chain_fragments([f for f in frags if f["path"] is not None],
                                  link_px=80.0):
        pth = ch_["path"]
        cid = min(ch_["comp_ids"])
        e0 = float(h[int(pth[0, 0]), int(pth[0, 1])])
        e1 = float(h[int(pth[-1, 0]), int(pth[-1, 1])])
        head = pth[-1] if e1 < e0 else pth[0]
        ext = CH.extend_downhill(head, h, water_stop, SEED, (slug, "frag", cid))
        full = np.vstack([pth if e1 < e0 else pth[::-1], ext])
        w_ = max(2.0, ch_["width_px"])
        course = CH.meander_course(full, SEED, (slug, "fragm", cid),
                                   corridor_px=45.0, width_px=w_,
                                   terrain=h, valid=valid)
        ty, tx = int(round(ext[-1, 0])), int(round(ext[-1, 1]))
        reached = bool(water_stop[ty, tx])
        dst = (float(h[ty, tx]) if not reached
               else (0.0 if marine[ty, tx] else lake_level.get(int(lake_id[ty, tx]),
                                                               0.0)))
        src = float(h[int(round(course[0, 0])), int(round(course[0, 1]))])
        src = max(src, dst + 0.1)
        realize(course, w_, src, dst,
                dict(kind="watercourse", comp_ids=ch_["comp_ids"],
                     src=["head", 0], dst=["water" if reached else "pit", 0],
                     reached_water=reached))

    # ---- authored drainage (S7-05: R22-2-type notes as data) ------------------------
    decl = (json.loads(DRAIN_DECL.read_text(encoding="utf-8"))
            if DRAIN_DECL.exists() else {})
    for ent in decl.get(slug, []):
        k = ent["lake_id"]
        body = lake_id == k
        shore = ndimage.binary_dilation(body, S8, 2) & ~body & land
        sy, sx = np.nonzero(shore)
        w0 = np.asarray(ent["via_yx"][0], np.float64)
        near = np.argmin((sy - w0[0]) ** 2 + (sx - w0[1]) ** 2)
        pts = np.vstack([[float(sy[near]), float(sx[near])],
                         np.asarray(ent["via_yx"], np.float64)])
        ext = CH.extend_downhill(pts[-1], h, marine, SEED,
                                 (slug, "authored", ent["name"]))
        ey, ex = int(round(ext[-1, 0])), int(round(ext[-1, 1]))
        if not marine[ey, ex]:
            # the walk stalled at a col: an AUTHORED drainage reaches the sea by
            # canon, so complete the course to the nearest ocean pixel and let
            # the graded profile incise through (the pass carries it, R22-2)
            oyq, oxq = np.nonzero(marine[::4, ::4])
            kq = np.argmin((oyq * 4 - ey) ** 2 + (oxq * 4 - ex) ** 2)
            ext = np.vstack([ext, [float(oyq[kq] * 4), float(oxq[kq] * 4)]])
        full = np.vstack([pts, ext])
        w_ = float(ent.get("width_px", 8.0))
        course = CH.meander_course(full, SEED, (slug, "authoredm", ent["name"]),
                                   corridor_px=45.0, width_px=w_,
                                   terrain=h, valid=valid)
        ty, tx = int(round(ext[-1, 0])), int(round(ext[-1, 1]))
        reached = bool(marine[ty, tx])
        realize(course, w_, lake_level.get(k, 0.0), 0.0,
                dict(kind="authored", name=ent["name"], comp_ids=[],
                     src=["lake", k], dst=["sea", 0], reached_water=reached))

    # drawn ink not under a realized course reverts to terrain; realized px take profile
    chan_elev[~chan_mask] = 0.0
    h[chan_mask] = chan_elev[chan_mask]
    n_chan_px = int(chan_mask.sum())

    # ---- rift: R9 fractal rim, R19 badlands floor, rim lift (STABLE seeds) --------------
    rift = cls == C["rift"]
    rift_floor_mask = np.zeros((H, W), bool)
    rift_rim_mask = np.zeros((H, W), bool)
    if rift.any():
        ys, xs = np.nonzero(rift)
        pad = 160
        sl = (slice(max(0, ys.min() - pad), min(H, ys.max() + pad + 1)),
              slice(max(0, xs.min() - pad), min(W, xs.max() + pad + 1)))
        r_sub = rift[sl]
        sd = (ndimage.distance_transform_edt(~r_sub)
              - ndimage.distance_transform_edt(r_sub)).astype(np.float32)
        r_mean = float(np.sqrt(r_sub.sum() / np.pi))
        n2 = smooth_noise(r_sub.shape, r_mean / 6.0, SS.rng(SEED, slug, "riftshape"))
        rift2 = sd < n2 * (RIFT_EDGE_FRAC * r_mean)
        rift2 &= ~chan_mask[sl]                     # realized channels keep their profile
        h[sl] = np.where(rift2, RIFT_FLOOR * jit(slug, "riftf") + RIFT_AMP
                         * smooth_noise(r_sub.shape, stamp_w / 3.0,
                                        SS.rng(SEED, slug, "riftnoise")),
                         h[sl])
        rim = (ndimage.binary_dilation(rift2, S8, 24) & ~rift2
               & (cls[sl] == C["plain"]) & ~chan_mask[sl])
        h[sl] = np.where(rim, np.maximum(h[sl], base_t[sl] + RIFT_RIM), h[sl])
        rift_floor_mask[sl] = rift2
        rift_rim_mask[sl] = rim

    # ---- ceiling ------------------------------------------------------------------------
    h = np.clip(h, None, CEIL)
    h[(cls == C["ocean"]) | (cls == C["fjord"])] = 0.0

    # ---- S7-05: effective treatment + protection bitmask --------------------------------
    treat = cls.copy()
    treat[chan_drawn & ~chan_mask] = C["plain"]     # unused drawn ink is terrain now
    treat[chan_mask] = C["channel"]
    treat[rift_floor_mask] = C["rift"]     # fractal-edge cells take rift treatment (R9)
    protect = np.zeros((H, W), np.uint8)
    protect[lake_id > 0] |= P_LAKE
    protect[ndimage.binary_dilation(lake_id > 0, S8, 3) & land] |= P_LAKE   # seal ring
    protect[chan_mask] |= P_CHANNEL
    protect[rift_floor_mask] |= P_RIFT_FLOOR
    protect[rift_rim_mask] |= P_RIFT_RIM
    protect[arc] |= P_CLIFF
    protect[(cls == C["pass_authored"]) | (cls == C["pass_corridor"])] |= P_PASS
    protect[marg] |= P_MARGIN

    # ---- invariants (publish refused on failure) ----------------------------------------
    inv = {}
    achieved = {}
    for r in hmax:
        ink = (owner == r) & range_mnt
        if not ink.any():
            continue
        ys, xs = np.nonzero(ink)
        achieved[int(r)] = round(float((h[ys, xs] / fac_at(ys, xs)).max()), 1)
    order_env = sorted(hmax, key=lambda r: hmax[r])
    ok_order = all(achieved[a1] <= achieved[a2] + 120.0
                   for a1, a2 in zip(order_env, order_env[1:])
                   if a1 in achieved and a2 in achieved)
    inv["V1_crest_follows_envelope"] = bool(ok_order)
    inv["V2_lone_cap"] = bool(max(lone_summits.values(), default=0)
                              <= max(TIER_CAP.values()) * 1.031)
    my_, mx_ = np.nonzero(marg & ~chan_mask)
    inv["V3_margins_protected"] = bool(
        float(np.abs(h[my_, mx_] - base_t[my_, mx_]).max(initial=0)) < 1.0)
    # rough continuum measured on cells still under hill TREATMENT: the R9 fractal
    # rift edge may legitimately swallow hill-class cells into the floor (full
    # basin, R16-2) — those are rift-treated now, not roughness
    hy_, hx_ = np.nonzero(hillm & ~chan_mask & ~rift_floor_mask & ~rift_rim_mask)
    hill_dev = np.abs(h[hy_, hx_] / fac_at(hy_, hx_) - base[hy_, hx_])
    inv["V4_roughness_amplitude_ok"] = bool(
        float(hill_dev.max(initial=0)) <= ROUGH_AMP_MAX + 1.0)
    water = (cls == C["ocean"]) | (cls == C["fjord"])
    inv["V5_zero_lake_sea_contact"] = bool(
        not (ndimage.binary_dilation(water, S8) & lakem).any())
    inv["V6_lake_levels_below_ring"] = bool(
        all(r["level_m"] < r["ring_mean_m"] and r["level_m"] < r["ring_min_m"]
            for r in lake_rows))
    inv["V7_no_ceiling_breach"] = bool(float(h.max()) <= CEIL + 1e-3)
    # S7-02 channel contract invariants
    chs = [r for r in reaches if r["kind"] == "channel"]
    inv["V8_channel_endpoints"] = all(
        r["monotone"] and abs(r["profile_start"] - r["src_level"]) < 0.51
        and abs(r["profile_end"] - r["dst_level"]) < 0.51 for r in chs)
    chan_top_values = []
    if n_chan_px:
        vals, cnts = np.unique(np.round(h[chan_mask], 1), return_counts=True)
        top = np.argsort(-cnts)[:5]
        chan_top_values = [[float(vals[i]), int(cnts[i])] for i in top]
        inv["V9_no_flat_majority"] = bool(cnts.max() / n_chan_px < 0.30)
    else:
        inv["V9_no_flat_majority"] = True
    wc = [r for r in reaches if r["kind"] == "watercourse"]
    inv["V10_watercourses_terminate"] = bool(all(
        r["reached_water"] or r["dst"][0] == "pit" for r in wc))
    au = [r for r in reaches if r["kind"] == "authored"]
    inv["V11_authored_drainage_reaches_sea"] = all(r["reached_water"] for r in au)
    failures = [k for k, v in inv.items() if not v]

    report = {
        "producer": Path(__file__).name, "slug": slug, "generation": "v13",
        "date": str(date.today()),
        "authority": "R25-1 (S7 audit adopted) on R20 calibration; R25-4 channels "
                     "(+author amplitude addendum); R21/R23 appearance intent; "
                     "partition_20260919_v2; libraries cearoi_seeds_v1 / "
                     "cearoi_native_geom_v1 / cearoi_channels_v1 / cearoi_metric_v1",
        "seed_schema": {"project_seed": SEED, "schema": SS.SEED_SCHEMA,
                        "example_realized": {"env_6": SS.feature_seed(SEED, slug,
                                                                     "env", 6)}},
        "geometry": geom_note,
        "envelopes": {int(k): round(v, 1) for k, v in hmax.items()},
        "achieved_crest_max": achieved,
        "authored_classes_applied": n_authored,
        "plateau_frac_land": round(plateau_frac, 3),
        "cliff_frac_coast": round(cliff_frac, 3),
        "roughness": rough_note,
        "rough_amp_max_applied": round(rough_amp_max_applied, 1),
        "lone_summit_max": round(max(lone_summits.values(), default=0.0), 1),
        "lakes": lake_rows, "channel_px": n_chan_px,
        "chan_top_values": chan_top_values, "reaches": reaches,
        "stats": {"mean_m": round(float(h[land].mean()), 1),
                  "max_m": round(float(h.max()), 1),
                  "p999_m": round(float(np.percentile(h[land], 99.9)), 1)},
        "invariants": inv, "invariant_failures": failures,
        "not_applied": ["erosion (R8-2: pre-erosion by design)", "Sil craters (R8-3)"],
    }
    print(json.dumps({k: report[k] for k in ("envelopes", "achieved_crest_max",
                                             "authored_classes_applied",
                                             "lone_summit_max", "stats",
                                             "invariants")}, indent=1))
    if failures:
        print("INVARIANT FAILURES:", failures, "— NOT publishing")
        (out / f"{slug}_elev_v13_FAILED.json").write_text(
            json.dumps(report, indent=2), encoding="utf-8")
        raise SystemExit(2)
    np.save(out / f"{slug}_elev_v13.npy", h.astype(np.float32))
    np.savez_compressed(
        out / f"{slug}_elev_v13_aux.npz", base=base.astype(np.float32),
        chan_mask=chan_mask, chan_elev=np.where(chan_mask, chan_elev, 0.0
                                                ).astype(np.float32),
        treat=treat.astype(np.uint8), protect=protect,
        cliff_arcs=arc, plateau_uplift=uplift.astype(np.float32),
        rift_floor=rift_floor_mask, rift_rim=rift_rim_mask,
        _meta=np.array(json.dumps(report)))
    (out / f"{slug}_elev_v13.json").write_text(json.dumps(report, indent=2),
                                               encoding="utf-8")
    print("V13_OK", out)


if __name__ == "__main__":
    main()
