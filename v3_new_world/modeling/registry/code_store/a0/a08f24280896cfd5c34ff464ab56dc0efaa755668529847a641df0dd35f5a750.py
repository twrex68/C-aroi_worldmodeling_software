import numpy as np
from PIL import Image
from scipy.signal import find_peaks

nogrid = np.array(Image.open("/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/Cëaroi back side texture and passes no grid.jpg").convert("RGB")).astype(int)
grid = np.array(Image.open("/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/Cëaroi back side- texture and passes grid.jpg").convert("RGB")).astype(int)
H,W,_ = nogrid.shape

strip = grid[20:42,:,:].mean(axis=2)
colprof = strip.mean(axis=0)
inv = colprof.max() - colprof
peaks,_ = find_peaks(inv, distance=20, prominence=3)
print("V: first", peaks[0], "last", peaks[-1], "count", len(peaks), "span", peaks[-1]-peaks[0], "pitch", (peaks[-1]-peaks[0])/(len(peaks)-1))

c = 62
stripH = grid[:, c-10:c+10, :].mean(axis=2).mean(axis=1)
inv2 = stripH.max()-stripH
peaksH,_ = find_peaks(inv2, distance=20, prominence=3)
print("H: first", peaksH[0], "last", peaksH[-1], "count", len(peaksH), "span", peaksH[-1]-peaksH[0], "pitch", (peaksH[-1]-peaksH[0])/(len(peaksH)-1))

print("W,H", W, H)
print("implied full-width squares", W/((peaks[-1]-peaks[0])/(len(peaks)-1)))
print("implied full-height squares", H/((peaksH[-1]-peaksH[0])/(len(peaksH)-1)))
