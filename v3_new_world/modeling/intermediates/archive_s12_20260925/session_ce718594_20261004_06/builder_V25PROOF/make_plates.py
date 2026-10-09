"""[builder_V25PROOF] Render one proof plate per window: baseline (flag off) carved hillshade, fix (flag on) carved
hillshade, the elevation-vs-distance transect (off vs on vs the pre-carve start, for context) per site, and the
moat metric table (ring_min, depth_below_upland, any_octant_true_moat) before/after, for the author's/integrator's
check. Muted palette; locator box (window bounds in sheet px + lat/lon via cearoi_sheet_geom_v2), scale bar.
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.gridspec import GridSpec

HERE = Path(__file__).resolve().parent
SCRIPTS = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts"
sys.path.insert(0, SCRIPTS)
import cearoi_sheet_geom_v2 as SG  # noqa: E402

SLUG = "alturasia"


def hillshade(z, dy, dx, az=315.0, alt=45.0):
    gy, gx = np.gradient(z.astype(np.float64), dy * 1000.0, dx * 1000.0)
    slope = np.pi / 2.0 - np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    azr, altr = np.radians(az), np.radians(alt)
    hs = np.sin(altr) * np.sin(slope) + np.cos(altr) * np.cos(slope) * np.cos(azr - aspect)
    return np.clip(hs, 0, 1)


def main():
    wname, rows_csv = sys.argv[1], sys.argv[2]
    rows = [int(r) for r in rows_csv.split(",")]
    d = json.loads((HERE / f"{wname}_analysis.json").read_text(encoding="utf-8"))
    y0, x0, h, w = d["bounds_y0_x0_h_w"]
    dy, dx = d["dy_km"], d["dx_km"]
    z_off = np.load(HERE / f"outD_{wname}_off" / f"{SLUG}_lem.npy")
    z_on = np.load(HERE / f"outD_{wname}_on" / f"{SLUG}_lem.npy")

    g = SG.sheet_geom(SLUG)
    try:
        lat0, lon0 = g.latlon(y0, x0)
        lat1, lon1 = g.latlon(y0 + h, x0 + w)
        locator = f"alturasia px y[{y0}:{y0+h}] x[{x0}:{x0+w}]  lat {lat0:.2f}..{lat1:.2f}  lon {lon0:.2f}..{lon1:.2f}"
    except Exception as e:
        locator = f"alturasia px y[{y0}:{y0+h}] x[{x0}:{x0+w}] (latlon unavailable: {e})"

    n_rows = len(rows)
    fig = plt.figure(figsize=(14, 4.0 * n_rows + 0.9), facecolor="#f4f1ea")
    gs = GridSpec(n_rows + 1, 4, figure=fig, height_ratios=[0.22] + [1.0] * n_rows, hspace=0.4, wspace=0.35,
                  top=0.94, bottom=0.05, left=0.03, right=0.98)

    ax_title = fig.add_subplot(gs[0, :])
    ax_title.axis("off")
    vmin, vmax = min(z_off.min(), z_on.min()), max(z_off.max(), z_on.max())
    ax_title.text(0.0, 0.85, f"D47/R135 window proof -- driver l3_mountain_lem_v41.py -- window {wname}", fontsize=13, weight="bold", va="top")
    ax_title.text(0.0, 0.25, locator + f"   |  scale bar 20 km  |  elevation range shown {vmin:.0f}..{vmax:.0f} m", fontsize=9, color="#333", va="top")

    hs_off = hillshade(z_off, dy, dx)
    hs_on = hillshade(z_on, dy, dx)

    for r_i, row in enumerate(rows):
        s = d["sites"][str(row)]
        ly, lx = s["local_yx"]
        ro, rn = s.get("ring_off", {}), s.get("ring_on", {})

        axb = fig.add_subplot(gs[r_i + 1, 0])
        axb.imshow(hs_off, cmap="gray", vmin=0, vmax=1)
        im = axb.imshow(z_off, cmap="terrain", alpha=0.55, vmin=vmin, vmax=vmax)
        axb.plot(lx, ly, "r+", ms=14, mew=2)
        axb.set_title(f"row{row} baseline (flag OFF)\n{s['name'][:34]}", fontsize=8.5)
        axb.set_xticks([]); axb.set_yticks([])
        sb_len_px = 20.0 / dx
        axb.plot([8, 8 + sb_len_px], [h - 12, h - 12], color="k", lw=2)
        axb.text(8, h - 18, "20 km", fontsize=7)

        axf = fig.add_subplot(gs[r_i + 1, 1])
        axf.imshow(hs_on, cmap="gray", vmin=0, vmax=1)
        axf.imshow(z_on, cmap="terrain", alpha=0.55, vmin=vmin, vmax=vmax)
        axf.plot(lx, ly, "r+", ms=14, mew=2)
        axf.set_title(f"row{row} fix (flag ON)\n{s['name'][:34]}", fontsize=8.5)
        axf.set_xticks([]); axf.set_yticks([])

        axt = fig.add_subplot(gs[r_i + 1, 2])
        samp = s["transect"]["samples"]
        dist = [p["dist_km"] for p in samp]
        axt.plot(dist, [p["z_off"] for p in samp], color="#8a6d3b", lw=1.6, label="carved OFF (baseline)")
        axt.plot(dist, [p["z_on"] for p in samp], color="#1f6f54", lw=1.6, label="carved ON (fix)")
        axt.plot(dist, [p["z_start_off"] for p in samp], color="#8a6d3b", lw=1.0, ls=":", alpha=0.6, label="pre-carve start OFF")
        axt.plot(dist, [p["z_start_on"] for p in samp], color="#1f6f54", lw=1.0, ls=":", alpha=0.6, label="pre-carve start ON")
        axt.axvline(s["transect"]["to_original_ring_min_km"], color="#b33", lw=0.8, ls="--")
        axt.set_xlabel("distance from site (km)", fontsize=8)
        axt.set_ylabel("elevation (m)", fontsize=8)
        axt.set_title("transect: site -> original ring minimum", fontsize=8.5)
        axt.tick_params(labelsize=7)
        axt.legend(fontsize=6, loc="best")
        axt.grid(alpha=0.25)

        axm = fig.add_subplot(gs[r_i + 1, 3])
        axm.axis("off")
        def fmt_ring(rg):
            if not rg.get("ok", False):
                return "ring: n/a (site not a labelled stamp cell in this crop)"
            return (f"ring_min_m {rg['ring_min_m']:.0f}\n"
                    f"depth_below_upland_m {rg['depth_below_upland_m']:.0f}\n"
                    f"azimuthal moat: {rg['moat_azimuthal_mean']['is_moat']}\n"
                    f"any_octant_true_moat: {rg['any_octant_true_moat']}")
        txt = (f"summit OFF {s.get('summit_m_off', float('nan')):.1f} m\n"
               f"summit ON  {s.get('summit_m_on', float('nan')):.1f} m\n\n"
               f"-- OFF (baseline) --\n{fmt_ring(ro)}\n\n"
               f"-- ON (fix) --\n{fmt_ring(rn)}")
        axm.text(0.0, 1.0, txt, fontsize=8, va="top", family="monospace")

    out_path = HERE / f"plate_{wname}.png"
    fig.savefig(out_path, dpi=130, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("wrote", out_path)


if __name__ == "__main__":
    main()
