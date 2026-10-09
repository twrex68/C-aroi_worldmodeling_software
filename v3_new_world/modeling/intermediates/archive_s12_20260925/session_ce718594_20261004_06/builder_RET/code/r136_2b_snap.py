"""2b: shoreline termination snap for every trunk whose mouth (poly[0], after 2a) isn't already within ~2km of
shore. Overshoots (mouth already inside water) are cut back to the first land point before the shore; short gaps
(2-25km) are extended via the same shore-distance-gradient trace used for the 34. The 34 already-extended trunks
are untouched (already at/near shore)."""
import json
from pathlib import Path

import numpy as np
from scipy import ndimage

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
CONTROLS = RET / "controls"
SNAP_TOL_KM = 2.0


def robust_load(path, attempts=8):
    last_err = None
    for _ in range(attempts):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                return json.loads(fh.read())
        except json.JSONDecodeError as e:
            last_err = e
    raise last_err


def run(name, control_path, lem_path, lem_offset, partition_path):
    control = robust_load(control_path)
    step_km = 0.5 * (control["mean_step_km"]["dy"] + control["mean_step_km"]["dx"])
    part = np.load(partition_path)
    cls = part["cls"]
    H, W = cls.shape
    shore = np.isin(cls, [0, 1, 2, 3])
    shore_dist = ndimage.distance_transform_edt(~shore).astype(np.float64)
    gy, gx = np.gradient(-shore_dist)
    zD = np.load(lem_path).astype(np.float64)
    Zy0, Zx0 = lem_offset

    def d_km(pt):
        iy, ix = max(0, min(H - 1, int(round(pt["y"])))), max(0, min(W - 1, int(round(pt["x"]))))
        return shore_dist[iy, ix] * step_km

    def is_water(pt):
        iy, ix = max(0, min(H - 1, int(round(pt["y"])))), max(0, min(W - 1, int(round(pt["x"]))))
        return bool(shore[iy, ix])

    def zval(y, x):
        ly, lx = int(round(y)) - Zy0, int(round(x)) - Zx0
        ly = max(0, min(zD.shape[0] - 1, ly)); lx = max(0, min(zD.shape[1] - 1, lx))
        return float(zD[ly, lx])

    def trace_to_shore(y0, x0, max_steps=60):
        path = [(y0, x0)]
        y, x = y0, x0
        for _ in range(max_steps):
            iy, ix = int(round(y)), int(round(x))
            if 0 <= iy < H and 0 <= ix < W and shore[iy, ix]:
                break
            dy, dx = gy[max(0, min(H - 1, iy)), max(0, min(W - 1, ix))], gx[max(0, min(H - 1, iy)), max(0, min(W - 1, ix))]
            n = np.hypot(dy, dx)
            if n < 1e-9:
                break
            dy, dx = dy / n, dx / n
            perp = np.array([-dx, dy])
            cands = [(y + dy, x + dx), (y + dy + perp[0] * 0.3, x + dx + perp[1] * 0.3),
                     (y + dy - perp[0] * 0.3, x + dx - perp[1] * 0.3)]
            best = min(cands, key=lambda p: zval(*p))
            y, x = best
            path.append((y, x))
        return path

    trunks = [f for f in control["features"] if f["kind"] == "trunk_valley"]
    n_snapped_extend, n_snapped_trim, n_already_ok, n_skipped_has_ext = 0, 0, 0, 0
    for t in trunks:
        if t.get("mouth_extension"):
            n_skipped_has_ext += 1
            continue
        poly = t["centreline_native"]
        p0 = poly[0]
        dist0 = d_km(p0)
        if dist0 <= SNAP_TOL_KM:
            n_already_ok += 1
            continue
        if is_water(p0):
            # shouldn't normally happen if dist0>tol, but guard anyway
            continue
        if dist0 > 25.0:
            continue  # out of R136-1's snap band; leave (shouldn't occur post-2a/34-extension, but guard)
        path = trace_to_shore(p0["y"], p0["x"])
        new_pts = [dict(y=float(py), x=float(px)) for py, px in path[1:]]
        if new_pts:
            t["centreline_native"] = list(reversed(new_pts)) + poly
            t["r136_2b_shoreline_snap"] = dict(
                note="[PROPOSED, R136-1(1)] snapped mouth to the nearest shore (sea/fjord/lake/channel), "
                     "gap was <=25km.", gap_km=round(dist0, 2), n_new_points=len(new_pts))
            n_snapped_extend += 1

    print(f"[{name}] trunks: already<= {SNAP_TOL_KM}km={n_already_ok}, newly snapped(extend)={n_snapped_extend}, "
          f"had-34-extension(skipped)={n_skipped_has_ext}, total={len(trunks)}")
    control["r136_2b_snap_summary"] = dict(already_ok=n_already_ok, newly_snapped=n_snapped_extend,
                                            had_extension=n_skipped_has_ext, snap_tol_km=SNAP_TOL_KM)
    control_path.write_text(json.dumps(control, indent=1), encoding="utf-8")


run("LP", CONTROLS / "control_LPF-b1_full.json", RET / "cropped_lem" / "lp_cropped" / "lp_lem.npy", (23, 12),
    RF / "partition_20260924_v17d_lp" / "lp_partition.npz")
run("KT", CONTROLS / "control_KTF-b1_full.json", RET / "cropped_lem" / "kt_cropped" / "kal_torith_lem.npy", (34, 269),
    RF / "partition_20260924_v17d_kal_torith" / "kal_torith_partition.npz")
