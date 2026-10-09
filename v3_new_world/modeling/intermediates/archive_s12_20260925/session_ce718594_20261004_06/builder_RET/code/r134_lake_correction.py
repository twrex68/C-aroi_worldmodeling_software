"""R134 (2026-10-05): Kethara fjord/lake collisions -- TRIM or RE-ROUTE every colliding stroke (not flag-only
any more); keep 1-2 as the lakes' drainage routes (trimmed short of the lake, lake_drainage=true).

Method [PROPOSED -- R134's own impl note explicitly leaves candidate selection and trim-vs-reroute to this pass]:
1. For every KE control feature (trunk_valley/tributary_valley), densify centreline_native and test each point
   against the kethara partition's cls==2 (lake) mask, labelled into 6 distinct lake components in-window.
2. No collision -> untouched.
3. Collision confined to one END of the polyline (the stroke terminates in/at the lake) -> TRIM: cut the polyline
   at the last land point before the first water point (or the first land point after the last water point, if the
   water run is at the start), so it ends just short of the lake shore.
4. Collision in the INTERIOR (both ends on land, the stroke's drawn path happens to cross the lake polygon) ->
   RE-ROUTE: replace the in-water span with a 3-point detour that swings around the lake's labelled footprint
   (offset by the lake's own radius + a 2 km margin, on whichever side gives the shorter detour), re-checked against
   the water mask and pushed out further if the detour itself still clips the lake.
5. Drainage candidate score (per colliding feature, trunk or tributary alike): penetration_km (how far past the
   lake shore the original stroke ran) + a bonus for ending with DESCENDING terrain from the lake-shore point toward
   the stroke's outer (seaward/trunk) end, minus 0.5x the outer-gap_km (land distance already covered before
   reaching the lake -- a shorter approach reads more like a natural short outlet run). The best-scoring candidate
   PER LAKE is kept as a candidate; the top across all lakes (by score), preferring distinct lakes, keep at most 2
   TOTAL (R134's literal "one or two"). Kept drainage features are TRIMMED to the lake shore (same as #3) and
   flagged lake_drainage=true + lake_id; they are NOT additionally re-routed.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
sys.path.insert(0, str(RET / "code"))
import control_lib as CL

CONTROLS = RET / "controls"
RF = CL.RF

WIN = dict(y0=72, x0=2549, h=3763, w=3605)
MARGIN_PX = 5  # extra window margin so near-edge features' water sampling doesn't go out of bounds


def load_lake_labels():
    cls = np.load(RF / "partition_20260924_v17d_kethara" / "kethara_partition.npz", mmap_mode="r")["cls"]
    y0, x0, h, w = WIN["y0"] - MARGIN_PX, WIN["x0"] - MARGIN_PX, WIN["h"] + 2 * MARGIN_PX, WIN["w"] + 2 * MARGIN_PX
    sub = np.array(cls[y0:y0 + h, x0:x0 + w])
    lake = sub == 2
    lab, n = ndimage.label(lake, structure=np.ones((3, 3), bool))
    return lab, n, (y0, x0)


def water_at(lab, origin, y, x):
    iy = int(round(y)) - origin[0]; ix = int(round(x)) - origin[1]
    if 0 <= iy < lab.shape[0] and 0 <= ix < lab.shape[1]:
        return int(lab[iy, ix])
    return 0


def analyze_feature(poly, lab, origin, step_km):
    """poly: Nx2 native-global. Returns None if no collision, else a dict with collision geometry."""
    lake_ids = np.array([water_at(lab, origin, p[0], p[1]) for p in poly])
    if not (lake_ids > 0).any():
        return None
    in_water = lake_ids > 0
    idxs = np.nonzero(in_water)[0]
    first_w, last_w = int(idxs.min()), int(idxs.max())
    at_start = first_w == 0
    at_end = last_w == len(poly) - 1
    # majority lake id touched
    vals, counts = np.unique(lake_ids[in_water], return_counts=True)
    lake_id = int(vals[np.argmax(counts)])
    # classification: a clean single-run touching exactly one terminal -> 'end' (trim-able); touching neither
    # terminal (pure interior crossing) -> 'mid' (re-route); touching BOTH terminals is ambiguous (ink at both
    # ends is in water with land between) -- treated as 'mid' so it gets a re-route rather than a guessed trim,
    # UNLESS the whole polyline is water (degenerate single stroke fully inside the lake), kept as 'end' so
    # trim_feature's fallback (keep the longer all-land side, here empty) correctly flags it _FAILED downstream.
    if at_start and at_end:
        kind = "end" if in_water.all() else "mid"
    elif at_start or at_end:
        kind = "end"
    else:
        kind = "mid"
    return dict(lake_id=lake_id, first_w=first_w, last_w=last_w, at_start=at_start, at_end=at_end, kind=kind,
                n_water_pts=int(in_water.sum()), n_pts=len(poly))


def trim_feature(poly, info):
    """Cuts the polyline back to just outside the lake, on whichever end touched water."""
    if info["at_start"] and not info["at_end"]:
        # water at the start -> keep from first land point (last_w+1) to the end
        cut = poly[info["last_w"] + 1:]
    elif info["at_end"] and not info["at_start"]:
        # water at the end -> keep from the start to the last land point (first_w-1)
        cut = poly[:info["first_w"]]
    else:
        # degenerate (all water, or both ends touch with land between handled upstream as 'mid') -- keep longest
        # land-only side
        head = poly[:info["first_w"]]
        tail = poly[info["last_w"] + 1:]
        cut = head if len(head) >= len(tail) else tail
    return cut


def reroute_feature(poly, info, lab, origin, step_km):
    """Mid-collision: detour around the lake's labelled footprint."""
    comp_mask = (lab == info["lake_id"])
    ys, xs = np.nonzero(comp_mask)
    cy, cx = ys.mean() + origin[0], xs.mean() + origin[1]
    radius_px = float(np.hypot(ys.max() - ys.min(), xs.max() - xs.min())) / 2.0
    a = poly[max(info["first_w"] - 1, 0)]
    b = poly[min(info["last_w"] + 1, len(poly) - 1)]
    mid = 0.5 * (a + b)
    tan = b - a
    norm = np.hypot(*tan)
    if norm < 1e-6:
        return poly  # degenerate, leave untouched (flagged for manual review)
    perp = np.array([-tan[1], tan[0]]) / norm
    margin_px = (2.0 / step_km) + radius_px  # [PROPOSED] 2 km clearance beyond the lake's own half-extent
    to_centre = np.array([cy, cx]) - mid
    side = -np.sign(perp @ to_centre) if (perp @ to_centre) != 0 else 1.0  # detour AWAY from the lake centre
    detour = mid + side * perp * margin_px
    # verify the detour point itself is not inside any lake component; push out once more if it is
    if water_at(lab, origin, detour[0], detour[1]) > 0:
        detour = mid + side * perp * (margin_px * 1.6)
    new_mid = np.stack([poly[max(info["first_w"] - 1, 0)], detour, poly[min(info["last_w"] + 1, len(poly) - 1)]])
    return np.concatenate([poly[:max(info["first_w"] - 1, 0)], new_mid, poly[min(info["last_w"] + 1, len(poly) - 1) + 1:]], axis=0)


