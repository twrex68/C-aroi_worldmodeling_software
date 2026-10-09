"""S13 W2 round 3 (R130) -- build control version L2-a1 from the author's extracted red/orange strokes.

Elaboration implemented (all [PROPOSED], bounded, reported -- never silently dropping an authored stroke):
  * centreline SMOOTHING only (a short moving-average over the raw per-pixel diameter path, which is itself a
    little jagged from thinning/pixel staircasing -- NOT additional synthetic sinuosity layered on top of the
    author's own hand-drawn curve). Deviation from the raw extracted path is measured and reported (max/median km)
    so "bounded... as makes sense" is a checked fact, not an assertion.
  * widths by rank, station-interpolated exactly as builder_P1/the L1-L3 layouts did: trunks base width from the
    brief's "4-7 km" (7 km at the mouth tapering per the existing width_stations() mouth/mid/head 1.6/1.0/0.55
    pattern -- base_w=5.5 km, i.e. mid-station is the "trunks 4-7km" midpoint), branches base_w=3.0 km (midpoint of
    the brief's "2-4 km").
  * floor depths: raster_lib.assign_floor_depths (unchanged method -- p20 local-10km relief along the whole
    feature x 0.6, floor 60 m), reused verbatim from the L1/L2/L3 build.
  * mouths SNAPPED to the actual land/sea boundary (the nearest true coastline pixel to the stroke's coastal-end
    point), not left wherever the hand-drawn stroke happened to end.
  * NO invented extra tributaries beyond the author's orange strokes: the brief's "extra minor tributaries" option
    is NOT exercised here -- every branch in L2-a1 traces to an orange stroke, so nothing added is untraceable to
    the author's own drawing. (If the author wants more branching, that is their next sketch pass, not this one.)
  * L2's original generated systems SURVIVE only where no author trunk mouth is within 40 km of their own mouth
    (the brief's radius); the rest are dropped from L2-a1 (L2's full generated design remains intact and unedited
    in control_L2_full.json -- L2-a1 is a NEW, separate control version, plan Sec0.0's "persistent design input").
"""
import json

import numpy as np
from scipy import ndimage

import ws_common as C
import raster_lib as RL

HERE = C.WS
SMOOTH_WIN = 9   # [PROPOSED] pixels, moving-average window on the raw diameter path
N_CTRL_VERTS = 7  # [PROPOSED] control vertices stored per feature after smoothing/resampling
SURVIVE_RADIUS_KM = 40.0
MOUTH_SNAP_SEARCH_PX = 40


def moving_average_path(path, win=SMOOTH_WIN):
    arr = np.array(path, dtype=np.float64)
    if len(arr) < 3:
        return arr
    k = min(win, len(arr) if len(arr) % 2 == 1 else len(arr) - 1)
    if k < 3:
        return arr
    pad = k // 2
    padded = np.pad(arr, ((pad, pad), (0, 0)), mode="edge")
    kernel = np.ones(k) / k
    sm_y = np.convolve(padded[:, 0], kernel, mode="valid")
    sm_x = np.convolve(padded[:, 1], kernel, mode="valid")
    return np.stack([sm_y, sm_x], axis=1)


def resample_n(arr, n=N_CTRL_VERTS):
    d = np.diff(arr, axis=0)
    seglen = np.hypot(d[:, 0], d[:, 1])
    cum = np.concatenate([[0.0], np.cumsum(seglen)])
    total = cum[-1]
    if total < 1e-6:
        return arr[:1].tolist() * 2
    targets = np.linspace(0, total, n)
    out = []
    for t in targets:
        j = int(np.searchsorted(cum, t))
        j = min(max(j, 1), len(cum) - 1)
        f = (t - cum[j - 1]) / max(cum[j] - cum[j - 1], 1e-9)
        p = arr[j - 1] + f * (arr[j] - arr[j - 1])
        out.append(p.tolist())
    return out


