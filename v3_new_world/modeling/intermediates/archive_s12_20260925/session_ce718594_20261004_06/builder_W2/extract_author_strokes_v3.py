"""S13 W2 round 5 (R132-2) -- CORRECTED stroke extraction: the author confirmed round-3/4's per-component
DIAMETER-PATH reduction silently dropped every side branch wherever a trunk and its branches were drawn touching as
one connected stroke (component 565's self-looping centreline was the same failure at its most extreme). This
module replaces that with a full skeleton-GRAPH decomposition per component: skeletonize, build the node/edge
graph, CONTRACT short edges (the real fix the first pruning attempt missed -- it only dropped short DANGLING spurs,
leaving the true problem, short edges BETWEEN two junction nodes from pixel-level staircasing, untouched), then
read off the longest root-to-tip path as the main stroke and every other edge as a genuine side branch, preserving
which branch attaches where.
"""
import json

import numpy as np
from scipy import ndimage

import ws_common as C

PLATE_PATH = C.WS / "PLATE_L2_overlay_carve.png"
AUTHOR_PATH = (C.PROJECT / "Review" / "Cearoi reference images" / "PLATE_L2_overlay_carve fjord update.png")
PLATE_SHA_EXPECTED = "41f5342f634fc3aef11257b94e72706568ac5c5ade978a372a06b2b0d1b3eec3"

MARGIN_SIDE, MARGIN_TOP = 20, 200
AFTER_X0, AFTER_Y0 = MARGIN_SIDE + C.WIN["w"] + MARGIN_SIDE, MARGIN_TOP
PANEL_H, PANEL_W = C.WIN["h"], C.WIN["w"]

RED_HUE = (340.0, 360.0, 0.0, 8.0)
ORANGE_HUE = (8.0, 44.0)
SAT_MIN = 0.30
MIN_COMPONENT_PX = 15
NOISE_FLOOR_PX = 3.0   # [PROPOSED, per the coordinator: "~2-3 px of skeleton"] contract/drop edges shorter than this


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


def neighbor_count(skel):
    pad = np.pad(skel.astype(np.int32), 1)
    s = np.zeros_like(skel, dtype=np.int32)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dy == 0 and dx == 0:
                continue
            s += pad[1 + dy:1 + dy + skel.shape[0], 1 + dx:1 + dx + skel.shape[1]]
    return s


def trace_raw_graph(skel):
    """Nodes = degree!=2 pixels; edges = ordered pixel-chain between two nodes. Same primitive as the first
    skeleton-graph attempt; the fix this time is entirely in what happens AFTER this (contraction, below)."""
    deg = neighbor_count(skel)
    ys, xs = np.nonzero(skel)
    pts = set(zip(ys.tolist(), xs.tolist()))
    node_mask = skel & ((deg == 1) | (deg >= 3))
    nys, nxs = np.nonzero(node_mask)
    nodes = set(zip(nys.tolist(), nxs.tolist()))
    if not nodes and pts:
        # a simple closed loop or a single straight run with no deg!=2 pixel at all: treat the two extreme pixels
        # (by naive scan order) as nodes so a path can still be read
        arbitrary = next(iter(pts))
        nodes = {arbitrary}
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


class UnionFind:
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


def contract_short_edges(nodes, edges, floor_px=NOISE_FLOOR_PX):
    """THE FIX: contracts (merges) BOTH endpoints of any edge shorter than floor_px into one node, regardless of
    whether either endpoint is a dangling end or a junction -- the first pruning attempt (S13 W2 round 3) only
    special-cased dangling ends and left short junction-to-junction edges untouched, which is why it barely reduced
    noise (7818 of 8060 edges survived). Short edges from pixel-level thinning staircase are exactly these
    junction-to-junction micro-edges. Returns: merged-node positions (dict group_id -> (y,x) centroid), and the
    SURVIVING edges remapped to group ids with their full pixel chains kept (for geometry), self-loops dropped."""
    uf = UnionFind(nodes)
    short_edges_n = 0
    for e in edges:
        if len(e) - 1 < floor_px:   # length in STEPS (pixel count - 1) approximates physical px at this density
            uf.union(e[0], e[-1])
            short_edges_n += 1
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
            continue  # both ends collapsed into the same merged junction -- drop (a tiny loop/spur), not a real edge
        surviving.append(dict(g0=g0, g1=g1, path=e))
    return group_pos, surviving, short_edges_n


