"""Cëaroi S13 W2 -- the standard author-sketch stroke extractor (built during the L2-a1/a2/a3 rounds, promoted to
standalone tooling per the coordinator's direction after the author found the L2-a2 extraction had silently
dropped branching structure). Reads a PAINTED plate against the exact PRISTINE plate it was drawn on, registers
them (pixel-identical outside the paint, R126/ALTB precedent), separates strokes by colour, and for every connected
stroke component builds the skeleton GRAPH (not just its longest path) so every drawn side branch survives:
the component's graph-diameter path is the main stroke (a trunk, for a red component; a branch, for orange), and
every other graph edge is a genuine side branch (an authored branch off a trunk; a sub-branch/tertiary off a
branch), each tagged with where it attaches.

USAGE
-----
    import extract_strokes as ES
    result = ES.extract_strokes(
        painted_plate_path=r"...\\PLATE_whatever fjord update.png",
        pristine_plate_path=r"...\\PLATE_whatever.png",          # the exact file the author drew on
        panel_bbox=dict(x0=2008, y0=200, w=1968, h=1297),         # the AFTER (or whichever) panel's box on the plate
    )
    # result["red"]["components"]   -> list of {component_id, size_px, main_poly, branches:[{poly, attach_group}]}
    # result["orange"]["components"]-> same shape
    # result["coverage"]["red"]/["orange"] -> {share_within_1px, share_within_3px, n_drawn_px, uncovered_mask}
    # result["registration"] -> {dims_match, changed_px, stray_px_outside_panel, n_diff_components}

All polyline coordinates are PANEL-LOCAL pixel (y, x) -- identical to native window-local cells whenever the panel
was pasted 1:1 without resampling (true for every plate this project's plate_lib.py builds); convert to native
global by adding the window's (y0, x0) if the panel is a native-resolution district window.

CALIBRATION (every number below is [PROPOSED]; none is a ruling):
  * red/orange hue bins: tuned on this project's actual stroke colours (see the module history below); PASS YOUR
    OWN if a different palette is used -- `red_hue_ranges`/`orange_hue_range`/`sat_min` are all parameters.
  * NOISE_FLOOR_PX (skeleton-edge contraction floor, default 3.0 px): collapses pixel-level thinning staircase
    into clean junctions. KNOWN LIMITATION, found testing this tool on a real drawn mark: a FILLED BLOB (a thick
    dab, not a thin brush line) skeletonizes into a complex medial-axis tree with many more branches than the
    artist intended, because every boundary-curvature feature of a 2D blob produces its own skeleton spur -- no
    noise floor cleanly separates "intended side branch" from "blob medial-axis noise" in that case. This tool
    reports branch COUNT and the coverage audit regardless, so a suspiciously high branch count on one component is
    visible immediately (compare size_px to its bounding-box diagonal: a component where size_px is large relative
    to a SMALL bounding diagonal is likely a blob, not a line) rather than silently producing a wrong read.
  * MIN_COMPONENT_PX (default 15): drops sub-stroke speckle before any graph work.

HISTORY: v1 (per-component diameter-path only) and v2 (added a 3px dangling-spur-only prune) are both superseded --
both of those LOST every side branch wherever a stroke touched another stroke or itself, which is this project's
actual use case (authored trunks WITH branches drawn as one connected mark). v3 (this file) decomposes the full
skeleton graph instead. v3's first draft of the graph-diameter step used a hand-rolled relaxation assuming a tree;
after edge contraction the graph can still contain cycles (confirmed: a real tested component contracted to 32
nodes / 62 edges, ~31 independent cycles), and the untested tree assumption caused an infinite relaxation loop that
crashed the Python interpreter. Fixed by using proper Dijkstra (two-sweep diameter approximation, scipy, always
terminates regardless of cycles) -- the same primitive this workspace's terrain_geom.least_cost_path already uses.
"""
from __future__ import annotations

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra as sp_dijkstra


# ------------------------------------------------------------------------------------------------- colour + hsv
def rgb_to_hsv_np(rgb):
    r, g, b = rgb[..., 0] / 255.0, rgb[..., 1] / 255.0, rgb[..., 2] / 255.0
    maxc = np.maximum(np.maximum(r, g), b)
    minc = np.minimum(np.minimum(r, g), b)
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
    return h * 360.0, s, maxc


