import numpy as np
from PIL import Image
from scipy import ndimage

nogrid = np.array(Image.open("/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/Cëaroi back side texture and passes no grid.jpg").convert("RGB")).astype(int)
H,W,_ = nogrid.shape
ref = nogrid[5,5].astype(float)
dist = np.sqrt(((nogrid.astype(float)-ref)**2).sum(2))
land = dist > 20  # not ocean-colored

# clean small noise
land = ndimage.binary_opening(land, structure=np.ones((3,3)))
lbl, n = ndimage.label(land, structure=np.ones((3,3)))
print("num components", n)
sizes = ndimage.sum(np.ones_like(lbl), lbl, index=range(1,n+1))
order = np.argsort(-sizes)
for idx in order[:20]:
    comp = idx+1
    size = sizes[idx]
    ys, xs = np.where(lbl==comp)
    print(f"comp {comp}: size={size:.0f} xrange=({xs.min()},{xs.max()}) yrange=({ys.min()},{ys.max()})")
