"""make_figures_l6.py -- audit renders for L6. Look for banding, blocks, coastline steps."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
S = 5; NROW, NCOL = 2625, 5250
land = np.load("g9_land_v11b.npy")[::S, ::S]
Z = np.load("l6_precip_v26.npz")
P = Z["P_cearoi_year"].astype(np.float64)[::S, ::S]
M = Z["moisture"].astype(np.float64)
Pm = Z["P_month"].astype(np.float64)
LAT = np.linspace(90, -90, NROW)[::S]
ext = [0, 360, -90, 90]
fig, ax = plt.subplots(2, 2, figsize=(15, 8))
im = ax[0, 0].imshow(np.where(land, P, np.nan), extent=ext, cmap="YlGnBu",
                     norm=LogNorm(vmin=50, vmax=4000), interpolation="nearest", aspect="auto")
ax[0, 0].set_title("L6 annual precipitation, land (mm per Cearoi year, log)", fontsize=9)
plt.colorbar(im, ax=ax[0, 0], shrink=0.85)
im = ax[0, 1].imshow(P, extent=ext, cmap="YlGnBu", norm=LogNorm(vmin=50, vmax=4000),
                     interpolation="nearest", aspect="auto")
ax[0, 1].set_title("same, including ocean (checks for coastline steps)", fontsize=9)
plt.colorbar(im, ax=ax[0, 1], shrink=0.85)
im = ax[1, 0].imshow(M, extent=ext, cmap="magma", interpolation="nearest", aspect="auto")
ax[1, 0].set_title("solved moisture field M (annual mean) -- the directional term", fontsize=9)
plt.colorbar(im, ax=ax[1, 0], shrink=0.85)
MON = Z["monsoon_index"].astype(np.float64)
im = ax[1, 1].imshow(MON.max(0) - MON.min(0), extent=ext, cmap="BrBG",
                     vmin=0, vmax=2, interpolation="nearest", aspect="auto")
ax[1, 1].set_title("monsoon index range (wettest minus driest phase)", fontsize=9)
plt.colorbar(im, ax=ax[1, 1], shrink=0.85)
for a in ax.ravel():
    a.set_xticks([0, 90, 180, 270, 360]); a.set_yticks([-60, -30, 0, 30, 60]); a.tick_params(labelsize=7)
fig.suptitle("Cearoi L6 v23 -- precipitation, moisture and seasonality", fontsize=10)
fig.tight_layout(rect=[0, 0, 1, 0.95]); fig.savefig("fig_l6_v26.png", dpi=110)
print("wrote fig_l6_v26.png")
