"""builder_GV8: long-profile plots (baseline zD | v7 carve | v8 carve) along each acceptance feature's FULL dense
centreline (not just the 3 named stations), by sampling the actual output rasters. Also reports achieved-vs-target
numbers with the rcap-cap explanation where the -35.2 m (etc) target is not fully reached.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs"
CONTROLS = HERE / "controls"
RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")

LP_Y0W, LP_X0W = 23, 12  # lp_cropped's own report.json window offset


def load_dense(npz_path, prefix):
    d = np.load(npz_path)
    return d[f"{prefix}_centre_y"], d[f"{prefix}_centre_x"], d[f"{prefix}_centre_frac"]


def sample(z, cy, cx, y0w, x0w):
    iy = np.clip(np.round(cy - y0w).astype(np.int64), 0, z.shape[0] - 1)
    ix = np.clip(np.round(cx - x0w).astype(np.int64), 0, z.shape[1] - 1)
    return z[iy, ix]


def profile_plot(title, out_png, cy, cx, frac, total_km, zD, z_v7, z_v8, target_m, y0w=LP_Y0W, x0w=LP_X0W, mouth_first=True):
    base = sample(zD, cy, cx, y0w, x0w)
    c7 = sample(z_v7, cy, cx, y0w, x0w)
    c8 = sample(z_v8, cy, cx, y0w, x0w)
    arc = frac * total_km
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(arc, base, label="baseline (zD, pre-carve)", color="#888888", lw=1.5)
    ax.plot(arc, c7, label="v7 carve (local-upland datum)", color="#d62728", lw=1.5)
    ax.plot(arc, c8, label="v8 carve (receiving-level datum)", color="#1f77b4", lw=1.8)
    if target_m is not None:
        ax.axhline(target_m, color="#2ca02c", ls="--", lw=1.2, label=f"R136-2 absolute target ({target_m:.1f} m)")
    ax.set_xlabel("arc length from mouth (km)" if mouth_first else "arc length (km)")
    ax.set_ylabel("elevation (m)")
    ax.set_title(title)
    ax.legend(loc="best", fontsize=8)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_png, dpi=130)
    plt.close(fig)
    return dict(arc_km=arc.tolist(), baseline_m=base.tolist(), v7_m=c7.tolist(), v8_m=c8.tolist())


def summarize_achieved(name, arc, v8, target_m, cap_flags=None):
    i_mouth = int(np.argmin(arc))
    achieved_at_mouth = float(v8[i_mouth])
    best = float(np.min(v8))
    print(f"[{name}] target={target_m:.1f} m | v8 floor AT the mouth={achieved_at_mouth:.1f} m "
          f"(gap={achieved_at_mouth-target_m:+.1f} m) | deepest v8 floor anywhere on reach={best:.1f} m")


def main():
    # ---------------- Test A: lake-draining LP_trunk_771 ----------------
    cy, cx, frac = load_dense(CONTROLS / "A_lake_LP_trunk_771.npz", "trunk")
    zD = np.load(RET / "cropped_lem" / "lp_cropped" / "lp_lem.npy", mmap_mode="r")
    z7 = np.load(RUNS / "A_lake_v7" / "lp_glacial.npy")
    z8 = np.load(RUNS / "A_lake_v8" / "lp_glacial.npy")
    dat = profile_plot("LP_trunk_771 (lake-draining; receiving=84.5 m, depth=119.7 m, target=-35.2 m)",
                        HERE / "PLATE_A_lake_long_profile.png", cy, cx, frac, 130.68, zD, z7, z8, target_m=-35.2)
    summarize_achieved("A_lake_LP_trunk_771", np.array(dat["arc_km"]), np.array(dat["v8_m"]), -35.2)
    rA = json.loads((RUNS / "A_lake_v8" / "control_carve_report.json").read_text())
    capA = rA["by_feature"]["LP_trunk_771"]["relief_cap_bind_dense_pts"]
    nA = rA["by_feature"]["LP_trunk_771"]["n_dense"]
    print(f"  relief-cap bound at {capA}/{nA} dense points (control_rcap=0.7 x local 10km relief -- engine physics, Finding A, unchanged)")

    # ---------------- Test B: sea-mouth primary LP_trunk_1 ----------------
    cyB, cxB, fracB = load_dense(CONTROLS / "B_sea_LP_trunk_1.npz", "trunk")
    z7b = np.load(RUNS / "B_sea_v7" / "lp_glacial.npy")
    z8b = np.load(RUNS / "B_sea_v8" / "lp_glacial.npy")
    datB = profile_plot("LP_trunk_1 (sea-mouth primary; receiving=0.0 m, depth=108.9 m, target=-108.9 m)",
                         HERE / "PLATE_B_sea_long_profile.png", cyB, cxB, fracB, 93.7, zD, z7b, z8b, target_m=-108.9)
    arcB = np.array(datB["arc_km"]); v7b = np.array(datB["v7_m"]); v8b = np.array(datB["v8_m"])
    diff = v8b - v7b
    print(f"\n[B_sea_LP_trunk_1] max|v8-v7| over the whole reach = {np.max(np.abs(diff)):.3f} m; "
          f"at the mouth (arc~0): v7={v7b[np.argmin(arcB)]:.2f} m, v8={v8b[np.argmin(arcB)]:.2f} m, "
          f"diff={diff[np.argmin(arcB)]:.4f} m")
    print(f"  (expected: tiny near the coast where local_upland_D ~ sea level ~ 0 already -- v7's and v8's datums coincide)")

    # ---------------- Test C: junction pair LP_trunk_771 + branch r1 ----------------
    cyT, cxT, fracT = load_dense(CONTROLS / "C_junction_LP_trunk_771_pair.npz", "trunk")
    cyR, cxR, fracR = load_dense(CONTROLS / "C_junction_LP_trunk_771_pair.npz", "trib")
    z7c = np.load(RUNS / "C_junction_v7" / "lp_glacial.npy")
    z8c = np.load(RUNS / "C_junction_v8" / "lp_glacial.npy")
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    for ax, (cy_, cx_, frac_, total_, lbl) in zip(axes, [(cyT, cxT, fracT, 130.68, "trunk LP_trunk_771"),
                                                          (cyR, cxR, fracR, 14.69, "branch LP_branch_LP_trunk_771_r1")]):
        base = sample(zD, cy_, cx_, LP_Y0W, LP_X0W)
        c7 = sample(z7c, cy_, cx_, LP_Y0W, LP_X0W)
        c8 = sample(z8c, cy_, cx_, LP_Y0W, LP_X0W)
        arc = frac_ * total_
        ax.plot(arc, base, color="#888888", lw=1.3, label="baseline")
        ax.plot(arc, c7, color="#d62728", lw=1.3, label="v7")
        ax.plot(arc, c8, color="#1f77b4", lw=1.6, label="v8")
        ax.set_title(lbl)
        ax.set_xlabel("arc length (km)")
        ax.set_ylabel("elevation (m)")
        ax.legend(fontsize=8)
        ax.grid(alpha=0.3)
    axes[0].axhline(-35.2, color="#2ca02c", ls="--", lw=1.0, label="trunk target -35.2 m")
    axes[1].axhline(-92.0, color="#2ca02c", ls="--", lw=1.0, label="branch target -92.0 m (inherited at junction)")
    fig.suptitle("Junction pair: branch mouth-depth inheritance (R136-2 junction-continuity rule)")
    fig.tight_layout()
    fig.savefig(HERE / "PLATE_C_junction_profiles.png", dpi=130)
    plt.close(fig)

    rC = json.loads((RUNS / "C_junction_v8" / "control_carve_report.json").read_text())
    print("\n[C_junction] v8 stations:")
    for k, v in rC["stations"].items():
        print(f"  {k}: floor_final_dense_m={v['floor_final_dense_m']}  pre_carve_z_m={v['pre_carve_z_m']}  cap_bound_raw={v['cap_bound_raw']}")
    print("  datum_summary:", json.dumps(rC.get("datum_summary"), indent=1))


if __name__ == "__main__":
    main()
