import numpy as np
from pathlib import Path

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")

y0c, x0c, hc, wc = 7186, 3691, 400, 400

lem = np.load(RF / "mountain_lem_20261003_m1_ela_tarem" / "ela_tarem_lem.npy", mmap_mode="r")
raw = np.load(RF / "mountain_lem_20261003_m1_ela_tarem" / "ela_tarem_lem_raw.npy", mmap_mode="r")
start = np.load(RF / "mountain_lem_20261003_m1_ela_tarem" / "ela_tarem_lem_start.npy", mmap_mode="r")

core_lem = np.array(lem[y0c:y0c+hc, x0c:x0c+wc])
core_raw = np.array(raw[y0c:y0c+hc, x0c:x0c+wc])
core_start = np.array(start[y0c:y0c+hc, x0c:x0c+wc])

np.save(Path(__file__).parent / "m1_core_lem.npy", core_lem)
np.save(Path(__file__).parent / "m1_core_raw.npy", core_raw)
np.save(Path(__file__).parent / "m1_core_start.npy", core_start)

print("lem range", core_lem.min(), core_lem.max())
print("raw range", core_raw.min(), core_raw.max())
print("start range", core_start.min(), core_start.max())

# simple hillshade
def hillshade(z, cellsize_km=1.17, az=315.0, alt=45.0, vexag=1.0):
    gy, gx = np.gradient(z.astype(np.float64) * vexag, cellsize_km * 1000.0)
    slope = np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    az_r = np.deg2rad(az); alt_r = np.deg2rad(alt)
    hs = (np.sin(alt_r) * np.cos(slope) + np.cos(alt_r) * np.sin(slope) * np.cos(az_r - aspect))
    return np.clip(hs, 0, 1)

from PIL import Image
for name, arr in (("lem", core_lem), ("raw", core_raw), ("start", core_start)):
    hs = hillshade(arr)
    img = (hs * 255).astype(np.uint8)
    Image.fromarray(img, mode="L").save(Path(__file__).parent / f"m1_core_{name}_hillshade.png")

print("done")
