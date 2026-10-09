"""Lishan & Palantine — composite extraction deliverable.
Combines ranges, foothills, Riftlands, Carrand Sea + great lakes, drainage.
"""
from PIL import Image, ImageDraw
import numpy as np
from scipy import ndimage as ndi
Image.MAX_IMAGE_PIXELS=None
base="/mnt/user-data/uploads/Cëaroi Worldbuilding/Review/Lishan and Palantine V2 no grid.png"
im=Image.open(base).convert("RGB"); a=np.asarray(im).astype(np.float32); H0,W0=a.shape[:2]
R,G,B=a[:,:,0],a[:,:,1],a[:,:,2]; br=a.mean(2)
K=8; Hc,Wc=H0//K,W0//K
bm=lambda x:x[:Hc*K,:Wc*K].astype(np.float32).reshape(Hc,K,Wc,K).mean((1,3))
LANDc=np.load("modeling/intermediates/lp_land.npy")
RANGES=np.load("modeling/intermediates/lp_ranges.npy")
FOOT=np.load("modeling/intermediates/lp_scatter.npy")
LAKES=np.load("modeling/intermediates/lp_lakes_annot.npy")
DRAIN=np.load("modeling/intermediates/lp_drain_annot.npy")
rr=lambda px:max(1,round(px*Wc/1024))
# Riftlands: smooth grey compact region around dark Sil craters, inside the arc
VD=bm((br<70)&(~((B-G)>-20)))
craters=VD>0.15
cl,cn=ndi.label(ndi.binary_dilation(craters,np.ones((rr(6),rr(6)))))
RIFT=np.zeros_like(LANDc)
if cn:
    csz=ndi.sum(np.ones_like(cl),cl,range(1,cn+1))
    big=cl==1+int(np.argmax(csz))
    # grow to the smooth grey disc: low texture + not mountain, connected to craters
    tex=np.load("modeling/intermediates/lp_tex.npy")
    smooth=LANDc&(tex<0.05)&~RANGES&~FOOT&~LAKES
    seed=ndi.binary_dilation(big,np.ones((rr(3),rr(3))))
    # region grow: smooth region touching the seed
    lab,ln=ndi.label(smooth)
    ids=set(np.unique(lab[seed&(lab>0)]))
    RIFT=np.isin(lab,list(ids))|big
    RIFT=ndi.binary_fill_holes(ndi.binary_closing(RIFT,np.ones((rr(4),rr(4)))))&LANDc
    # cap size (disc, not whole continent)
    if RIFT.sum()>0.15*LANDc.sum(): RIFT=ndi.binary_fill_holes(ndi.binary_closing(big,np.ones((rr(10),rr(10)))))
print("rift cells",RIFT.sum())
# draining lakes shouldn't overlap mountains/rift
LAKES=LAKES&LANDc&~RIFT
# compose
base_s=np.asarray(im.reduce(K)).astype(np.uint8)[:Hc,:Wc].copy()
comp=base_s.copy()
comp[FOOT]=(240,180,60)
comp[RANGES]=(200,40,40)
comp[RIFT]=(120,110,130)
comp[LAKES]=(45,115,225)
comp[ndi.binary_dilation(DRAIN,np.ones((2,2)))]=(0,220,255)
Image.fromarray(comp).save("/tmp/lp_composite.png")
np.save("modeling/intermediates/lp_rift.npy",RIFT)
np.save("modeling/intermediates/lp_lakes.npy",LAKES)
# stats
tot=LANDc.sum()
print(f"LAND cells {tot} | ranges {100*RANGES.sum()/tot:.1f}% | foothills {100*FOOT.sum()/tot:.1f}% | riftlands {100*RIFT.sum()/tot:.1f}% | lakes {100*LAKES.sum()/tot:.1f}%")
print("saved /tmp/lp_composite.png")
