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

DEGPX = 0.0685486
LON0, X0 = 248.9, 1411.0
LAT0, Y0 = 34.6, 249.0
def lon(x): return (LON0 + (x-X0)*DEGPX) % 360
def lat(y): return LAT0 - (y-Y0)*DEGPX

targets = {
 'blob205':(172.2,178.3,10.5,19.4),
 'blob150':(177.2,183.9,21.1,31.4),
 'blob277':(192.7,199.2,-9.4,-1.6),
 'blob151':(301.8,308.1,25.4,31.1),
 'blob415':(216.1,223.1,-30.9,-24.9),
 'blob419':(232.4,237.6,-33.3,-27.5),
 'blob219':(245.3,249.4,4.9,12.8),
}

print("Islands (excluding 3 mainlands) size>150px, with lon/lat bbox:")
main = {21,45,67}
rows=[]
for i in range(1,n+1):
    if i in main: continue
    if sizes[i-1] < 150: continue
    ys,xs = np.where(lbl==i)
    lon0,lon1 = lon(xs.min()), lon(xs.max())
    lat0,lat1 = lat(ys.max()), lat(ys.min())
    rows.append((sizes[i-1], lon0,lon1,lat0,lat1, xs.min(),xs.max(),ys.min(),ys.max()))
rows.sort(key=lambda r:-r[0])
for r in rows:
    print(f"  size={r[0]:.0f} lon[{r[1]:.1f},{r[2]:.1f}] lat[{r[3]:.1f},{r[4]:.1f}]  px x[{r[5]},{r[6]}] y[{r[7]},{r[8]}]")

print()
print("Matching to target blobs (checking overlap):")
for name,(lo0,lo1,la0,la1) in targets.items():
    hits=[]
    for r in rows:
        s,lon0,lon1,lat0,lat1 = r[:5]
        if lon1>=lo0-3 and lon0<=lo1+3 and lat1>=la0-3 and lat0<=la1+3:
            hits.append((s,lon0,lon1,lat0,lat1))
    print(f" {name} target lon[{lo0},{lo1}] lat[{la0},{la1}]: {len(hits)} candidate overlaps")
    for h in hits[:5]:
        print("    ", h)