def width_stations(base_w):
    return [dict(frac=0.0, label="mouth", width_km=round(base_w * 1.6, 2)),
            dict(frac=0.5, label="mid", width_km=round(base_w * 1.0, 2)),
            dict(frac=1.0, label="head", width_km=round(base_w * 0.55, 2))]


def trib_width_stations(base_w):
    return [dict(frac=0.0, label="head", width_km=round(base_w * 0.55, 2)),
            dict(frac=0.5, label="mid", width_km=round(base_w, 2)),
            dict(frac=1.0, label="junction (confluence)", width_km=round(base_w * 1.3, 2))]


def nearest_coast_point(land, y, x, search=MOUTH_SNAP_SEARCH_PX):
    H, W = land.shape
    y0, y1 = max(0, int(y) - search), min(H, int(y) + search + 1)
    x0, x1 = max(0, int(x) - search), min(W, int(x) + search + 1)
    sub_land = land[y0:y1, x0:x1]
    if not sub_land.any():
        return float(y), float(x)
    # coast = land cell 8-adjacent to a non-land cell
    not_land = ~sub_land
    adj = ndimage.binary_dilation(not_land, iterations=1)
    coast = sub_land & adj
    if not coast.any():
        return float(y), float(x)
    cys, cxs = np.nonzero(coast)
    d2 = (cys - (y - y0)) ** 2 + (cxs - (x - x0)) ** 2
    j = int(np.argmin(d2))
    return float(cys[j] + y0), float(cxs[j] + x0)


