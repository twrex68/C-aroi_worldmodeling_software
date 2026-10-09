"""builder_GV8: zoomed (first 20 km from the mouth) versions of the v9 A/B profile plots, to make the item2/item3
effect visible at the scale that matters (the full-length plots compress it to a sliver)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import make_profiles_v9 as P

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs"
CONTROLS = HERE / "controls"
RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")


def zoom_plot(title, out_png, cy, cx, frac, total_km, zD, series, target, xmax_km=20.0):
    arc = frac * total_km
    m = arc <= xmax_km
    fig, ax = plt.subplots(figsize=(8.5, 5.5))
    ax.plot(arc[m], P.sample(zD, cy, cx)[m], color="#888888", lw=1.8, marker=".", ms=3, label="baseline (zD)")
    for label, z, color, lw, ls in series:
        ax.plot(arc[m], P.sample(z, cy, cx)[m], color=color, lw=lw, ls=ls, marker=".", ms=3, label=label)
    ax.plot(arc[m], target[m], color="#2ca02c", lw=1.4, ls="--", label="R136-2 target")
    ax.axhline(0, color="#cccccc", lw=0.8)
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

    cy, cx, cf = P.load_dense(CONTROLS / "A_lake_LP_trunk_771_v9.npz", "trunk")
    z7 = np.load(RUNS / "A_lake_v7" / "lp_glacial.npy")
    z9off = np.load(RUNS / "A_lake_v9_zoff" / "lp_glacial.npy")
    z9on = np.load(RUNS / "A_lake_v9_zon" / "lp_glacial.npy")
    tA = P.target_curve(CONTROLS / "A_lake_LP_trunk_771_v9.json", "LP_trunk_771", cf, 130.68, "trunk_valley")
    zoom_plot("LP_trunk_771 mouth zoom (first 20 km) -- protected lake edge + a steep unadmitted rise",
              HERE / "PLATE_A_lake_v9_mouth_zoom.png", cy, cx, cf, 130.68, zD,
              [("v7", z7, "#d62728", 1.1, "-"), ("v9 zone OFF", z9off, "#1f77b4", 1.3, "-"),
               ("v9 zone ON", z9on, "#9467bd", 1.8, "-")], tA, xmax_km=20.0)

    cyB, cxB, cfB = P.load_dense(CONTROLS / "B_sea_LP_trunk_1_v9.npz", "trunk")
    z7b = np.load(RUNS / "B_sea_v7" / "lp_glacial.npy")
    z9boff = np.load(RUNS / "B_sea_v9_zoff" / "lp_glacial.npy")
    z9bon = np.load(RUNS / "B_sea_v9_zon" / "lp_glacial.npy")
    tB = P.target_curve(CONTROLS / "B_sea_LP_trunk_1_v9.json", "LP_trunk_1", cfB, 93.7, "trunk_valley")
    zoom_plot("LP_trunk_1 mouth zoom (first 20 km) -- zone ON reaches the authored -108.9 m at the coast",
              HERE / "PLATE_B_sea_v9_mouth_zoom.png", cyB, cxB, cfB, 93.7, zD,
              [("v7", z7b, "#d62728", 1.1, "-"), ("v9 zone OFF", z9boff, "#1f77b4", 1.3, "-"),
               ("v9 zone ON", z9bon, "#9467bd", 1.8, "-")], tB, xmax_km=20.0)
    print("zoom plots written")


if __name__ == "__main__":
    main()
