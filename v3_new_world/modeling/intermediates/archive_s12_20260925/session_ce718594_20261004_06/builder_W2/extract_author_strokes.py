"""S13 W2 round 3 (R130) -- register the author's annotated plate against the exact staged PNG it was drawn on,
extract red (main fjord trunk) / orange (branch) strokes, and reduce each to a centreline polyline in native cells.

METHOD, v2 (the full skeleton-graph attempt in v1 is abandoned, not reported further: Zhang-Suen thinning on a
hand-drawn, anti-aliased, few-px-wide stroke produces many spurious micro-junctions from pixel-level staircasing --
8060 'edges' for a 5105-px red skeleton, 7682 of them <=3 px, and pruning short dangling spurs barely helped
(7818 edges) because most of the noise is fake JUNCTION-to-junction edges, not dangling spurs). v2 instead works
per CONNECTED COMPONENT of each colour mask (closed to bridge anti-aliasing/crossing gaps): RED gives 38 components
of individually plausible single-stroke size (no huge merged blob), i.e. the author very likely drew 38 separate
red strokes that do not touch each other -- one component = one trunk, no graph-decomposition needed. For each
component: skeletonize (Zhang-Suen, still useful for a clean 1-px path WITHIN one component), then take the
graph-diameter path (two rounds of Dijkstra on the skeleton-pixel adjacency graph: farthest point from an arbitrary
start, then farthest point from THAT) as its centreline. ORANGE gives 884 raw components (many tiny, from the
orange/red crossings and anti-aliasing) -- closed more aggressively, specks dropped, then the same per-component
diameter path.
"""
import json

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

import ws_common as C

HERE = C.WS
PLATE_PATH = HERE / "PLATE_L2_overlay_carve.png"
AUTHOR_PATH = (C.PROJECT / "Review" / "Cearoi reference images" / "PLATE_L2_overlay_carve fjord update.png")
PLATE_SHA_EXPECTED = "41f5342f634fc3aef11257b94e72706568ac5c5ade978a372a06b2b0d1b3eec3"

MARGIN_SIDE, MARGIN_TOP = 20, 200
AFTER_X0, AFTER_Y0 = MARGIN_SIDE + C.WIN["w"] + MARGIN_SIDE, MARGIN_TOP
PANEL_H, PANEL_W = C.WIN["h"], C.WIN["w"]

RED_HUE = (340.0, 360.0, 0.0, 8.0)
ORANGE_HUE = (8.0, 44.0)
SAT_MIN = 0.30
MIN_COMPONENT_PX = 15
JOIN_TOL_PX = 10.0   # [PROPOSED] an orange endpoint within this many px of red (or another orange) counts as attached


def rgb_to_hsv_np(rgb):
    r, g, b = rgb[..., 0] / 255.0, rgb[..., 1] / 255.0, rgb[..., 2] / 255.0
    maxc = np.maximum(np.maximum(r, g), b)
    minc = np.minimum(np.minimum(r, g), b)
    v = maxc
    delta = maxc - minc
    s = np.where(maxc > 0, delta / np.where(maxc == 0, 1, maxc), 0.0)
    rc = np.where(delta > 0, (maxc - r) / np.where(delta == 0, 1, delta), 0.0)
    gc = np.where(delta > 0, (maxc - g) / np.where(delta == 0, 1, delta), 0.0)
    bc = np.where(delta > 0, (maxc - b) / np.where(delta == 0, 1, delta), 0.0)
    is_r = (maxc == r) & (delta > 0); is_g = (maxc == g) & (delta > 0); is_b = (maxc == b) & (delta > 0)
    h = np.where(is_r, bc - gc, 0.0)
    h = np.where(is_g, 2.0 + rc - bc, h)
    h = np.where(is_b, 4.0 + gc - rc, h)
    h = (h / 6.0) % 1.0
    return h * 360.0, s, v


