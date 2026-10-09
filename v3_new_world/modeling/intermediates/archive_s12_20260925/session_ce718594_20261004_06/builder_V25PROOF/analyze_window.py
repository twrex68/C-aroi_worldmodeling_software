"""[builder_V25PROOF] Per-window analysis: gate comparison (off vs on), lib_moat_v1 ring metrics on the CARVED
surface (the _lem.npy driver output, not the Stage C field -- the brief's point: Stage C alone cannot show
moat closure, only Stage D/the driver can), and an elevation transect through the site in the direction of the
originally-measured ring minimum (site_measurements.json, builder_D47, read-only).

Usage: python analyze_window.py <window_name> <site_rows_csv> <y0> <x0> <h> <w>
Writes <window_name>_analysis.json in this workspace.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "builder_D47"))
import lib_moat_v1 as M  # noqa: E402

SLUG = "alturasia"
PART = "partition_20260924_v17d_alturasia"
SITES = {s["row"]: s for s in json.loads((HERE.parent / "builder_D47" / "site_measurements.json").read_text())}


def load_report(out_dir):
    return json.loads((HERE / out_dir / "report.json").read_text(encoding="utf-8"))


def main():
    wname, rows_csv, y0, x0, h, w = sys.argv[1:7]
    y0, x0, h, w = int(y0), int(x0), int(h), int(w)
    rows = [int(r) for r in rows_csv.split(",")]

    dy, dx = M.mean_step_km(SLUG)
    part = np.load(M.RF / PART / f"{SLUG}_partition.npz", allow_pickle=True)
    cls_full = part["cls"]
    # GLOBAL on-stamp anchor per site's recorded comp_id (site_measurements.json's own (y,x) is the R129 defect
    # point, which sits ON the stamp for rows 4/7 but a few/tens of km OFF it on the plain for rows 5/8 -- confirmed
    # by cls lookup. Using comp_id directly (as builder_D47/D47V25's own diagnosis did) rather than re-deriving the
    # component from the window-local pixel at (y,x) avoids silently picking the wrong, or no, component.
    lab_full, _ = M.stamp_components(cls_full, min_px=20)
    on_stamp_global = {}
    for row_, s_ in SITES.items():
        ys_, xs_ = np.nonzero(lab_full == s_["comp_id"])
        cy, cx = ys_.mean(), xs_.mean()
        k_ = np.argmin((ys_ - cy) ** 2 + (xs_ - cx) ** 2)
        on_stamp_global[row_] = (int(ys_[k_]), int(xs_[k_]))
    del lab_full
    cls_win = cls_full[y0:y0 + h, x0:x0 + w]
    del part, cls_full
    lab_win, keep_ids = M.stamp_components(cls_win, min_px=20)

    out = dict(window=wname, bounds_y0_x0_h_w=[y0, x0, h, w], dy_km=dy, dx_km=dx, sites={})

    rep_off = load_report(f"outD_{wname}_off")
    rep_on = load_report(f"outD_{wname}_on")
    out["gates_off"] = rep_off["gates"]
    out["gates_on"] = rep_on["gates"]
    out["all_green_off"] = rep_off["all_green"]
    out["all_green_on"] = rep_on["all_green"]
    out["seconds_off"] = rep_off["seconds"]
    out["seconds_on"] = rep_on["seconds"]
    out["domain_px_off"] = rep_off["domain_px"]
    out["domain_px_on"] = rep_on["domain_px"]
    out["range_mean_m_off"] = rep_off.get("range_mean_m")
    out["range_mean_m_on"] = rep_on.get("range_mean_m")
    out["at_ceiling_off"] = rep_off.get("at_ceiling")
    out["at_ceiling_on"] = rep_on.get("at_ceiling")
    out["ftp_off"] = rep_off.get("fit_texture_preserve_v38")
    out["ftp_on"] = rep_on.get("fit_texture_preserve_v38")

    z_off = np.load(HERE / f"outD_{wname}_off" / f"{SLUG}_lem.npy")
    z_on = np.load(HERE / f"outD_{wname}_on" / f"{SLUG}_lem.npy")
    zstart_off = np.load(HERE / f"outD_{wname}_off" / f"{SLUG}_lem_start.npy")
    zstart_on = np.load(HERE / f"outD_{wname}_on" / f"{SLUG}_lem_start.npy")
    assert z_off.shape == (h, w) == z_on.shape, (z_off.shape, z_on.shape, (h, w))

    for row in rows:
        s = SITES[row]
        ly, lx = s["y"] - y0, s["x"] - x0
        if not (0 <= ly < h and 0 <= lx < w):
            out["sites"][row] = {"error": "site falls outside window", "ly": ly, "lx": lx}
            continue
        gy_stamp, gx_stamp = on_stamp_global[row]
        ly_s, lx_s = gy_stamp - y0, gx_stamp - x0
        if not (0 <= ly_s < h and 0 <= lx_s < w):
            out["sites"][row] = {"error": "the component's on-stamp anchor pixel falls outside the window",
                                 "on_stamp_global_yx": [gy_stamp, gx_stamp]}
            continue
        local_comp = int(lab_win[ly_s, lx_s])
        site_to_stamp_km = float(np.hypot((s["y"] - gy_stamp) * dy, (s["x"] - gx_stamp) * dx))
        site_rec = dict(row=row, name=s["name"], global_yx=[s["y"], s["x"]], local_yx=[ly, lx],
                        on_stamp_global_yx=[gy_stamp, gx_stamp], local_comp_id=local_comp,
                        site_to_nearest_stamp_km=round(site_to_stamp_km, 3), comp_id_global_record=s["comp_id"])
        for tag, z in (("off", z_off), ("on", z_on)):
            if local_comp == 0:
                site_rec[f"ring_{tag}"] = {"ok": False, "reason": "site pixel not labelled a stamp cell in this crop"}
                continue
            ring = M.ring_metrics_for_component(z.astype(np.float64), cls_win, lab_win, local_comp, dy, dx,
                                                collar_km=20.0, ann_lo_km=10.0, ann_hi_km=20.0, pad_km=25.0)
            site_rec[f"ring_{tag}"] = ring
        # site summit (peak within the stamp component, carved surface)
        comp_mask = lab_win == local_comp
        for tag, z in (("off", z_off), ("on", z_on)):
            if comp_mask.any():
                site_rec[f"summit_m_{tag}"] = float(z[comp_mask].max())
        # transect: site -> the ORIGINAL ring_min_abs_yx direction (global coords from site_measurements.json),
        # extended to 35 km beyond that point, 1-px steps, both off/on + the pre-carve start for context
        ring0 = s["ring"]
        gy1, gx1 = ring0["ring_min_abs_yx"]
        vy, vx = gy1 - s["y"], gx1 - s["x"]          # pixel offset, site -> the originally-measured ring minimum
        vlen_km = float(np.hypot(vy * dy, vx * dx))  # physical length of that offset
        ext_km = vlen_km + 35.0                       # extend 35 km past the original ring-min point
        step_km = min(dy, dx)                          # sample every ~1 native pixel along the ray
        if vlen_km > 0:
            py_per_km, px_per_km = vy / vlen_km, vx / vlen_km   # pixel step per km, along the site->ring-min ray
        else:
            py_per_km, px_per_km = 1.0 / dy, 0.0
        samples = []
        kk = 0.0
        while kk <= ext_km:
            py = ly + py_per_km * kk
            px = lx + px_per_km * kk
            iy, ix = int(round(py)), int(round(px))
            if 0 <= iy < h and 0 <= ix < w:
                samples.append(dict(dist_km=round(kk, 3), y=iy, x=ix,
                                    z_off=float(z_off[iy, ix]), z_on=float(z_on[iy, ix]),
                                    z_start_off=float(zstart_off[iy, ix]), z_start_on=float(zstart_on[iy, ix]),
                                    cls=int(cls_win[iy, ix])))
            kk += step_km
        site_rec["transect"] = dict(direction_note="site -> original ring_min_abs_yx (site_measurements.json), extended 35 km past it",
                                    ray_len_km=round(ext_km, 2), to_original_ring_min_km=round(vlen_km, 2), samples=samples)
        out["sites"][row] = site_rec

    (HERE / f"{wname}_analysis.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("wrote", f"{wname}_analysis.json")
    for row in rows:
        sr = out["sites"][row]
        if "ring_off" in sr and sr["ring_off"].get("ok"):
            print(f"row{row} OFF any_octant_true_moat={sr['ring_off']['any_octant_true_moat']} "
                  f"azimuthal_mean_moat={sr['ring_off']['moat_azimuthal_mean']['is_moat']}")
        if "ring_on" in sr and sr["ring_on"].get("ok"):
            print(f"row{row} ON  any_octant_true_moat={sr['ring_on']['any_octant_true_moat']} "
                  f"azimuthal_mean_moat={sr['ring_on']['moat_azimuthal_mean']['is_moat']}")


if __name__ == "__main__":
    main()
