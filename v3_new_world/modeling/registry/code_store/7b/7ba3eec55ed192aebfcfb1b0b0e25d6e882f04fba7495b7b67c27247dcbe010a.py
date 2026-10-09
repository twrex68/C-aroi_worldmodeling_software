"""make_figures_l7.py -- the Koppen map, plus the fields that decide it."""
import json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
import matplotlib.patches as mpatches
S = 5; NROW, NCOL = 2625, 5250
TAG = "v26"
land = np.load("g9_land_v11b.npy")[::S, ::S]
Z = np.load("l7_koppen_%s.npz" % TAG)
code = Z["code"].astype(int)[::S, ::S]
LEG = json.loads(str(Z["legend"]))
Tc, Tw = Z["T_cold"], Z["T_warm"]
COL = {"Af": "#0b6623", "Am": "#3aa14a", "Aw": "#8fce6b", "BWh": "#d64b2a", "BWk": "#e89b7a",
       "BSh": "#e3a43b", "BSk": "#efd08a", "Csa": "#f2e33a", "Csb": "#d7d43f", "Cfa": "#4fb36b",
       "Cfb": "#6fd39a", "Cfc": "#a7e6c4", "Cwa": "#66c2a5", "Cwb": "#99d8c9",
       "Dfa": "#4a7fb5", "Dfb": "#6fa8dc", "Dfc": "#a4c2e8", "Dfd": "#2b4a75",
       "Dsa": "#9b7fc4", "Dsb": "#bda6dc", "Dsc": "#d6c7ea", "ET": "#bdbdbd", "EF": "#f0f0f0"}
names = [k for k, v in sorted(LEG.items(), key=lambda kv: kv[1])]
cmap = ListedColormap(["#ffffff"] + [COL.get(n, "#888888") for n in names])
norm = BoundaryNorm(np.arange(-0.5, len(names) + 1), cmap.N)
fig = plt.figure(figsize=(16, 9))
ax = fig.add_axes([0.03, 0.30, 0.78, 0.64])
ax.imshow(np.where(land, code, 0), extent=[0, 360, -90, 90], cmap=cmap, norm=norm,
          interpolation="nearest", aspect="auto")
ax.set_title("Cëaroi L7 %s — Köppen (Earth thresholds; 30-Earth-day months; PET on the Earth-year basis)" % TAG,
             fontsize=11)
ax.set_xticks([0, 60, 120, 180, 240, 300, 360]); ax.set_yticks([-60, -30, 0, 30, 60])
rep = json.load(open("l7_koppen_%s_report.json" % TAG))
present = [(k, rep["classes"][k]) for k in names if rep["classes"].get(k, 0) >= 0.05]
present.sort(key=lambda kv: -kv[1])
ax.legend(handles=[mpatches.Patch(color=COL.get(k, "#888888"), label="%s  %.1f%%" % (k, f))
                   for k, f in present],
          loc="center left", bbox_to_anchor=(1.01, 0.5), fontsize=8, frameon=False, ncol=1)
a2 = fig.add_axes([0.05, 0.05, 0.40, 0.20]); a3 = fig.add_axes([0.52, 0.05, 0.40, 0.20])
for a, F, t, cm in ((a2, Tc, "coldest 30-day month (°C)", "coolwarm"),
                    (a3, Tw, "warmest 30-day month (°C)", "coolwarm")):
    im = a.imshow(F, extent=[0, 360, -90, 90], cmap=cm, interpolation="nearest", aspect="auto")
    a.set_title(t, fontsize=9); a.tick_params(labelsize=7)
    plt.colorbar(im, ax=a, shrink=0.9)
fig.savefig("fig_l7_%s.png" % TAG, dpi=110, bbox_inches="tight")
print("wrote fig_l7_%s.png" % TAG)
