import numpy as np
from PIL import Image

nogrid = np.array(Image.open("/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/Cëaroi back side texture and passes no grid.jpg").convert("RGB")).astype(int)
grid = np.array(Image.open("/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/Cëaroi back side- texture and passes grid.jpg").convert("RGB")).astype(int)

H,W,_ = nogrid.shape
# sample corner pixel (should be ocean)
print("corner color", nogrid[5,5], nogrid[5,W-5], nogrid[H-5,5], nogrid[H-5,W-5])

# ocean mask: close to corner color
ref = nogrid[5,5].astype(float)
dist = np.sqrt(((nogrid.astype(float)-ref)**2).sum(2))
ocean = dist < 15
print("ocean fraction", ocean.mean())

# find a horizontal strip fully ocean across a wide x range
row_ocean_frac = ocean.mean(axis=1)
# print rows with high ocean fraction
top_rows = np.argsort(-row_ocean_frac)[:20]
print("rows w high ocean frac", sorted(top_rows.tolist()))
print(row_ocean_frac[::100])
