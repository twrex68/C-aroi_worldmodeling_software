"""Root-cause fix for the 294 (LP) unwired features: they descend from AUTHORED 'unattached orange' branches (no
`joins` field, not a trunk_valley -- 30 such roots previously flagged, not force-attached to any trunk) which my
trunk-seeded BFS never visited. Treat each such root as its own primary (same sea/fjord/lake mouth-depth+width
rule as a trunk, using ITS OWN mouth end), then re-run the parent-first BFS seeded from trunks + these roots so
their descendants get wired too. Target: zero unreached afterward."""
import json
from collections import deque
from pathlib import Path

import numpy as np

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
CONTROLS = RET / "controls"
BACKGRADE_KM = 11.5
BACKGRADE_RATE_M_PER_KM = 5.0 / BACKGRADE_KM
GAMMA = 1.5
MOUTH_TAPER_RATIOS = (1.0, 0.65, 0.40)


def robust_load(path, attempts=8):
    last_err = None
    for _ in range(attempts):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                return json.loads(fh.read())
        except json.JSONDecodeError as e:
            last_err = e
    raise last_err


def arc_len_km(poly, step_km):
    pts = np.array([[p["y"], p["x"]] for p in poly])
    seg = np.hypot(np.diff(pts[:, 0]), np.diff(pts[:, 1])) * step_km
    return seg, float(seg.sum())


