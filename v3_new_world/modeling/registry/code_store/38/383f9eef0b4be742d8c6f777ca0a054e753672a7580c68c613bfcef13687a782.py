import numpy as np
from scipy import ndimage
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
# anchor: Polnaria northern coastline as f(lon)
K=ndimage.binary_opening(np.load('/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/koppen_land.npy'),np.ones((3,3)))
hK,wK=K.shape
lab,n=ndimage.label(K,np.ones((3,3)))
sz=ndimage.sum(K,lab,range(1,n+1)); pol=int(np.argmax(sz))+1
P=(lab==pol)
anch=np.full(360,np.nan)
for d in range(360):
    c=int((d+0.5)*wK/360.0); col=np.where(P[:,c])[0]
    if len(col): anch[d]=90.0-(col.min()+0.5)*180.0/hK   # northernmost
print("anchor coastline: min %.1f max %.1f"%(np.nanmin(anch),np.nanmax(anch)))
# art: outer boundary radius as f(azimuth)
p='/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/Cëaroi South Pole - Polnaria no grid.jpg'
a=np.array(Image.open(p).convert('RGB')).astype(int)
art=ndimage.binary_opening((a[:,:,1]-a[:,:,2])>10,np.ones((3,3)))
la,na=ndimage.label(art,np.ones((3,3)))
sa=ndimage.sum(art,la,range(1,na+1)); main=int(np.argmax(sa))+1
M=(la==main); ys,xs=np.where(M); ys=ys.astype(float); xs=xs.astype(float)
def rmax_by_az(cx,cy):
    dy=cy-ys; dx=xs-cx
    r=np.hypot(dx,dy); az=np.degrees(np.arctan2(dx,dy))%360.0
    out=np.full(360,np.nan); idx=az.astype(int)
    np.maximum.at(out:=np.full(360,-1.0),idx,r)
    out[out<0]=np.nan
    return out
best=None
for cx in np.arange(1480,1601,8.):
  for cy in np.arange(1480,1601,8.):
    rm=rmax_by_az(cx,cy)
    for k in np.arange(0.0200,0.0281,0.0005):
      lat_art=-90.0+k*rm
      for A in np.arange(0.,360.,2.):
        for sgn in (+1,-1):
          lonb=((A+sgn*np.arange(360))%360).astype(int)
          d=lat_art-anch[lonb]
          m=np.isfinite(d)
          if m.sum()<300: continue
          rms=np.sqrt(np.mean(d[m]**2))
          if best is None or rms<best[0]: best=(rms,cx,cy,k,A,sgn)
print("best coastline RMS=%.2f deg  cx=%.0f cy=%.0f k=%.5f A=%.0f sgn=%+d"%best)
rms,cx,cy,k,A,sgn=best
# canon-k comparison
rm=rmax_by_az(cx,cy)
for ktest,lbl in [(k,"fitted"),(38.57/1536.0,"canon edge=-51.43")]:
    lat_art=-90.0+ktest*rm
    lonb=((A+sgn*np.arange(360))%360).astype(int)
    d=lat_art-anch[lonb]; m=np.isfinite(d)
    print("  k=%.5f (%s): RMS %.2f deg, edge lat at r=1536: %.2f"%(ktest,lbl,np.sqrt(np.mean(d[m]**2)),-90+ktest*1536))
