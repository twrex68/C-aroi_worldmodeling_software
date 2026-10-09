import numpy as np
from PIL import Image
from scipy import ndimage

nogrid = np.array(Image.open("/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/Cëaroi back side texture and passes no grid.jpg").convert("RGB")).astype(int)
H,W,_ = nogrid.shape
ref = nogrid[5,5].astype(float)
dist = np.sqrt(((nogrid.astype(float)-ref)**2).sum(2))
land = dist > 20
land = ndimage.binary_opening(land, structure=np.ones((3,3)))
lbl, n = ndimage.label(land, structure=np.ones((3,3)))
sizes = ndimage.sum(np.ones_like(lbl), lbl, index=range(1,n+1))

def px2sq(x,y):
    return (x-25)/25.60169, (y-25)/25.603448  # (col, row) fractional square index, 0-based at first gridline

# main landmasses
for comp,label in [(21,'LEFT (Kethara+KalTorith?)'), (45,'MID (Karas Guran?)'), (67,'RIGHT partial (Ela Tarem?)')]:
    mask = lbl==comp
    ys,xs = np.where(mask)
    print(label, "px bbox x", xs.min(), xs.max(), "y", ys.min(), ys.max())
    # holes = lakes
    filled = ndimage.binary_fill_holes(mask)
    holes = filled & ~mask
    hl, hn = ndimage.label(holes, structure=np.ones((3,3)))
    hsizes = ndimage.sum(np.ones_like(hl), hl, index=range(1,hn+1))
    for i in range(hn):
        if hsizes[i] > 50:
            hys,hxs = np.where(hl==i+1)
            cx,cy = hxs.mean(), hys.mean()
            print("  lake comp", i+1, "size", hsizes[i], "center px", cx, cy, "bbox x",hxs.min(),hxs.max(),"y",hys.min(),hys.max())