def run(name, control_path, partition_path, lake_level_lookup):
    control = robust_load(control_path)
    step_km = 0.5 * (control["mean_step_km"]["dy"] + control["mean_step_km"]["dx"])
    part = np.load(partition_path)
    cls = part["cls"]
    lake_id_arr = part["lake_id"] if "lake_id" in part.files else None
    H, W = cls.shape
    feats = control["features"]
    by_id = {f["id"]: f for f in feats}
    children_by_parent = {}
    for f in feats:
        p = f.get("joins")
        if p:
            children_by_parent.setdefault(p, []).append(f)

    trunks = [f for f in feats if f["kind"] == "trunk_valley"]
    unwired = [f for f in feats if f.get("joins") and "r136_2c" not in f]
    unattached_roots = sorted({f["joins"] for f in unwired if by_id.get(f["joins"], {}).get("joins") is None
                                and by_id[f["joins"]]["kind"] != "trunk_valley"})
    # also directly include any authored_stroke with no joins and not a trunk that has unwired descendants somewhere
    root_feats = [by_id[r] for r in unattached_roots if r in by_id]
    print(f"[{name}] unwired before fix: {len(unwired)}; unattached-orange roots found: {len(root_feats)}")

    def cls_at(pt):
        iy, ix = max(0, min(H - 1, int(round(pt["y"])))), max(0, min(W - 1, int(round(pt["x"]))))
        return int(cls[iy, ix])

    def lake_id_at(pt):
        if lake_id_arr is None:
            return 0
        iy, ix = max(0, min(H - 1, int(round(pt["y"])))), max(0, min(W - 1, int(round(pt["x"]))))
        return int(lake_id_arr[iy, ix])

    # rank these roots among themselves (own small population) by length -- same method as trunks
    sizes = []
    for f in root_feats:
        _, L = arc_len_km(f["centreline_native"], step_km)
        net = sum(arc_len_km(k["centreline_native"], step_km)[1] for k in children_by_parent.get(f["id"], []))
        sizes.append((f["id"], L + net))
    sizes.sort(key=lambda r: r[1])
    n = len(sizes)
    rank_of = {fid: (i / max(n - 1, 1)) for i, (fid, _) in enumerate(sizes)} if n else {}

    for f in root_feats:
        poly = f["centreline_native"]
        # these have no proven seaward-first orientation guarantee (never part of the 2a trunk fix) -- use the
        # shore-nearer end as the mouth for this purpose only (read-only choice of which end, no reordering needed
        # since we only need a depth/width VALUE here, not a carve centreline orientation)
        p0, p1 = poly[0], poly[-1]
        c0, c1 = cls_at(p0), cls_at(p1)
        mouth_pt = p0 if c0 in (0, 1, 2, 3) else (p1 if c1 in (0, 1, 2, 3) else p0)
        c = cls_at(mouth_pt)
        r = rank_of.get(f["id"], 0.5)
        mouth_width_km = round(1 + 14 * (r ** GAMMA), 2)
        if c == 2:
            lid = lake_id_at(mouth_pt)
            receiving_level = lake_level_lookup.get(lid, 0.0)
            kind_note = f"unattached-orange primary at LAKE {lid} (level {receiving_level:.1f}m)"
        else:
            receiving_level = 0.0
            kind_note = "unattached-orange primary at SEA/fjord (level 0m) or no clear shore found (defaulted to sea)"
        mouth_depth = round(100 + 25 * r, 1)
        _, total_len = arc_len_km(poly, step_km)
        f["r136_2c"] = dict(
            role="primary_unattached", drainage_rank=round(r, 4), mouth_width_km=mouth_width_km,
            mouth_depth_below_receiving_m=mouth_depth, receiving_level_m=receiving_level,
            receiving_kind=kind_note, mouth_abs_elevation_m=round(receiving_level - mouth_depth, 1),
            backgrade_rate_m_per_km=round(BACKGRADE_RATE_M_PER_KM, 4), total_length_km=round(total_len, 2),
            note="[PROPOSED] this authored branch has no trunk parent (one of the 'unattached orange' flags, no "
                 "trunk found within 15km at build time) -- treated as its own primary for depth/width purposes "
                 "only, using its own shore-nearer end as the reference mouth.")

    # re-run BFS seeded from trunks + these roots
    queue = deque([t["id"] for t in trunks] + [f["id"] for f in root_feats])
    processed = set(queue)
    n_newly = 0
    while queue:
        pid = queue.popleft()
        parent = by_id[pid]
        p2c = parent.get("r136_2c")
        if p2c is None:
            continue
        parent_pts = np.array([[p["y"], p["x"]] for p in parent["centreline_native"]])
        parent_seg, _ = arc_len_km(parent["centreline_native"], step_km)
        parent_cum = np.concatenate([[0.0], np.cumsum(parent_seg)])
        for child in children_by_parent.get(pid, []):
            if child["id"] in processed:
                continue
            processed.add(child["id"])
            if "r136_2c" not in child:
                c_poly = child["centreline_native"]
                attach_pt = c_poly[-1]
                d2 = np.hypot(parent_pts[:, 0] - attach_pt["y"], parent_pts[:, 1] - attach_pt["x"])
                j = int(np.argmin(d2))
                arc_at_junction = parent_cum[j]
                depth_at_junction = p2c["mouth_depth_below_receiving_m"] + arc_at_junction * p2c["backgrade_rate_m_per_km"]
                _, c_total = arc_len_km(c_poly, step_km)
                child["r136_2c"] = dict(
                    role="branch", parent_id=pid, junction_arc_km=round(arc_at_junction, 2),
                    mouth_depth_below_receiving_m=round(depth_at_junction, 1), receiving_level_m=p2c["receiving_level_m"],
                    receiving_kind=f"inherited from parent {pid} at its junction station",
                    mouth_abs_elevation_m=round(p2c["receiving_level_m"] - depth_at_junction, 1),
                    backgrade_rate_m_per_km=round(BACKGRADE_RATE_M_PER_KM, 4), total_length_km=round(c_total, 2),
                    note="[PROPOSED] junction-continuity: depth inherited from parent at the junction, backgraded further.")
                n_newly += 1
            queue.append(child["id"])

    # now (re-)wire floor_depth + width for everything with r136_2c (idempotent re-application is fine)
    n_depth_wired = 0
    n_width_wired = 0
    for f in feats:
        c2 = f.get("r136_2c")
        if c2 is None:
            continue
        f["floor_depth_m_below_local_upland"] = c2["mouth_depth_below_receiving_m"]
        n_depth_wired += 1
        if c2.get("role") in ("primary", "primary_unattached"):
            mouth_w = c2["mouth_width_km"]
            f["stations"] = [
                dict(frac=0.0, label="mouth", width_km=round(mouth_w * MOUTH_TAPER_RATIOS[0], 2)),
                dict(frac=0.5, label="mid", width_km=round(mouth_w * MOUTH_TAPER_RATIOS[1], 2)),
                dict(frac=1.0, label="head", width_km=round(mouth_w * MOUTH_TAPER_RATIOS[2], 2)),
            ]
            n_width_wired += 1

    n_unreached_final = sum(1 for f in feats if f.get("joins") and "r136_2c" not in f)
    print(f"[{name}] newly wired via unattached-orange roots: {n_newly}; final unreached: {n_unreached_final}")
    print(f"[{name}] total depth wired: {n_depth_wired}/{len(feats)}; total mouth-width stations: {n_width_wired}")
    control["r136_2c_unattached_fix"] = dict(n_roots=len(root_feats), n_newly_wired=n_newly,
                                              n_unreached_final=n_unreached_final)
    control_path.write_text(json.dumps(control, indent=1), encoding="utf-8")


run("LP", CONTROLS / "control_LPF-b1_full.json", RF / "partition_20260924_v17d_lp" / "lp_partition.npz", {1: 84.5})
run("KT", CONTROLS / "control_KTF-b1_full.json", RF / "partition_20260924_v17d_kal_torith" / "kal_torith_partition.npz", {})