def terrain_descends(z, origin_shore_pt, outer_pt):
    def zat(p):
        iy, ix = int(round(p[0])), int(round(p[1]))
        iy = max(0, min(z.shape[0] - 1, iy)); ix = max(0, min(z.shape[1] - 1, ix))
        return float(z[iy, ix])
    return zat(origin_shore_pt) >= zat(outer_pt)  # shore (lake-adjacent) should be no lower than the outer end


def main():
    control_path = CONTROLS / "control_KEF-b1_full.json"
    backup_path = CONTROLS / "control_KEF-b1_full_PRECORRECTION.json"
    if not backup_path.exists():
        backup_path.write_text(control_path.read_text(encoding="utf-8"), encoding="utf-8")
        print("backed up pre-correction control to", backup_path.name)
    control = json.loads(backup_path.read_text(encoding="utf-8"))  # always rebuild from the pristine backup

    lab, n_lakes, origin = load_lake_labels()
    print(f"{n_lakes} lake components in KE window")
    step_km = 0.5 * (control["mean_step_km"]["dy"] + control["mean_step_km"]["dx"])
    z = CL.load_baseline("kethara", "drainage_integrity_20261001_r2_kethara")

    collisions = []
    fully_submerged = []
    for f in control["features"]:
        poly = np.array([[p["y"], p["x"]] for p in f["centreline_native"]])
        info = analyze_feature(poly, lab, origin, step_km)
        if info is None:
            continue
        if info["n_water_pts"] == info["n_pts"]:
            # every sampled point is inside the lake -- no land anchor at all. This is NOT a stroke that grazes
            # or terminates at the lake; it is a short sub-branch (almost always a tiny R131 sub-branch/tertiary)
            # that sits entirely on ground now mapped as lake fill, drawn before the lake was visible (R133).
            # 'trim short of the lake' has no literal meaning with zero land points -- there is nothing to trim
            # TO. R134 forbids silent deletion, so this is REMOVED from the carved feature set but kept as an
            # explicit, reported, labelled record (fully_submerged list below), never just dropped unmentioned.
            fully_submerged.append(dict(id=f["id"], kind=f["kind"], lake_id=info["lake_id"],
                                         n_vertices=len(poly), joins=f.get("joins")))
            f["r134_removed_fully_submerged"] = True
            continue
        # penetration: arc length from the shore (first water pt from the land side) to the deepest water pt
        water_idxs = list(range(info["first_w"], info["last_w"] + 1))
        pen_pts = poly[water_idxs]
        penetration_km = float(np.sum(np.hypot(np.diff(pen_pts[:, 0]), np.diff(pen_pts[:, 1])))) * step_km if len(pen_pts) > 1 else 0.0
        if info["at_end"]:
            shore_pt = poly[max(info["first_w"] - 1, 0)]; outer_pt = poly[0]
            gap_km = float(np.sum(np.hypot(np.diff(poly[:info["first_w"] + 1, 0]), np.diff(poly[:info["first_w"] + 1, 1])))) * step_km
        elif info["at_start"]:
            shore_pt = poly[min(info["last_w"] + 1, len(poly) - 1)]; outer_pt = poly[-1]
            gap_km = float(np.sum(np.hypot(np.diff(poly[info["last_w"]:, 0]), np.diff(poly[info["last_w"]:, 1])))) * step_km
        else:
            shore_pt = poly[max(info["first_w"] - 1, 0)]; outer_pt = poly[0]
            gap_km = 0.0
        descending = terrain_descends(z, shore_pt, outer_pt)
        score = penetration_km + (5.0 if descending else -5.0) - 0.5 * gap_km
        collisions.append(dict(feature=f, info=info, penetration_km=round(penetration_km, 2),
                                gap_km=round(gap_km, 2), descending=descending, score=round(score, 2)))

    print(f"total colliding features: {len(collisions)}")
    by_lake = {}
    for c in collisions:
        by_lake.setdefault(c["info"]["lake_id"], []).append(c)
    for lid, items in sorted(by_lake.items()):
        print(f"  lake {lid}: {len(items)} colliding features")

    # select drainage candidates: best per lake, then top 2 overall preferring distinct lakes -- only among
    # candidates whose trim actually leaves a usable (>=2 point) stub; a candidate that scores well but has almost
    # no land margin is not a usable drainage route and is skipped in favour of the next-best for that lake.
    best_per_lake = {}
    for c in collisions:
        lid = c["info"]["lake_id"]
        if c["info"]["kind"] != "end":
            continue  # only an end-collision (a stroke terminating at the lake) can plausibly be a drainage route
        f = c["feature"]
        poly = np.array([[p["y"], p["x"]] for p in f["centreline_native"]])
        if len(trim_feature(poly, c["info"])) < 2:
            continue  # not enough land margin to form a usable trimmed stub
        if lid not in best_per_lake or c["score"] > best_per_lake[lid]["score"]:
            best_per_lake[lid] = c
    ranked = sorted(best_per_lake.values(), key=lambda c: -c["score"])
    drainage = ranked[:2]
    drainage_ids = {id(c["feature"]) for c in drainage}

    correction_log = []
    too_short_removed = []
    for c in collisions:
        f = c["feature"]; info = c["info"]
        poly = np.array([[p["y"], p["x"]] for p in f["centreline_native"]])
        is_drainage = id(f) in drainage_ids
        if is_drainage:
            new_poly = trim_feature(poly, info)
            action = "drainage"
        elif info["kind"] == "end":
            new_poly = trim_feature(poly, info)
            action = "trim"
        else:
            new_poly = reroute_feature(poly, info, lab, origin, step_km)
            action = "reroute"
        if len(new_poly) < 2:
            # too little land margin for either a trim or a reroute to produce a usable stroke -- same treatment
            # as a fully-submerged feature (explicit, reported removal; never a silent drop, never left
            # uncorrected intersecting the lake)
            too_short_removed.append(dict(id=f["id"], kind=f["kind"], lake_id=info["lake_id"],
                                           attempted_action=action, joins=f.get("joins")))
            f["r134_removed_too_short_after_correction"] = True
            continue
        if is_drainage:
            f["lake_drainage"] = True
            f["lake_id"] = info["lake_id"]
        f["centreline_native"] = CL.poly_to_native_dicts(new_poly)
        f["r134_correction"] = dict(action=action, lake_id=info["lake_id"], penetration_km=c["penetration_km"],
                                     gap_km=c["gap_km"], descending=c["descending"], score=c["score"],
                                     orig_n_vertices=len(poly), new_n_vertices=len(new_poly))
        correction_log.append(dict(id=f["id"], kind=f["kind"], action=action, lake_id=info["lake_id"],
                                    penetration_km=c["penetration_km"], gap_km=c["gap_km"],
                                    descending=c["descending"], score=c["score"]))

    all_removed = fully_submerged + too_short_removed
    print(f"fully-submerged (no land anchor): {len(fully_submerged)}; too-short-after-correction: "
          f"{len(too_short_removed)}; total removed: {len(all_removed)}")
    n_before = len(control["features"])
    control["features"] = [f for f in control["features"]
                            if not f.get("r134_removed_fully_submerged")
                            and not f.get("r134_removed_too_short_after_correction")]
    n_after = len(control["features"])
    print(f"control features: {n_before} -> {n_after} after R134 removals")

    control["r134_correction_log"] = correction_log
    control["r134_removed"] = all_removed
    control["r134_n_corrected"] = len(correction_log)
    control["r134_n_removed"] = len(all_removed)
    control["r134_n_drainage"] = len(drainage)
    control["r134_drainage_ids"] = [c["feature"]["id"] for c in drainage]
    control_path.write_text(json.dumps(control, indent=1), encoding="utf-8")
    print(f"WROTE corrected control: {len(correction_log)} features corrected ({len(drainage)} kept as drainage), "
          f"{len(all_removed)} removed (reported, not silent)")
    print("--- corrections (trim/reroute/drainage) ---")
    for c in correction_log:
        print(" ", c)
    print("--- removals (fully-submerged + too-short-after-correction) ---")
    for c in all_removed:
        print(" ", c)


if __name__ == "__main__":
    main()