def zhang_suen_thin(mask):
    img = np.pad(mask.astype(np.uint8), 1)
    changed = True
    it = 0
    while changed and it < 200:
        changed = False
        for sub in (0, 1):
            P2 = img[0:-2, 1:-1]; P3 = img[0:-2, 2:]; P4 = img[1:-1, 2:]; P5 = img[2:, 2:]
            P6 = img[2:, 1:-1]; P7 = img[2:, 0:-2]; P8 = img[1:-1, 0:-2]; P9 = img[0:-2, 0:-2]
            C_ = img[1:-1, 1:-1]
            neighbors = [P2, P3, P4, P5, P6, P7, P8, P9]
            B = sum(neighbors)
            seq = neighbors + [P2]
            A = np.zeros_like(C_, dtype=np.int32)
            for a, b in zip(seq[:-1], seq[1:]):
                A += ((a == 0) & (b == 1)).astype(np.int32)
            cond1 = (B >= 2) & (B <= 6)
            cond2 = (A == 1)
            if sub == 0:
                cond3 = (P2 * P4 * P6) == 0; cond4 = (P4 * P6 * P8) == 0
            else:
                cond3 = (P2 * P4 * P8) == 0; cond4 = (P2 * P6 * P8) == 0
            to_remove = (C_ == 1) & cond1 & cond2 & cond3 & cond4
            if to_remove.any():
                img[1:-1, 1:-1][to_remove] = 0
                changed = True
        it += 1
    return img[1:-1, 1:-1].astype(bool)


def diameter_path(skel_comp_mask):
    """skel_comp_mask: bool array (cropped to the component's bbox+1 pad) of ONE connected skeleton component.
    Returns an ordered list of (y, x) pixel coords from one diameter endpoint to the other (graph-geodesic, 8-conn,
    unit weight per step -- adequate for a hand-drawn stroke's centreline, not claimed sub-pixel exact)."""
    ys, xs = np.nonzero(skel_comp_mask)
    n = len(ys)
    if n == 0:
        return []
    if n == 1:
        return [(int(ys[0]), int(xs[0]))]
    idx_of = {(int(y), int(x)): i for i, (y, x) in enumerate(zip(ys, xs))}
    rows, cols, w = [], [], []
    for i, (y, x) in enumerate(zip(ys, xs)):
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy == 0 and dx == 0:
                    continue
                q = (int(y) + dy, int(x) + dx)
                j = idx_of.get(q)
                if j is not None:
                    rows.append(i); cols.append(j); w.append(np.hypot(dy, dx))
    graph = coo_matrix((w, (rows, cols)), shape=(n, n)).tocsr()
    d0 = dijkstra(graph, indices=0, directed=False)
    a = int(np.argmax(np.where(np.isfinite(d0), d0, -1)))
    da = dijkstra(graph, indices=a, directed=False, return_predecessors=True)
    dist_a, pred = da
    b = int(np.argmax(np.where(np.isfinite(dist_a), dist_a, -1)))
    path_idx = [b]
    cur = b
    while cur != a and pred[cur] >= 0:
        cur = pred[cur]
        path_idx.append(cur)
    path_idx.reverse()
    return [(int(ys[i]), int(xs[i])) for i in path_idx]


def extract_centrelines(mask_panel, min_px=MIN_COMPONENT_PX, close_iters=2):
    closed = ndimage.binary_closing(mask_panel, structure=np.ones((3, 3), bool), iterations=close_iters)
    lab, n = ndimage.label(closed, structure=np.ones((3, 3), bool))
    polylines = []
    if n == 0:
        return polylines, closed
    sizes = ndimage.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1))
    slices = ndimage.find_objects(lab)
    for i in range(1, n + 1):
        if sizes[i - 1] < min_px:
            continue
        sl = slices[i - 1]
        pad = 2
        y0 = max(sl[0].start - pad, 0); x0 = max(sl[1].start - pad, 0)
        sub = (lab[sl] == i)
        sub_p = np.pad(sub, pad)
        skel = zhang_suen_thin(sub_p)
        if skel.sum() == 0:
            skel = sub_p
        path = diameter_path(skel)
        if len(path) < 2:
            continue
        poly = [(y + y0, x + x0) for (y, x) in path]
        polylines.append(dict(component_id=i, size_px=int(sizes[i - 1]), path_panel=poly))
    return polylines, closed


