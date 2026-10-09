"""builder_RET round 2 -- merge LP's 5 plates (4 overlap seams) in native space. Same dedup method as
merge_district.py (round 1, ET/KE): a component's centroid in the overlap band is matched against the ADJACENT
plate's same-colour components by symmetric nearest-point distance <= MATCH_THRESHOLD_CELLS, keep the larger
(more ink). The 4 overlaps are column bands that do not themselves overlap each other, so all 4 are resolved
independently in one pass (not a sequential chain) and then every plate's surviving components are unioned.
"""
import json
import sys
from pathlib import Path

import numpy as np

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
EXTRACT = RET / "extractions"
OUT = RET / "merged"
OUT.mkdir(exist_ok=True)

MATCH_THRESHOLD_CELLS = 8.0  # [PROPOSED], same as round 1

OVERLAPS = [("LP-F1", "LP-F2", 1468, 1898), ("LP-F2", "LP-F3", 3063, 3493),
            ("LP-F3", "LP-F4", 4658, 5088), ("LP-F4", "LP-F5", 6253, 6683)]
PLATES = ["LP-F1", "LP-F2", "LP-F3", "LP-F4", "LP-F5"]


def all_points_native(comp):
    pts = [np.array(comp["main_poly_native"], dtype=np.float64)]
    for b in comp["branches"]:
        pts.append(np.array(b["poly_native"], dtype=np.float64))
    pts = [p for p in pts if len(p)]
    return np.concatenate(pts, axis=0) if pts else np.zeros((0, 2))


def centroid(pts):
    return pts.mean(axis=0) if len(pts) else np.array([np.nan, np.nan])


def nearest_mean_dist(ptsA, ptsB):
    if len(ptsA) == 0 or len(ptsB) == 0:
        return np.inf
    from scipy.spatial import cKDTree
    tA = cKDTree(ptsA); tB = cKDTree(ptsB)
    dAB, _ = tB.query(ptsA, k=1)
    dBA, _ = tA.query(ptsB, k=1)
    return 0.5 * (dAB.mean() + dBA.mean())


def main():
    data = {}
    for pid in PLATES:
        data[pid] = json.loads((EXTRACT / f"{pid}_extracted.json").read_text(encoding="utf-8"))

    all_matches = {"red": [], "orange": []}
    dropped = {"red": set(), "orange": set()}  # (plate, component_id)

    for colour in ("red", "orange"):
        for pa, pb, x0, x1 in OVERLAPS:
            comps_a = data[pa][colour]["components"]
            comps_b = data[pb][colour]["components"]
            pts_a = {c["component_id"]: all_points_native(c) for c in comps_a}
            pts_b = {c["component_id"]: all_points_native(c) for c in comps_b}
            cen_a = {cid: centroid(p) for cid, p in pts_a.items()}
            cen_b = {cid: centroid(p) for cid, p in pts_b.items()}
            a_in = [c["component_id"] for c in comps_a if x0 <= cen_a[c["component_id"]][1] <= x1]
            b_in = [c["component_id"] for c in comps_b if x0 <= cen_b[c["component_id"]][1] <= x1]
            sizes_a = {c["component_id"]: c["size_px"] for c in comps_a}
            sizes_b = {c["component_id"]: c["size_px"] for c in comps_b}
            used_b = set()
            for aid in a_in:
                best_bid, best_score = None, np.inf
                for bid in b_in:
                    if bid in used_b:
                        continue
                    score = nearest_mean_dist(pts_a[aid], pts_b[bid])
                    if score < best_score:
                        best_score, best_bid = score, bid
                if best_bid is not None and best_score <= MATCH_THRESHOLD_CELLS:
                    used_b.add(best_bid)
                    sa, sb = sizes_a[aid], sizes_b[best_bid]
                    keep = (pa, aid) if sa >= sb else (pb, best_bid)
                    drop = (pb, best_bid) if keep == (pa, aid) else (pa, aid)
                    dropped[colour].add(drop)
                    all_matches[colour].append(dict(a=f"{pa}:{aid}", b=f"{pb}:{best_bid}",
                                                     overlap=f"{pa}-{pb}", score_native_cells=round(float(best_score), 3),
                                                     size_a=sa, size_b=sb, kept=f"{keep[0]}:{keep[1]}", dropped=f"{drop[0]}:{drop[1]}"))

    merged = {"red": [], "orange": []}
    for colour in ("red", "orange"):
        for pid in PLATES:
            for c in data[pid][colour]["components"]:
                if (pid, c["component_id"]) in dropped[colour]:
                    continue
                c2 = dict(c)
                c2["source_plate"] = pid
                c2["source_component_id"] = c["component_id"]
                merged[colour].append(c2)

    (OUT / "LP_merged.json").write_text(json.dumps(merged, indent=1), encoding="utf-8")
    report = dict(district="lp", overlaps=[f"{a}-{b}" for a, b, _, _ in OVERLAPS],
                  colours={c: dict(n_merged=len(merged[c]), n_dedup_matches=len(all_matches[c]), matches=all_matches[c])
                           for c in ("red", "orange")})
    (OUT / "LP_merge_report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print("LP merged:", {k: len(v) for k, v in merged.items()},
          "dedup matches:", {k: len(all_matches[k]) for k in ("red", "orange")})


if __name__ == "__main__":
    main()
