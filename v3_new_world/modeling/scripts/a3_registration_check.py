"""Phase A3 — confirm the saved registration still holds with the RF1 masks. Transforms are NOT refitted: this
reproduces composite_v3flat.place() exactly (reflect -> rotate(reshape) -> area-match scale -> centroid alignment
onto the world land component picked by max overlap with the saved bbox) and reports the IoU it achieves.
Comparison baseline: the IoU recorded in rotate_fits.json from the RF2 fit."""
import json, numpy as np, cv2
from scipy import ndimage as ndi
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
D="intermediates/rf1"; RED=8
w=np.asarray(Image.open("../../Review/Cëaroi New World Map flat no grid.png").convert("RGB").reduce(RED))
Hh,Ww=w.shape[:2]
WLAND=~((w[:,:,2].astype(np.int16)-w[:,:,0])>15)
WLAND=ndi.binary_opening(WLAND,np.ones((2,2)))
POLAR=int(112/120*Hh); wmap=WLAND.copy(); wmap[POLAR:,:]=False
lbw,_=ndi.label(wmap)
reg=json.load(open("intermediates/registration_all.json")); fits=json.load(open("intermediates/rotate_fits.json"))
prep=lambda m:(lambda ys,xs:m[ys.min():ys.max()+1,xs.min():xs.max()+1])(*np.where(m))
out=[]
for c,r in reg.items():
    c0,c1=r["cols"]; r0,r1=r["rows"]
    x0,x1=int(c0/256*Ww),int(np.ceil(c1/256*Ww)); y0,y1=int(r0/120*Hh),int(np.ceil(r1/120*Hh))
    sub=lbw[max(0,y0):min(Hh,y1+1),max(0,x0):min(Ww,x1+1)]
    v,cnt=np.unique(sub[sub>0],return_counts=True)
    if not len(v): print("no target",c); continue
    wm=(lbw==int(v[np.argmax(cnt)])); wmc=prep(wm)
    m=np.load(f"{D}/{c}_rf1_masks.npz")["land"]
    m=cv2.resize(m.astype(np.uint8),(m.shape[1]//8,m.shape[0]//8),interpolation=cv2.INTER_NEAREST).astype(bool)
    f=fits[c]
    if f["reflect"]: m=m[:,::-1]
    lc=ndi.rotate(m.astype(np.uint8),f["rot"],order=0,reshape=True)>0
    lc=prep(lc)
    s=np.sqrt(wm.sum()/max(1,lc.sum()))
    lcs=cv2.resize(lc.astype(np.uint8),(max(1,int(round(lc.shape[1]*s))),max(1,int(round(lc.shape[0]*s)))),interpolation=cv2.INTER_NEAREST).astype(bool)
    ys,xs=np.where(wm); wy0,wx0=ys.min(),xs.min()
    wc=np.array(ndi.center_of_mass(wmc)); lcent=np.array(ndi.center_of_mass(lcs))
    oy=int(round(wc[0]-lcent[0]))+wy0; ox=int(round(wc[1]-lcent[1]))+wx0
    can=np.zeros((Hh,Ww),bool)
    ys0,xs0=max(0,oy),max(0,ox); ye,xe=min(Hh,oy+lcs.shape[0]),min(Ww,ox+lcs.shape[1])
    can[ys0:ye,xs0:xe]=lcs[ys0-oy:ye-oy,xs0-ox:xe-ox]
    iou=(can&wm).sum()/max(1,(can|wm).sum())
    out.append({"slug":c,"iou_rf1":round(float(iou),3),"iou_rf2_fit":fits[c]["iou"],"scale":round(float(s),3),
                "world_cells":int(wm.sum()*(256/Ww)*(120/Hh)),"rot":f["rot"],"reflect":f["reflect"]})
    print(out[-1])
json.dump(out,open(f"{D}/a3_registration_check.json","w"),indent=1)
print("mean IoU now %.3f vs saved %.3f"%(np.mean([o["iou_rf1"] for o in out]),np.mean([o["iou_rf2_fit"] for o in out])))
