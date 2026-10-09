"""A3 follow-up (author: diagnose, don't refit): show where Sironia's registered mask disagrees with the world
sheet. Green = both, red = continent mask only, blue = world sheet only."""
import json, numpy as np, cv2
from scipy import ndimage as ndi
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
SL="sironia"; RED=8
w=np.asarray(Image.open("../../Review/Cëaroi New World Map flat no grid.png").convert("RGB").reduce(RED))
Hh,Ww=w.shape[:2]
WLAND=ndi.binary_opening(~((w[:,:,2].astype(np.int16)-w[:,:,0])>15),np.ones((2,2)))
wmap=WLAND.copy(); wmap[int(112/120*Hh):,:]=False
lbw,_=ndi.label(wmap)
reg=json.load(open("intermediates/registration_all.json"))[SL]; fit=json.load(open("intermediates/rotate_fits.json"))[SL]
c0,c1=reg["cols"]; r0,r1=reg["rows"]
x0,x1=int(c0/256*Ww),int(np.ceil(c1/256*Ww)); y0,y1=int(r0/120*Hh),int(np.ceil(r1/120*Hh))
sub=lbw[max(0,y0):min(Hh,y1+1),max(0,x0):min(Ww,x1+1)]; v,cnt=np.unique(sub[sub>0],return_counts=True)
wm=(lbw==int(v[np.argmax(cnt)]))
prep=lambda m:(lambda ys,xs:m[ys.min():ys.max()+1,xs.min():xs.max()+1])(*np.where(m))
m=np.load(f"intermediates/rf1/{SL}_rf1_masks.npz")["land"]
m=cv2.resize(m.astype(np.uint8),(m.shape[1]//8,m.shape[0]//8),interpolation=cv2.INTER_NEAREST).astype(bool)
if fit["reflect"]: m=m[:,::-1]
lc=prep(ndi.rotate(m.astype(np.uint8),fit["rot"],order=0,reshape=True)>0)
s=np.sqrt(wm.sum()/max(1,lc.sum()))
lcs=cv2.resize(lc.astype(np.uint8),(int(round(lc.shape[1]*s)),int(round(lc.shape[0]*s))),interpolation=cv2.INTER_NEAREST).astype(bool)
ys,xs=np.where(wm); wy0,wx0=ys.min(),xs.min()
wc=np.array(ndi.center_of_mass(prep(wm))); lcent=np.array(ndi.center_of_mass(lcs))
oy=int(round(wc[0]-lcent[0]))+wy0; ox=int(round(wc[1]-lcent[1]))+wx0
can=np.zeros((Hh,Ww),bool)
a0,b0=max(0,oy),max(0,ox); a1,b1=min(Hh,oy+lcs.shape[0]),min(Ww,ox+lcs.shape[1])
can[a0:a1,b0:b1]=lcs[a0-oy:a1-oy,b0-ox:b1-ox]
pad=40; yy0,yy1=max(0,min(y0,a0)-pad),min(Hh,max(y1,a1)+pad); xx0,xx1=max(0,min(x0,b0)-pad),min(Ww,max(x1,b1)+pad)
vis=np.zeros((yy1-yy0,xx1-xx0,3),np.uint8); vis[...]=(35,60,95)
C=can[yy0:yy1,xx0:xx1]; W_=wm[yy0:yy1,xx0:xx1]
vis[W_&~C]=(70,130,220); vis[C&~W_]=(215,70,60); vis[C&W_]=(90,170,90)
sc=900/max(vis.shape[:2]); vis=cv2.resize(vis,(int(vis.shape[1]*sc),int(vis.shape[0]*sc)),interpolation=cv2.INTER_NEAREST)
cv2.imwrite("intermediates/rf1/_a3_sironia_diag.jpg",cv2.cvtColor(vis,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,92])
print("IoU",round(float((can&wm).sum()/(can|wm).sum()),3),"| continent-only px",int((can&~wm).sum()),
      "| world-only px",int((wm&~can).sum()),"| rot",fit["rot"],"scale",round(float(s),3))
