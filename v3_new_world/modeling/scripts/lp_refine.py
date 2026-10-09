"""Lishan & Palantine refinements: Riftlands disc + saddle passes."""
from PIL import Image
import numpy as np
from scipy import ndimage as ndi
Image.MAX_IMAGE_PIXELS=None
base="/mnt/user-data/uploads/Cëaroi Worldbuilding/Review/Lishan and Palantine V2 no grid.png"
a=np.asarray(Image.open(base).convert("RGB")).astype(np.float32); H0,W0=a.shape[:2]
R,G,B=a[:,:,0],a[:,:,1],a[:,:,2]; br=a.mean(2); green=G-(R+B)/2
w=5; m=ndi.uniform_filter(br,w); m2=ndi.uniform_filter(br*br,w); lstd=np.sqrt(np.clip(m2-m*m,0,None))
LAND=~((B-G)>-20)
K=8; Hc,Wc=H0//K,W0//K
bm=lambda x:x[:Hc*K,:Wc*K].astype(np.float32).reshape(Hc,K,Wc,K).mean((1,3))
rr=lambda px:max(1,round(px*Wc/1024))
LANDc=np.load("modeling/intermediates/lp_land.npy")
RANGES=np.load("modeling/intermediates/lp_ranges.npy")
FOOT=np.load("modeling/intermediates/lp_scatter.npy")

# --- Riftlands: grey-flat disc ---
discpix=LAND&(np.abs(green)<22)&(lstd<6)&(br>50)&(br<178)
disc_c=bm(discpix)>0.4
lb,n=ndi.label(ndi.binary_closing(disc_c,np.ones((rr(4),rr(4)))))
RIFT=np.zeros_like(LANDc)
if n:
    sz=ndi.sum(np.ones_like(lb),lb,range(1,n+1))
    if sz.max()>(rr(10))**2:
        RIFT=ndi.binary_fill_holes(lb==1+int(np.argmax(sz)))&LANDc
print(f"Riftlands cells {RIFT.sum()} ({100*RIFT.sum()/LANDc.sum():.1f}% land)")
# remove any range/foot inside rift
RANGES=RANGES&~RIFT; FOOT=FOOT&~RIFT

# --- Saddle passes: gaps bridging two range segments ---
rl,rn=ndi.label(RANGES)                         # range segments
closed=ndi.binary_closing(RANGES,np.ones((rr(12),rr(12))))
gaps=closed&~RANGES&LANDc&~RIFT
gl,gn=ndi.label(gaps)
PASS=np.zeros_like(LANDc)
passpts=[]
for i in range(1,gn+1):
    g=gl==i
    if g.sum()<2 or g.sum()>(rr(14))**2: continue      # too big = not a saddle
    # range labels adjacent to this gap
    around=ndi.binary_dilation(g,np.ones((rr(3),rr(3))))&RANGES
    labs=set(np.unique(rl[around])); labs.discard(0)
    if len(labs)>=2:                                     # flanked by >=2 segments
        PASS|=g
        ys,xs=np.where(g); passpts.append((int(xs.mean()),int(ys.mean())))
print(f"saddle passes: {len(passpts)} (cells {PASS.sum()})")
np.save("modeling/intermediates/lp_rift.npy",RIFT)
np.save("modeling/intermediates/lp_ranges.npy",RANGES)
np.save("modeling/intermediates/lp_scatter.npy",FOOT)
np.save("modeling/intermediates/lp_passes.npy",PASS)
import json; json.dump(passpts,open("modeling/intermediates/lp_passes.json","w"))
# render
LAKES=np.load("modeling/intermediates/lp_lakes.npy")
DRAIN=np.load("modeling/intermediates/lp_drain_annot.npy")
ov=np.asarray(Image.open(base).convert("RGB").reduce(K)).astype(np.uint8)[:Hc,:Wc].copy()
ov[FOOT]=(240,180,60); ov[RANGES]=(200,40,40); ov[RIFT]=(120,110,130)
ov[LAKES]=(45,115,225); ov[ndi.binary_dilation(DRAIN,np.ones((2,2)))]=(0,220,255)
# mark passes as bright green X
for (x,y) in passpts:
    ov[max(0,y-2):y+3,max(0,x-2):x+3]=(0,255,0)
Image.fromarray(ov).save("/tmp/lp_refined.png")
print("saved /tmp/lp_refined.png")
