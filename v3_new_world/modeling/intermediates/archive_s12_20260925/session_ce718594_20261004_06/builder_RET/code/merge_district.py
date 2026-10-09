"""builder_RET STEP 2 -- merge the two-plate districts (ET = ET-F1+ET-F2, KE = KE-F1+KE-F2) in NATIVE space,
deduplicating strokes drawn on both plates in the overlap zone.

Method [PROPOSED, flagged per the brief]: a component (one connected ink blob -- a trunk+its attached branches,
or a standalone branch) from plate A is compared against every same-colour component from plate B whose native
centroid also falls in the overlap band. Match score = the mean of the two nearest-point distances (A's dense
points -> nearest B point, and vice versa, i.e. a symmetric mean), in native cells. Below MATCH_THRESHOLD_CELLS
[PROPOSED 8.0] cells counts as the SAME drawn stroke captured by both plates; the instance with more total ink
(size_px, summed across its own branches) is kept (the brief's 'longer/cleaner' preference), the other dropped.
Every match (kept + dropped id, score, size comparison) is logged. Components with no match within the threshold
are kept from their own plate untouched -- they are not treated as duplicates just because they graze the seam.
"""
import json
import sys
from pathlib import Path

import numpy as np

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
EXTRACT = RET / "extractions"
OUT = RET / "merged"
OUT.mkdir(exist_ok=True)

MATCH_THRESHOLD_CELLS = 8.0  # [PROPOSED]


def all_points_native(comp):
    pts = [np.array(comp["main_poly_native"], dtype=np.float64)]
    for b in comp["branches"]:
        pts.append(np.array(b["poly_native"], dtype=np.float64))
    pts = [p for p in pts if len(p)]
    return np.concatenate(pts, axis=0) if pts else np.zeros((0, 2))


def total_ink(comp):
    # size_px of the component itself is the whole connected ink blob (trunk+branches together, already summed
    # by the labelling step), so it alone is the right "amount of ink" measure -- no need to add branch sizes.
    return comp["size_px"]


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


def in_band(centroid_yx, axis, lo, hi):
    v = centroid_yx[0] if axis == "row" else centroid_yx[1]
    return lo <= v <= hi


def merge_two_plates(id_a, id_b, colour, overlap_axis, overlap_lo, overlap_hi):
    da = json.loads((EXTRACT / f"{id_a}_extracted.json").read_text(encoding="utf-8"))
    db = json.loads((EXTRACT / f"{id_b}_extracted.json").read_text(encoding="utf-8"))
    comps_a = da[colour]["components"]
    comps_b = db[colour]["components"]

    pts_a = {c["component_id"]: all_points_native(c) for c in comps_a}
    pts_b = {c["component_id"]: all_points_native(c) for c in comps_b}
    cen_a = {cid: centroid(p) for cid, p in pts_a.items()}
    cen_b = {cid: centroid(p) for cid, p in pts_b.items()}

    a_in_band = [c["component_id"] for c in comps_a if in_band(cen_a[c["component_id"]], overlap_axis, overlap_lo, overlap_hi)]
    b_in_band = [c["component_id"] for c in comps_b if in_band(cen_b[c["component_id"]], overlap_axis, overlap_lo, overlap_hi)]

    comps_a_by_id = {c["component_id"]: c for c in comps_a}
    comps_b_by_id = {c["component_id"]: c for c in comps_b}

    matches = []
    used_b = set()
    for aid in a_in_band:
        best_bid, best_score = None, np.inf
        for bid in b_in_band:
            if bid in used_b:
                continue
            score = nearest_mean_dist(pts_a[aid], pts_b[bid])
            if score < best_score:
                best_score, best_bid = score, bid
        if best_bid is not None and best_score <= MATCH_THRESHOLD_CELLS:
            used_b.add(best_bid)
            size_a = total_ink(comps_a_by_id[aid]); size_b = total_ink(comps_b_by_id[best_bid])
            keep = (id_a, aid) if size_a >= size_b else (id_b, best_bid)
            drop = (id_b, best_bid) if keep == (id_a, aid) else (id_a, aid)
            matches.append(dict(a_id=f"{id_a}:{colour}:{aid}", b_id=f"{id_b}:{colour}:{best_bid}",
                                 score_native_cells=round(float(best_score), 3),
                                 size_a=size_a, size_b=size_b,
                                 kept=f"{keep[0]}:{colour}:{keep[1]}", dropped=f"{drop[0]}:{colour}:{drop[1]}"))

    dropped_ids = set(m["dropped"] for m in matches)
    merged = []
    for plate_id, comps in ((id_a, comps_a), (id_b, comps_b)):
        for c in comps:
            tag = f"{plate_id}:{colour}:{c['component_id']}"
            if tag in dropped_ids:
                continue
            c2 = dict(c)
            c2["source_plate"] = plate_id
            c2["source_component_id"] = c["component_id"]
            merged.append(c2)
    return merged, matches


def main():
    # ET: overlap rows 7123-7285 (native), split along rows (ET-F1 north, ET-F2 south)
    et_report = dict(district="ela_tarem", colours={})
    et_merged = dict(red=[], orange=[])
    for colour in ("red", "orange"):
        merged, matches = merge_two_plates("ET-F1", "ET-F2", colour, "row", 7123, 7285)
        et_merged[colour] = merged
        et_report["colours"][colour] = dict(n_merged=len(merged), n_dedup_matches=len(matches), matches=matches)
    (OUT / "ET_merged.json").write_text(json.dumps(et_merged, indent=1), encoding="utf-8")
    (OUT / "ET_merge_report.json").write_text(json.dumps(et_report, indent=1), encoding="utf-8")
    print("ET merged:", {k: len(v) for k, v in et_merged.items()}, "dedup matches:",
          {k: et_report["colours"][k]["n_dedup_matches"] for k in ("red", "orange")})

    # KE: overlap cols 4243-4459 (native), split along cols (KE-F1 west, KE-F2 east)
    ke_report = dict(district="kethara", colours={})
    ke_merged = dict(red=[], orange=[])
    for colour in ("red", "orange"):
        merged, matches = merge_two_plates("KE-F1", "KE-F2", colour, "col", 4243, 4459)
        ke_merged[colour] = merged
        ke_report["colours"][colour] = dict(n_merged=len(merged), n_dedup_matches=len(matches), matches=matches)
    (OUT / "KE_merged.json").write_text(json.dumps(ke_merged, indent=1), encoding="utf-8")
    (OUT / "KE_merge_report.json").write_text(json.dumps(ke_report, indent=1), encoding="utf-8")
    print("KE merged:", {k: len(v) for k, v in ke_merged.items()}, "dedup matches:",
          {k: ke_report["colours"][k]["n_dedup_matches"] for k in ("red", "orange")})


if __name__ == "__main__":
    main()
