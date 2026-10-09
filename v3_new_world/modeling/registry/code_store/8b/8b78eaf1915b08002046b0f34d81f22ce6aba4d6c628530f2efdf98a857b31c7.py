"""Scratch (agent_I): profiles across Pantal's plateau edges, and the same statistic on ETOPO escarpments at wider scales."""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage
from PIL import Image

SCR = Path(__file__).resolve().parent
PROJ = Path(r"C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/v3_new_world/modeling")
sys.path.insert(0, str(PROJ / "scripts"))
RF = PROJ / "intermediates/rf1"
z = np.load(RF / "mountain_lem_20260927_v1_sironia/sironia_lem.npy", mmap_mode="r")
dy, dx = 0.5283, 0.5804
# vertical transects (N-S) across the north plateau's southern edge and horizontal across the SI-2a circle
for name, (y0, y1, x) in {"N plateau S edge x6900": (5900, 6500, 6900), "N plateau S edge x7050": (5900, 6500, 7050),
                          "S plateau E edge": None, }.items() if False else []:
    pass
tr = [("N-S x=6900", "v", 5800, 6600, 6900), ("N-S x=7050", "v", 5800, 6600, 7050), ("N-S x=6750", "v", 5800, 6600, 6750),
      ("E-W y=5550 (SI-2a circle)", "h", 7000, 7800, 5550), ("E-W y=7300 (S plateau E edge)", "h", 5400, 6600, 7300),
      ("E-W y=7000", "h", 5400, 6600, 7000)]
for nm, o, a0, a1, c in tr:
    if o == "v":
        p = np.asarray(z[a0:a1, c], np.float64); km = np.arange(p.size) * dy
    else:
        p = np.asarray(z[c, a0:a1], np.float64); km = np.arange(p.size) * dx
    # print every 2 km
    stepi = int(round(2.0 / (dy if o == "v" else dx)))
    print(nm, " ".join(f"{v:.0f}" for v in p[::stepi]))
    g = np.abs(np.diff(p)) / ((dy if o == "v" else dx) * 1000)
    print("   max grade over 1 cell %.3f; max drop over 2 km %.0f m; over 5 km %.0f; over 10 km %.0f" % (
        g.max(), max(abs(p[i + stepi] - p[i]) for i in range(p.size - stepi)),
        max(abs(p[i + int(2.5 * stepi)] - p[i]) for i in range(p.size - int(2.5 * stepi))),
        max(abs(p[i + 5 * stepi] - p[i]) for i in range(p.size - 5 * stepi))))
