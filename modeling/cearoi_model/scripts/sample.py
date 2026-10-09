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

DEGPX = 0.0685486  # deg per pixel both axes (1.755/25.60169 avg)
LON0, X0 = 248.9, 1411.0
LAT0, Y0 = 34.6, 249.0
def lon(x): return (LON0 + (x-X0)*DEGPX) % 360
def lat(y): return LAT0 - (y-Y0)*DEGPX

def sample_coast(comp, name, latstep=5, lonstep=5):
    mask = lbl==comp
    ys,xs = np.where(mask)
    y0,y1 = ys.min(), ys.max()
    x0,x1 = xs.min(), xs.max()
    print(f"--- {name} bbox px x[{x0},{x1}] y[{y0},{y1}]  lon[{lon(x0):.2f},{lon(x1):.2f}] lat[{lat(y1):.2f},{lat(y0):.2f}]")
    # west/east coast per lat band
    print("  West/East coast by latitude (every ~5 deg):")
    ypx_step = latstep/DEGPX
    yb = y0
    while yb < y1:
        yb2 = min(yb+ypx_step, y1)
        band = mask[int(yb):int(yb2)+1, :]
        cols = np.where(band.any(axis=0))[0]
        if len(cols):
            w,e = cols.min(), cols.max()
            midlat = lat((yb+yb2)/2)
            print(f"    lat {midlat:6.1f}N: west lon {lon(w):7.2f}  east lon {lon(e):7.2f}   (px w={w} e={e})")
        yb = yb2
    print("  North/South coast by longitude (every ~5 deg):")
    xpx_step = lonstep/DEGPX
    xb = x0
    while xb < x1:
        xb2 = min(xb+xpx_step, x1)
        band = mask[:, int(xb):int(xb2)+1]
        rows = np.where(band.any(axis=1))[0]
        if len(rows):
            n_,s_ = rows.min(), rows.max()
            midlon = lon((xb+xb2)/2)
            print(f"    lon {midlon:7.2f}E: north lat {lat(n_):6.2f}  south lat {lat(s_):6.2f}   (px n={n_} s={s_})")
        xb = xb2

sample_coast(45, "Karas Guran (mid landmass)")
print()
sample_coast(21, "Kethara+north peninsula (left landmass)")
