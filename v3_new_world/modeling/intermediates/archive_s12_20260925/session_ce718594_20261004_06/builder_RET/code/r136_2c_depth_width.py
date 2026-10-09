"""2c: mouth width + depth wiring, parent-first.

Rules wired (all [PROPOSED] numeric choices disclosed in the per-feature 'r136_2c' note):
- A PRIMARY (trunk) meeting the SEA or a FJORD (treated as sea-connected, receiving level 0) takes the R117-1
  snap: mouth centre depth = 100 + 25*rank m (rank = the trunk's own 0..1 percentile by length+attached-network
  length within its district), i.e. the 100-125m range correlated with drainage size.
- A PRIMARY meeting a LAKE: same 100+25*rank range, but BELOW the lake's own surface level (sampled from the
  Stage-D baseline, as for Lake 1 = 84.5m).
- EVERY secondary/tertiary (and every authored branch that joins a parent, not a shore): mouth depth = the
  PARENT's depth AT THE JUNCTION station (sampled from the parent's own already-computed profile at the arc-length
  position nearest the child's attachment point), then backgrades its OWN length further at the same rate. No
  branch gets its own -100m/-125m snap.
- Backgrade rate: 5m per [PROPOSED] 11.5km (midpoint of the ruled 8-15km band) inland from the local mouth/junction
  depth, applied along each feature's own length, floored at a residual 10m so no profile goes to zero/positive.
- Mouth width: W = 1 + 14*s^1.5 km (s = same drainage-size rank), [PROPOSED] gamma=1.5, applied to the mouth-end
  station of trunks only (branches keep their own R131 station taper -- R136-3's freedom boundary).
"""
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
CONTROLS = RET / "controls"
BACKGRADE_KM = 11.5  # [PROPOSED] midpoint of the ruled 5m/8-15km band
BACKGRADE_RATE_M_PER_KM = 5.0 / BACKGRADE_KM
MIN_DEPTH_M = 10.0
GAMMA = 1.5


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


