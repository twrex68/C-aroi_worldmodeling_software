"""builder_GV8: v9 acceptance long-profile plots (same style as the v8 round): baseline | v7 | v9(zone off) |
v9(zone on where run), plus the per-station-interpolated TARGET curve (not a flat line any more, now that item 1
makes the target vary with the backgrade along the reach)."""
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
LP_Y0W, LP_X0W = 23, 12


def load_dense(npz_path, prefix):
    d = np.load(npz_path)
    return d[f"{prefix}_centre_y"], d[f"{prefix}_centre_x"], d[f"{prefix}_centre_frac"]


def sample(z, cy, cx, y0w=LP_Y0W, x0w=LP_X0W):
    iy = np.clip(np.round(cy - y0w).astype(np.int64), 0, z.shape[0] - 1)
    ix = np.clip(np.round(cx - x0w).astype(np.int64), 0, z.shape[1] - 1)
    return z[iy, ix]


def target_curve(control_json_path, feat_id, cf, total_km, kind):
    feats = json.loads(control_json_path.read_text(encoding="utf-8"))["features"]
    feat = next(f for f in feats if f["id"] == feat_id)
    rl = feat["receiving_level_m"]
    st = feat["stations"]
    st_frac = np.array([s_["frac"] for s_ in st])
    st_depth = np.array([s_["depth_m"] for s_ in st])
    order = np.argsort(st_frac)
    depth_dense = np.interp(cf, st_frac[order], st_depth[order])
    return rl - depth_dense


def plot_abc(title, out_png, cy, cx, frac, total_km, zD, series, target=None):
    """series: list of (label, array, color, lw, ls)."""
    arc = frac * total_km
    fig, ax = plt.subplots(figsize=(9.5, 5.5))
    ax.plot(arc, sample(zD, cy, cx), color="#888888", lw=1.4, label="baseline (zD)")
    for label, z, color, lw, ls in series:
        ax.plot(arc, sample(z, cy, cx), color=color, lw=lw, ls=ls, label=label)
    if target is not None:
        ax.plot(arc, target, color="#2ca02c", lw=1.3, ls="--", label="R136-2 target (per-station backgrade)")
    ax.set_xlabel("arc length from mouth (km)")
    ax.set_ylabel("elevation (m)")
    ax.set_title(title)
    ax.legend(loc="best", fontsize=8)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_png, dpi=130)
    plt.close(fig)


def main():
    zD = np.load(RET / "cropped_lem" / "lp_cropped" / "lp_lem.npy", mmap_mode="r")

    # ---- A: lake-draining LP_trunk_771 ----
    cy, cx, cf = load_dense(CONTROLS / "A_lake_LP_trunk_771_v9.npz", "trunk")
    z7 = np.load(RUNS / "A_lake_v7" / "lp_glacial.npy")
    z9off = np.load(RUNS / "A_lake_v9_zoff" / "lp_glacial.npy")
    z9on = np.load(RUNS / "A_lake_v9_zon" / "lp_glacial.npy")
    tA = target_curve(CONTROLS / "A_lake_LP_trunk_771_v9.json", "LP_trunk_771", cf, 130.68, "trunk_valley")
    plot_abc("LP_trunk_771 (lake-draining; v9 item1 per-station depth, item2 domain admission always-on)",
             HERE / "PLATE_A_lake_v9_long_profile.png", cy, cx, cf, 130.68, zD,
             [("v7 (old, local-upland datum)", z7, "#d62728", 1.2, "-"),
              ("v9 zone OFF (domain admission only)", z9off, "#1f77b4", 1.4, "-"),
              ("v9 zone ON (authored_floor_zone_km=15)", z9on, "#9467bd", 1.8, "-")],
             target=tA)

    # ---- B: sea-mouth primary LP_trunk_1 ----
    cyB, cxB, cfB = load_dense(CONTROLS / "B_sea_LP_trunk_1_v9.npz", "trunk")
    z7b = np.load(RUNS / "B_sea_v7" / "lp_glacial.npy")
    z9boff = np.load(RUNS / "B_sea_v9_zoff" / "lp_glacial.npy")
    z9bon = np.load(RUNS / "B_sea_v9_zon" / "lp_glacial.npy")
    tB = target_curve(CONTROLS / "B_sea_LP_trunk_1_v9.json", "LP_trunk_1", cfB, 93.7, "trunk_valley")
    plot_abc("LP_trunk_1 (sea-mouth primary; receiving=0.0 m)",
             HERE / "PLATE_B_sea_v9_long_profile.png", cyB, cxB, cfB, 93.7, zD,
             [("v7 (old, local-upland datum)", z7b, "#d62728", 1.2, "-"),
              ("v9 zone OFF", z9boff, "#1f77b4", 1.4, "-"),
              ("v9 zone ON (authored_floor_zone_km=15)", z9bon, "#9467bd", 1.8, "-")],
             target=tB)

    # ---- C: junction pair, zone off ----
    cyT, cxT, cfT = load_dense(CONTROLS / "C_junction_LP_trunk_771_pair_v9.npz", "trunk")
    cyR, cxR, cfR = load_dense(CONTROLS / "C_junction_LP_trunk_771_pair_v9.npz", "trib")
    z7c = np.load(RUNS / "C_junction_v7" / "lp_glacial.npy")
    z9c = np.load(RUNS / "C_junction_v9_zoff" / "lp_glacial.npy")
    tT = target_curve(CONTROLS / "C_junction_LP_trunk_771_pair_v9.json", "LP_trunk_771", cfT, 130.68, "trunk_valley")
    tR = target_curve(CONTROLS / "C_junction_LP_trunk_771_pair_v9.json", "LP_branch_LP_trunk_771_r1", cfR, 14.69, "tributary_valley")
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    for ax, (cy_, cx_, cf_, total_, lbl, tgt) in zip(axes, [(cyT, cxT, cfT, 130.68, "trunk LP_trunk_771", tT),
                                                             (cyR, cxR, cfR, 14.69, "branch LP_branch_LP_trunk_771_r1", tR)]):
        arc = cf_ * total_
        ax.plot(arc, sample(zD, cy_, cx_), color="#888888", lw=1.3, label="baseline")
        ax.plot(arc, sample(z7c, cy_, cx_), color="#d62728", lw=1.2, label="v7")
        ax.plot(arc, sample(z9c, cy_, cx_), color="#1f77b4", lw=1.6, label="v9 (zone off)")
        ax.plot(arc, tgt, color="#2ca02c", lw=1.1, ls="--", label="target (backgrade)")
        ax.set_title(lbl)
        ax.set_xlabel("arc length (km)")
        ax.set_ylabel("elevation (m)")
        ax.legend(fontsize=8)
        ax.grid(alpha=0.3)
    fig.suptitle("Junction pair: per-station backgrade + branch depth inheritance (v9 item 1, R136-2 junction-continuity)")
    fig.tight_layout()
    fig.savefig(HERE / "PLATE_C_junction_v9_profiles.png", dpi=130)
    plt.close(fig)
    print("plots written")


if __name__ == "__main__":
    main()
