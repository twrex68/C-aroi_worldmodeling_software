"""Extract Tyler's annotations from the freshwater/drainage sheet.
RED outlines = freshwater bodies (Carrand Sea + great lakes).
YELLOW lines = drainage routes. BLACK short marks = falls.
"""
from PIL import Image
import numpy as np
from scipy import ndimage as ndi
Image.MAX_IMAGE_PIXELS=None
annot="/mnt/user-data/uploads/Cëaroi Worldbuilding/Review/Lishan and Palantine V2 no grid - freshwater lakes, drainage.png"
base="/mnt/user-data/uploads/Cëaroi Worldbuilding/Review/Lishan and Palantine V2 no grid.png"
A=np.asarray(Image.open(annot).convert("RGB")).astype(np.float32)
Bb=np.asarray(Image.open(base).convert("RGB")).astype(np.float32)
H0,W0=A.shape[:2]
Ra,Ga,Ba=A[:,:,0],A[:,:,1],A[:,:,2]
# annotations = where annotated differs strongly from base AND is saturated red/yellow
diff=np.abs(A-Bb).sum(2)
RED=(Ra>150)&(Ga<90)&(Ba<90)&(diff>80)
YEL=(Ra>170)&(Ga>150)&(Ba<90)&(diff>80)
print(f"RED px {RED.sum()}  YELLOW px {YEL.sum()}")
K=8; Hc,Wc=H0//K,W0//K
bm=lambda x:x[:Hc*K,:Wc*K].astype(np.float32).reshape(Hc,K,Wc,K).mean((1,3))
redc=bm(RED)>0.02; yelc=bm(YEL)>0.02
# fill red outlines to get lake regions
redfill=ndi.binary_fill_holes(ndi.binary_closing(redc,np.ones((5,5))))
print(f"red-outlined area (cells): {redfill.sum()}  yellow drainage cells: {yelc.sum()}")
np.save("modeling/intermediates/lp_lakes_annot.npy",redfill)
np.save("modeling/intermediates/lp_drain_annot.npy",yelc)
np.save("modeling/intermediates/lp_red_outline.npy",redc)
# viz
ov=np.asarray(Image.open(base).convert("RGB").reduce(K)).astype(np.uint8)[:Hc,:Wc].copy()
ov[redfill]=(40,120,230); ov[redc]=(230,20,20); ov[yelc]=(255,240,0)
Image.fromarray(ov).save("/tmp/lp_annot_extract.png")
print("saved",ov.shape)
