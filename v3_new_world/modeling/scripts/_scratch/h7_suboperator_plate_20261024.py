# REUSE CHECK: Adapted the existing H7 scale-correct viewer's sheet geometry,
# class-5 coverage, and ETOPO comparison to the approved saved trace.
"""One-use, physically scaled comparison at the first observed H7 closure."""
import hashlib
import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import ndimage
from scipy.interpolate import RegularGridInterpolator

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cearoi_metric_v1 as METRIC  # noqa: E402
import cearoi_sheet_geom_v2 as SHEET  # noqa: E402
B = ROOT / "v3_new_world/modeling/intermediates/rf1"
E = ROOT / "ChatGPT/world_model/evidence/LP_H7_20261024"
OUT = E / "h7_suboperator_first_closure_v1.png"
TRACE = B / "h7_suboperator_trace_20261024_lp_g53_v1/trace.npz"
FIELD = B / "uplift_field_20261024_lp_h7_crop_v34/lp_uplift_field.npz"
EARTH = B / "etopo2022_windows_20260924_v1/iceland.npz"
Y0, X0, N = 1604, 4400, 160

def native(z):
    fy = z.shape[0] / 192
    y = (np.arange(192) + .5) * fy - .5
    q0 = np.clip(np.floor(y).astype(int), 0, z.shape[0]-1)
    q1 = np.clip(q0+1, 0, z.shape[0]-1)
    v = np.clip(y-q0, 0, 1)[:, None]
    b = ndimage.gaussian_filter1d(z.astype(np.float32).astype(np.float64), .5*fy, axis=0, mode="nearest")
    return (b[q0]*(1-v)+b[q1]*v).astype(np.float32)

def main():
    if OUT.exists():
        raise SystemExit("REFUSED: plate exists")
    with np.load(TRACE) as a:
        z = a["z"][[0, 3, 4]]
        assert [(int(a["step"][i]), str(a["stage"][i])) for i in (0, 3, 4)] == [
            (0, "model_start"), (1, "post_sediment"), (1, "post_diffusion")]
    heights = [native(q)[Y0-1592:Y0-1592+N, X0-4400:X0-4400+N] for q in z]
    with np.load(FIELD) as a:
        cls = a["source_cls"][Y0:Y0+N, X0:X0+N] == 5
    labels, n = ndimage.label(cls, np.ones((3, 3)))
    subject = labels[1674-Y0, 4473-X0]
    lone = labels == subject
    assert n >= 1 and int(lone.sum()) == 5058
    geom = SHEET.sheet_geom("lp")
    sy, sx = 1674, 4473
    lat0, lon0 = (float(q) for q in geom.latlon(sy, sx))
    yy, xx = np.meshgrid(np.arange(Y0-.5, Y0+N+.5), np.arange(X0-.5, X0+N+.5), indexing="ij")
    lat, lon = geom.latlon(yy, xx)
    east = (np.asarray(lon)-lon0)*METRIC.KM_PER_DEG*math.cos(math.radians(lat0))
    north = (np.asarray(lat)-lat0)*METRIC.KM_PER_DEG
    ec = .25*(east[:-1,:-1]+east[1:,:-1]+east[:-1,1:]+east[1:,1:])
    nc = .25*(north[:-1,:-1]+north[1:,:-1]+north[:-1,1:]+north[1:,1:])
    with np.load(EARTH) as a:
        rz, rlat, rlon = a["z"], a["lat"], a["lon"]
    earth = RegularGridInterpolator((rlat[::-1], rlon), rz[::-1], bounds_error=True)(
        np.stack((65.033+nc/111.195,
                  -16.783+ec/(111.195*math.cos(math.radians(65.033)))), axis=-1))
    fig, axs = plt.subplots(2, 2, figsize=(14, 15))
    panels = [("LP model start", heights[0]), ("LP step 1, after sediment", heights[1]),
              ("LP step 1, after diffusion", heights[2]), ("Earth: Askja, ETOPO 2022", earth)]
    for i, (ax, (title, h)) in enumerate(zip(axs.flat, panels)):
        im = ax.pcolormesh(east, north, h, cmap="terrain", vmin=0 if i == 3 else 500,
                           vmax=2200 if i == 3 else 5000, shading="flat")
        ax.contour(ec, nc, h, levels=np.arange(0, 5500, 500), colors="#303030", linewidths=.35, alpha=.6)
        if i < 3:
            ax.contour(ec, nc, lone, levels=[.5], colors=["#b11f42"], linewidths=1.2)
            for label, gy, gx, color in (("S", sy, sx, "black"), ("F", 1646, 4542, "#e11d48"),
                                         ("R", 1658, 4549, "#7528af")):
                px, py = ec[gy-Y0, gx-X0], nc[gy-Y0, gx-X0]
                ax.scatter(px, py, s=55, facecolors="white", edgecolors=color, linewidths=1.4, zorder=5)
                ax.annotate(label, (px, py), xytext=(5, 5), textcoords="offset points", color=color)
        else:
            ax.scatter(0, 0, s=55, facecolors="white", edgecolors="black", linewidths=1.4)
            ax.annotate("Askja", (0, 0), xytext=(5, 5), textcoords="offset points")
        ax.set(aspect="equal", xlabel="east (km)", ylabel="north (km)", title=title)
        ax.plot([-75, -25], [-178, -178], color="black", lw=3)
        ax.text(-50, -174, "50 km", ha="center", fontsize=9)
        fig.colorbar(im, ax=ax, fraction=.035, pad=.02, label="elevation (m)")
    fig.suptitle("H7 diagnostic: which operation first encloses the R low?\n"
                 "R full-window depth: 0 m after sediment → 104.8 m after diffusion", fontsize=14)
    fig.text(.5, .045, f"LP y{Y0}–{Y0+N-1} x{X0}–{X0+N-1}; lone summit {lat0:.2f}°N {lon0:.2f}°E; "
             "5058/5058 class-5 lone cells shown in each LP panel", ha="center", fontsize=9)
    fig.text(.5, .027, "Red line: complete lone; S summit, F footprint, R ring. 500 m contours; "
             "Earth sampled at matching physical spacing. Diagnostic only.", ha="center", fontsize=9)
    fig.subplots_adjust(left=.08, right=.94, bottom=.09, top=.91, hspace=.2, wspace=.28)
    fig.savefig(OUT, dpi=160, facecolor="white")
    with OUT.open("rb") as stream:
        print(OUT, hashlib.file_digest(stream, "sha256").hexdigest())

if __name__ == "__main__":
    main()
