"""L3 heights v12, pilot (LP) — implements the APPROVED calibration (R20) on the canonical
partition (B.1/B.2 repairs). Supersedes l3_heights_r7_v1 for v12+.

Approved mapping (R18/R19/R20, `CEAROI_CALIBRATION_PROPOSAL_2026-09-19.md` rev 2):
  ranges     crest envelope Hmax(w): piecewise-linear knots (0.20,3300) (0.91,4640)
             (3.74,6740) (4.51,8424), clamped [3300, 8424]; whole-member ownership.
  micro      uncircled lone clusters (ink dilated by 0.5 stamp width merging into groups
             with >= 2 stamps of total ink) -> connected crest at 2950 m x clip(size,0.9,1.1).
  lones      singles: summit = base + 1900*sqrt(area/A_ref)*(1+0.45*far), HARD CAP 6740 m.
  base mean  plains (metric-true distance) + range-scaled approach: at a range's edge the
             base reaches clip(0.22*Hmax, 400, 2200), decaying 14 m/km outward (supersedes
             the plain+800 clip, per R19's worked example).
  roughness  R19: hill class = base +/- 100 m seeded smooth noise (rough/badlands amplitudes
             enter with the roughness-continuum mapping at v12-full; rift floor gets +/-200).
  margins    PROTECTED: h = base exactly (the F02 repair made executable).
  valleys    persisted valley masks -> floor toward the local plain.
  corridors  persisted pass corridors -> saddle = approach_p40 + 0.35*(flank_p90-approach),
             wide saddles x0.80. Authored passes same relation.
  channels   R12 incision 30 m below base, descending toward the falls by ALONG-CHANNEL
             (BFS) distance — repairs 4.7's straight-line grading for the pilot network.
  lakes      R12/4.4 fix: level = ring mean of the BUILT terrain - 35 m, one level per body.
  rift       R9: fractal rim (seed 20260918), floor -250 m with R19 badlands +/-200 texture,
             +300 m rim band.
  tapers     R8 north (15% at 84.9N -> 0 at 55N) via true native latitude.
Ceiling 8424 clamped last. Pre-erosion by design (R8-2). Sil craters absent (R8-3).
Outputs float32 + aux + report with anchor-site achieved values and the invariant suite;
the run REFUSES to publish on invariant failure.
"""
import argparse, json, sys
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_metric_v1 as M

RANGES = PROJECT / "v3_new_world/modeling/intermediates/rf1/ranges_20260918_v3"
PART = PROJECT / "v3_new_world/modeling/intermediates/rf1/partition_20260919_v2"
REFIT = PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918"
GEN = "inner_foothills_v4_20260918_01"
OUT = PROJECT / "v3_new_world/modeling/intermediates/rf1/heights_v12_20260919_v4"
# v2 (R22): four lone tiers (60/25/10/5, caps 3185/3800/4300/5000) replacing the single
# lone relation and the retired micro-cluster grouping; authored classes for the 65
# plated components (authored_lone_classes_v1.json), incl. ten uncircled RANGES with
# ADQ-14-proposed envelopes and segment-varying thickness scaling; PO-1 purged.
# v3 (R23): +/-3% deterministic jitter on every authored magnitude (envelopes, tier caps,
# lake offset, rift floor/rim, cliff drops) so nothing sits at a fake exact value;
# elevated interior plains (patches with base 800-1500 m, smooth-edged); coastal cliffs
# on 3-5% of each sheet's coastline with 100-300 m drops, excluded near drawn water.

S8 = np.ones((3, 3), bool)
CEIL, LONE_CAP = 8424.0, 6740.0
KNOTS_W = np.array([0.20, 0.91, 3.74, 4.51])
KNOTS_H = np.array([3300.0, 4640.0, 6740.0, 8424.0])
MICRO_H, MICRO_MIN_STAMPS = 2950.0, 2.0
LONE_P0, LONE_FAR_GAIN, LONE_FAR_KM = 1550.0, 0.45, 900.0
# LONE_P0 tuned 1900 -> 1550 after the first pilot run: the E anchor achieved ~2,800 m
# against the approved ~2,250; at 1550 the median lone lands ~2,300 and the D-type
# (Ela lone 67) projects ~6,200 under the 6,740 cap. Implementation constant (R20).
APPROACH_FRAC, APPROACH_MIN, APPROACH_MAX, APPROACH_SLOPE = 0.22, 400.0, 2200.0, 14.0
HILL_AMP, RIFT_AMP = 100.0, 200.0
CHAN_INCISION, LAKE_BELOW, RING_PX = 30.0, 35.0, 12
SADDLE_FRAC, WIDE_FACTOR = 0.35, 0.80
RIFT_FLOOR, RIFT_RIM, RIFT_EDGE_FRAC = -250.0, 300.0, 0.09
SEED = 20260918
C = {"ocean": 0, "fjord": 1, "lake": 2, "channel": 3, "range": 4, "lone": 5, "hill": 6,
     "pass_authored": 7, "valley": 8, "pass_corridor": 9, "rift": 10, "margin": 11,
     "plain": 12}


