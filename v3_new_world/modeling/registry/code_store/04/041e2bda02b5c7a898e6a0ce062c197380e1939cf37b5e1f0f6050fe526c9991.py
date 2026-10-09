#!/usr/bin/env python3
"""
c1_fjord_regions_v5.py -- v4 + --axis spine (R125-2): Kal Torith's L-shaped fjord district takes the R94
centre-to-ends profile ALONG ITS COAST instead of one straight PCA/snap axis. Per district: smooth its land
mask (gaussian, --spine-smooth-km, default 150 km, threshold 0.5, clipped back to the district), a scipy-only
skeleton (no skimage installed: the distance-transform ridge, EDT local maxima by 3x3 non-max suppression),
the largest connected component, its longest path by a two-pass BFS (unweighted hops, 8-connected -- the tree
diameter), parametrized by physical arc length (km, the sheet's mean native step, as v4 already does for its
own close_km/merge_km/taper_km distances). t for every district cell = its nearest spine point's arc-length
position, rescaled so the spine's midpoint (half the total length) is t = 0 and its two ends are t = +-1; w
and everything else are unchanged from v4. --axis snap/pca/ew/ns unaffected; no --axis spine = v4 bit-exact.

c1_fjord_regions_v4.py -- v3 + --districts <npz> (R122-1): the author's confirmed fjord districts (one uint8
label array per sheet, key = slug; rf1/fjord_districts_<date>_v1/fjord_districts.npz) ARE the fjord-country ground.
Each present district label becomes its own region (no MERGE_KM, no MIN_KM2 drop, no --close-km/--wobble: the
outlines are already closed filled polygons); axis / t / w are computed per district exactly as v3 per region. The
npz (region, t, w) format is unchanged, so Stage C / driver / Stage E consume it unchanged. No --districts = v3
bit-exact. PROJECT also honours $CEAROI_PROJECT when set (unset == parents[3]).

c1_fjord_regions_v3.py -- v2 with the extension as ITS OWN region (max id + 1: its own Stage C fit groups) and a
lake-shore taper on its w (x smoothstep(geodesic distance to the nearest lake / --extend-lake-km 30)). No --extend = v1.

c1_fjord_regions_v2.py -- v1 + --extend <regions file> <region id> [--extend-taper-km 150] (R103-1): a bound rough-country
region's province cores join the nearest fjord region as its tail at the R94 ends level (|t| = 1), w = 1 on the cores and
a geodesic smoothstep taper over land beyond them; v1's region cells unchanged. No --extend = v1 bit-for-bit.

c1_fjord_regions_v1.py -- R94: the FJORD REGIONS of a sheet, the ground the fjord upland is raised on ("a higher uplifted
center, sloping away to the east and west (or north and south as the coast indicates)", the author 2026-09-25).

    python c1_fjord_regions_v1.py --slug lp --out <new dir> [--zone <fjord_zone npz>] [--centre geometric|terrain]

Region ground: the fjord-coast district blocks (district loader, purpose terrain, class 8 = D15 fjord coast) on land,
or a confirmed fjord zone (--zone, e.g. Kethara's R90-3 band). Blocks within MERGE_KM of each other form one region;
regions under MIN_KM2 are dropped. Per region:
  axis    the principal axis of the region's land (PCA in km, local cell metric) -- the along-coast direction; its
          bearing is reported (0 = N, 90 = E);
  t       position along the axis, -1 .. +1 between the 1st and 99th percentiles of the projections; the centre t = 0
          is the geometric midpoint (--centre geometric) or the terrain-indication-weighted centre (--centre terrain:
          the 80-km density of drawn stamps, R89-2's rule for Kethara);
  w       the inland taper: smoothstep(distance to non-region LAND / TAPER_KM) -- the upland fades into neighbouring
          non-fjord ground (coasts and sheet edges do not taper).
Outputs <slug>_fjord_regions.npz (region uint8, t float32, w float32), fjord_regions.json, a plate.
"""
import argparse
import json
from collections import deque
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree

import cearoi_districts_loader_v1 as DL
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G
import cearoi_erosion_v6 as E5
import cearoi_sheet_geom_v2 as SG
import cearoi_noise_v1 as NZ