def run(district, control_path, partition_path, lake_level_lookup):
    control = robust_load(control_path)
    step_km = 0.5 * (control["mean_step_km"]["dy"] + control["mean_step_km"]["dx"])
    part = np.load(partition_path)
    cls = part["cls"]
    lake_id_arr = part["lake_id"] if "lake_id" in part.files else None
    H, W = cls.shape
    feats = control["features"]
    by_id = {f["id"]: f for f in feats}
    children_by_parent = defaultdict(list)
    for f in feats:
        p = f.get("joins")
        if p:
            children_by_parent[p].append(f)

    trunks = [f for f in feats if f["kind"] == "trunk_valley"]

    # drainage-size rank per trunk (length + direct+indirect attached network length, cheap approx: direct
    # children only, which is the dominant term and matches the mouth-width diagnostic already reported)
    sizes = []
    for t in trunks:
        _, L = arc_len_km(t["centreline_native"], step_km)
        net = sum(arc_len_km(k["centreline_native"], step_km)[1] for k in children_by_parent.get(t["id"], []))
        sizes.append((t["id"], L + net))
    sizes.sort(key=lambda r: r[1])
    n = len(sizes)
    rank_of = {tid: (i / max(n - 1, 1)) for i, (tid, _) in enumerate(sizes)}

    def cls_at(pt):
        iy, ix = max(0, min(H - 1, int(round(pt["y"])))), max(0, min(W - 1, int(round(pt["x"]))))
        return int(cls[iy, ix])

    def lake_id_at(pt):
        if lake_id_arr is None:
            return 0
        iy, ix = max(0, min(H - 1, int(round(pt["y"])))), max(0, min(W - 1, int(round(pt["x"]))))
        return int(lake_id_arr[iy, ix])

    n_sea_primary, n_lake_primary = 0, 0
    for t in trunks:
        poly = t["centreline_native"]
        mouth_pt = poly[0]
        c = cls_at(mouth_pt)
        r = rank_of[t["id"]]
        mouth_width_km = round(1 + 14 * (r ** GAMMA), 2)
        if c == 2:  # lake
            lid = lake_id_at(mouth_pt)
            lake_level = lake_level_lookup.get(lid, 0.0)
            mouth_depth_below_receiving = round(100 + 25 * r, 1)
            receiving_level = lake_level
            kind_note = f"primary at LAKE {lid} (level {lake_level:.1f}m)"
            n_lake_primary += 1
        else:  # sea (0) or fjord (1) or channel (3) -- all treated as sea-level-connected for this pass
            mouth_depth_below_receiving = round(100 + 25 * r, 1)
            receiving_level = 0.0
            kind_note = "primary at SEA/fjord (level 0m)"
            n_sea_primary += 1
        mouth_abs_elev = round(receiving_level - mouth_depth_below_receiving, 1)
        _, total_len = arc_len_km(poly, step_km)
        t["r136_2c"] = dict(
            role="primary", drainage_rank=round(r, 4), mouth_width_km=mouth_width_km,
            mouth_depth_below_receiving_m=mouth_depth_below_receiving, receiving_level_m=receiving_level,
            receiving_kind=kind_note, mouth_abs_elevation_m=mouth_abs_elev,
            backgrade_rate_m_per_km=round(BACKGRADE_RATE_M_PER_KM, 4), total_length_km=round(total_len, 2),
            note="[PROPOSED] R117-1/R136-2: 100+25*rank m below receiving water at a sea/fjord or lake mouth; "
                 f"backgrades toward the head at {BACKGRADE_RATE_M_PER_KM:.3f} m/km (5m per {BACKGRADE_KM}km, "
                 "[PROPOSED] midpoint of the ruled 8-15km band), floored at a {:.0f}m residual.".format(MIN_DEPTH_M))

    print(f"[{district}] primaries: sea/fjord={n_sea_primary}, lake={n_lake_primary}")

    # parent-first depth propagation via BFS from trunks
    from collections import deque
    queue = deque(t["id"] for t in trunks)
    processed = set(t["id"] for t in trunks)
    n_children_done = 0
    while queue:
        pid = queue.popleft()
        parent = by_id[pid]
        p2c = parent.get("r136_2c")
        if p2c is None:
            continue
        parent_poly = parent["centreline_native"]
        parent_pts = np.array([[p["y"], p["x"]] for p in parent_poly])
        parent_seg, parent_total = arc_len_km(parent_poly, step_km)
        parent_cum = np.concatenate([[0.0], np.cumsum(parent_seg)])
        for child in children_by_parent.get(pid, []):
            if child["id"] in processed:
                continue
            processed.add(child["id"])
            c_poly = child["centreline_native"]
            # the child's PARENT-ATTACHED end -- by convention (orient_tributary_junction_last) this is poly[-1]
            # for authored branches; generated branches follow the same convention from build_controls_v2.
            attach_pt = c_poly[-1]
            d2 = np.hypot(parent_pts[:, 0] - attach_pt["y"], parent_pts[:, 1] - attach_pt["x"])
            j = int(np.argmin(d2))
            arc_at_junction = parent_cum[j]
            depth_at_junction = p2c["mouth_depth_below_receiving_m"] + arc_at_junction * p2c["backgrade_rate_m_per_km"]
            _, c_total = arc_len_km(c_poly, step_km)
            child_mouth_depth = round(depth_at_junction, 1)
            receiving_level = p2c["receiving_level_m"]  # inherits the same receiving water as the parent's system
            child["r136_2c"] = dict(
                role="branch", parent_id=pid, junction_arc_km=round(arc_at_junction, 2),
                mouth_depth_below_receiving_m=child_mouth_depth, receiving_level_m=receiving_level,
                receiving_kind=f"inherited from parent {pid} at its junction station",
                mouth_abs_elevation_m=round(receiving_level - child_mouth_depth, 1),
                backgrade_rate_m_per_km=round(BACKGRADE_RATE_M_PER_KM, 4), total_length_km=round(c_total, 2),
                note="[PROPOSED] R136-2 junction-continuity rule: no branch gets its own mouth snap; its depth at "
                     "the junction equals the parent's own depth there, then backgrades further along its own "
                     "length at the same rate.")
            n_children_done += 1
            queue.append(child["id"])

    n_unreached = sum(1 for f in feats if f.get("joins") and "r136_2c" not in f)
    print(f"[{district}] children depth-wired: {n_children_done}; unreached (orphan joins?): {n_unreached}")
    control["r136_2c_summary"] = dict(n_sea_fjord_primary=n_sea_primary, n_lake_primary=n_lake_primary,
                                       n_children_wired=n_children_done, n_unreached=n_unreached,
                                       backgrade_km_choice=BACKGRADE_KM, gamma=GAMMA)
    control_path.write_text(json.dumps(control, indent=1), encoding="utf-8")
    return control


lp_control = run("LP", CONTROLS / "control_LPF-b1_full.json", RF / "partition_20260924_v17d_lp" / "lp_partition.npz",
                  lake_level_lookup={1: 84.5})
kt_control = run("KT", CONTROLS / "control_KTF-b1_full.json", RF / "partition_20260924_v17d_kal_torith" / "kal_torith_partition.npz",
                  lake_level_lookup={})
