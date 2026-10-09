import numpy as np
from PIL import Image
from scipy.signal import find_peaks

nogrid = np.array(Image.open("/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/Cëaroi back side texture and passes no grid.jpg").convert("RGB")).astype(int)
grid = np.array(Image.open("/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/Cëaroi back side- texture and passes grid.jpg").convert("RGB")).astype(int)
H,W,_ = nogrid.shape
ref = nogrid[5,5].astype(float)
dist = np.sqrt(((nogrid.astype(float)-ref)**2).sum(2))
ocean = dist < 15
col_ocean_frac = ocean.mean(axis=0)
best_cols = np.argsort(-col_ocean_frac)
print("best all-ocean columns (top20):", sorted(best_cols[:20].tolist()))
print(col_ocean_frac[best_cols[:5]])

# use a strip of columns around the best one width 20
c = best_cols[0]
print("chosen col", c, "frac", col_ocean_frac[c])
strip = grid[:, c-10:c+10, :].mean(axis=2).mean(axis=1)
inv = strip.max()-strip
peaks,_ = find_peaks(inv, distance=20, prominence=3)
print("num horiz peaks", len(peaks))
print(peaks[:40])
d = np.diff(peaks)
print(d)
print("median", np.median(d))