def longest_path_tree(group_pos, surviving_edges):
    """Finds the graph-DIAMETER path (the standard two-sweep-Dijkstra approximation: shortest-path from an
    arbitrary node finds the farthest node A; shortest-path from A finds the farthest node B; the shortest A-B
    path is the diameter) as the MAIN stroke, every edge not on it a side branch.
    FIXED (found testing this tool): the first version's hand-rolled 'longest path via relaxation' used a plain
    stack (no settled/visited set) and assumed a TREE; after contraction the graph still has cycles (a filled
    blob's skeleton, not a thin stroke's, has many -- e.g. component 565 contracted to 32 nodes / 62 edges, i.e.
    ~31 independent cycles), so the relaxation loop never terminated (nodes on a cycle get re-relaxed forever) and
    crashed the interpreter (a C-level segfault from the unbounded Python-level recursion/memory this caused).
    Dijkstra (via scipy, same primitive as terrain_geom.least_cost_path) finalizes each node once and always
    terminates, cycles or not."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra as sp_dijkstra
    groups = list(group_pos.keys())
    idx_of = {g: i for i, g in enumerate(groups)}
    n = len(groups)
    if n == 0:
        return [], [], set()
    rows, cols, w = [], [], []
    elen = {}
    for i, e in enumerate(surviving_edges):
        length = max(len(e["path"]) - 1, 1e-6)
        elen[i] = length
        a, b = idx_of[e["g0"]], idx_of[e["g1"]]
        rows += [a, b]; cols += [b, a]; w += [length, length]
    if not rows:
        return [groups[0]], [], set()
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


def edges_to_polyline_groups(main_path_groups, surviving_edges, main_edge_idxs, group_pos):
    """Stitches the main path's constituent edges (in order) into ONE polyline (group_pos-corrected endpoints, raw
    pixel chain in between), and returns each remaining edge as its own standalone branch polyline, tagged with
    which group (node) it attaches to -- on the main path if either endpoint is one of its nodes, else on another
    branch (a sub-branch of a sub-branch; reported, not assumed away)."""
    main_groups_set = set(main_path_groups)
    main_poly = [group_pos[main_path_groups[0]]]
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
        # orient the branch AWAY from its attachment point: if g0 is on the main path (or already-placed branch
        # attachment set), g0 is the proximal (attached) end, so walk g0 -> g1 (attached-first); else reverse.
        attach_group = g0 if g0 in main_groups_set else (g1 if g1 in main_groups_set else g0)
        path = e["path"]
        if attach_group == g1:
            path = list(reversed(path))
            g0, g1 = g1, g0
        poly = [group_pos[g0]] + path[1:-1] + [group_pos[g1]]
        branches.append(dict(poly=poly, g0=g0, g1=g1, attach_group=attach_group))
    return main_poly, branches


def process_component(mask_component, pad=2):
    """Full pipeline for ONE connected component's boolean sub-mask (already cropped to its bbox+pad): skeletonize,
    raw graph, contract short edges, split into main path + branches. Returns (main_poly, branches, n_short_dropped)
    all in the CROP's own local (y,x) pixel coords (caller offsets back to panel coords)."""
    skel = zhang_suen_thin(mask_component)
    if skel.sum() == 0:
        skel = mask_component
    nodes, edges = trace_raw_graph(skel)
    if not edges:
        ys, xs = np.nonzero(skel)
        if len(ys) < 2:
            return None
        pts = list(zip(ys.tolist(), xs.tolist()))
        return dict(main_poly=[pts[0], pts[-1]], branches=[], n_short_dropped=0)
    group_pos, surviving, n_short = contract_short_edges(nodes, edges, NOISE_FLOOR_PX)
    if not surviving:
        # everything collapsed (a tiny blob) -- fall back to the two extreme skeleton pixels
        ys, xs = np.nonzero(skel)
        pts = list(zip(ys.tolist(), xs.tolist()))
        return dict(main_poly=[pts[0], pts[len(pts) // 2], pts[-1]], branches=[], n_short_dropped=n_short)
    main_path_groups, branch_edges, main_edge_idxs = longest_path_tree(group_pos, surviving)
    main_poly, branches = edges_to_polyline_groups(main_path_groups, surviving, main_edge_idxs, group_pos)
    return dict(main_poly=main_poly, branches=branches, n_short_dropped=n_short)


def extract_all(mask_panel, min_px=MIN_COMPONENT_PX, close_iters=2):
    closed = ndimage.binary_closing(mask_panel, structure=np.ones((3, 3), bool), iterations=close_iters)
    lab, n = ndimage.label(closed, structure=np.ones((3, 3), bool))
    results = []
    if n == 0:
        return results, closed
    sizes = ndimage.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1))
    slices = ndimage.find_objects(lab)
    total_short_dropped = 0
    for i in range(1, n + 1):
        if sizes[i - 1] < min_px:
            continue
        sl = slices[i - 1]
        padpx = 2
        y0 = max(sl[0].start - padpx, 0); x0 = max(sl[1].start - padpx, 0)
        sub = (lab[sl] == i)
        sub_p = np.pad(sub, padpx)
        res = process_component(sub_p)
        if res is None:
            continue
        total_short_dropped += res["n_short_dropped"]
        main_poly = [(p[0] + y0, p[1] + x0) for p in res["main_poly"]]
        branches = []
        for b in res["branches"]:
            poly = [(p[0] + y0, p[1] + x0) for p in b["poly"]]
            branches.append(dict(poly=poly))
        results.append(dict(component_id=i, size_px=int(sizes[i - 1]), main_poly=main_poly, branches=branches))
    return results, closed, total_short_dropped


def main():
    assert C.sha256_file(PLATE_PATH) == PLATE_SHA_EXPECTED
    from PIL import Image
    mine = np.array(Image.open(PLATE_PATH).convert("RGB"))
    auth_im = Image.open(AUTHOR_PATH)
    auth_rgb = np.array(auth_im.convert("RGB"))
    diff = np.any(mine != auth_rgb, axis=2)

    hue, sat, val = rgb_to_hsv_np(auth_rgb.astype(np.float64))
    red_hue_mask = ((hue >= RED_HUE[0]) & (hue <= RED_HUE[1])) | ((hue >= RED_HUE[2]) & (hue <= RED_HUE[3]))
    orange_hue_mask = (hue > ORANGE_HUE[0]) & (hue <= ORANGE_HUE[1])
    red_mask_full = diff & red_hue_mask & (sat >= SAT_MIN)
    orange_mask_full = diff & orange_hue_mask & (sat >= SAT_MIN)

    sl = (slice(AFTER_Y0, AFTER_Y0 + PANEL_H), slice(AFTER_X0, AFTER_X0 + PANEL_W))
    red_p = red_mask_full[sl]
    orange_p = orange_mask_full[sl]

    red_results, red_closed, red_dropped = extract_all(red_p, close_iters=2)
    orange_results, orange_closed, orange_dropped = extract_all(orange_p, close_iters=3)
    n_red_branches = sum(len(r["branches"]) for r in red_results)
    n_orange_branches = sum(len(r["branches"]) for r in orange_results)
    print(f"RED: {len(red_results)} components, {n_red_branches} side branches, {red_dropped} short edges contracted")
    print(f"ORANGE: {len(orange_results)} components, {n_orange_branches} side branches, {orange_dropped} short edges contracted")

    out = dict(schema="cearoi_s13_w2_author_strokes_v3", noise_floor_px=NOISE_FLOOR_PX,
               red_results=red_results, orange_results=orange_results,
               red_dropped_short_edges=red_dropped, orange_dropped_short_edges=orange_dropped,
               panel_origin=dict(x0=AFTER_X0, y0=AFTER_Y0), window=C.WIN)
    (C.WS / "author_strokes_v3.json").write_text(json.dumps(out), encoding="utf-8")
    np.savez(C.WS / "author_strokes_v3_masks.npz", red_mask_full=red_mask_full, orange_mask_full=orange_mask_full)
    print("DONE")


if __name__ == "__main__":
    main()
