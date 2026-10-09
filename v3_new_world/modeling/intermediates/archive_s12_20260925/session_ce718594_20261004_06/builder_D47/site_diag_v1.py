"""
site_diag_v1.py -- [PROPOSED, builder_D47 scratch] D47 per-site moat measurement + figures, on
the Altruëasia F80 candidate (drainage_integrity_20261001_c2_alturasia), for the R129 named sites:
row4 volcanic range, row5 lone-cluster/region upland 40001, row7 island 25033, row8 island 25032.

Run: python site_diag_v1.py
Writes: <workspace>/figs/site_<n>_<slug_name>.png, <workspace>/site_measurements.json
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

WS = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_D47")
sys.path.insert(0, str(WS))
import lib_moat_v1 as M
from mem_probe_v1 import peak_working_set_mb

SLUG = "alturasia"
CANDIDATE_DIR = "drainage_integrity_20261001_c2_alturasia"
ELEV_FILE = f"{SLUG}_elev_integrity.npy"
PARTITION_DIR = "partition_20260924_v17d_alturasia"
FIELD_DIR = "uplift_field_20260929_v1_alturasia"  # confirmed from PROVENANCE.json (brief named 20260927_v2, which does
                                                    # not exist for alturasia -- that tag belongs to ela_tarem, see report)

SITES = [
    dict(row=4, name="volcanic range (largest)", y=1921, x=3135, comp_id=11, upl_group=20008,
         upl_kind="island (v17 plain-kept, the 22.5% simple-recipe pool)"),
    dict(row=5, name="lone-cluster upland 40001 (actually region_id=1, REGION_GROUP0=40000)",
         y=5182, x=3872, comp_id=83, upl_group=40001, upl_kind="rough-region upland (R100/R104 mean-fit envelope)"),
    dict(row=7, name="island 25033", y=2764, x=3251, comp_id=16, upl_group=25033,
         upl_kind="island (full v18-v20 plateau contract, graded by island-contract-region-taper)"),
    dict(row=8, name="island 25032", y=2741, x=2821, comp_id=19, upl_group=25032,
         upl_kind="island (full v18-v20 plateau contract, graded by island-contract-region-taper)"),
]


def main():
    t0 = time.perf_counter()
    elev_path = M.RF / CANDIDATE_DIR / ELEV_FILE
    d = M.load_candidate(SLUG, elev_path, PARTITION_DIR, FIELD_DIR)
    cls, elev, dy, dx, F = d["cls"], d["elev"], d["dy"], d["dx"], d["field"]
    lab, keep_ids = M.stamp_components(cls, min_px=20)
    upl_type = F["upl_type"]; upl_group = F["upl_group"]; upl_mean = F["upl_mean"]; upl_peak = F["upl_peak"]
    z_start = F["z_start"]; ceiling = F["ceiling"]; protect = F["protect"]; u_shape = F["u_shape"]

    (WS / "figs").mkdir(exist_ok=True)
    results = []
    for s in SITES:
        cid = s["comp_id"]
        rm = M.ring_metrics_for_component(elev, cls, lab, cid, dy, dx)
        gi = s["upl_group"]
        gmask = upl_group == gi
        attrib = dict(
            group_px=int(gmask.sum()),
            group_cls_histogram={int(k_): int(v_) for k_, v_ in zip(*np.unique(cls[gmask], return_counts=True))},
            group_upl_mean_p10_p50_p90=[float(x_) for x_ in np.percentile(upl_mean[gmask], [10, 50, 90])] if gmask.any() else None,
            group_upl_peak_p10_p50_p90=[float(x_) for x_ in np.percentile(upl_peak[gmask], [10, 50, 90])] if gmask.any() else None,
            stamp_protect_frac=float(protect[lab == cid].mean()),
            stamp_u_shape_zero_frac=float((u_shape[lab == cid] == 0).mean()),
            stamp_z_start_p10_p50_p90=[float(x_) for x_ in np.percentile(z_start[lab == cid], [10, 50, 90])],
            stamp_ceiling=float(np.nanmedian(np.where(np.isfinite(ceiling[lab == cid]), ceiling[lab == cid], np.nan))),
        )
        rec = dict(row=s["row"], name=s["name"], y=s["y"], x=s["x"], comp_id=cid, upl_group=gi,
                   upl_kind=s["upl_kind"], ring=rm, field_evidence=attrib)
        results.append(rec)
        print(json.dumps(rec, indent=1, default=str))

        # figure: native-cell crop (elevation) + radial profile
        half = 200
        y0, y1 = s["y"] - half, s["y"] + half
        x0, x1 = s["x"] - half, s["x"] + half
        crop = elev[y0:y1, x0:x1]
        crop_cls = cls[y0:y1, x0:x1]
        fig, axes = plt.subplots(1, 2, figsize=(12, 5.2))
        im = axes[0].imshow(crop, cmap="terrain", vmin=np.percentile(crop, 1), vmax=np.percentile(crop, 99))
        stampc = np.isin(crop_cls, M.STAMP_CODES)
        axes[0].contour(stampc, levels=[0.5], colors="red", linewidths=1.0)
        plt.colorbar(im, ax=axes[0], label="elevation (m)", shrink=0.8)
        axes[0].set_title(f"row{s['row']} {s['name']}\ncrop {2*half}x{2*half}px @ (y={s['y']},x={s['x']})  [red = stamp cls 4/5]")
        axes[0].axis("off")

        if rm.get("ok"):
            bins = np.array(rm["radial_profile_bins_km"])
            prof = np.array(rm["radial_profile_mean_m"])
            axes[1].plot(bins, prof, "-o", ms=3, label="binned mean elevation (collar, excl. other stamps/water)")
            axes[1].axhline(rm["surrounding_upland_p50_m"], color="g", ls="--",
                             label=f"surrounding upland p50 = {rm['surrounding_upland_p50_m']:.0f} m (10-20 km annulus)")
            axes[1].axhline(rm["stamp_edge_p10_m"], color="orange", ls="--",
                             label=f"stamp-edge base p10 = {rm['stamp_edge_p10_m']:.0f} m")
            axes[1].axhline(rm["ring_min_m"], color="r", ls=":",
                             label=f"ring min = {rm['ring_min_m']:.0f} m @ {rm['ring_min_dist_km']:.1f} km")
            axes[1].set_xlabel("distance from stamp boundary (km)")
            axes[1].set_ylabel("elevation (m)")
            axes[1].set_title(f"radial profile 0-20 km collar  |  depth below upland = {rm['depth_below_upland_m']:.0f} m, "
                               f"width = {rm['ring_width_km']:.0f} km")
            axes[1].legend(fontsize=7, loc="best")
            axes[1].grid(alpha=0.3)
        fig.tight_layout()
        fname = WS / "figs" / f"site_row{s['row']}_{SLUG}.png"
        fig.savefig(fname, dpi=130)
        plt.close(fig)
        print("wrote", fname)

    (WS / "site_measurements.json").write_text(json.dumps(results, indent=1, default=str), encoding="utf-8")
    dt = time.perf_counter() - t0
    print(f"\nelapsed: {dt:.1f} s   peak working set: {peak_working_set_mb():.1f} MB")


if __name__ == "__main__":
    main()
