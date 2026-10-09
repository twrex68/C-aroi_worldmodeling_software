"""Passes: consolidate range arcs, then larger gaps between aligned segments = saddles."""
import numpy as np
from scipy import ndimage as ndi
import json
Wc=1024; rr=lambda px:max(1,round(px*Wc/1024))
LANDc=np.load("modeling/intermediates/lp_land.npy")
RANGES=np.load("modeling/intermediates/lp_ranges.npy")
RIFT=np.load("modeling/intermediates/lp_rift.npy")
FOOT=np.load("modeling/intermediates/lp_scatter.npy")
# consolidate arcs: bridge fine fragmentation (small close) + drop specks
cons=ndi.binary_closing(RANGES,np.ones((rr(5),rr(5))))
cons=ndi.binary_opening(cons,np.ones((rr(2),rr(2))))
rl,rn=ndi.label(cons); rsz=ndi.sum(np.ones_like(rl),rl,range(1,rn+1)) if rn else np.array([])
big=set(i+1 for i in range(rn) if rsz[i]>=(rr(10))**2)
BIGR=np.isin(rl,list(big))
print(f"consolidated segments {rn}, substantial {len(big)}")
# passes: bridge gaps up to ~10 cells between substantial segments
closed=ndi.binary_closing(BIGR,np.ones((rr(11),rr(11))))
gaps=closed&~BIGR&LANDc&~RIFT
gl,gn=ndi.label(gaps)
PASS=np.zeros_like(LANDc); passpts=[]
for i in range(1,gn+1):
    g=gl==i
    if not (2<=g.sum()<=(rr(11))**2): continue
    around=ndi.binary_dilation(g,np.ones((rr(3),rr(3))))
    labs=set(np.unique(rl[around&BIGR])); labs.discard(0)
    if len(labs)>=2:
        PASS|=g; ys,xs=np.where(g); passpts.append((int(xs.mean()),int(ys.mean())))
print(f"saddle passes: {len(passpts)}")
np.save("modeling/intermediates/lp_ranges_consolidated.npy",BIGR)
np.save("modeling/intermediates/lp_passes.npy",PASS)
json.dump(passpts,open("modeling/intermediates/lp_passes.json","w"))
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
base="/mnt/user-data/uploads/Cëaroi Worldbuilding/Review/Lishan and Palantine V2 no grid.png"
K=8; im=Image.open(base).convert("RGB"); Hc=im.size[1]//K
LAKES=np.load("modeling/intermediates/lp_lakes.npy"); DRAIN=np.load("modeling/intermediates/lp_drain_annot.npy")
ov=np.asarray(im.reduce(K)).astype(np.uint8)[:Hc,:Wc].copy()
ov[FOOT]=(240,180,60); ov[RANGES]=(200,40,40); ov[RIFT]=(150,70,190)
ov[LAKES]=(45,115,225); ov[ndi.binary_dilation(DRAIN,np.ones((2,2)))]=(0,220,255)
for (x,y) in passpts: ov[max(0,y-3):y+4,max(0,x-3):x+4]=(0,255,0)
Image.fromarray(ov).save("/tmp/lp_refined.png"); print("saved")