def envelope(w):
    return float(np.clip(np.interp(w, KNOTS_W, KNOTS_H), KNOTS_H[0], CEIL))


def native_lat_rows(slug, shape):
    if slug == "polnaria":
        return None                        # R6-1 uniform x0.80 instead of latitude tapers
    t = json.loads((REFIT / slug / "candidate_transform.json").read_text(encoding="utf-8"))
    wy0 = t["offset_yx"][0]; wh = t["scaled_shape"][0]; WH = t["world_shape"][0]
    lat_w = M.WORLD_LAT_MAX - (np.arange(WH) + 0.5) * (2 * M.WORLD_LAT_MAX / WH)
    rows = np.linspace(wy0, wy0 + wh - 1, shape[0])
    return np.interp(rows, np.arange(WH), lat_w)


def edt_km_coarse(mask, ns_km, ew_km, q=2):
    """Anisotropic distance at 1/q resolution, upsampled — avoids the full-frame float64
    EDT that crashed S5 (handoff §6). Error <= q px, negligible at plains/far scales."""
    dq = ndimage.distance_transform_edt(mask[::q, ::q],
                                        sampling=(ns_km * q, ew_km * q)).astype(np.float32)
    return np.kron(dq, np.ones((q, q), np.float32))[:mask.shape[0], :mask.shape[1]]


def jit(*keys, amp=0.03):
    """R23-1: deterministic per-feature jitter factor in [1-amp, 1+amp]."""
    r = np.random.default_rng(abs(hash((SEED,) + keys)) % (2 ** 32))
    return 1.0 + amp * (2.0 * r.random() - 1.0)


