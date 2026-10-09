"""builder_GV8: deeper diagnosis of test A's mouth-end shortfall. v8's own report says floor_final_dense_m=-35.2 m
at the mouth dense point, but the output RASTER there is unchanged (84.5 m) -- this is because that exact dense
point's nearest pixel is the lake's OWN water cell, outside l3_glacial_v7/v8's `sculpt` domain (carving only
happens within the Stage-D mountain domain / corridor cells; `ctrl_trunk &= sculpt` masks it out, and the station
report already flags this with "imposed_floor_px_m": null). This independently RECOMPUTES (replicates, does not
change) v8's per-dense-point floor/cap formula for every one of the 435 dense points, purely for the plot/report --
no producer code is touched here -- and overlays it against the actual carved raster, so the domain-boundary vs
relief-cap effects are both visible and distinguished honestly.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs"
CONTROLS = HERE / "controls"
RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")

LP_Y0W, LP_X0W = 23, 12
STEP_KM = 2.0445827496024071  # lp_cropped's own mean step (0.5*(dy+dx))
CONTROL_RCAP = 0.7


def main():
    zD = np.load(RET / "cropped_lem" / "lp_cropped" / "lp_lem.npy").astype(np.float64)
    z8 = np.load(RUNS / "A_lake_v8" / "lp_glacial.npy")
    z7 = np.load(RUNS / "A_lake_v7" / "lp_glacial.npy")

    # replicate relief10 and cap_field exactly as l3_glacial_v7/v8 compute them
    n10 = max(3, int(round(10.0 / STEP_KM)) | 1)
    relief10 = ndimage.maximum_filter(zD, size=n10) - zD
    cap_field = CONTROL_RCAP * relief10

    d = np.load(CONTROLS / "A_lake_LP_trunk_771.npz")
    cy, cx, cf = d["trunk_centre_y"], d["trunk_centre_x"], d["trunk_centre_frac"]
    iy = np.clip(np.round(cy - LP_Y0W).astype(np.int64), 0, zD.shape[0] - 1)
    ix = np.clip(np.round(cx - LP_X0W).astype(np.int64), 0, zD.shape[1] - 1)
    zD_here = zD[iy, ix]
    cap_here = cap_field[iy, ix]

    fdepth = 119.7
    receiving_level_m = 84.5
    ftarget = receiving_level_m - fdepth  # -35.2, constant (v8 receiving mode)
    deep_raw = np.maximum(zD_here - ftarget, 0.0)
    cap_bound = deep_raw > (cap_here + 1e-6)
    deep_capped = np.minimum(deep_raw, cap_here)
    floor_capped = zD_here - deep_capped
    # monotone running min, downstream = DECREASING index for trunk_valley (frac 0 = mouth = index 0, so downstream
    # order is index 0,1,2,...  i.e. NOT reversed when walking from mouth outward -- but v7/v8's own
    # DOWNSTREAM_REVERSED["trunk_valley"]=True means ds_order = idx_all[::-1] (head-to-mouth, so running-min
    # accumulates from the HEAD down to the MOUTH) -- replicate exactly:
    idx_all = np.arange(len(cf))
    ds_order = idx_all[::-1]
    floor_mono = floor_capped.copy()
    run_min = np.inf
    for k in ds_order:
        if floor_capped[k] < run_min:
            run_min = floor_capped[k]
        floor_mono[k] = run_min

    # domain mask: does `sculpt` cover this pixel? We don't have the exact sculpt array handy without re-deriving
    # the whole Stage-D domain inputs, but the RASTER comparison already tells us directly: where ctrl_trunk was
    # masked out, z8 == zD exactly (no profiling influence reached it either, confirmed below per-point).
    on_raster = z8[iy, ix]
    unmoved = np.isclose(on_raster, zD_here, atol=1e-3)

    arc = cf * 130.68
    print("dense points:", len(cf))
    print("points where the v8 RASTER is unchanged from baseline (outside sculpt / no profiling influence reached them):", int(unmoved.sum()))
    first_moved = np.argmax(~unmoved) if (~unmoved).any() else None
    print("first dense index (from the mouth, idx 0) where the raster IS carved:", first_moved,
          "at arc_km=", round(float(arc[first_moved]), 2) if first_moved is not None else None,
          "raster_z=", round(float(on_raster[first_moved]), 1) if first_moved is not None else None,
          "intended floor_mono=", round(float(floor_mono[first_moved]), 1) if first_moved is not None else None)
    print("deepest intended floor_mono anywhere (pre-domain-mask):", round(float(floor_mono.min()), 1),
          "at arc_km=", round(float(arc[int(np.argmin(floor_mono))]), 2))
    print("deepest ACTUAL raster value anywhere on the reach:", round(float(on_raster.min()), 1),
          "at arc_km=", round(float(arc[int(np.argmin(on_raster))]), 2))
    print("cap-bound dense points (deep_raw > cap_here):", int(cap_bound.sum()), "/", len(cf))

    fig, ax = plt.subplots(figsize=(9.5, 5.5))
    ax.plot(arc, zD_here, color="#888888", lw=1.4, label="baseline (zD along centreline)")
    ax.plot(arc, sample_series(z7, iy, ix), color="#d62728", lw=1.3, label="v7 raster carve (local-upland datum)")
    ax.plot(arc, on_raster, color="#1f77b4", lw=1.8, label="v8 raster carve (receiving-level datum)")
    ax.plot(arc, floor_mono, color="#1f77b4", lw=1.0, ls=":", label="v8 INTENDED floor (pre domain-mask, this dense point's own target)")
    ax.axhline(-35.2, color="#2ca02c", ls="--", lw=1.2, label="R136-2 absolute target (-35.2 m)")
    ax.axvline(float(arc[first_moved]), color="#999999", ls=":", lw=0.8)
    ax.annotate("first in-domain\n(carvable) cell", (float(arc[first_moved]), float(on_raster[first_moved])),
                xytext=(10, 20), textcoords="offset points", fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.set_xlabel("arc length from mouth (km)")
    ax.set_ylabel("elevation (m)")
    ax.set_title("LP_trunk_771 long profile -- raster vs intended target (full 435-point dense resolution)")
    ax.legend(loc="upper right", fontsize=7.5)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(HERE / "PLATE_A_lake_long_profile_full.png", dpi=130)
    plt.close(fig)

    out = dict(n_dense=len(cf), unmoved_dense_pts=int(unmoved.sum()),
               first_in_domain_idx=int(first_moved) if first_moved is not None else None,
               first_in_domain_arc_km=round(float(arc[first_moved]), 2) if first_moved is not None else None,
               first_in_domain_raster_m=round(float(on_raster[first_moved]), 1) if first_moved is not None else None,
               deepest_intended_floor_m=round(float(floor_mono.min()), 1),
               deepest_actual_raster_m=round(float(on_raster.min()), 1),
               cap_bound_dense_pts=int(cap_bound.sum()), target_m=-35.2)
    (HERE / "test_A_diagnosis.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


def sample_series(z, iy, ix):
    return z[iy, ix]


if __name__ == "__main__":
    main()