def main():
    assert C.sha256_file(PLATE_PATH) == PLATE_SHA_EXPECTED, "staged plate hash mismatch"
    mine = np.array(Image.open(PLATE_PATH).convert("RGB"))
    auth_im = Image.open(AUTHOR_PATH)
    print("author image mode/size", auth_im.mode, auth_im.size)
    a_arr = np.array(auth_im)
    alpha_info = dict(unique=[int(v) for v in np.unique(a_arr[..., 3])]) if a_arr.shape[-1] == 4 else None
    auth_rgb = np.array(auth_im.convert("RGB"))
    assert mine.shape == auth_rgb.shape, f"dimension mismatch {mine.shape} vs {auth_rgb.shape}"
    diff = np.any(mine != auth_rgb, axis=2)
    outside = diff.copy()
    outside[AFTER_Y0:AFTER_Y0 + PANEL_H, AFTER_X0:AFTER_X0 + PANEL_W] = False
    n_stray = int(outside.sum())
    lab_all, n_all = ndimage.label(diff, structure=np.ones((3, 3), bool))

    hue, sat, val = rgb_to_hsv_np(auth_rgb.astype(np.float64))
    red_hue_mask = ((hue >= RED_HUE[0]) & (hue <= RED_HUE[1])) | ((hue >= RED_HUE[2]) & (hue <= RED_HUE[3]))
    orange_hue_mask = (hue > ORANGE_HUE[0]) & (hue <= ORANGE_HUE[1])
    red_mask_full = diff & red_hue_mask & (sat >= SAT_MIN)
    orange_mask_full = diff & orange_hue_mask & (sat >= SAT_MIN)
    unclassified = diff & ~red_mask_full & ~orange_mask_full

    report = dict(schema="cearoi_s13_w2_author_strokes_v2", plate_sha256=PLATE_SHA_EXPECTED,
                  author_image_mode=auth_im.mode, author_image_size=list(auth_im.size), alpha=alpha_info,
                  dims_match=True, changed_px=int(diff.sum()), stray_px_outside_after_panel=n_stray,
                  n_diff_components=int(n_all), red_px=int(red_mask_full.sum()), orange_px=int(orange_mask_full.sum()),
                  unclassified_px=int(unclassified.sum()))

    sl = (slice(AFTER_Y0, AFTER_Y0 + PANEL_H), slice(AFTER_X0, AFTER_X0 + PANEL_W))
    red_p = red_mask_full[sl]
    orange_p = orange_mask_full[sl]

    red_lines, red_closed = extract_centrelines(red_p, close_iters=2)
    orange_lines, orange_closed = extract_centrelines(orange_p, close_iters=3)
    print("RED components (>=%d px): %d" % (MIN_COMPONENT_PX, len(red_lines)))
    print("ORANGE components (>=%d px): %d" % (MIN_COMPONENT_PX, len(orange_lines)))

    # attach orange branches to the nearest red (or orange) centreline within JOIN_TOL_PX, at EITHER endpoint
    red_pts_all = np.array([p for rl in red_lines for p in rl["path_panel"]], dtype=np.float64) if red_lines else np.zeros((0, 2))
    orphans = []
    for ol in orange_lines:
        ends = [ol["path_panel"][0], ol["path_panel"][-1]]
        best = None
        for e in ends:
            if red_pts_all.shape[0]:
                d = np.hypot(red_pts_all[:, 0] - e[0], red_pts_all[:, 1] - e[1])
                j = int(np.argmin(d))
                if best is None or d[j] < best[0]:
                    best = (float(d[j]), j, e)
        if best is not None and best[0] <= JOIN_TOL_PX:
            # identify which red line owns that nearest point
            cum = 0
            for rl in red_lines:
                ln = len(rl["path_panel"])
                if cum <= best[1] < cum + ln:
                    ol["joins_red_component"] = rl["component_id"]
                    ol["join_dist_px"] = round(best[0], 2)
                    break
                cum += ln
        else:
            ol["joins_red_component"] = None
            ol["join_dist_px"] = None if best is None else round(best[0], 2)
            orphans.append(ol["component_id"])

    report["n_orange_orphans"] = len(orphans)
    report["orphan_orange_component_ids"] = orphans

    np.savez(HERE / "author_strokes_masks.npz", red_mask_full=red_mask_full, orange_mask_full=orange_mask_full,
             red_closed_panel=red_closed, orange_closed_panel=orange_closed)
    out = dict(red_lines=red_lines, orange_lines=orange_lines,
               panel_origin=dict(x0=AFTER_X0, y0=AFTER_Y0), window=C.WIN)
    (HERE / "author_strokes_lines.json").write_text(json.dumps(out), encoding="utf-8")
    (HERE / "author_strokes_report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(json.dumps(report, indent=1))
    print("DONE")


if __name__ == "__main__":
    main()