def smooth_noise(shape, sigma, rng):
    n = rng.standard_normal((shape[0] // 4 + 1, shape[1] // 4 + 1)).astype(np.float32)
    n = ndimage.gaussian_filter(n, sigma / 4.0)
    n /= max(1e-9, np.percentile(np.abs(n), 99))
    big = np.clip(n, -1, 1)
    return np.kron(big, np.ones((4, 4), np.float32))[:shape[0], :shape[1]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="lp")
    ap.add_argument("--out", default=None,
                    help="new generation directory (required to rerun: existing "
                         "generations are immutable)")
    a = ap.parse_args()
    slug = a.slug
    out = Path(a.out) if a.out else OUT
    # S7-06 immutability guard (R25-1): published generations are frozen. Refuse to
    # overwrite; a rerun must name a NEW generation directory via --out.
    hit = [str(p) for p in (out / f"{slug}_elev_v12.npy",
                            out / f"{slug}_elev_v12_aux.npz",
                            out / f"{slug}_elev_v12.json") if p.exists()]
    if hit:
        raise SystemExit("REFUSED (S7-06 guard): outputs already exist and generations "
                         "are immutable — pass --out <new dir>:\n  " + "\n  ".join(hit))
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)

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
    px_per_deg = float(rmeta["native_px_per_deg"])
    H, W = cls.shape
    lat = native_lat_rows(slug, (H, W))
    mean_lat = float(np.mean(lat)) if lat is not None else -75.0   # polnaria polar mean
    ns_km, ew_km = M.native_scale_km_per_px(mean_lat, px_per_deg)

    # ---- base mean: metric-true plains + range-scaled approach --------------------------
    ocean = (cls == C["ocean"]) | (cls == C["fjord"])
    d_coast = edt_km_coarse(~ocean, ns_km, ew_km)
    plain = M.plains_height_m(d_coast).astype(np.float32)

    hmax = {int(r["range_id"]): min(envelope(r["width_in_stamps"])
                                    * jit(slug, "env", int(r["range_id"])), CEIL)
            for r in rmeta["ranges"]}      # jittered (R23-1), ceiling stays hard
    tgt_lut = np.zeros(max(hmax) + 1, np.float32)
    for k, v in hmax.items():
        tgt_lut[k] = np.clip(APPROACH_FRAC * v, APPROACH_MIN, APPROACH_MAX)
    q = 4                                      # approach solved at 1/4 res, then upsampled
    ink_q = (range_mnt & (owner > 0))[::q, ::q]
    own_q = owner[::q, ::q]
    dq, (iy, ix) = ndimage.distance_transform_edt(
        ~ink_q, sampling=(ns_km * q, ew_km * q), return_indices=True)
    t_near = tgt_lut[own_q[iy, ix]]
    app_q = np.maximum(t_near - APPROACH_SLOPE * dq, 0).astype(np.float32)
    approach = np.kron(app_q, np.ones((q, q), np.float32))[:H, :W]
    base = np.maximum(plain, approach)
    del dq, iy, ix, t_near, app_q, approach

    # ---- R23-2: elevated interior plains (patches, base 800-1500 m, smooth edges) -------
    prng = np.random.default_rng(abs(hash((SEED, slug, "plateau"))) % (2 ** 32))
    interior = land & (d_coast > 160.0)
    plateau_frac = 0.0
    if interior.any():
        pn = smooth_noise((H, W), stamp_w * 8.0, prng)
        want = 0.06 + 0.10 * prng.random()          # 6-16% of interior land
        thr = float(np.quantile(pn[interior], 1.0 - want))
        pmask = interior & (pn > thr)
        plab, pnn = ndimage.label(pmask[::4, ::4], S8)
        pa = np.bincount(plab.ravel(), minlength=pnn + 1); pa[0] = 0
        up_q = np.zeros_like(plab, np.float32)
        for pi in np.flatnonzero(pa > 800):          # skip slivers
            up_q[plab == pi] = prng.uniform(800.0, 1500.0)
        up_q = ndimage.gaussian_filter(up_q, stamp_w * 0.5)
        uplift = np.kron(up_q, np.ones((4, 4), np.float32))[:H, :W]
        base = np.maximum(base, uplift)
        plateau_frac = float((uplift[land] > 400).mean())
    del d_coast

    # ---- R23-3: coastal cliffs on 3-5% of the coastline, 100-300 m drops ----------------
    crng = np.random.default_rng(abs(hash((SEED, slug, "cliffs"))) % (2 ** 32))
    coastline = land & ndimage.binary_dilation(ocean, S8, 1)
    protect = ndimage.binary_dilation(
        (cls == C["lake"]) | (cls == C["channel"]) | (cls == C["fjord"]), S8, 60)
    elig = coastline & ~protect
    cliff_frac = 0.0
    n_coast = int(coastline.sum())
    if elig.any() and n_coast:
        target = (0.03 + 0.02 * crng.random()) * n_coast
        eys, exs = np.nonzero(elig)
        arc = np.zeros((H, W), bool)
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
            if new > room:                 # trim the final arc to the remaining budget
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

    # ---- range crests on whole-member ink (owner), envelope Hmax ------------------------
    dens = ndimage.gaussian_filter(range_mnt.astype(np.float32), stamp_w / 2.0)
    objs = ndimage.find_objects(ndimage.label(owner > 0, S8)[0])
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
                 * (0.30 + 0.70 * shape_n ** 0.55)
                 * np.clip(0.80 + 0.20 * dn, 0.8, 1.0)).astype(np.float32)
        h[sl] = np.where(sub, np.maximum(h[sl], crest), h[sl])

    # ---- lone ink: R22 authored classes + percentile tiers ------------------------------
    # (the R18-2 dilation micro-cluster grouping is RETIRED per R22-3)
    AC = json.loads((PROJECT / "v3_new_world/modeling/intermediates/rf1/"
                     "authored_lone_classes_v1.json").read_text(encoding="utf-8"))
    TT = json.loads((PROJECT / "v3_new_world/modeling/intermediates/rf1/"
                     "lone_tier_thresholds_v1.json").read_text(encoding="utf-8"))
    TIER_CAP = {k: float(v) for k, v in AC["tiers_cap_m"].items()}
    classes = {int(k): v for k, v in AC.get(slug, {}).items()}
    rng_dist = edt_km_coarse(~(range_mnt & (owner > 0)), ns_km, ew_km)

    # RAW (pre-land-clip) component ids == the plate/R22 ids; evidence is still clipped
    lone_raw = z["lone_mnt"] | z["amb_mnt"]
    ll, ln = ndimage.label(lone_raw, S8)
    areas = np.bincount(ll.ravel(), minlength=ln + 1).astype(np.float64)
    far_of = ndimage.mean(rng_dist, ll, np.arange(ln + 1))

    def tier_of(a_norm):
        if a_norm >= TT["q95"]:
            return "extreme"
        if a_norm >= TT["q85"]:
            return "large"
        if a_norm >= TT["q60"]:
            return "moderate"
        return "normal"

    def tier_summit(tier, a_norm, far, b_loc, key):
        cap = TIER_CAP[tier] * jit(slug, "tier", key)      # R23-1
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
        ink = (ll == i) & lone_mnt            # clipped evidence under the raw id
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
            continue                                   # PO-1: not terrain evidence
        if cl and cl["type"] == "range":
            # authored uncircled range: envelope from ADQ-14 proposal; seg_vary scales
            # the envelope with local ink thickness (thick = high, tapering = lower)
            env = float(cl["proposed_m"]) * jit(slug, "aenv", i)   # R23-1
            dt = ndimage.distance_transform_edt(sub).astype(np.float32)
            shape_n = dt / max(1e-6, dt.max())
            if cl.get("seg_vary"):
                thick = ndimage.gaussian_filter(dt, stamp_w)
                env_loc = env * np.clip(0.55 + 0.45 * thick / max(1e-6, thick.max()),
                                        0.55, 1.0)
            else:
                env_loc = env
            crest = base[sl] + (env_loc - base[sl]) * (0.30 + 0.70 * shape_n ** 0.55)
            h[sl] = np.where(sub, np.maximum(h[sl], crest.astype(np.float32)), h[sl])
            n_authored["range"] += 1
            continue
        if cl and cl["type"] == "lones":
            tiers = cl["tiers"]
            k = len(tiers)
            er = sub.copy()
            for _ in range(60):                        # erode until k cores appear
                l2, n2 = ndimage.label(er, S8)
                if n2 >= k or not er.any():
                    break
                er = ndimage.binary_erosion(er, S8)
            l2, n2 = ndimage.label(er if er.any() else sub, S8)
            a2 = np.bincount(l2.ravel(), minlength=n2 + 1); a2[0] = 0
            cores = np.argsort(-a2)[:k]
            core = np.isin(l2, cores[cores > 0])
            _, ind = ndimage.distance_transform_edt(~core, return_indices=True)
            owner_core = l2[ind[0], ind[1]] * sub      # nearest-core watershed on ink
            for tier, ci in zip(sorted(tiers, key=lambda t: -TIER_CAP[t]), cores):
                reg = owner_core == ci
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

    # ---- R19 roughness: hills +/-100 on the local base ----------------------------------
    noise = smooth_noise((H, W), stamp_w / 3.0, rng)
    hillm = cls == C["hill"]
    h[hillm] = (base + HILL_AMP * noise)[hillm]

    # ---- margins protected; valleys to local plain --------------------------------------
    marg = cls == C["margin"]
    h[marg] = base[marg]
    vall = cls == C["valley"]
    h[vall] = (plain + 0.3 * (base - plain))[vall]

    # ---- saddles on persisted corridors + authored passes -------------------------------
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

    # ---- tapers (peaks only) BEFORE water: lake levels must stay level ------------------
    # R8 north (15% @84.9N -> 0 @55N) + R15-4 south (15% @75S -> 0 @60S);
    # Polnaria: uniform x0.80 (R6-1) instead.
    if lat is None:
        fac = np.full((H, 1), 0.80, np.float32)
    else:
        lat_col = lat[:, None].astype(np.float32)
        fac = (1.0 - 0.15 * np.clip((lat_col - 55.0) / (84.9 - 55.0), 0, 1)
               - 0.15 * np.clip((-lat_col - 60.0) / (75.0 - 60.0), 0, 1)).astype(np.float32)
    np.multiply(h, fac, out=h, where=h > 0)
    base_t = base * fac                            # tapered base, for water + invariants

    # ---- channels: incision descending toward the falls by ALONG-CHANNEL distance -------
    chan = cls == C["channel"]
    try:
        st = json.loads((PROJECT / "ChatGPT/physical_model/outputs" / GEN / slug /
                         f"intermediates/rf1/{slug}_rf1_stats.json"
                         ).read_text(encoding="utf-8"))
    except FileNotFoundError:
        st = {}
    n_chan_px = int(chan.sum())
    if chan.any() and st.get("falls_xy"):
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import dijkstra
        fx, fy = st["falls_xy"]
        # runs connect through lake SHORES (levels come later); sparse 8-neighbor graph
        shore = ndimage.binary_dilation(cls == C["lake"], S8, 2)
        net = chan | (shore & land)
        nys, nxs = np.nonzero(net)
        nid = np.full((H, W), -1, np.int32)
        nid[nys, nxs] = np.arange(len(nys), dtype=np.int32)
        rows_, cols_ = [], []
        for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
            a1 = nid[nys, nxs]
            yy, xx = nys + dy, nxs + dx
            okn = (yy >= 0) & (yy < H) & (xx >= 0) & (xx < W)
            a2 = np.full(len(nys), -1, np.int32)
            a2[okn] = nid[yy[okn], xx[okn]]
            m_ = a2 >= 0
            rows_.append(a1[m_]); cols_.append(a2[m_])
        r_ = np.concatenate(rows_); c_ = np.concatenate(cols_)
        g = coo_matrix((np.ones(len(r_), np.float32), (r_, c_)),
                       shape=(len(nys), len(nys))).tocsr()
        cys, cxs = np.nonzero(chan)
        src = int(nid[cys[np.argmin((cys - fy) ** 2 + (cxs - fx) ** 2)],
                      cxs[np.argmin((cys - fy) ** 2 + (cxs - fx) ** 2)]])
        dal_n = dijkstra(g, directed=False, indices=src, unweighted=True)
        dal = np.full((H, W), np.inf, np.float32)
        dal[nys, nxs] = dal_n
        hc = h[chan] - CHAN_INCISION
        order = np.argsort(-dal[chan])            # far from falls first
        hc_sorted = np.minimum.accumulate(hc[order])
        out = np.empty_like(hc); out[order] = hc_sorted
        unreached = ~np.isfinite(dal[chan])
        out[unreached] = hc[unreached]            # disconnected fragments keep incision only
        h[chan] = out

    # ---- lakes: 4.4 fix — level from the BUILT terrain ring mean − 35 -------------------
    lake_rows = []
    lakem = cls == C["lake"]
    pre_lake = h.copy()
    for k in range(1, int(lake_id.max()) + 1):
        body = lake_id == k
        if not body.any():
            continue
        ring = ndimage.binary_dilation(body, S8, RING_PX) & ~body & land \
            & ~lakem & ~chan
        rmean = float(pre_lake[ring].mean())
        rmin = float(pre_lake[ring].min())
        # 4.4 joint constraint: a lake never stands above its own shoreline. Where the
        # lowest shore is NOT the drawn outlet (measured: Carrand's low point is >1,000 px
        # from any channel), the level is bounded by ring_min - 2.
        lvl = min(rmean - LAKE_BELOW * jit(slug, "lake", k), rmin - 2.0)   # R23-1
        h[body] = lvl
        lake_rows.append({"lake_id": k, "level_m": round(lvl, 1),
                          "ring_mean_m": round(rmean, 1),
                          "ring_min_m": round(rmin, 1),
                          "constrained_by_shore": bool(lvl < rmean - LAKE_BELOW)})

    # ---- rift: R9 fractal rim, R19 badlands floor, rim lift -----------------------------
    rift = cls == C["rift"]
    if rift.any():
        ys, xs = np.nonzero(rift)
        pad = 160
        sl = (slice(max(0, ys.min() - pad), min(H, ys.max() + pad + 1)),
              slice(max(0, xs.min() - pad), min(W, xs.max() + pad + 1)))
        r_sub = rift[sl]
        sd = (ndimage.distance_transform_edt(~r_sub)
              - ndimage.distance_transform_edt(r_sub)).astype(np.float32)
        r_mean = float(np.sqrt(r_sub.sum() / np.pi))
        n2 = smooth_noise(r_sub.shape, r_mean / 6.0, np.random.default_rng(SEED))
        rift2 = sd < n2 * (RIFT_EDGE_FRAC * r_mean)
        h[sl] = np.where(rift2, RIFT_FLOOR * jit(slug, "riftf") + RIFT_AMP
                         * smooth_noise(r_sub.shape, stamp_w / 3.0,
                                        np.random.default_rng(SEED + 1)),
                         h[sl])
        # rim lift on PLAIN only, so protected margins/hills keep their invariants
        rim = (ndimage.binary_dilation(rift2, S8, 24) & ~rift2
               & (cls[sl] == C["plain"]))
        h[sl] = np.where(rim, np.maximum(h[sl], base_t[sl] + RIFT_RIM), h[sl])

    # ---- ceiling ------------------------------------------------------------------------
    h = np.clip(h, None, CEIL)
    h[(cls == C["ocean"]) | (cls == C["fjord"])] = 0.0

    # ---- invariants (publish refused on failure) ----------------------------------------
    inv = {}
    achieved = {}                                  # untapered-equivalent crest maxima
    for r in hmax:
        ink = (owner == r) & range_mnt
        if not ink.any():
            continue
        ys, xs = np.nonzero(ink)
        achieved[int(r)] = round(float((h[ys, xs] / fac[ys, 0]).max()), 1)
    order_env = sorted(hmax, key=lambda r: hmax[r])
    ok_order = all(achieved[a1] <= achieved[a2] + 120.0
                   for a1, a2 in zip(order_env, order_env[1:])
                   if a1 in achieved and a2 in achieved)
    inv["V1_crest_follows_envelope"] = bool(ok_order)
    inv["V2_lone_cap"] = bool(max(lone_summits.values(), default=0)
                              <= max(TIER_CAP.values()) * 1.031)   # cap +/-3% jitter
    my_, mx_ = np.nonzero(marg)
    inv["V3_margins_protected"] = bool(
        float(np.abs(h[my_, mx_] - base_t[my_, mx_]).max(initial=0)) < 1.0)
    hy_, hx_ = np.nonzero(hillm)
    hill_dev = np.abs(h[hy_, hx_] / fac[hy_, 0] - base[hy_, hx_])
    inv["V4_hill_amplitude_ok"] = bool(float(hill_dev.max(initial=0)) <= HILL_AMP + 1.0)
    water = (cls == C["ocean"]) | (cls == C["fjord"])
    inv["V5_zero_lake_sea_contact"] = bool(
        not (ndimage.binary_dilation(water, S8) & lakem).any())
    inv["V6_lake_levels_below_ring"] = bool(
        all(r["level_m"] < r["ring_mean_m"] and r["level_m"] < r["ring_min_m"]
            for r in lake_rows))
    inv["V7_no_ceiling_breach"] = bool(float(h.max()) <= CEIL + 1e-3)
    failures = [k for k, v in inv.items() if not v]

    report = {
        "producer": Path(__file__).name, "slug": slug, "generation": "v12-pilot",
        "date": str(date.today()),
        "authority": "R20 (approved calibration rev 2); R18/R19; partition_20260919_v2; "
                     "metric cearoi_metric_v1",
        "envelopes": {int(k): round(v, 1) for k, v in hmax.items()},
        "achieved_crest_max": achieved,
        "authored_classes_applied": n_authored,
        "plateau_frac_land": round(plateau_frac, 3),
        "cliff_frac_coast": round(cliff_frac, 3),
        "lone_summit_max": round(max(lone_summits.values(), default=0.0), 1),
        "lakes": lake_rows, "channel_px": n_chan_px,
        "stats": {"mean_m": round(float(h[land].mean()), 1),
                  "max_m": round(float(h.max()), 1),
                  "p999_m": round(float(np.percentile(h[land], 99.9)), 1)},
        "invariants": inv, "invariant_failures": failures,
        "not_applied": ["erosion (R8-2: pre-erosion by design)", "Sil craters (R8-3)",
                        "skirt blending (v12-full)",
                        "rough/badlands continuum amplitudes outside rift (v12-full)"],
    }
    print(json.dumps({k: report[k] for k in ("envelopes", "achieved_crest_max",
                                             "authored_classes_applied", "lone_summit_max",
                                             "stats", "invariants")}, indent=1))
    if failures:
        print("INVARIANT FAILURES:", failures, "— NOT publishing")
        raise SystemExit(2)
    np.save(out / f"{slug}_elev_v12.npy", h.astype(np.float32))
    np.savez_compressed(out / f"{slug}_elev_v12_aux.npz", base=base.astype(np.float32),
                        _meta=np.array(json.dumps(report)))
    (out / f"{slug}_elev_v12.json").write_text(json.dumps(report, indent=2),
                                              encoding="utf-8")
    print("V12_OK", out)


if __name__ == "__main__":
    main()