# ------------------------------------------------------------------------------------------------- skeletonize
def zhang_suen_thin(mask):
    """Standard public-domain two-subiteration thinning, vectorized. No skimage on this host (R119-2: install
    nothing) -- written from scratch, not copied from any project or third-party source file."""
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


def _neighbor_count(skel):
    pad = np.pad(skel.astype(np.int32), 1)
    s = np.zeros_like(skel, dtype=np.int32)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dy == 0 and dx == 0:
                continue
            s += pad[1 + dy:1 + dy + skel.shape[0], 1 + dx:1 + dx + skel.shape[1]]
    return s


def _trace_raw_graph(skel):
    deg = _neighbor_count(skel)
    ys, xs = np.nonzero(skel)
    pts = set(zip(ys.tolist(), xs.tolist()))
    node_mask = skel & ((deg == 1) | (deg >= 3))
    nys, nxs = np.nonzero(node_mask)
    nodes = set(zip(nys.tolist(), nxs.tolist()))
    if not nodes and pts:
        nodes = {next(iter(pts))}
    visited_dir = set()
    edges = []

    def neighbors_of(p):
        y, x = p
        out = []
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy == 0 and dx == 0:
                    continue
                q = (y + dy, x + dx)
                if q in pts:
                    out.append(q)
        return out

    for n0 in list(nodes):
        for n1 in neighbors_of(n0):
            if (n0, n1) in visited_dir:
                continue
            path = [n0, n1]
            visited_dir.add((n0, n1))
            prev, cur = n0, n1
            while cur not in nodes:
                nbrs = [q for q in neighbors_of(cur) if q != prev]
                if not nbrs:
                    break
                nxt = nbrs[0]
                visited_dir.add((cur, nxt))
                path.append(nxt)
                prev, cur = cur, nxt
            visited_dir.add((path[-2], path[-1]))
            edges.append(path)
    return nodes, edges


class _UnionFind:
    def __init__(self, items):
        self.parent = {x: x for x in items}

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[ra] = rb


def _contract_short_edges(nodes, edges, floor_px):
    """Merges BOTH endpoints of any edge shorter than floor_px into one node, whether the endpoints are dangling
    ends or junctions (contracting only dangling spurs, as a first draft of this tool did, leaves the real noise --
    short junction-to-junction edges from pixel-level thinning staircase -- untouched: on a real test case that
    left 7,818 of 8,060 edges after 'pruning')."""
    uf = _UnionFind(nodes)
    n_short = 0
    for e in edges:
        if len(e) - 1 < floor_px:
            uf.union(e[0], e[-1])
            n_short += 1
    groups = {}
    for n in nodes:
        groups.setdefault(uf.find(n), []).append(n)
    group_pos = {g: (float(np.mean([p[0] for p in members])), float(np.mean([p[1] for p in members])))
                 for g, members in groups.items()}
    surviving = []
    for e in edges:
        if len(e) - 1 < floor_px:
            continue
        g0, g1 = uf.find(e[0]), uf.find(e[-1])
        if g0 == g1:
            continue
        surviving.append(dict(g0=g0, g1=g1, path=e))
    return group_pos, surviving, n_short


def _graph_diameter_path(group_pos, surviving_edges):
    """Two-sweep Dijkstra diameter approximation (always terminates, cycles or not -- see module docstring for why
    a hand-rolled tree-only version crashed)."""
    groups = list(group_pos.keys())
    idx_of = {g: i for i, g in enumerate(groups)}
    n = len(groups)
    if n == 0:
        return [], [], set()
    if not surviving_edges:
        return [groups[0]], [], set()
    rows, cols, w = [], [], []
    for e in surviving_edges:
        length = max(len(e["path"]) - 1, 1e-6)
        a, b = idx_of[e["g0"]], idx_of[e["g1"]]
        rows += [a, b]; cols += [b, a]; w += [length, length]
    graph = coo_matrix((w, (rows, cols)), shape=(n, n)).tocsr()
    d0 = sp_dijkstra(graph, indices=0, directed=False)
    a_idx = int(np.argmax(np.where(np.isfinite(d0), d0, -1)))
    dist_b, pred = sp_dijkstra(graph, indices=a_idx, directed=False, return_predecessors=True)
    b_idx = int(np.argmax(np.where(np.isfinite(dist_b), dist_b, -1)))
    main_idx_path = [b_idx]
    cur = b_idx
    while cur != a_idx and pred[cur] >= 0:
        cur = int(pred[cur])
        main_idx_path.append(cur)
    main_idx_path.reverse()
    main_path_groups = [groups[i] for i in main_idx_path]
    main_edge_idxs = set()
    for a, b in zip(main_idx_path[:-1], main_idx_path[1:]):
        ga, gb = groups[a], groups[b]
        for i, e in enumerate(surviving_edges):
            if {e["g0"], e["g1"]} == {ga, gb}:
                main_edge_idxs.add(i); break
    branch_edges = [(i, e) for i, e in enumerate(surviving_edges) if i not in main_edge_idxs]
    return main_path_groups, branch_edges, main_edge_idxs


