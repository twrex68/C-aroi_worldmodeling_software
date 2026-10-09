"""Lishan & Palantine mountains v20 FINAL — local contrast, body-filled, size-split.
Validated: full-res local std (>9) closed to bodies -> block density -> ~10% land = mountains.
Ranges = large connected footprints; foothills/rough = smaller; lone peaks = tiny.
Riftlands via dark Sil-crater cluster.
"""
from PIL import Image
import numpy as np
from scipy import ndimage as ndi
Image.MAX_IMAGE_PIXELS=None
base="/mnt/user-data/uploads/Cëaroi Worldbuilding/Review/Lishan and Palantine V2 no grid.png"
im=Image.open(base).convert("RGB"); a=np.asarray(im).astype(np.float32); H0,W0=a.shape[:2]
R,G,B=a[:,:,0],a[:,:,1],a[:,:,2]; br=a.mean(2)
LAND=~((B-G)>-20)
w=5; m=ndi.uniform_filter(br,w); m2=ndi.uniform_filter(br*br,w)
lstd=np.sqrt(np.clip(m2-m*m,0,None)); TEX=(lstd>9)&LAND
TEXf=ndi.binary_opening(ndi.binary_closing(TEX,np.ones((17,17))),np.ones((3,3)))&LAND
K=8; Hc,Wc=H0//K,W0//K
bm=lambda x:x[:Hc*K,:Wc*K].astype(np.float32).reshape(Hc,K,Wc,K).mean((1,3))
tex=bm(TEXf); landf=bm(LAND); LANDc=landf>0.6
rr=lambda px:max(1,round(px*Wc/1024))
# Riftlands via dark Sil craters
VD=(br<70)&LAND; vd=bm(VD); vseed=(vd>0.25)&LANDc
vl,vn=ndi.label(ndi.binary_dilation(vseed,np.ones((3,3))))
RIFT=np.zeros_like(LANDc)
if vn:
    vsz=ndi.sum(np.ones_like(vl),vl,range(1,vn+1))
    if vsz.max()>=4:
        RIFT=ndi.binary_fill_holes(ndi.binary_closing(vl==1+int(np.argmax(vsz)),np.ones((rr(14),rr(14)))))&LANDc
MTN=(tex>0.25)&LANDc&~RIFT
MTN=ndi.binary_closing(MTN,np.ones((rr(3),rr(3))))&LANDc&~RIFT
MTN=ndi.binary_opening(MTN,np.ones((2,2)))
# split ranges (large connected) vs foothills/lone peaks (small)
lb,n=ndi.label(MTN); sz=ndi.sum(np.ones_like(lb),lb,range(1,n+1))
big=(rr(14))**2                      # ~ big massifs
RANGES=np.isin(lb,[i+1 for i in range(n) if sz[i]>=big])
FOOT=MTN&~RANGES
print(f"MTN {100*MTN.sum()/LANDc.sum():.1f}%land | ranges {100*RANGES.sum()/LANDc.sum():.1f}% foot {100*FOOT.sum()/LANDc.sum():.1f}% | comps {n} big {int((sz>=big).sum())} | rift {RIFT.sum()} cells")
for nm,mm in [("lp_land",LANDc),("lp_ranges",RANGES),("lp_scatter",FOOT),("lp_rift",RIFT),("lp_mtn",MTN),("lp_tex",tex)]:
    np.save(f"modeling/intermediates/{nm}.npy",mm)
ov=np.asarray(im.reduce(K)).astype(np.uint8)[:Hc,:Wc].copy()
ov[FOOT]=(255,170,30); ov[RANGES]=(225,30,30); ov[RIFT]=(150,60,200)
Image.fromarray(ov).save("/tmp/lp_mtn_overlay.png")
# also heatmap of tex
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.figure(figsize=(11,10)); plt.imshow(np.asarray(im.reduce(K))[:Hc,:Wc]); 
plt.imshow(np.where((tex>0.05)&LANDc,tex,np.nan),cmap='hot_r',alpha=0.75,vmax=1.0); plt.axis('off')
plt.title("mountain texture intensity"); plt.savefig("/tmp/lp_texmap.png",dpi=80,bbox_inches='tight')
print("saved")

# --- v20b: coverage-based range/foothill split (appended) ---
cov=ndi.uniform_filter(MTN.astype(float),size=rr(12))
RANGES=MTN&(cov>0.30)
RANGES=ndi.binary_closing(RANGES,np.ones((rr(4),rr(4))))&MTN
FOOT=MTN&~RANGES
print(f"[cov-split] ranges {100*RANGES.sum()/LANDc.sum():.1f}% foot {100*FOOT.sum()/LANDc.sum():.1f}%")
np.save("modeling/intermediates/lp_ranges.npy",RANGES)
np.save("modeling/intermediates/lp_scatter.npy",FOOT)
ov=np.asarray(im.reduce(K)).astype(np.uint8)[:Hc,:Wc].copy()
ov[FOOT]=(255,170,30); ov[RANGES]=(225,30,30); ov[RIFT]=(150,60,200)
Image.fromarray(ov).save("/tmp/lp_mtn_overlay.png"); print("saved cov overlay")
