# RF2 REBASELINE COPY (2026-09-16 S1): verbatim logic of continent_extract_final.py, paths repointed to local disk because the original RF2 masks were lost with the cloud container.

"""Final continent extraction (stamps-anchored, FAST, saves masks + overlay). Vectorized — no
per-component Python loops. Runs in the cloud on the staged 8K source art at RF (default 2 = 4096
scale: sharp enough to remove coastal-fringe artifacts, light enough for RAM).
args: SRC SLUG [RF LSTD R_TH F_TH ERODE]   outputs -> OUTDIR/<slug>_{land,ranges,foot,lakes,pass}.npy + _extraction_<slug>.png
"""
import sys, numpy as np
from scipy import ndimage as ndi
from PIL import Image
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.patches as mp
Image.MAX_IMAGE_PIXELS=None
SRC=sys.argv[1]; SLUG=sys.argv[2]
RF   = int(sys.argv[3]) if len(sys.argv)>3 else 2
LSTD = float(sys.argv[4]) if len(sys.argv)>4 else 11.0
R_TH = float(sys.argv[5]) if len(sys.argv)>5 else 0.20
F_TH = float(sys.argv[6]) if len(sys.argv)>6 else 0.05
ERODE= float(sys.argv[7]) if len(sys.argv)>7 else 5.0
OUTM="/sessions/rcw-01ytjbabbpvotnzrqtl68mkv/mnt/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf2_baseline"; OUTR="/sessions/rcw-01ytjbabbpvotnzrqtl68mkv/mnt/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf2_baseline/review"
import os; os.makedirs(OUTM,exist_ok=True); os.makedirs(OUTR,exist_ok=True)

im=Image.open(SRC).convert("RGB")
if RF>1: im=im.reduce(RF)
a=np.asarray(im).astype(np.float32); H0,W0=a.shape[:2]
R,G,B=a[:,:,0],a[:,:,1],a[:,:,2]; br=a.mean(2)
LAND=~((B-R)>15)
rr=lambda px:max(1,int(round(px*W0/4096)))                 # ref 4096 now
LAND_ER=ndi.binary_erosion(LAND,np.ones((rr(ERODE),rr(ERODE))))
# stamps
w=5; m=ndi.uniform_filter(br,w); m2=ndi.uniform_filter(br*br,w)
lstd=np.sqrt(np.clip(m2-m*m,0,None))
STAMP=ndi.binary_opening((lstd>LSTD)&LAND_ER,np.ones((2,2)))
dens=ndi.uniform_filter(STAMP.astype(np.float32),size=rr(16))
RANGE=(dens>R_TH)&LAND_ER
FOOT=((dens>F_TH)|STAMP)&~RANGE&LAND_ER
OCEAN=((B-R)>15)
# passes: a gap that BRIDGES two substantial range segments (not every interior gap)
BIG=ndi.binary_opening(RANGE,np.ones((rr(3),rr(3))))
rlB,nB=ndi.label(BIG)
if nB:
    bsz=ndi.sum(np.ones_like(rlB),rlB,range(1,nB+1))
    BIG=np.isin(rlB,1+np.where(bsz>=(rr(10))**2)[0]); rlB,nB=ndi.label(BIG)
gaps=ndi.binary_closing(BIG,np.ones((rr(12),rr(12))))&~BIG&LAND_ER
gaps&=~ndi.binary_dilation(OCEAN,np.ones((rr(6),rr(6))))     # interior only
lab,nn=ndi.label(gaps); PASS=np.zeros_like(LAND)
if nn:
    szs=ndi.sum(np.ones_like(lab),lab,range(1,nn+1))
    cand=[i+1 for i in range(nn) if rr(2)**2<=szs[i]<=(rr(12))**2]
    for i in cand:  # keep only gaps flanked by >=2 distinct big range segments
        g=lab==i
        if len(set(np.unique(rlB[ndi.binary_dilation(g,np.ones((rr(3),rr(3))))&BIG]))-{0})>=2: PASS|=g
# inland lakes (exclude snow-cap specks inside ranges)
oc=ndi.binary_opening(OCEAN,np.ones((rr(3),rr(3))))
lb,_=ndi.label(oc)
border=set(np.unique(np.concatenate([lb[0],lb[-1],lb[:,0],lb[:,-1]]))); border.discard(0)
LAKES=(~np.isin(lb,list(border)))&oc&~ndi.binary_dilation(RANGE,np.ones((rr(3),rr(3))))
llb,ln=ndi.label(LAKES)
if ln:
    lsz=ndi.sum(np.ones_like(llb),llb,range(1,ln+1))
    LAKES=np.isin(llb,1+np.where(lsz>=rr(6)**2)[0])
# save masks
for nm,mm in [("land",LAND),("ranges",RANGE),("foot",FOOT),("lakes",LAKES),("pass",PASS)]:
    np.save(f"{OUTM}/{SLUG}_{nm}.npy",mm)
# overlay
base=np.asarray(im).astype(np.uint8); ov=(base*0.5).astype(np.uint8); ov[LAND]=(base[LAND]*0.72).astype(np.uint8)
ov[FOOT]=(232,178,64); ov[RANGE]=(200,40,40); ov[LAKES]=(40,120,225); ov[PASS]=(0,220,60)
ov[LAND&~ndi.binary_erosion(LAND)]=(20,20,20)
tot=LAND.sum()
fig,ax=plt.subplots(figsize=(15,15*H0/W0+1.2)); ax.imshow(ov); ax.axis('off')
ax.set_title(f"{SLUG} — final extraction  ranges {100*RANGE.sum()/tot:.1f}% · foothills {100*FOOT.sum()/tot:.1f}% · "
  f"passes {int(ndi.label(PASS)[1])} · lakes {100*LAKES.sum()/tot:.1f}%   (RF{RF})",fontsize=11)
leg=[("range","#c82828"),("foothill/rough","#e8b240"),("pass","#00dc3c"),("lake","#2878e1"),("coast","#141414")]
ax.legend(handles=[mp.Patch(color=c,label=l) for l,c in leg],loc='lower left',fontsize=9,framealpha=0.9)
plt.tight_layout(); plt.savefig(f"{OUTR}/_extraction_{SLUG}.png",dpi=105,bbox_inches='tight')
print(f"{SLUG}: {H0}x{W0} ranges {100*RANGE.sum()/tot:.1f}% foot {100*FOOT.sum()/tot:.1f}% pass {int(ndi.label(PASS)[1])} lakes {100*LAKES.sum()/tot:.1f}%")
