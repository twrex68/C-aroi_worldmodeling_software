"""Render the authored hill-extent field over the drawn sheet, for author review (R-B1-9).
usage: hill_preview_rf1.py SLUG BASE_SHEET [--w 1100]"""
import sys,json,argparse,numpy as np,cv2
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
ap=argparse.ArgumentParser(); ap.add_argument("slug"); ap.add_argument("base"); ap.add_argument("--root",default=".")
ap.add_argument("--w",type=int,default=1100); A=ap.parse_args()
SL=A.slug; OUT=f"{A.root}/intermediates/rf1"
z=np.load(f"{OUT}/{SL}_rf1_hills.npz"); hill=z["hill"]; Wt=z["W"]
H0,W0=Wt.shape; w=A.w; h=int(round(w*H0/W0))
img=np.asarray(Image.open(A.base).convert("RGB").resize((w,h),Image.BILINEAR)).astype(np.float32)
Ws=cv2.resize(Wt,(w,h),interpolation=cv2.INTER_AREA)
tint=np.array([232,150,60],np.float32)                       # hill country: warm ochre wash, alpha = W
img=img*(1-0.55*Ws[...,None])+tint*(0.55*Ws[...,None])
edge=(np.abs(cv2.GaussianBlur(Ws,(0,0),1.2)-0.5)<0.02)       # W = 0.5 contour
img[edge]=np.array([120,30,0],np.float32)
hs=cv2.resize(hill.astype(np.uint8)*255,(w,h),interpolation=cv2.INTER_AREA)>50
img[hs]=np.array([255,0,255],np.float32)                     # the drawn stamps themselves
Image.fromarray(np.clip(img,0,255).astype(np.uint8)).save(f"{OUT}/diag/_hill_{SL}.jpg",quality=88)
m=json.loads(str(z["reg"])) if str(z["reg"])!="none" else None
print(f"{SL}: W>0.5 {100*float((Wt>0.5).mean()):.1f}% of frame, reg {m}")