import os as _os
PROJECT = Path(_os.environ["CEAROI_PROJECT"]) if _os.environ.get("CEAROI_PROJECT") else Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
BLOCK = 96
MERGE_KM, MIN_KM2, TAPER_KM = 100.0, 20000.0, 100.0
PARTS = {"lp": "partition_20260924_v17d_lp", "ela_tarem": "partition_20260925_v17e_ela_tarem",
         "polnaria": "partition_20260925_v17e_polnaria", "kal_ushar": "partition_20260925_v17e_kal_ushar",
         "sironia": "partition_20260924_v17b_sironia"}


def smoothstep(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def _v5_zhang_suen(img, max_iter=500):
    """v5 (R125-2): classic Zhang-Suen morphological thinning (parallel/vectorised form), numpy+scipy only (no
    skimage: checked absent on this host). Reduces a connected blob to an 8-connected 1-pixel-wide skeleton that
    preserves its topology -- robust where a bare local-maxima-of-the-distance-transform ridge fragments into
    disconnected points on an elongated, width-varying strip (measured: see the builder report)."""
    img = img.astype(np.uint8)
    Hh, Ww = img.shape
    for _it in range(max_iter):
        pad = np.zeros((Hh + 2, Ww + 2), np.uint8)
        pad[1:-1, 1:-1] = img
        P2 = pad[0:Hh, 1:Ww + 1]; P3 = pad[0:Hh, 2:Ww + 2]; P4 = pad[1:Hh + 1, 2:Ww + 2]
        P5 = pad[2:Hh + 2, 2:Ww + 2]; P6 = pad[2:Hh + 2, 1:Ww + 1]; P7 = pad[2:Hh + 2, 0:Ww]
        P8 = pad[1:Hh + 1, 0:Ww]; P9 = pad[0:Hh, 0:Ww]
        B = (P2 + P3 + P4 + P5 + P6 + P7 + P8 + P9).astype(np.int32)
        seq = [P2, P3, P4, P5, P6, P7, P8, P9, P2]
        A = np.zeros_like(B)
        for i in range(8):
            A += ((seq[i] == 0) & (seq[i + 1] == 1)).astype(np.int32)
        common = (img == 1) & (B >= 2) & (B <= 6) & (A == 1)
        step1 = common & ((P2 * P4 * P6) == 0) & ((P4 * P6 * P8) == 0)
        img1 = img.copy(); img1[step1] = 0
        pad[1:-1, 1:-1] = img1
        P2 = pad[0:Hh, 1:Ww + 1]; P3 = pad[0:Hh, 2:Ww + 2]; P4 = pad[1:Hh + 1, 2:Ww + 2]
        P5 = pad[2:Hh + 2, 2:Ww + 2]; P6 = pad[2:Hh + 2, 1:Ww + 1]; P7 = pad[2:Hh + 2, 0:Ww]
        P8 = pad[1:Hh + 1, 0:Ww]; P9 = pad[0:Hh, 0:Ww]
        B = (P2 + P3 + P4 + P5 + P6 + P7 + P8 + P9).astype(np.int32)
        seq = [P2, P3, P4, P5, P6, P7, P8, P9, P2]
        A = np.zeros_like(B)
        for i in range(8):
            A += ((seq[i] == 0) & (seq[i + 1] == 1)).astype(np.int32)
        common = (img1 == 1) & (B >= 2) & (B <= 6) & (A == 1)
        step2 = common & ((P2 * P4 * P8) == 0) & ((P2 * P6 * P8) == 0)
        img2 = img1.copy(); img2[step2] = 0
        if np.array_equal(img2, img):
            break
        img = img2
    return img.astype(bool)


def _v5_spine_path(mask, dy, dx, smooth_km):
    """v5 (R125-2): the district's own spine -- smooth MASK (gaussian at smooth_km, threshold 0.5, clipped back
    to MASK so the spine never leaves the district's land), keep its largest connected piece, a scipy/numpy-only
    skeleton (no skimage: Zhang-Suen thinning, _v5_zhang_suen), the largest connected skeleton component, then
    its longest path by a two-pass BFS (unweighted hops, 8-connected -- the tree diameter). Returns (path
    [(y, x), ...] ordered end to end in NATIVE pixel coordinates, cumulative arc length km of the same length,
    arclen[0] == 0.0). The smoothing/skeleton step runs on a block-coarsened copy of MASK when smooth_km would
    otherwise need a very large native-pixel gaussian kernel (q chosen so the coarse pixel is about smooth_km/8;
    capped at 32); the arc length and reported coordinates are converted back to native km (coarse-block
    centres), so this is a performance measure only -- it does not change the physical units."""
    H, W = mask.shape
    q = max(1, min(32, int(round(smooth_km / (8.0 * max(min(dy, dx), 1e-6))))))
    if q > 1:
        Hc, Wc = (H + q - 1) // q, (W + q - 1) // q
        padded = np.zeros((Hc * q, Wc * q), bool)
        padded[:H, :W] = mask
        maskc = padded.reshape(Hc, q, Wc, q).mean(axis=(1, 3)) > 0.5
        dyc, dxc = dy * q, dx * q
    else:
        maskc, dyc, dxc = mask, dy, dx
    sig_y = max(smooth_km / max(dyc, 1e-6), 0.5)
    sig_x = max(smooth_km / max(dxc, 1e-6), 0.5)
    sm = ndimage.gaussian_filter(maskc.astype(np.float64), (sig_y, sig_x)) > 0.5
    sm &= maskc
    if not sm.any():
        sm = maskc.copy()
    labM, nM = ndimage.label(sm, np.ones((3, 3), bool))
    if nM > 1:                                              # the main strip only; drop smoothing fragments
        sm = labM == (int(np.argmax(np.bincount(labM.ravel())[1:])) + 1)
    skel = _v5_zhang_suen(sm)
    if not skel.any():
        ys0, xs0 = np.nonzero(sm)
        D0 = ndimage.distance_transform_edt(sm, sampling=(dyc, dxc))
        j = int(np.argmax(D0[ys0, xs0]))
        yn = min(int(ys0[j]) * q + q // 2, H - 1); xn = min(int(xs0[j]) * q + q // 2, W - 1)
        return [(yn, xn)], [0.0]
    lab, n = ndimage.label(skel, np.ones((3, 3), bool))
    sizes = np.bincount(lab.ravel())[1:]
    keep_id = int(np.argmax(sizes)) + 1
    ys_r, xs_r = np.nonzero(lab == keep_id)
    nodes = list(zip(ys_r.tolist(), xs_r.tolist()))
    idx_of = {p: k for k, p in enumerate(nodes)}
    nn = len(nodes)
    adj = [[] for _ in range(nn)]
    for k, (y, x) in enumerate(nodes):
        for dyo in (-1, 0, 1):
            for dxo in (-1, 0, 1):
                if dyo == 0 and dxo == 0:
                    continue
                j = idx_of.get((y + dyo, x + dxo))
                if j is not None:
                    adj[k].append(j)

    def _bfs(src):
        dist = [-1] * nn
        prev = [-1] * nn
        dist[src] = 0
        dq = deque([src])
        while dq:
            u = dq.popleft()
            for v in adj[u]:
                if dist[v] < 0:
                    dist[v] = dist[u] + 1
                    prev[v] = u
                    dq.append(v)
        far = int(np.argmax(dist))
        return far, prev

    a0, _ = _bfs(0)                                        # pass 1: an arbitrary start -> its farthest node
    b0, prev_b = _bfs(a0)                                   # pass 2: from there -> the true far end (tree diameter)
    chain = [b0]
    while prev_b[chain[-1]] != -1:
        chain.append(prev_b[chain[-1]])
    chain.reverse()
    path_c = [nodes[k] for k in chain]
    path = [(min(y * q + q // 2, H - 1), min(x * q + q // 2, W - 1)) for (y, x) in path_c]   # native-equivalent
    arclen = [0.0]
    for (y0, x0), (y1, x1) in zip(path[:-1], path[1:]):
        arclen.append(arclen[-1] + float(np.hypot((y1 - y0) * dy, (x1 - x0) * dx)))
    return path, arclen


def _v5_spine_t(ys, xs, path, arclen, dy, dx):
    """v5 (R125-2): t for cells (ys, xs) = the nearest spine point's arc-length position, rescaled so the
    spine's midpoint (half its total length) is t = 0 and its two ends are t = +-1."""
    py = np.asarray([p[0] for p in path], np.float64) * dy
    px = np.asarray([p[1] for p in path], np.float64) * dx
    tree = cKDTree(np.stack([py, px], axis=1))
    cy = ys.astype(np.float64) * dy
    cx = xs.astype(np.float64) * dx
    _, nn_idx = tree.query(np.stack([cy, cx], axis=1))
    pos = np.asarray(arclen, np.float64)[nn_idx]
    total = float(arclen[-1])
    half = total / 2.0 if total > 0 else 1.0
    t = np.clip((pos - half) / half, -1, 1).astype(np.float32)
    return t, total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--zone", default=None)
    ap.add_argument("--centre", choices=("geometric", "terrain"), default="geometric")
    ap.add_argument("--merge-km", type=float, default=MERGE_KM)
    ap.add_argument("--close-km", type=float, default=0.0, help="gap-fill the district marks (closing radius, km)")
    ap.add_argument("--taper-km", type=float, default=TAPER_KM)
    ap.add_argument("--wobble-km", type=float, default=0.0, help="seeded noise on the gap-filled outline (organic edge)")
    ap.add_argument("--axis", choices=("snap", "pca", "ew", "ns", "spine"), default="snap")
    ap.add_argument("--spine-smooth-km", type=float, default=150.0, help="v5 (R125-2): --axis spine's land-mask gaussian smoothing before skeletonizing (km)")
    ap.add_argument("--districts", default=None, help="v4 (R122-1): tracked fjord-district npz (one uint8 label array per sheet, key=slug); each present district = its own region. None = v3 bit-exact")
    ap.add_argument("--extend", nargs=2, default=None, metavar=("REGIONS_FILE", "REGION_ID"), help="v2 (R103-1): a bound region (c1_rough_regions --regions file) joining the nearest fjord region as its ends-level tail")
    ap.add_argument("--extend-taper-km", type=float, default=150.0, help="v2: the extension's taper beyond its cores (km)")
    ap.add_argument("--extend-lake-km", type=float, default=30.0, help="v3: the extension's lake-shore taper (km; geodesic over land to the nearest lake)")
    a = ap.parse_args()
    slug, out = a.slug, Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    part = PARTS.get(slug, f"partition_20260924_v17d_{slug}")
    P = np.load(RF / part / f"{slug}_partition.npz")
    cls, lake_id = P["cls"], P["lake_id"]
    H, W = cls.shape
    land = ~np.isin(cls, (0, 1, 2)) & (lake_id == 0)
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    c0, cy, cx = nt.lat_affine(); WH, WW = nt.world_shape
    rows = np.arange(H, dtype=np.float64)
    lat_r = c0 + cy * rows + cx * (W / 2.0)                       # row latitude at the sheet's centre column
    g_r = E5.geom_from_affine(nt.jacobian(), (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG, (360.0 / WW) * M.KM_PER_DEG, lat_r[:, None])
    gyy_r = np.hypot(np.asarray(g_r["gyy"], np.float64), np.asarray(g_r["gxy"], np.float64))[:, 0]
    gxx_r = np.hypot(np.asarray(g_r["gyx"], np.float64), np.asarray(g_r["gxx"], np.float64))[:, 0]
    dy, dx = nt.mean_step_km()
    if a.districts:
        D_ = np.load(a.districts)
        if slug not in D_.files:
            raise SystemExit(f"REFUSED: {slug} is not a key in the districts npz {a.districts} (keys: {list(D_.files)})")
        dist_lab = D_[slug].astype(np.int64)
        if dist_lab.shape != (H, W):
            raise SystemExit(f"REFUSED: district array shape {dist_lab.shape} != sheet shape {(H, W)} for {slug}")
        ground = dist_lab > 0
        src = f"fjord districts R122-1 ({Path(a.districts).parent.name}/{Path(a.districts).name}); each label a region"
    elif a.zone:
        fz = np.load(a.zone); q_ = int(fz["q"])
        ground = np.kron(fz["zone"].astype(np.uint8), np.ones((q_, q_), np.uint8))[:H, :W].astype(bool)
        ground = np.pad(ground, ((0, H - ground.shape[0]), (0, W - ground.shape[1])))
        src = f"zone {Path(a.zone).parent.name}"
    else:
        dblk = DL.load_districts(slug, purpose="terrain")["district"]
        g_ = np.kron((dblk == 8).astype(np.uint8), np.ones((BLOCK, BLOCK), np.uint8))
        ground = np.pad(g_, ((0, max(0, H - g_.shape[0])), (0, max(0, W - g_.shape[1]))), mode="edge")[:H, :W].astype(bool)
        src = "district D15 fjord coast (class 8)"
    if a.close_km > 0 and a.districts is None:             # gap-fill the patchy 96-px district marks (v4: skipped for authored districts)
        q_ = 8
        gq = ground[::q_, ::q_]
        rq = max(1, int(round(a.close_km / (q_ * 0.5 * (dy + dx)))))
        yy_, xx_ = np.mgrid[-rq:rq + 1, -rq:rq + 1]
        disk = (yy_ ** 2 + xx_ ** 2) <= rq * rq
        gq = ndimage.binary_closing(np.pad(gq, rq), structure=disk)[rq:-rq, rq:-rq]
        gq = ndimage.binary_fill_holes(gq)
        gq = ndimage.gaussian_filter(gq.astype(np.float32), rq / 3.0) > 0.5
        if a.wobble_km > 0:                                # organic outline: signed distance + seeded noise (no disk scallops)
            pxq = q_ * 0.5 * (dy + dx)
            sd_ = (ndimage.distance_transform_edt(gq) - ndimage.distance_transform_edt(~gq)) * pxq
            nz_ = NZ.value_noise(gq.shape, max(2.0, 160.0 / pxq), slug, "fjord_regions_v1", "wobble", octaves=3)
            nz_ = (nz_ - nz_.mean()) / max(float(nz_.std()), 1e-9)
            gq = (sd_ + a.wobble_km * np.clip(nz_, -2.5, 2.5)) > 0
        ground = np.kron(gq.astype(np.uint8), np.ones((q_, q_), np.uint8))[:H, :W].astype(bool) | ground
        ground = np.pad(ground, ((0, H - ground.shape[0]), (0, W - ground.shape[1])))
    ground &= land
    if a.districts is not None:                            # v4 (R122-1): each authored district is its own region
        present = sorted(int(v) for v in np.unique(dist_lab[ground]) if v > 0)
        lab = np.zeros((H, W), np.int32)
        for _rid2, _dv in enumerate(present, 1):
            lab[(dist_lab == _dv) & ground] = _rid2
        n = len(present); keep = list(range(1, n + 1))
        area = np.bincount(lab.ravel(), minlength=n + 1).astype(np.float64) * dy * dx
    else:
        # merge blocks within MERGE_KM into regions
        near = ndimage.distance_transform_edt(~ground, sampling=(dy, dx)) <= a.merge_km / 2.0
        lab, n = ndimage.label(near, np.ones((3, 3), bool))
        lab = np.where(ground, lab, 0)
        area = np.bincount(lab.ravel(), minlength=n + 1).astype(np.float64) * dy * dx
        keep = [i for i in range(1, n + 1) if area[i] >= MIN_KM2]
    region = np.zeros((H, W), np.uint8); t_f = np.zeros((H, W), np.float32)
    stamps = np.isin(cls, (4, 5, 6)).astype(np.float32)
    regs = []
    axes_ = {}                                                    # v2: each region's axis (for --extend)
    for rid, i in enumerate(keep, 1):
        m = lab == i
        region[m] = rid
        ys, xs = np.nonzero(m)
        if a.axis == "spine":                                      # v5 (R125-2): the R94 profile ALONG THE COAST
            path, arclen = _v5_spine_path(m, dy, dx, a.spine_smooth_km)
            t_vals, total_len = _v5_spine_t(ys, xs, path, arclen, dy, dx)
            t_f[ys, xs] = t_vals
            y0_, x0_ = path[0]; y1_, x1_ = path[-1]
            e1 = np.array([float(y1_ - y0_), float(x1_ - x0_)])
            e1n = e1 / max(float(np.hypot(e1[0] * dy, e1[1] * dx)), 1e-9)
            axes_[rid] = (np.array([float(np.mean(ys)), float(np.mean(xs))]), e1n, 0.0, max(total_len / 2.0, 1.0))
            bearing = float((np.degrees(np.arctan2(e1[1] * dx, -e1[0] * dy)) + 360.0) % 360.0)
            regs.append(dict(region=rid, px=int(m.sum()), area_km2=round(float(m.sum() * dy * dx)), axis_bearing_deg=round(bearing, 1),
                             length_km=round(total_len), centre_mode="spine (R125-2)", centre_offset_km=None,
                             bbox=[int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())],
                             spine_points=len(path), spine_smooth_km=a.spine_smooth_km))
            continue
        Y = ys * gyy_r[ys]; X = xs * gxx_r[ys]                    # km, local metric per row
        mu = np.array([Y.mean(), X.mean()])
        C = np.cov(np.vstack([Y - mu[0], X - mu[1]]))
        evals, evecs = np.linalg.eigh(C)
        e1 = evecs[:, np.argmax(evals)]                            # (dy, dx) unit, the long axis
        if a.axis == "ew" or (a.axis == "snap" and abs(e1[1]) >= abs(e1[0])):
            e1 = np.array([0.0, 1.0])
        elif a.axis == "ns" or a.axis == "snap":
            e1 = np.array([-1.0, 0.0])
        if e1[1] < 0 or (abs(e1[1]) < 1e-9 and e1[0] > 0):
            e1 = -e1                                               # point roughly east (or north)
        proj = (Y - mu[0]) * e1[0] + (X - mu[1]) * e1[1]
        lo, hi = np.percentile(proj, [1, 99])
        if a.centre == "terrain":
            dens = ndimage.gaussian_filter(stamps, 80.0 / (0.5 * (dy + dx)))[ys, xs] + 1e-6
            cen = float(np.average(proj, weights=dens))
        else:
            cen = 0.5 * (lo + hi)
        half = max(hi - cen, cen - lo, 1.0)
        axes_[rid] = (mu, e1, cen, half)
        t_f[ys, xs] = np.clip((proj - cen) / half, -1, 1).astype(np.float32)
        bearing = float((np.degrees(np.arctan2(e1[1], -e1[0])) + 360.0) % 360.0)
        regs.append(dict(region=rid, px=int(m.sum()), area_km2=round(float(m.sum() * dy * dx)), axis_bearing_deg=round(bearing, 1),
                         length_km=round(float(hi - lo)), centre_mode=a.centre, centre_offset_km=round(float(cen - 0.5 * (lo + hi)), 1),
                         bbox=[int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())]))
    # inland taper: distance to non-region LAND (water and the sheet edge do not taper)
    nonreg_land = land & (region == 0)
    dl_ = ndimage.distance_transform_edt(~nonreg_land, sampling=(dy, dx))
    w = np.where(region > 0, smoothstep(dl_ / a.taper_km), 0.0).astype(np.float32)
    # ---- v2 (R103-1): a bound rough-country region as the ENDS-LEVEL TAIL of the nearest fjord region ----------------
    ext_rep = None; ext_mask = None
    if a.extend:
        import c1_rough_provinces_v1 as RPX
        import c1_rough_regions_v2 as RRX
        ext_file, ext_id = a.extend
        RBX = RRX.load_bindings(ext_file, slug)
        regx = next((r_ for r_ in RBX["regions"] if r_["id"] == ext_id), None)
        if regx is None:
            raise SystemExit(f"REFUSED: region {ext_id} is not bound on {slug} in {ext_file}")
        PVX = RPX.recompute(slug)
        if PVX["partition"] != part:
            raise SystemExit(f"REFUSED: the locator partition {PVX['partition']} is not {part}")
        if PVX["max_rel_err"] > 0.005 or not PVX["same_method"]:
            raise SystemExit(f"REFUSED: the recomputed provinces do not match the ledger (max rel err {PVX['max_rel_err']})")
        labx = [int(PVX["patches"][p_]["label"]) for p_ in regx["provinces"]]
        core_x = PVX["core"] & np.isin(PVX["lab"], labx) & land
        if not core_x.any():
            raise SystemExit(f"REFUSED: {ext_id} has no core on land")
        if not (region > 0).any():
            raise SystemExit("REFUSED: no fjord region to extend")
        del PVX
        ysx, xsx = np.nonzero(core_x)
        # the fjord region the tail joins: the region cell nearest to the core's centroid (km, the mean cell metric)
        cyx, cxx = float(ysx.mean()), float(xsx.mean())
        yr_, xr_ = np.nonzero(region > 0)
        j_ = int(np.argmin(((yr_ - cyx) * dy) ** 2 + ((xr_ - cxx) * dx) ** 2))
        rid_near = int(region[yr_[j_], xr_[j_]]); dist_x = float(np.hypot((yr_[j_] - cyx) * dy, (xr_[j_] - cxx) * dx))
        rid_x = int(region.max()) + 1                                # v3: the extension is its own region (its own fit groups)
        if rid_x > 255:
            raise SystemExit("REFUSED: no free uint8 region id for the extension")
        del yr_, xr_
        # t: the sign of the nearer end, from the core cells' mean along-axis coordinate on that region's own axis
        mu_x, e1_x, cen_x, half_x = axes_[rid_near]
        Yx = ysx * gyy_r[ysx]; Xx = xsx * gxx_r[ysx]
        tx_raw = ((Yx - mu_x[0]) * e1_x[0] + (Xx - mu_x[1]) * e1_x[1] - cen_x) / half_x
        sgn_x = 1.0 if float(tx_raw.mean()) >= 0.0 else -1.0
        # w: 1 on the core, a smoothstep over the geodesic distance over land beyond it
        my_, mx_ = int(np.ceil(a.extend_taper_km / dy)) + 3, int(np.ceil(a.extend_taper_km / dx)) + 3
        ya_, yb_ = max(0, int(ysx.min()) - my_), min(H, int(ysx.max()) + 1 + my_)
        xa_, xb_ = max(0, int(xsx.min()) - mx_), min(W, int(xsx.max()) + 1 + mx_)
        sbx = (slice(ya_, yb_), slice(xa_, xb_))
        dgx, itx = RRX.geodesic_km(core_x[sbx], land[sbx], dy, dx, a.extend_taper_km)
        wx_ = np.where(np.isfinite(dgx), 1.0 - smoothstep(dgx / a.extend_taper_km), 0.0)
        # v3: the LAKE-SHORE TAPER -- x smoothstep(d_lake / extend_lake_km), d_lake the geodesic distance over land to the
        # nearest lake cell (class 2 or lake_id > 0; not the sea), measured in a box widened by the lake reach
        lk_all = (cls == 2) | (lake_id > 0)
        ml_ = int(np.ceil(a.extend_lake_km / min(dy, dx))) + 3
        la_, lb_, lc_, ld_ = max(0, ya_ - ml_), min(H, yb_ + ml_), max(0, xa_ - ml_), min(W, xb_ + ml_)
        lsub_ = (slice(la_, lb_), slice(lc_, ld_))
        shore_ = land[lsub_] & ndimage.binary_dilation(lk_all[lsub_], np.ones((3, 3), bool))
        dlk_, itl_ = RRX.geodesic_km(shore_, land[lsub_], dy, dx, a.extend_lake_km)
        dlk = dlk_[ya_ - la_:yb_ - la_, xa_ - lc_:xb_ - lc_]
        ltap = np.where(np.isfinite(dlk), smoothstep(dlk / a.extend_lake_km), 1.0)
        wx0_ = wx_.copy()
        wx_ = wx_ * ltap
        del dlk_, shore_
        before_ = region[sbx].copy()
        E_ = (wx_ > 0.0) & land[sbx] & (before_ == 0)
        E0_ = (wx0_ > 0.0) & land[sbx] & (before_ == 0)              # v3: the footprint before the lake taper
        nearl_ = E0_ & np.isfinite(dlk) & (dlk < a.extend_lake_km)
        lake_rep = dict(lake_km=a.extend_lake_km, geodesic_iterations=int(itl_), footprint_px_before=int(E0_.sum()), footprint_px_after=int(E_.sum()),
                        within_lake_km_px=int(nearl_.sum()), removed_px_w0=int((E0_ & ~E_).sum()),
                        within_w_before_p10_50_90=[round(float(v_), 4) for v_ in np.percentile(wx0_[nearl_], (10, 50, 90))] if nearl_.any() else None,
                        within_w_after_p10_50_90=[round(float(v_), 4) for v_ in np.percentile(wx_[nearl_], (10, 50, 90))] if nearl_.any() else None,
                        lowered_px=int((E0_ & (wx_ < wx0_)).sum()))
        contact = E_ & ndimage.binary_dilation(before_ > 0, np.ones((3, 3), bool))
        sub_r = region[sbx]; sub_t = t_f[sbx]; sub_w = w[sbx]
        sub_r[E_] = rid_x; sub_t[E_] = np.float32(sgn_x); sub_w[E_] = wx_[E_].astype(np.float32)
        ext_mask = np.zeros((H, W), bool); ext_mask[sbx] = E_
        ext_rep = dict(regions_file=str(ext_file), region=ext_id, provinces=regx["provinces"], labels=labx, joins_fjord_region=rid_x, region_id_v3=rid_x, axis_from_region=rid_near, lake_taper_v3=lake_rep,
                       nearest_region_cell_km=round(dist_x, 1), core_px=int(core_x.sum()), core_km2=round(float(core_x.sum() * dy * dx)),
                       footprint_px=int(E_.sum()), footprint_km2=round(float(E_.sum() * dy * dx)), w1_px=int((E_ & (wx_ >= 0.999)).sum()),
                       taper_km=a.extend_taper_km, geodesic_iterations=int(itx), bbox_yyxx=[ya_, yb_, xa_, xb_],
                       t_core_raw=dict(mean=round(float(tx_raw.mean()), 3), min=round(float(tx_raw.min()), 3), max=round(float(tx_raw.max()), 3)),
                       t_set=sgn_x, contact_px_with_existing_region=int(contact.sum()),
                       note="t = the sign of the nearer end (|t| = 1: the R94 ends level); v1's region cells untouched")
        print("v2 extension:", ext_rep, flush=True)
        if contact.any():
            print(f"WARNING v2: the extension touches fjord region {rid_x} on {int(contact.sum())} px (t and w are not blended into v1's cells)", flush=True)
        yE_, xE_ = np.nonzero(E_)
        regs.append(dict(region=rid_x, px=int(E_.sum()), area_km2=round(float(E_.sum() * dy * dx)), axis_bearing_deg=next(r_["axis_bearing_deg"] for r_ in regs if r_["region"] == rid_near),
                         length_km=round(float((xE_.max() - xE_.min() + 1) * dx)), centre_mode="extension (t = the nearer end of R%d)" % rid_near, centre_offset_km=None,
                         bbox=[int(yE_.min() + ya_), int(yE_.max() + ya_), int(xE_.min() + xa_), int(xE_.max() + xa_)], extension_of=ext_id))   # v3
        del core_x, dgx, wx_, wx0_, before_, E_, E0_, nearl_, contact, dlk, ltap
    out.mkdir(parents=True)
    if ext_mask is None:
        np.savez_compressed(out / f"{slug}_fjord_regions.npz", region=region, t=t_f, w=w)
    else:                                                         # v2: the footprint mask only with --extend
        np.savez_compressed(out / f"{slug}_fjord_regions.npz", region=region, t=t_f, w=w, extension=ext_mask)
    rep = dict(producer=Path(__file__).name, slug=slug, date=str(date.today()), authority="R94 (fjord coasts: raised centre, sloping along the coast)",
               source=src, partition=part, params=dict(merge_km=a.merge_km, close_km=a.close_km, wobble_km=a.wobble_km, min_km2=MIN_KM2, taper_km=a.taper_km, centre=a.centre, axis=a.axis, districts=a.districts, spine_smooth_km=a.spine_smooth_km),
               regions=regs, region_px=int((region > 0).sum()))
    if ext_rep is not None:
        rep["extension_v2"] = ext_rep; rep["producer_v2"] = "c1_fjord_regions_v2.py (R103-1)"
    (out / "fjord_regions.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    f = max(1, int(np.ceil(max(H, W) / 1100)))
    rgb = np.full((H // f + 1, W // f + 1, 3), 235, np.uint8)[: (H + f - 1) // f, : (W + f - 1) // f]
    cl = cls[::f, ::f]; rg = region[::f, ::f]; tt = t_f[::f, ::f]; ww = w[::f, ::f]
    rgb[np.isin(cl, (0, 1))] = (170, 195, 220); rgb[cl == 2] = (140, 180, 215)
    lm = ~np.isin(cl, (0, 1, 2))
    rgb[lm] = (205, 205, 190)
    rgb[np.isin(cl, (4, 5, 6)) & lm] = (150, 130, 110)
    sel = rg > 0
    tc = 1.0 - np.abs(tt[sel])                                    # centre bright
    rgb[sel] = np.stack([60 + 195 * tc * ww[sel], 90 + 60 * ww[sel], 200 - 120 * tc], -1).astype(np.uint8)
    im = Image.fromarray(rgb); d = ImageDraw.Draw(im)
    d.text((6, 6), f"R94 fjord regions {slug}: colour = uplift centre (bright) -> ends (dark) x inland taper; brown = drawn stamps", fill=(10, 10, 10))
    for r in regs:
        y0, y1, x0, x1 = r["bbox"]
        d.rectangle([x0 // f, y0 // f, x1 // f, y1 // f], outline=(200, 0, 0))
        d.text((x0 // f + 3, y0 // f + 3), f"R{r['region']} axis {r['axis_bearing_deg']} deg, {r['length_km']} km", fill=(200, 0, 0))
    if ext_rep is not None:                                        # v2: the extension outlined
        ya_, yb_, xa_, xb_ = ext_rep["bbox_yyxx"]
        d.rectangle([xa_ // f, ya_ // f, xb_ // f, yb_ // f], outline=(220, 0, 220))
        d.text((xa_ // f + 3, yb_ // f - 14), f"ext {ext_rep['region']} = R{ext_rep['region_id_v3']} (axis of R{ext_rep['axis_from_region']}), t = {ext_rep['t_set']:+.0f}", fill=(220, 0, 220))
    im.save(out / f"{slug}_fjord_regions_plate.png")
    print(json.dumps(regs))


if __name__ == "__main__":
    main()