def main():
    ctx = C.load_context()
    geom = ctx["geom"]
    land = ctx["land_district"]
    land_win = ctx["land_win"]
    cls = ctx["cls"]
    H, W = land.shape
    zD = np.load(C.OUTD_B / f"{C.SLUG}_lem.npy").astype(np.float32)

    data = json.loads((HERE / "author_strokes_lines.json").read_text(encoding="utf-8"))
    red_lines = data["red_lines"]
    orange_lines = data["orange_lines"]

    features = []
    flags = dict(red_not_near_coast=[], orange_orphans=[], red_truncated_by_stamp=[])
    deviations_km = []

    def km_dist(p, q):
        dy = (p[0] - q[0]); dx = (p[1] - q[1])
        gyy = geom.gyy(np.array([p[0]]))[0]; gxx = geom.gxx(np.array([p[0]]))[0]
        return float(np.hypot(dy * gyy, dx * gxx))

    trunk_id_by_component = {}
    for i, rl in enumerate(red_lines, 1):
        raw = np.array(rl["path_panel"], dtype=np.float64)
        # orient mouth-first: the stroke endpoint closer to open water (land_win False) is the mouth (frac=0)
        end0, end1 = raw[0], raw[-1]

        def water_adjacency_score(p):
            y, x = int(round(p[0])), int(round(p[1]))
            y0, y1 = max(0, y - 20), min(H, y + 21); x0, x1 = max(0, x - 20), min(W, x + 21)
            return float((~land_win[y0:y1, x0:x1]).sum())
        if water_adjacency_score(end0) < water_adjacency_score(end1):
            raw = raw[::-1]
        sm = moving_average_path(raw)
        dev = np.hypot(raw[:, 0] - sm[:, 0], raw[:, 1] - sm[:, 1])
        dev_km = [km_dist((raw[k, 0], raw[k, 1]), (sm[k, 0], sm[k, 1])) for k in range(0, len(raw), max(1, len(raw) // 20))]
        deviations_km.extend(dev_km)
        verts = resample_n(sm, N_CTRL_VERTS)
        # snap the mouth (frac 0) to the real coastline
        my, mx = nearest_coast_point(land_win, verts[0][0], verts[0][1])
        verts[0] = [my, mx]
        # coastal reach check: is the (snapped) mouth within ~15 km of ANY sea cell (it should be, by construction
        # of the snap) -- the real check is whether the ORIGINAL raw stroke endpoint was already close; report the
        # raw-endpoint-to-coast distance before snapping
        y0r, x0r = int(round(raw[0][0])), int(round(raw[0][1]))
        distpx = ndimage.distance_transform_edt(land_win, sampling=(geom.mean_steps()))[min(max(y0r, 0), H - 1), min(max(x0r, 0), W - 1)] if land_win[min(max(y0r,0),H-1), min(max(x0r,0),W-1)] else 0.0
        if distpx > 15.0:
            flags["red_not_near_coast"].append(dict(component_id=rl["component_id"], raw_mouth_to_coast_km=round(float(distpx), 1)))
        fid = f"L2a1_trunk_{i}"
        trunk_id_by_component[rl["component_id"]] = fid
        gy0, gx0 = C.WIN["y0"], C.WIN["x0"]
        feat = dict(id=fid, kind="trunk_valley", process="fjord_glacial",
                    provenance=f"author stroke, R130 (red component {rl['component_id']}, {rl['size_px']} px); "
                                f"[PROPOSED] bounded elaboration: {SMOOTH_WIN}-px moving-average smoothing of the "
                                f"extracted diameter-path centreline, resampled to {N_CTRL_VERTS} vertices; mouth "
                                f"snapped to the nearest true coastline pixel.",
                    centreline_native=[dict(y=gy0 + p[0], x=gx0 + p[1]) for p in verts],
                    centreline_local=[dict(y=p[0], x=p[1]) for p in verts],
                    stations=width_stations(5.5), hanging=False)
        features.append(feat)

    for j, ol in enumerate(orange_lines, 1):
        raw = np.array(ol["path_panel"], dtype=np.float64)
        parent_comp = ol.get("joins_red_component")
        parent_id = trunk_id_by_component.get(parent_comp)
        forced = False
        if parent_id is None:
            # never drop silently: attach to the geometrically nearest trunk regardless of tolerance
            if trunk_id_by_component:
                all_trunk_pts = []
                for rl in red_lines:
                    for p in rl["path_panel"]:
                        all_trunk_pts.append((p[0], p[1], rl["component_id"]))
                arr = np.array([(p[0], p[1]) for p in all_trunk_pts])
                d = np.hypot(arr[:, 0] - raw[-1][0], arr[:, 1] - raw[-1][1])
                k = int(np.argmin(d))
                parent_comp = all_trunk_pts[k][2]
                parent_id = trunk_id_by_component[parent_comp]
                forced = True
                flags["orange_orphans"].append(dict(component_id=ol["component_id"], forced_parent=parent_id,
                                                      forced_join_dist_px=round(float(d[k]), 1)))
            else:
                continue
        # orient head-first (frac=0=head, frac=1=junction/confluence), matching v7's tributary_valley convention:
        # the END nearer the parent trunk's own points is the confluence (frac=1)
        parent_pts = np.array([[p[0], p[1]] for p in red_lines[[rl["component_id"] for rl in red_lines].index(parent_comp)]["path_panel"]])
        d_end0 = np.min(np.hypot(parent_pts[:, 0] - raw[0][0], parent_pts[:, 1] - raw[0][1]))
        d_end1 = np.min(np.hypot(parent_pts[:, 0] - raw[-1][0], parent_pts[:, 1] - raw[-1][1]))
        if d_end0 > d_end1:
            raw = raw[::-1]   # ensure raw[-1] is the confluence end
        sm = moving_average_path(raw)
        verts = resample_n(sm, N_CTRL_VERTS)
        gy0, gx0 = C.WIN["y0"], C.WIN["x0"]
        fid = f"{parent_id}_abranch_{j}"
        feat = dict(id=fid, kind="tributary_valley", process="fjord_glacial", joins=parent_id,
                    provenance=f"author stroke, R130 (orange component {ol['component_id']}, {ol['size_px']} px); "
                                + ("[FLAG] no red stroke within join tolerance -- forced to the nearest trunk, not dropped"
                                   if forced else f"attached to {parent_id} at {ol.get('join_dist_px')} px")
                                + f"; [PROPOSED] {SMOOTH_WIN}-px smoothing, resampled to {N_CTRL_VERTS} vertices, "
                                  f"stored head-first per v7's tributary_valley convention.",
                    centreline_native=[dict(y=gy0 + p[0], x=gx0 + p[1]) for p in verts],
                    centreline_local=[dict(y=p[0], x=p[1]) for p in verts],
                    stations=trib_width_stations(3.0), hanging=True)
        features.append(feat)

    # floor depths via the existing method
    design = dict(schema="cearoi_s13_control_design_v1", layout_id="L2-a1",
                  name="L2 with the author's fjord sketch (R130)",
                  purpose="S13 W2 round 3 (R130): the author's own red/orange strokes on PLATE_L2_overlay_carve.png "
                           "(sha 41f5342f...), extracted and bounded-elaborated per this file's docstring.",
                  sheet=C.SLUG, window=C.WIN, coast_length_25km_km=None,
                  n_trunks_built=len(red_lines), n_branches_built=len(orange_lines), features=features)
    RL.assign_floor_depths(design, zD, geom)

    # which of L2's ORIGINAL generated trunks survive (no author trunk mouth within 40 km)?
    l2_design = json.loads((HERE / "control_L2_full.json").read_text(encoding="utf-8"))
    l2_trunks = [f for f in l2_design["features"] if f["kind"] == "trunk_valley"]
    author_mouths_native = [(f["centreline_native"][0]["y"], f["centreline_native"][0]["x"]) for f in features if f["kind"] == "trunk_valley"]

    def km_native(p, q):
        dy = p[0] - q[0]; dx = p[1] - q[1]
        gyy = geom.gyy(np.array([p[0] - C.WIN["y0"]]))[0]; gxx = geom.gxx(np.array([p[0] - C.WIN["y0"]]))[0]
        return float(np.hypot(dy * gyy, dx * gxx))

    surviving = []
    for f in l2_trunks:
        m = (f["centreline_native"][0]["y"], f["centreline_native"][0]["x"])
        dmin = min((km_native(m, am) for am in author_mouths_native), default=1e9)
        if dmin > SURVIVE_RADIUS_KM:
            surviving.append(f)
    print(f"L2 generated trunks: {len(l2_trunks)} total, {len(surviving)} survive (> {SURVIVE_RADIUS_KM} km from any author mouth)")
    for f in surviving:
        f2 = dict(f)
        f2["provenance"] = f.get("provenance", "") + " [RETAINED in L2-a1: no author stroke within 40 km of this trunk's mouth]"
        design["features"].append(f2)
        # carry its own tributaries too
        for t in l2_design["features"]:
            if t.get("joins") == f["id"]:
                t2 = dict(t)
                design["features"].append(t2)

    design["l2_generated_trunks_total"] = len(l2_trunks)
    design["l2_generated_trunks_surviving"] = len(surviving)
    design["deviation_km_smoothing"] = dict(
        n=len(deviations_km), max=round(max(deviations_km), 3) if deviations_km else 0.0,
        median=round(float(np.median(deviations_km)), 3) if deviations_km else 0.0,
        p90=round(float(np.percentile(deviations_km, 90)), 3) if deviations_km else 0.0)
    design["flags"] = flags

    (HERE / "control_L2-a1_full.json").write_text(json.dumps(design, indent=1), encoding="utf-8")
    print("trunks", len(red_lines), "branches", len(orange_lines), "orphans_forced", len(flags["orange_orphans"]),
          "red_not_near_coast", len(flags["red_not_near_coast"]))
    print("deviation_km_smoothing", design["deviation_km_smoothing"])
    print("l2 generated survive", len(surviving), "/", len(l2_trunks))
    print("DONE")


if __name__ == "__main__":
    main()