def _stitch_polylines(main_path_groups, surviving_edges, main_edge_idxs, group_pos):
    main_groups_set = set(main_path_groups)
    main_poly = [group_pos[main_path_groups[0]]] if main_path_groups else []
    for a, b in zip(main_path_groups[:-1], main_path_groups[1:]):
        found = None
        for i in main_edge_idxs:
            e = surviving_edges[i]
            if {e["g0"], e["g1"]} == {a, b}:
                found = e; break
        if found is None:
            continue
        path = found["path"]
        if found["g0"] != a:
            path = list(reversed(path))
        main_poly.extend(path[1:-1])
        main_poly.append(group_pos[b])
    branches = []
    for i, e in enumerate(surviving_edges):
        if i in main_edge_idxs:
            continue
        g0, g1 = e["g0"], e["g1"]
        attach_group = g0 if g0 in main_groups_set else (g1 if g1 in main_groups_set else g0)
        path = e["path"]
        if attach_group == g1:
            path = list(reversed(path)); g0, g1 = g1, g0
        poly = [group_pos[g0]] + path[1:-1] + [group_pos[g1]]
        branches.append(dict(poly=poly, attach_group=attach_group))
    return main_poly, branches


def _process_component(mask_component, noise_floor_px):
    skel = zhang_suen_thin(mask_component)
    if skel.sum() == 0:
        skel = mask_component
    nodes, edges = _trace_raw_graph(skel)
    if not edges:
        ys, xs = np.nonzero(skel)
        pts = list(zip(ys.tolist(), xs.tolist()))
        if len(pts) < 2:
            return None
        return dict(main_poly=[pts[0], pts[-1]], branches=[], n_short_dropped=0)
    group_pos, surviving, n_short = _contract_short_edges(nodes, edges, noise_floor_px)
    if not surviving:
        ys, xs = np.nonzero(skel)
        pts = list(zip(ys.tolist(), xs.tolist()))
        return dict(main_poly=[pts[0], pts[len(pts) // 2], pts[-1]], branches=[], n_short_dropped=n_short)
    main_path_groups, branch_edges, main_edge_idxs = _graph_diameter_path(group_pos, surviving)
    main_poly, branches = _stitch_polylines(main_path_groups, surviving, main_edge_idxs, group_pos)
    return dict(main_poly=main_poly, branches=branches, n_short_dropped=n_short)


def _extract_colour(mask_panel, noise_floor_px, min_component_px, close_iters):
    closed = ndimage.binary_closing(mask_panel, structure=np.ones((3, 3), bool), iterations=close_iters)
    lab, n = ndimage.label(closed, structure=np.ones((3, 3), bool))
    results = []
    total_short = 0
    if n == 0:
        return results, closed, total_short
    sizes = ndimage.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1))
    slices = ndimage.find_objects(lab)
    for i in range(1, n + 1):
        if sizes[i - 1] < min_component_px:
            continue
        sl = slices[i - 1]
        pad = 2
        y0 = max(sl[0].start - pad, 0); x0 = max(sl[1].start - pad, 0)
        sub = (lab[sl] == i)
        sub_p = np.pad(sub, pad)
        res = _process_component(sub_p, noise_floor_px)
        if res is None:
            continue
        total_short += res["n_short_dropped"]
        main_poly = [(p[0] + y0, p[1] + x0) for p in res["main_poly"]]
        branches = [dict(poly=[(p[0] + y0, p[1] + x0) for p in b["poly"]]) for b in res["branches"]]
        ys_c, xs_c = np.nonzero(sub)
        bbox_diag = float(np.hypot(ys_c.max() - ys_c.min(), xs_c.max() - xs_c.min())) if len(ys_c) else 0.0
        results.append(dict(component_id=i, size_px=int(sizes[i - 1]), bbox_diag_px=round(bbox_diag, 1),
                             likely_blob=bool(sizes[i - 1] > 3 * bbox_diag * bbox_diag ** 0.0 and bbox_diag > 0 and sizes[i - 1] / max(bbox_diag, 1) > 20),
                             main_poly=main_poly, branches=branches))
    return results, closed, total_short


def _polyline_dense_points(poly, step_px=1.0):
    """Densifies a (y,x) polyline (pixel coords) at ~step_px spacing for coverage-distance checks."""
    arr = np.array(poly, dtype=np.float64)
    if len(arr) < 2:
        return arr
    out = [arr[0]]
    for a, b in zip(arr[:-1], arr[1:]):
        d = float(np.hypot(*(b - a)))
        n = max(int(d / step_px), 1)
        for t in np.linspace(0, 1, n + 1)[1:]:
            out.append(a + t * (b - a))
    return np.array(out)


def coverage_audit(drawn_mask, components, cell_px=1.0):
    """For every drawn-ink pixel, distance to the nearest extracted centreline point (main_poly + every branch,
    across all components), in NATIVE CELLS (cell_px lets the caller pass a non-1:1 px/cell scale; default 1:1).
    Returns share within 1 and 3 cells, plus a boolean 'uncovered' mask (>3 cells) at drawn_mask's own shape for a
    QA image."""
    H, W = drawn_mask.shape
    all_pts = []
    for c in components:
        all_pts.append(_polyline_dense_points(c["main_poly"]))
        for b in c["branches"]:
            all_pts.append(_polyline_dense_points(b["poly"]))
    ys_d, xs_d = np.nonzero(drawn_mask)
    n_drawn = len(ys_d)
    if n_drawn == 0:
        return dict(n_drawn_px=0, share_within_1px=None, share_within_3px=None, uncovered_mask=np.zeros_like(drawn_mask))
    if not all_pts or all(len(p) == 0 for p in all_pts):
        return dict(n_drawn_px=n_drawn, share_within_1px=0.0, share_within_3px=0.0, uncovered_mask=drawn_mask.copy())
    pts = np.concatenate([p for p in all_pts if len(p)], axis=0)
    # nearest-centreline distance via a coarse grid bucket to avoid an O(n_drawn x n_pts) blowup on dense strokes
    from scipy.spatial import cKDTree
    tree = cKDTree(pts)
    d, _ = tree.query(np.stack([ys_d, xs_d], axis=1), k=1)
    d_cells = d / cell_px
    within1 = d_cells <= 1.0
    within3 = d_cells <= 3.0
    uncovered = np.zeros_like(drawn_mask)
    uncov_ys, uncov_xs = ys_d[~within3], xs_d[~within3]
    uncovered[uncov_ys, uncov_xs] = True
    return dict(n_drawn_px=int(n_drawn), share_within_1px=round(float(within1.mean()), 4),
                share_within_3px=round(float(within3.mean()), 4), uncovered_mask=uncovered)


def extract_strokes(painted_plate_path, pristine_plate_path, panel_bbox,
                     red_hue_ranges=((340.0, 360.0), (0.0, 8.0)), orange_hue_range=(8.0, 44.0), sat_min=0.30,
                     noise_floor_px=3.0, min_component_px=15, close_iters_red=2, close_iters_orange=3,
                     expected_pristine_sha256=None):
    """The clean entry point. panel_bbox = dict(x0, y0, w, h) in the PLATE's own pixel frame (the panel the author
    drew strokes on). Returns a dict: registration, red (components + coverage), orange (components + coverage)."""
    import hashlib
    pristine_bytes = open(pristine_plate_path, "rb").read()
    pristine_sha = hashlib.sha256(pristine_bytes).hexdigest()
    if expected_pristine_sha256 is not None and pristine_sha != expected_pristine_sha256:
        raise AssertionError(f"pristine plate hash mismatch: got {pristine_sha}, expected {expected_pristine_sha256}")
    mine = np.array(Image.open(pristine_plate_path).convert("RGB"))
    auth_im = Image.open(painted_plate_path)
    auth_rgb = np.array(auth_im.convert("RGB"))
    if mine.shape != auth_rgb.shape:
        raise AssertionError(f"dimension mismatch: pristine {mine.shape} vs painted {auth_rgb.shape}")
    diff = np.any(mine != auth_rgb, axis=2)
    x0, y0, w, h = panel_bbox["x0"], panel_bbox["y0"], panel_bbox["w"], panel_bbox["h"]
    outside = diff.copy()
    outside[y0:y0 + h, x0:x0 + w] = False
    n_stray = int(outside.sum())
    lab_all, n_all = ndimage.label(diff, structure=np.ones((3, 3), bool))

    hue, sat, val = rgb_to_hsv_np(auth_rgb.astype(np.float64))
    red_mask_full = diff & (sat >= sat_min) & np.any(
        [(hue >= lo) & (hue <= hi) for lo, hi in red_hue_ranges], axis=0)
    orange_mask_full = diff & (sat >= sat_min) & (hue > orange_hue_range[0]) & (hue <= orange_hue_range[1])

    sl = (slice(y0, y0 + h), slice(x0, x0 + w))
    red_p = red_mask_full[sl]; orange_p = orange_mask_full[sl]

    red_components, red_closed, red_dropped = _extract_colour(red_p, noise_floor_px, min_component_px, close_iters_red)
    orange_components, orange_closed, orange_dropped = _extract_colour(orange_p, noise_floor_px, min_component_px, close_iters_orange)

    red_cov = coverage_audit(red_p, red_components)
    orange_cov = coverage_audit(orange_p, orange_components)

    n_red_branches = sum(len(c["branches"]) for c in red_components)
    n_orange_branches = sum(len(c["branches"]) for c in orange_components)

    return dict(
        registration=dict(dims_match=True, pristine_sha256=pristine_sha, changed_px=int(diff.sum()),
                           stray_px_outside_panel=n_stray, n_diff_components=int(n_all)),
        red=dict(components=red_components, n_components=len(red_components), n_branches=n_red_branches,
                 n_short_edges_contracted=red_dropped, coverage=red_cov),
        orange=dict(components=orange_components, n_components=len(orange_components), n_branches=n_orange_branches,
                    n_short_edges_contracted=orange_dropped, coverage=orange_cov),
        params=dict(noise_floor_px=noise_floor_px, min_component_px=min_component_px, sat_min=sat_min,
                    red_hue_ranges=red_hue_ranges, orange_hue_range=orange_hue_range),
    )


if __name__ == "__main__":
    # SMOKE TEST ONLY (per the coordinator: "do not run it on the old sketch except as a smoke test") -- exercises
    # every code path (registration, both colours, the previously-crashing blob component, coverage audit) without
    # being treated as a new design deliverable. Prints a short summary and exits.
    import time
    import ws_common as C

    t0 = time.time()
    res = extract_strokes(
        painted_plate_path=str(C.PROJECT / "Review" / "Cearoi reference images" / "PLATE_L2_overlay_carve fjord update.png"),
        pristine_plate_path=str(C.WS / "PLATE_L2_overlay_carve.png"),
        panel_bbox=dict(x0=2008, y0=200, w=1968, h=1297),
        expected_pristine_sha256="41f5342f634fc3aef11257b94e72706568ac5c5ade978a372a06b2b0d1b3eec3",
    )
    dt = time.time() - t0
    print(f"[smoke test, {dt:.1f}s] registration:", res["registration"])
    print(f"RED: {res['red']['n_components']} components, {res['red']['n_branches']} branches, "
          f"coverage within1={res['red']['coverage']['share_within_1px']}, within3={res['red']['coverage']['share_within_3px']}")
    print(f"ORANGE: {res['orange']['n_components']} components, {res['orange']['n_branches']} branches, "
          f"coverage within1={res['orange']['coverage']['share_within_1px']}, within3={res['orange']['coverage']['share_within_3px']}")
    blobs = [c for c in res["orange"]["components"] if c["likely_blob"]]
    print(f"orange components flagged likely_blob: {[c['component_id'] for c in blobs]}")
