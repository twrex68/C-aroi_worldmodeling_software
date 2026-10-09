import numpy as np
from scipy import ndimage
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
p='/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/Cëaroi north pole geo No Grid.jpg'
a=np.array(Image.open(p).convert('RGB')).astype(int)
art=ndimage.binary_opening((a[:,:,1]-a[:,:,2])>10,np.ones((3,3)))
ys,xs=np.where(art)
sel=np.random.RandomState(0).choice(len(ys),30000,replace=False)
ys=ys[sel].astype(float); xs=xs[sel].astype(float)
K=ndimage.binary_opening(np.load('/mnt/user-data/uploads/Cëaroi/Claude output/_review_downsampled_3072/koppen_land.npy'),np.ones((3,3)))
hK,wK=K.shape
Kp=K.copy(); Kp[int((90-44)*hK/180.0):,:]=False
def score(cx,cy,k,A):
    dy=cy-ys; dx=xs-cx
    r=np.hypot(dx,dy); az=np.degrees(np.arctan2(dx,dy))%360.0
    lat=90.0-k*r; m=lat>44.5
    if m.sum()<2000: return 0.0,0
    lon=(A-az[m])%360.0
    rr=np.clip(((90.0-lat[m])*hK/180.0).astype(int),0,hK-1)
    cc=np.clip((lon*wK/360.0).astype(int),0,wK-1)
    return Kp[rr,cc].mean(), int(m.sum())
def search(cxr,cyr,kr,Ar):
    best=(0,)
    for cx in cxr:
        for cy in cyr:
            for k in kr:
                for A in Ar:
                    s,n=score(cx,cy,k,A)
                    if s>best[0]: best=(s,cx,cy,k,A,n)
    return best
b=search(np.arange(1420,1661,40.),np.arange(1420,1661,40.),np.arange(0.0200,0.0246,0.0010),np.arange(341.,350.,2.))
print("coarse  hit=%.4f cx=%.0f cy=%.0f k=%.4f A=%.1f n=%d"%b)
b=search(np.arange(b[1]-40,b[1]+41,10.),np.arange(b[2]-40,b[2]+41,10.),np.arange(b[3]-0.0010,b[3]+0.0011,0.00025),np.arange(b[4]-2,b[4]+2.1,0.5))
print("fine    hit=%.4f cx=%.0f cy=%.0f k=%.5f A=%.1f n=%d"%b)
b=search(np.arange(b[1]-10,b[1]+11,3.),np.arange(b[2]-10,b[2]+11,3.),np.arange(b[3]-0.00025,b[3]+0.00026,0.0001),np.arange(b[4]-0.5,b[4]+0.6,0.25))
print("finer   hit=%.4f cx=%.1f cy=%.1f k=%.5f A=%.2f n=%d"%b)
