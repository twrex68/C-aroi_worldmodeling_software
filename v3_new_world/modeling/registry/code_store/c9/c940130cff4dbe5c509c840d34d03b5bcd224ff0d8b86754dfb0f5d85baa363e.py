"""Generalized Cëaroi continent extractor (validated on Lishan & Palantine).
Usage: python continent_extract.py "<no-grid png>" <slug>
Pipeline: land/ocean -> mountains (full-res local contrast -> block density ->
ranges/foothills) -> inland freshwater lakes -> saddle passes. Writes masks +
overlay + stats to modeling/intermediates/<slug>_*.  Riftlands & annotation-lakes
are continent-specific and handled separately when present.
"""
import sys, json
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
Image.MAX_IMAGE_PIXELS=None

SRC, SLUG = sys.argv[1], sys.argv[2]
OUT="modeling/intermediates"
im=Image.open(SRC).convert("RGB")
RF=int(sys.argv[3]) if len(sys.argv)>3 else 1
if RF>1: im=im.reduce(RF)
a=np.asarray(im).astype(np.float32); H0,W0=a.shape[:2]
R,G,B=a[:,:,0],a[:,:,1],a[:,:,2]; br=a.mean(2)
LAND=~((B-R)>15)   # ocean=blue (B-R): grey mountains stay land
K=8; Hc,Wc=H0//K, W0//K
bm=lambda x:x[:Hc*K,:Wc*K].astype(np.float32).reshape(Hc,K,Wc,K).mean((1,3))
rr=lambda px:max(1,round(px*Wc/1024))

# --- mountains: full-res local contrast -> body -> block density ---
w=5; m=ndi.uniform_filter(br,w); m2=ndi.uniform_filter(br*br,w)
lstd=np.sqrt(np.clip(m2-m*m,0,None))
TEX=(lstd>9)&LAND
TEXf=ndi.binary_opening(ndi.binary_closing(TEX,np.ones((17,17))),np.ones((3,3)))&LAND
tex=bm(TEXf); landf=bm(LAND); LANDc=landf>0.6
LAND_IN=ndi.binary_erosion(LANDc,np.ones((rr(4),rr(4))))
MTN=(tex>0.25)&LANDc
MTN=ndi.binary_closing(MTN,np.ones((rr(3),rr(3))))&LANDc
MTN=ndi.binary_opening(MTN,np.ones((2,2)))
cov=ndi.uniform_filter(MTN.astype(float),size=rr(12))
RANGES=MTN&(cov>0.30); RANGES=ndi.binary_closing(RANGES,np.ones((rr(4),rr(4))))&MTN
FOOT=MTN&~RANGES

# --- inland freshwater lakes: ocean-colored bodies NOT connected to the map border ---
OCEAN=(B-R)>15
oc=bm(OCEAN)>0.6
lbl,n=ndi.label(oc)
border=set(np.unique(np.concatenate([lbl[0],lbl[-1],lbl[:,0],lbl[:,-1]]))); border.discard(0)
LAKES=(~np.isin(lbl,list(border)))&oc&~MTN
LAKES=ndi.binary_opening(LAKES,np.ones((rr(3),rr(3))))
llb,ln=ndi.label(LAKES)
if ln:
    lsz=ndi.sum(np.ones_like(llb),llb,range(1,ln+1))
    keep=[i+1 for i in range(ln) if lsz[i]>=(rr(3))**2]
    LAKES=np.isin(llb,keep)

# --- saddle passes ---
cons=ndi.binary_opening(ndi.binary_closing(RANGES,np.ones((rr(5),rr(5)))),np.ones((rr(2),rr(2))))
rl,rn=ndi.label(cons); rsz=ndi.sum(np.ones_like(rl),rl,range(1,rn+1)) if rn else np.array([])
bigset=set(i+1 for i in range(rn) if rsz[i]>=(rr(10))**2); BIGR=np.isin(rl,list(bigset))
closed=ndi.binary_closing(BIGR,np.ones((rr(11),rr(11)))); gaps=closed&~BIGR&LANDc
gl,gn=ndi.label(gaps); PASS=np.zeros_like(LANDc); passpts=[]
for i in range(1,gn+1):
    g=gl==i
    if not (2<=g.sum()<=(rr(11))**2): continue
    around=ndi.binary_dilation(g,np.ones((rr(3),rr(3))))
    labs=set(np.unique(rl[around&BIGR])); labs.discard(0)
    if len(labs)>=2: PASS|=g; ys,xs=np.where(g); passpts.append((int(xs.mean()),int(ys.mean())))

tot=LANDc.sum()
stats={"grid":[int(Wc),int(Hc)],"land_cells":int(tot),
  "ranges_pct":round(100*RANGES.sum()/tot,1),"foothills_pct":round(100*FOOT.sum()/tot,1),
  "lakes_pct":round(100*LAKES.sum()/tot,1),"passes":len(passpts)}
for nm,mm in [("land",LANDc),("ranges",RANGES),("scatter",FOOT),("mtn",MTN),("lakes",LAKES),("passes",PASS),("tex",tex)]:
    np.save(f"{OUT}/{SLUG}_{nm}.npy",mm)
json.dump({"passes":passpts,"stats":stats},open(f"{OUT}/{SLUG}_meta.json","w"))
ov=np.asarray(im.reduce(K)).astype(np.uint8)[:Hc,:Wc].copy()
ov[FOOT]=(240,180,60); ov[RANGES]=(200,40,40); ov[LAKES]=(45,115,225)
for (x,y) in passpts: ov[max(0,y-3):y+4,max(0,x-3):x+4]=(0,255,0)
Image.fromarray(ov).save(f"/tmp/{SLUG}_overlay.png")
print(SLUG, json.dumps(stats))
