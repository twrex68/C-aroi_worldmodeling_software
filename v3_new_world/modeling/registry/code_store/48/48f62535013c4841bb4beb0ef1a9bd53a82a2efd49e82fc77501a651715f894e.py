import numpy as np
from scipy import ndimage
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
CX=CY=1535.5; K=38.57/1536.0; A=316.0
p='/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/Cëaroi South Pole - Polnaria no grid.jpg'
a=np.array(Image.open(p).convert('RGB')).astype(int)
art=ndimage.binary_opening((a[:,:,1]-a[:,:,2])>10,np.ones((3,3)))
lab,n=ndimage.label(art,np.ones((3,3)))
sz=ndimage.sum(art,lab,range(1,n+1)); main=int(np.argmax(sz))+1
MI_PER_DEG=41030.0/360.0
def latlon(ys,xs):
    dy=CY-ys; dx=xs-CX
    r=np.hypot(dx,dy); az=np.degrees(np.arctan2(dx,dy))%360.0
    return -90.0+K*r,(A+az)%360.0
print("=== Polnaria northern coastline, every 15 deg lon ===")
ys,xs=np.where(lab==main); lat,lon=latlon(ys.astype(float),xs.astype(float))
rows=[]
for d in range(0,360,15):
    m=(np.abs(((lon-d+180)%360)-180)<1.0)
    if m.sum(): rows.append((d,lat[m].max()))
for d,l in rows: print(f"  lon {d:>3}E : {l:>7.1f}N")
print("  max north %.1f  min north %.1f  swing %.1f deg"%(max(r[1] for r in rows),min(r[1] for r in rows),max(r[1] for r in rows)-min(r[1] for r in rows)))
# pinch at 38.5E
m=(np.abs(((lon-38.5+180)%360)-180)<0.75)
pol_n=lat[m].max()
print("\n=== Austral pinch at lon 38.5E ===")
print("  Polnaria north coast: %.2f N"%pol_n)
# island chain from koppen anchor (comp 261) and from v10
Kp=ndimage.binary_opening(np.load('/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/koppen_land.npy'),np.ones((3,3)))
hK,wK=Kp.shape
c=int(38.5*wK/360.0); col=np.where(Kp[:,c])[0]
lats=90.0-(col+0.5)*180.0/hK
south=lats[lats<-40]
if len(south): print("  anchor land at 38.5E below -40N: %.2f to %.2f"%(south.max(),south.min()))
chain_s=south[south>pol_n].min() if len(south[south>pol_n]) else None
if chain_s is not None:
    gap=chain_s-pol_n
    print("  chain southern edge: %.2f N"%chain_s)
    print("  GAP = %.2f deg = %.0f miles"%(gap,gap*MI_PER_DEG))
print("\n  canon figure: 939 miles")
