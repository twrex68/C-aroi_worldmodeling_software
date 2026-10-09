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

R,G,B = nogrid[:,:,0], nogrid[:,:,1], nogrid[:,:,2]
maxc = np.maximum(np.maximum(R,G),B).astype(float)
minc = np.minimum(np.minimum(R,G),B).astype(float)
sat = (maxc-minc)/(maxc+1e-6)
grey = (sat < 0.18) & (maxc>80) & (maxc<230)  # mountain glyph greys
grey_land = grey & land

# density via box filter then close at glyph scale
from scipy.ndimage import uniform_filter, binary_closing, binary_dilation
dens = uniform_filter(grey_land.astype(float), size=15)
mtn_mask = dens > 0.12

DEGPX = 0.0685486
LON0, X0 = 248.9, 1411.0
LAT0, Y0 = 34.6, 249.0
def lon(x): return (LON0 + (x-X0)*DEGPX) % 360
def lat(y): return LAT0 - (y-Y0)*DEGPX

for comp,name in [(45,'Karas Guran'), (21,'Kethara/left'), (67,'Ela Tarem partial')]:
    landmask = lbl==comp
    m = mtn_mask & landmask
    mlbl, mn = ndimage.label(m, structure=np.ones((3,3)))
    sizes = ndimage.sum(np.ones_like(mlbl), mlbl, index=range(1,mn+1))
    print(f"=== {name}: {mn} mountain clusters ===")
    order = np.argsort(-sizes)
    for idx in order[:8]:
        if sizes[idx] < 200: continue
        comp2 = idx+1
        ys,xs = np.where(mlbl==comp2)
        print(f"  cluster size={sizes[idx]:.0f} px-bbox x[{xs.min()},{xs.max()}] y[{ys.min()},{ys.max()}]  lon[{lon(xs.min()):.1f},{lon(xs.max()):.1f}] lat[{lat(ys.max()):.1f},{lat(ys.min()):.1f}]")
