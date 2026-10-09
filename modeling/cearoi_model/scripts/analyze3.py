import numpy as np
from PIL import Image
from scipy.signal import find_peaks

nogrid = np.array(Image.open("/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/Cëaroi back side texture and passes no grid.jpg").convert("RGB")).astype(int)
grid = np.array(Image.open("/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/Cëaroi back side- texture and passes grid.jpg").convert("RGB")).astype(int)

H,W,_ = nogrid.shape

# vertical grid lines: use ocean strip rows 20-42
strip = grid[20:42,:,:].mean(axis=2)  # grayscale
colprof = strip.mean(axis=0)
# gridlines are darker -> local minima
inv = colprof.max() - colprof
peaks,_ = find_peaks(inv, distance=20, prominence=3)
print("num vertical line peaks", len(peaks))
print(peaks[:40])
diffs = np.diff(peaks)
print("diffs", diffs)
print("median diff", np.median(diffs))

# find an ocean vertical strip for horizontal lines
col_ocean = (np.sqrt(((nogrid.astype(float)-nogrid[5,5].astype(float))**2).sum(2))<15).mean(axis=0)
print(col_ocean[::100])
