#!/usr/bin/env python3
r"""make_fjord_regions_v5.py -- S6 (R125-2) patcher: c1_fjord_regions_v4.py -> c1_fjord_regions_v5.py.

v5 (R125-2): a new --axis choice "spine" (v4's snap/pca/ew/ns unchanged; null = v4 bit-exact). Kal Torith's
L-shaped fjord district (west coast + north coast) takes the R94 centre-to-ends profile ALONG ITS COAST instead
of one straight PCA/snap axis (which pinned the whole north arm near an end). Per district: smooth its land mask
(gaussian, --spine-smooth-km, default 150 km, threshold 0.5, clipped back to the district), a scipy-only skeleton
(skimage checked and absent on this host -- see the builder report; distance-transform-ridge: EDT local maxima by
3x3 non-max suppression), the largest connected skeleton component, its longest path by a two-pass BFS (unweighted
hops, 8-connected -- the tree diameter), parametrized by physical arc length in km using the sheet's mean native
step (as v4 already does for close_km/merge_km/taper_km distances). t for every district cell = its nearest
spine point's arc-length position, rescaled so the spine's midpoint (half the total length) is t = 0 and its two
ends are t = +-1. w and everything else are untouched. The other districts keep --axis snap (R125-2).

Usage:
    python make_fjord_regions_v5.py            # write c1_fjord_regions_v5.py beside this patcher
    python make_fjord_regions_v5.py --check    # verify source hash + idempotent regeneration; no write needed
"""
import argparse
import hashlib
from pathlib import Path

SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
SRC = SCRIPTS / "c1_fjord_regions_v4.py"
SRC_SHA = "087f098a707188ad558658f768610d522c5798edabdd006f7cd04d72b15746b1"
OUT = Path(__file__).resolve().parent / "c1_fjord_regions_v5.py"

HELPER_FUNCS = '''def _v5_zhang_suen(img, max_iter=500):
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


'''

ORIGINAL_LOOP_BODY = '''for rid, i in enumerate(keep, 1):
        m = lab == i
        region[m] = rid
        ys, xs = np.nonzero(m)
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
    '''

SPINE_LOOP_BODY = '''for rid, i in enumerate(keep, 1):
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
    '''

REPLACEMENTS = [
    # 1 -- docstring header
    (
        '"""\nc1_fjord_regions_v4.py -- v3 + --districts <npz> (R122-1): the author\'s confirmed fjord districts (one uint8',
        '"""\nc1_fjord_regions_v5.py -- v4 + --axis spine (R125-2): Kal Torith\'s L-shaped fjord district takes the R94\n'
        'centre-to-ends profile ALONG ITS COAST instead of one straight PCA/snap axis. Per district: smooth its land\n'
        'mask (gaussian, --spine-smooth-km, default 150 km, threshold 0.5, clipped back to the district), a scipy-only\n'
        'skeleton (no skimage installed: the distance-transform ridge, EDT local maxima by 3x3 non-max suppression),\n'
        'the largest connected component, its longest path by a two-pass BFS (unweighted hops, 8-connected -- the tree\n'
        'diameter), parametrized by physical arc length (km, the sheet\'s mean native step, as v4 already does for its\n'
        'own close_km/merge_km/taper_km distances). t for every district cell = its nearest spine point\'s arc-length\n'
        'position, rescaled so the spine\'s midpoint (half the total length) is t = 0 and its two ends are t = +-1; w\n'
        'and everything else are unchanged from v4. --axis snap/pca/ew/ns unaffected; no --axis spine = v4 bit-exact.\n\n'
        'c1_fjord_regions_v4.py -- v3 + --districts <npz> (R122-1): the author\'s confirmed fjord districts (one uint8',
    ),
    # 2 -- imports: deque + cKDTree
    (
        'import argparse\nimport json\nfrom datetime import date\nfrom pathlib import Path\n\nimport numpy as np\nfrom PIL import Image, ImageDraw\nfrom scipy import ndimage\n',
        'import argparse\nimport json\nfrom collections import deque\nfrom datetime import date\nfrom pathlib import Path\n\nimport numpy as np\nfrom PIL import Image, ImageDraw\nfrom scipy import ndimage\nfrom scipy.spatial import cKDTree\n',
    ),
    # 3 -- helper functions, inserted between smoothstep() and main()
    (
        'def smoothstep(t):\n    t = np.clip(t, 0, 1)\n    return t * t * (3 - 2 * t)\n\n\ndef main():',
        'def smoothstep(t):\n    t = np.clip(t, 0, 1)\n    return t * t * (3 - 2 * t)\n\n\n' + HELPER_FUNCS + 'def main():',
    ),
    # 4 -- argparse: --axis gains "spine"; new --spine-smooth-km
    (
        '    ap.add_argument("--axis", choices=("snap", "pca", "ew", "ns"), default="snap")\n',
        '    ap.add_argument("--axis", choices=("snap", "pca", "ew", "ns", "spine"), default="snap")\n'
        '    ap.add_argument("--spine-smooth-km", type=float, default=150.0, help="v5 (R125-2): --axis spine\'s land-mask gaussian smoothing before skeletonizing (km)")\n',
    ),
    # 5 -- per-region loop: branch to the spine path, else v4 unchanged
    (
        ORIGINAL_LOOP_BODY,
        SPINE_LOOP_BODY,
    ),
    # 6 -- record spine_smooth_km in the report params (json only; npz format unchanged)
    (
        'params=dict(merge_km=a.merge_km, close_km=a.close_km, wobble_km=a.wobble_km, min_km2=MIN_KM2, taper_km=a.taper_km, centre=a.centre, axis=a.axis, districts=a.districts),',
        'params=dict(merge_km=a.merge_km, close_km=a.close_km, wobble_km=a.wobble_km, min_km2=MIN_KM2, taper_km=a.taper_km, centre=a.centre, axis=a.axis, districts=a.districts, spine_smooth_km=a.spine_smooth_km),',
    ),
]


def build(text):
    old_fail = None
    for i, (old, new) in enumerate(REPLACEMENTS, 1):
        c = text.count(old)
        assert c == 1, f"replacement {i}: expected exactly 1 occurrence, found {c}"
        text = text.replace(old, new, 1)
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    raw = SRC.read_bytes()                                     # CRLF-preserving
    sha = hashlib.sha256(raw).hexdigest()
    assert sha == SRC_SHA, f"source sha mismatch: {sha} != {SRC_SHA}"
    text_lf = raw.decode("utf-8").replace("\r\n", "\n")        # work in LF space
    out_lf = build(text_lf)
    out_bytes = out_lf.replace("\n", "\r\n").encode("utf-8")   # back to CRLF
    v5sha = hashlib.sha256(out_bytes).hexdigest()
    if a.check:
        assert build(text_lf) == out_lf, "non-idempotent build"
        if OUT.exists():
            assert OUT.read_bytes() == out_bytes, "on-disk c1_fjord_regions_v5.py differs from a fresh build"
            print("CHECK OK: source sha matches, build idempotent, on-disk v5 matches.")
        else:
            print("CHECK OK: source sha matches, build idempotent (v5 not yet written).")
        print("v5 sha256:", v5sha)
        return
    OUT.write_bytes(out_bytes)
    print("wrote", OUT)
    print("v4 sha256:", sha)
    print("v5 sha256:", v5sha)


if __name__ == "__main__":
    main()
