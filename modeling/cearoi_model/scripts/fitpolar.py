import numpy as np
from scipy import ndimage
from PIL import Image
Image.MAX_IMAGE_PIXELS=None

# --- art: north polar sheet land mask
p='/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/Cëaroi north pole geo No Grid.jpg'
a=np.array(Image.open(p).convert('RGB')).astype(int)
art=(a[:,:,1]-a[:,:,2])>10
art=ndimage.binary_opening(art,np.ones((3,3)))
ys,xs=np.where(art)

# --- anchor: koppen land, restricted to northern polar belt
K=np.load('/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/koppen_land.npy')
K=ndimage.binary_opening(K,np.ones((3,3)))
hK,wK=K.shape
def k_rc(la,lo):
    r=((90.0-la)*hK/180.0).astype(int); c=((lo%360.0)*wK/360.0).astype(int)
    return np.clip(r,0,hK-1),np.clip(c,0,wK-1)
# only score against the polar landmasses (lat>45N)
belt=np.zeros_like(K); belt[:int((90-45)*hK/180.0),:]=True
Kp=K&belt
print("anchor polar land px:",Kp.sum())

best=None
for cx in np.arange(1400,1680,20.0):
  for cy in np.arange(1400,1680,20.0):
    dy=cy-ys; dx=xs-cx
    r=np.hypot(dx,dy); az=np.degrees(np.arctan2(dx,dy))%360.0
    for k in np.arange(0.0195,0.0250,0.0005):
      lat=90.0-k*r
      m=lat>44.0
      if m.sum()<1000: continue
      for A in np.arange(340.0,351.0,1.0):
        lon=(A-az[m])%360.0
        rr,cc=k_rc(lat[m],lon)
        hit=Kp[rr,cc].mean()
        if best is None or hit>best[0]:
            best=(hit,cx,cy,k,A,int(m.sum()))
print("coarse best: hit=%.4f cx=%.0f cy=%.0f k=%.4f A=%.1f n=%d"%best)
np.save('art_mask.npy',art)
