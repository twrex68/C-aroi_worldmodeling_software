"""
make_figures_v19.py -- audit renders for the v19 fields.

These exist to catch what a scalar test cannot: a rectangular artifact, a stripe along a
sector edge, a discontinuity at an outcrop line. The v14 bathymetry blocks were caught by eye
in exactly this way, and nothing since v16 has been rendered at all.

Every panel is drawn on the same equal-area-ish plate carree downsample (every 5th cell), with
land masked in grey so a coastal artifact cannot hide in the coastline.
"""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm

S = 5
NROW, NCOL = 2625, 5250
land = np.load("g9_land_v11b.npy")[::S, ::S]; ocean = ~land
LAT = np.linspace(90, -90, NROW)[::S]; LON = np.linspace(0, 360, NCOL, endpoint=False)[::S]
ext = [0, 360, LAT.min(), LAT.max()]

SST = np.load("sst_overturning_v19.npz")
E = np.load("ebm_v19.npz")
Q = np.load("q_ocean_v19.npz")
AD = np.load("l4_advect_relax_v19.npz")
TH = np.load("l4_thermocline_v19.npz")

def panel(ax, F, title, cmap="RdBu_r", center=True, vmin=None, vmax=None, mask=None, unit=""):
    G = np.array(F[::S, ::S], dtype=np.float64)
    if mask is not None:
        G = np.where(mask, G, np.nan)
    lo = np.nanpercentile(G, 1) if vmin is None else vmin
    hi = np.nanpercentile(G, 99) if vmax is None else vmax
    norm = TwoSlopeNorm(vmin=min(lo, -1e-6), vcenter=0, vmax=max(hi, 1e-6)) if center else None
    im = ax.imshow(G, extent=ext, cmap=cmap, norm=norm,
                   vmin=None if center else lo, vmax=None if center else hi,
                   interpolation="nearest", aspect="auto")
    ax.imshow(np.where(land, 0.55, np.nan), extent=ext, cmap="Greys", vmin=0, vmax=1,
              interpolation="nearest", aspect="auto")
    for y in (56, 75, -56):
        ax.axhline(y, color="k", lw=0.4, ls=":", alpha=0.5)
    for x in (30, 35, 115, 180, 250, 310):
        ax.axvline(x, color="k", lw=0.4, ls=":", alpha=0.35)
    ax.set_title(title, fontsize=9)
    ax.set_xticks([0, 90, 180, 270, 360]); ax.set_yticks([-60, -30, 0, 30, 60])
    ax.tick_params(labelsize=7)
    cb = plt.colorbar(im, ax=ax, shrink=0.8, pad=0.01); cb.ax.tick_params(labelsize=7)
    cb.set_label(unit, fontsize=7)

fig, axes = plt.subplots(3, 2, figsize=(15, 11))
panel(axes[0, 0], SST["sst"], "v19 SST (annual)", "RdYlBu_r", center=False, mask=ocean, unit="C")
panel(axes[0, 1], E["T_winter"], "v19 winter surface temperature", "RdYlBu_r", center=False, unit="C")
panel(axes[1, 0], Q["Q"], "Q_ocean: zero-sum heat convergence", mask=ocean, unit="W/m2")
panel(axes[1, 1], SST["dT_ocean_anom"], "overturning anomaly dT (zonal anomaly of Q)", mask=ocean, unit="C")
panel(axes[2, 0], AD["dT_advective"], "advective anomaly, solved", mask=ocean, unit="C")
panel(axes[2, 1], SST["dT_advective"], "advective anomaly AS APPLIED (zonal anomaly)", mask=ocean, unit="C")
fig.suptitle("Cearoi v19 -- ocean and surface temperature fields. Dotted lines: 56/75 N and the sector edges.\n"
             "Look for: stripes on the dotted lines, blocks, discontinuities at coasts.", fontsize=10)
fig.tight_layout(rect=[0, 0, 1, 0.95]); fig.savefig("fig_v19_fields.png", dpi=110)
print("wrote fig_v19_fields.png")

fig2, ax2 = plt.subplots(2, 2, figsize=(15, 7.5))
sp = np.hypot(TH["u_surf"], TH["v_surf"]) * 100
panel(ax2[0, 0], sp, "surface velocity magnitude", "viridis", center=False, mask=ocean, vmin=0, vmax=60, unit="cm/s")
panel(ax2[0, 1], TH["outcrop"].astype(float), "outcrop mask (1 = warm layer at the surface)", "coolwarm", center=False, mask=ocean, unit="")
panel(ax2[1, 0], TH["h"], "warm-layer thickness h", "magma", center=False, mask=ocean, unit="m")
rng = np.abs(E["T_summer"].astype(np.float64) - E["T_winter"].astype(np.float64))
panel(ax2[1, 1], rng, "annual temperature range (continentality)", "inferno", center=False, vmin=0, vmax=50, unit="C")
fig2.suptitle("Cearoi v19 -- ocean structure and continentality", fontsize=10)
fig2.tight_layout(rect=[0, 0, 1, 0.94]); fig2.savefig("fig_v19_structure.png", dpi=110)
print("wrote fig_v19_structure.png")

# northern close-up, where every argument in this chain has been about
fig3, ax3 = plt.subplots(1, 2, figsize=(15, 5))
r = LAT >= 40
for ax, F, t, u in ((ax3[0], SST["sst"], "v19 SST, northern hemisphere", "C"),
                    (ax3[1], SST["dT_advective"] + SST["dT_ocean_anom"], "both ocean anomalies summed", "C")):
    G = np.where(ocean[r], np.array(F[::S, ::S], dtype=np.float64)[r], np.nan)
    im = ax.imshow(G, extent=[0, 360, 40, 90], cmap="RdYlBu_r", interpolation="nearest", aspect="auto")
    ax.imshow(np.where(land[r], 0.55, np.nan), extent=[0, 360, 40, 90], cmap="Greys", vmin=0, vmax=1,
              interpolation="nearest", aspect="auto")
    for x in (30, 35, 115, 180, 250, 310):
        ax.axvline(x, color="k", lw=0.5, ls=":", alpha=0.5)
    ax.axhline(56, color="k", lw=0.5, ls=":"); ax.axhline(75, color="k", lw=0.5, ls=":")
    ax.set_title(t, fontsize=9); ax.tick_params(labelsize=7)
    plt.colorbar(im, ax=ax, shrink=0.85, pad=0.01).set_label(u, fontsize=7)
fig3.tight_layout(); fig3.savefig("fig_v19_north.png", dpi=110)
print("wrote fig_v19_north.png")
