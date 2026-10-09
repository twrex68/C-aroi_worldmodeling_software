"""Lishan-Palantine extraction VERIFICATION (v2, stamps-anchored) — runs on the user's machine.
Mountains classified from ACTUAL stamp bodies (strong local contrast + dark rock), coastal fringe
eroded, density-bounded (no blanket closing): dense contiguous = RANGE, scattered = FOOTHILL,
no stamps = plain. Freshwater from the annotated sheet (Carrand + Great Lakes + filled western
lake). Overlay on source art for author sign-off. Thresholds are CLI-tunable:
  argv: RF  LSTD  R_TH  F_TH   (defaults 3 12 0.20 0.05)
"""
import sys, numpy as np
from scipy import ndimage as ndi
from PIL import Image
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.patches as mp
Image.MAX_IMAGE_PIXELS=None
RF   = int(sys.argv[1]) if len(sys.argv)>1 else 3
LSTD = float(sys.argv[2]) if len(sys.argv)>2 else 12.0
R_TH = float(sys.argv[3]) if len(sys.argv)>3 else 0.20
F_TH = float(sys.argv[4]) if len(sys.argv)>4 else 0.05
REV="Review/"
BASE=REV+"Lishan and Palantine V2 no grid.png"
ANNO=REV+"Lishan and Palantine V2 no grid - freshwater lakes, drainage.png"

im=Image.open(BASE).convert("RGB")
if RF>1: im=im.reduce(RF)
a=np.asarray(im).astype(np.float32); H0,W0=a.shape[:2]
R,G,B=a[:,:,0],a[:,:,1],a[:,:,2]; br=a.mean(2)
LAND=~((B-R)>15)
rr=lambda px:max(1,round(px*W0/2048))
LAND_ER=ndi.binary_erosion(LAND,np.ones((rr(5),rr(5))))     # drop the coastal fringe

# --- stamp bodies: strong local contrast on eroded land (lean; fits one call) ---
w=5; m=ndi.uniform_filter(br,w); m2=ndi.uniform_filter(br*br,w)
lstd=np.sqrt(np.clip(m2-m*m,0,None))
STAMP=(lstd>LSTD)&LAND_ER
STAMP=ndi.binary_opening(STAMP,np.ones((2,2)))              # de-speck; NO big closing
# Riftlands grey basin (smooth, low-greenness, mid-bright, low variance, enclosed)
green=G-(R+B)/2
RIFT=(np.abs(green)<8)&(br>70)&(br<180)&(lstd<6)&LAND&~STAMP
RIFT=ndi.binary_opening(RIFT,np.ones((rr(6),rr(6))))
lbl,n=ndi.label(RIFT)
if n:
    sz=ndi.sum(np.ones_like(lbl),lbl,range(1,n+1)); big=1+int(np.argmax(sz))
    RIFT=(lbl==big) if sz.max()>(rr(18))**2 else np.zeros_like(RIFT)
    RIFT=ndi.binary_closing(RIFT,np.ones((rr(8),rr(8))))
STAMP&=~RIFT
# density -> ranges (dense contiguous) vs foothills (scattered)
dens=ndi.uniform_filter(STAMP.astype(float),size=rr(16))
RANGE=(dens>R_TH)&LAND_ER                                   # density-bounded, no blanket closing
FOOT=((dens>F_TH)|STAMP)&~RANGE&LAND_ER
# passes: gaps closing two substantial range segments
gaps=ndi.binary_closing(RANGE,np.ones((rr(11),rr(11))))&~RANGE&LAND
gl,gn=ndi.label(gaps); PASS=np.zeros_like(LAND); rl2,_=ndi.label(RANGE)
for i in range(1,gn+1):
    g=gl==i
    if not (2<=g.sum()<=(rr(11))**2): continue
    if len(set(np.unique(rl2[ndi.binary_dilation(g,np.ones((rr(3),rr(3))))&RANGE]))-{0})>=2: PASS|=g

# --- freshwater from annotated sheet ---
imA=Image.open(ANNO).convert("RGB")
if RF>1: imA=imA.reduce(RF)
aA=np.asarray(imA).astype(np.float32)
if aA.shape[:2]!=a.shape[:2]:
    imA=imA.resize((W0,H0)); aA=np.asarray(imA).astype(np.float32)
Ra,Ga,Ba=aA[:,:,0],aA[:,:,1],aA[:,:,2]
red=(Ra>140)&(Ga<110)&(Ba<110)&((Ra-R)>40)
yel=(Ra>150)&(Ga>140)&(Ba<110)&((Ga-G)>30)
blk=(aA.mean(2)<70)&(br>80)
# close red outlines (incl. the small western circle) then fill -> lake areas
redc=ndi.binary_closing(ndi.binary_dilation(red,np.ones((rr(3),rr(3)))),np.ones((rr(6),rr(6))))
LAKES=ndi.binary_fill_holes(redc)&LAND
DRAIN=ndi.binary_dilation(yel,np.ones((rr(2),rr(2))))
FALLS=ndi.binary_dilation(blk,np.ones((rr(3),rr(3))))

# --- render overlay ---
base_img=np.asarray(im).astype(np.uint8)
ov=(base_img*0.5).astype(np.uint8); ov[LAND]=(base_img[LAND]*0.72).astype(np.uint8)
ov[FOOT]=(232,178,64); ov[RANGE]=(200,40,40); ov[RIFT]=(150,80,180)
ov[PASS]=(0,220,60); ov[LAKES]=(40,120,225); ov[DRAIN]=(0,210,220); ov[FALLS]=(255,255,255)
ov[LAND&~ndi.binary_erosion(LAND)]=(20,20,20)
tot=LAND.sum()
fig,ax=plt.subplots(figsize=(16,15)); ax.imshow(ov); ax.axis('off')
ax.set_title("Lishan & Palantine — extraction check v2 (stamps-anchored)\n"
  f"ranges {100*RANGE.sum()/tot:.1f}% · foothills/rough {100*FOOT.sum()/tot:.1f}% · "
  f"passes {int(ndi.label(PASS)[1])} · Riftlands {100*RIFT.sum()/tot:.1f}% · lakes {100*LAKES.sum()/tot:.1f}%   "
  f"(RF{RF} lstd{LSTD} R{R_TH} F{F_TH})",fontsize=11)
leg=[("range (dense stamps)","#c82828"),("foothill/rough (scattered)","#e8b240"),
     ("saddle pass","#00dc3c"),("Riftlands basin","#9650b4"),("freshwater lake","#2878e1"),
     ("drainage (annotated)","#00d2dc"),("falls","#ffffff"),("coastline","#141414")]
ax.legend(handles=[mp.Patch(color=c,label=l) for l,c in leg],loc='lower left',fontsize=9,framealpha=0.9)
plt.tight_layout(); out="Review/_lp_extraction_check.png"; plt.savefig(out,dpi=110,bbox_inches='tight')
print(f"wrote {out} shape {H0}x{W0} | ranges {100*RANGE.sum()/tot:.1f}% foot {100*FOOT.sum()/tot:.1f}% rift {100*RIFT.sum()/tot:.1f}% lakes {100*LAKES.sum()/tot:.1f}%")
