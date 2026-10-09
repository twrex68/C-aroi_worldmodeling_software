from PIL import Image
import numpy as np
from scipy import ndimage as ndi
Image.MAX_IMAGE_PIXELS=None
base="/mnt/user-data/uploads/Cëaroi Worldbuilding/Review/Lishan and Palantine V2 no grid.png"
im=Image.open(base).convert("RGB"); a=np.asarray(im).astype(np.float32); H0,W0=a.shape[:2]
R,G,B=a[:,:,0],a[:,:,1],a[:,:,2]; br=a.mean(2)
LAND=~((B-R)>15)                       # B-R land (consistent)
w=5; m=ndi.uniform_filter(br,w); m2=ndi.uniform_filter(br*br,w)
lstd=np.sqrt(np.clip(m2-m*m,0,None)); TEX=(lstd>9)&LAND
TEXf=ndi.binary_opening(ndi.binary_closing(TEX,np.ones((17,17))),np.ones((3,3)))&LAND
K=8; Hc,Wc=H0//K,W0//K
bm=lambda x:x[:Hc*K,:Wc*K].astype(np.float32).reshape(Hc,K,Wc,K).mean((1,3))
tex=bm(TEXf); landf=bm(LAND); LANDc=landf>0.6
rr=lambda px:max(1,round(px*Wc/1024))
RIFT=np.load("modeling/intermediates/lp_rift.npy")
# lower MTN threshold 0.25->0.14 to catch roughness; keep rift out
MTN=(tex>0.14)&LANDc&~RIFT
MTN=ndi.binary_closing(MTN,np.ones((rr(3),rr(3))))&LANDc&~RIFT
MTN=ndi.binary_opening(MTN,np.ones((2,2)))
cov=ndi.uniform_filter(MTN.astype(float),size=rr(12))
RANGES=MTN&(cov>0.28); RANGES=ndi.binary_closing(RANGES,np.ones((rr(4),rr(4))))&MTN
FOOT=MTN&~RANGES
print(f"LP re-extract: MTN {100*MTN.sum()/LANDc.sum():.1f}% ranges {100*RANGES.sum()/LANDc.sum():.1f}% foot {100*FOOT.sum()/LANDc.sum():.1f}% (was ranges 2.5 foot 4.2)")
np.save("modeling/intermediates/lp_ranges.npy",RANGES)
np.save("modeling/intermediates/lp_scatter.npy",FOOT)
np.save("modeling/intermediates/lp_land.npy",LANDc)  # B-R land
# viz vs source
ov=np.asarray(im.reduce(K)).astype(np.uint8)[:Hc,:Wc].copy()
ov[FOOT]=(240,180,60); ov[RANGES]=(200,40,40); ov[RIFT]=(150,70,190)
LAKES=np.load("modeling/intermediates/lp_lakes.npy")
if LAKES.shape==ov.shape[:2]: ov[LAKES]=(45,115,225)
Image.fromarray(ov).save("/tmp/lp_reextract.png"); print("saved")
