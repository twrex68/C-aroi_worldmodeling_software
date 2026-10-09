"""Generalized continent extraction VERIFICATION (stamps-anchored) — runs on the user's machine.
Approved on Lishan-Palantine 2026-09-16. Land (B-R>15), mountains from ACTUAL stamp bodies
(local contrast on coast-eroded land, density-bounded: dense=RANGE, scattered=FOOTHILL), tightened
saddle passes, inland freshwater lakes (ocean-coloured bodies not connected to the map border).
Overlay on source art for author sign-off.  args: SRC SLUG [RF LSTD R_TH F_TH]
"""
import sys, numpy as np
from scipy import ndimage as ndi
from PIL import Image
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.patches as mp
Image.MAX_IMAGE_PIXELS=None
SRC=sys.argv[1]; SLUG=sys.argv[2]
RF   = int(sys.argv[3]) if len(sys.argv)>3 else 3
LSTD = float(sys.argv[4]) if len(sys.argv)>4 else 11.0
R_TH = float(sys.argv[5]) if len(sys.argv)>5 else 0.20
F_TH = float(sys.argv[6]) if len(sys.argv)>6 else 0.05
ERODE= float(sys.argv[7]) if len(sys.argv)>7 else 5.0   # coastal buffer (px @2048-ref)
OUT="Review/_extraction_"+SLUG+".png"

im=Image.open(SRC).convert("RGB")
if RF>1: im=im.reduce(RF)
a=np.asarray(im).astype(np.float32); H0,W0=a.shape[:2]
R,G,B=a[:,:,0],a[:,:,1],a[:,:,2]; br=a.mean(2)
LAND=~((B-R)>15)
rr=lambda px:max(1,round(px*W0/2048))
LAND_ER=ndi.binary_erosion(LAND,np.ones((rr(ERODE),rr(ERODE))))
# stamps
w=5; m=ndi.uniform_filter(br,w); m2=ndi.uniform_filter(br*br,w)
lstd=np.sqrt(np.clip(m2-m*m,0,None))
STAMP=ndi.binary_opening((lstd>LSTD)&LAND_ER,np.ones((2,2)))
dens=ndi.uniform_filter(STAMP.astype(float),size=rr(16))
RANGE=(dens>R_TH)&LAND_ER
FOOT=((dens>F_TH)|STAMP)&~RANGE&LAND_ER
# passes: gaps that bridge two SUBSTANTIAL range segments (tightened)
cons=ndi.binary_opening(RANGE,np.ones((rr(2),rr(2))))
rl,rn=ndi.label(cons)
if rn:
    rsz=ndi.sum(np.ones_like(rl),rl,range(1,rn+1)); BIG=np.isin(rl,[i+1 for i in range(rn) if rsz[i]>=(rr(14))**2])
else: BIG=np.zeros_like(RANGE)
gaps=ndi.binary_closing(BIG,np.ones((rr(10),rr(10))))&~BIG&LAND
gl,gn=ndi.label(gaps); PASS=np.zeros_like(LAND); rlB,_=ndi.label(BIG)
for i in range(1,gn+1):
    g=gl==i
    if not (rr(2)**2<=g.sum()<=(rr(10))**2): continue
    if len(set(np.unique(rlB[ndi.binary_dilation(g,np.ones((rr(3),rr(3))))&BIG]))-{0})>=2: PASS|=g
# inland lakes: ocean-coloured bodies not touching the map border, not stamps
OC=((B-R)>15)
oc=ndi.binary_opening(OC,np.ones((rr(3),rr(3))))
lb,nn=ndi.label(oc)
border=set(np.unique(np.concatenate([lb[0],lb[-1],lb[:,0],lb[:,-1]]))); border.discard(0)
LAKES=(~np.isin(lb,list(border)))&oc
llb,ln=ndi.label(LAKES)
if ln:
    lsz=ndi.sum(np.ones_like(llb),llb,range(1,ln+1))
    LAKES=np.isin(llb,[i+1 for i in range(ln) if lsz[i]>=(rr(5))**2])
# overlay
base=np.asarray(im).astype(np.uint8); ov=(base*0.5).astype(np.uint8); ov[LAND]=(base[LAND]*0.72).astype(np.uint8)
ov[FOOT]=(232,178,64); ov[RANGE]=(200,40,40); ov[LAKES]=(40,120,225)
ov[PASS]=(0,220,60); ov[LAND&~ndi.binary_erosion(LAND)]=(20,20,20)
tot=LAND.sum()
fig,ax=plt.subplots(figsize=(15,15*H0/W0+1.5)); ax.imshow(ov); ax.axis('off')
ax.set_title(f"{SLUG} — extraction check (stamps-anchored)\n"
  f"ranges {100*RANGE.sum()/tot:.1f}% · foothills/rough {100*FOOT.sum()/tot:.1f}% · "
  f"passes {int(ndi.label(PASS)[1])} · lakes {100*LAKES.sum()/tot:.1f}%   (RF{RF} lstd{LSTD})",fontsize=11)
leg=[("range (dense stamps)","#c82828"),("foothill/rough (scattered)","#e8b240"),
     ("saddle pass","#00dc3c"),("freshwater lake","#2878e1"),("coastline","#141414")]
ax.legend(handles=[mp.Patch(color=c,label=l) for l,c in leg],loc='lower left',fontsize=9,framealpha=0.9)
plt.tight_layout(); plt.savefig(OUT,dpi=105,bbox_inches='tight')
print(f"{SLUG}: ranges {100*RANGE.sum()/tot:.1f}% foot {100*FOOT.sum()/tot:.1f}% passes {int(ndi.label(PASS)[1])} lakes {100*LAKES.sum()/tot:.1f}% -> {OUT}")
