# RF2 REBASELINE COPY (2026-09-16 S1): verbatim logic of lp_extract_final.py, paths repointed to local disk because the original RF2 masks were lost with the cloud container.

"""Lishan-Palantine final extraction from the FLAT base + annotated freshwater sheet.
Standard stamps-anchored terrain (ranges/foothills/passes/lakes) + Riftlands grey basin +
annotation (Carrand/Great-Lakes fill, western lake, drainage, falls) from the annotated sheet
(same 8192x7572 registration). Saves masks + overlay. Run in cloud. arg: RF (default 2)."""
import sys, numpy as np
from scipy import ndimage as ndi
from PIL import Image
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.patches as mp
Image.MAX_IMAGE_PIXELS=None
RF=int(sys.argv[1]) if len(sys.argv)>1 else 2
U="/sessions/rcw-01ytjbabbpvotnzrqtl68mkv/mnt/Cëaroi Worldbuilding/Review/"
BASE=U+"Lishan and Palantine V2 flat no grid.png"
ANNO=U+"Lishan and Palantine V2 no grid - freshwater lakes, drainage.png"
OUTM="/sessions/rcw-01ytjbabbpvotnzrqtl68mkv/mnt/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf2_baseline"; OUTR="/sessions/rcw-01ytjbabbpvotnzrqtl68mkv/mnt/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf2_baseline/review"
import os; os.makedirs(OUTM,exist_ok=True); os.makedirs(OUTR,exist_ok=True)
LSTD=11.0; R_TH=0.20; F_TH=0.05; ERODE=2.0

im=Image.open(BASE).convert("RGB")
if RF>1: im=im.reduce(RF)
a=np.asarray(im).astype(np.float32); H0,W0=a.shape[:2]
R,G,B=a[:,:,0],a[:,:,1],a[:,:,2]; br=a.mean(2)
LAND=~((B-R)>15)
rr=lambda px:max(1,int(round(px*W0/4096)))
LAND_ER=ndi.binary_erosion(LAND,np.ones((rr(ERODE),rr(ERODE))))
w=5; m=ndi.uniform_filter(br,w); m2=ndi.uniform_filter(br*br,w)
lstd=np.sqrt(np.clip(m2-m*m,0,None))
# Riftlands: flat grey disc (low greenness, mid-bright, low local variance, enclosed largest blob)
green=G-(R+B)/2
RIFT=(np.abs(green)<10)&(br>60)&(br<190)&(lstd<6)&LAND
RIFT=ndi.binary_opening(RIFT,np.ones((rr(5),rr(5))))
lbl,n=ndi.label(RIFT)
if n:
    sz=ndi.sum(np.ones_like(lbl),lbl,range(1,n+1)); big=1+int(np.argmax(sz))
    RIFT=(lbl==big) if sz.max()>(rr(15))**2 else np.zeros_like(RIFT)
    RIFT=ndi.binary_closing(RIFT,np.ones((rr(10),rr(10))))
STAMP=ndi.binary_opening((lstd>LSTD)&LAND_ER&~RIFT,np.ones((2,2)))
dens=ndi.uniform_filter(STAMP.astype(np.float32),size=rr(16))
RANGE=(dens>R_TH)&LAND_ER&~RIFT
FOOT=((dens>F_TH)|STAMP)&~RANGE&LAND_ER&~RIFT
OCEAN=((B-R)>15)
# passes flanked by 2 big range segments
BIG=ndi.binary_opening(RANGE,np.ones((rr(3),rr(3)))); rlB,nB=ndi.label(BIG)
if nB:
    bsz=ndi.sum(np.ones_like(rlB),rlB,range(1,nB+1)); BIG=np.isin(rlB,1+np.where(bsz>=(rr(10))**2)[0]); rlB,nB=ndi.label(BIG)
gaps=ndi.binary_closing(BIG,np.ones((rr(12),rr(12))))&~BIG&LAND_ER&~ndi.binary_dilation(OCEAN,np.ones((rr(6),rr(6))))
lab,nn=ndi.label(gaps); PASS=np.zeros_like(LAND)
if nn:
    szs=ndi.sum(np.ones_like(lab),lab,range(1,nn+1))
    for i in [k+1 for k in range(nn) if rr(2)**2<=szs[k]<=(rr(12))**2]:
        g=lab==i
        if len(set(np.unique(rlB[ndi.binary_dilation(g,np.ones((rr(3),rr(3))))&BIG]))-{0})>=2: PASS|=g
# inland lakes (Carrand + great lakes) from flat base
oc=ndi.binary_opening(OCEAN,np.ones((rr(3),rr(3)))); lb,_=ndi.label(oc)
border=set(np.unique(np.concatenate([lb[0],lb[-1],lb[:,0],lb[:,-1]]))); border.discard(0)
LAKES=(~np.isin(lb,list(border)))&oc&~ndi.binary_dilation(RANGE,np.ones((rr(3),rr(3))))
llb,ln=ndi.label(LAKES)
if ln:
    lsz=ndi.sum(np.ones_like(llb),llb,range(1,ln+1)); LAKES=np.isin(llb,1+np.where(lsz>=rr(6)**2)[0])
# annotation (western lake fill + drainage + falls) from annotated sheet
imA=Image.open(ANNO).convert("RGB")
if RF>1: imA=imA.reduce(RF)
aA=np.asarray(imA).astype(np.float32)
if aA.shape[:2]!=a.shape[:2]:
    imA=imA.resize((W0,H0)); aA=np.asarray(imA).astype(np.float32)
Ra,Ga,Ba=aA[:,:,0],aA[:,:,1],aA[:,:,2]
# tight absolute thresholds for SATURATED annotation ink (olive land ~150,167,77 must not match)
red=(Ra>175)&(Ga<105)&(Ba<105)                 # red lake outlines
yel=(Ra>205)&(Ga>195)&(Ba<100)                 # yellow drainage lines
blk=(aA.mean(2)<55)                             # black falls marks
redfill=ndi.binary_fill_holes(ndi.binary_closing(ndi.binary_dilation(red,np.ones((rr(3),rr(3)))),np.ones((rr(6),rr(6)))))&LAND
LAKES=LAKES|(redfill&~ndi.binary_dilation(RANGE,np.ones((rr(3),rr(3)))))
DRAIN=ndi.binary_dilation(yel,np.ones((rr(2),rr(2)))); FALLS=ndi.binary_dilation(blk,np.ones((rr(3),rr(3))))
for nm,mm in [("land",LAND),("ranges",RANGE),("foot",FOOT),("lakes",LAKES),("pass",PASS),("rift",RIFT),("drain",DRAIN),("falls",FALLS)]:
    np.save(f"{OUTM}/lp_{nm}.npy",mm)
base=np.asarray(im).astype(np.uint8); ov=(base*0.5).astype(np.uint8); ov[LAND]=(base[LAND]*0.72).astype(np.uint8)
ov[FOOT]=(232,178,64); ov[RANGE]=(200,40,40); ov[RIFT]=(150,80,180); ov[LAKES]=(40,120,225)
ov[PASS]=(0,220,60); ov[DRAIN]=(0,210,220); ov[FALLS]=(255,255,255); ov[LAND&~ndi.binary_erosion(LAND)]=(20,20,20)
tot=LAND.sum()
fig,ax=plt.subplots(figsize=(15,15*H0/W0+1.2)); ax.imshow(ov); ax.axis('off')
ax.set_title(f"lp — final extraction (flat)  ranges {100*RANGE.sum()/tot:.1f}% · foothills {100*FOOT.sum()/tot:.1f}% · "
  f"passes {int(ndi.label(PASS)[1])} · Riftlands {100*RIFT.sum()/tot:.1f}% · lakes {100*LAKES.sum()/tot:.1f}%   (RF{RF})",fontsize=10)
leg=[("range","#c82828"),("foothill/rough","#e8b240"),("pass","#00dc3c"),("Riftlands","#9650b4"),("lake","#2878e1"),("drainage","#00d2dc"),("falls","#ffffff"),("coast","#141414")]
ax.legend(handles=[mp.Patch(color=c,label=l) for l,c in leg],loc='lower left',fontsize=8,framealpha=0.9)
plt.tight_layout(); plt.savefig(f"{OUTR}/_extraction_lp.png",dpi=105,bbox_inches='tight')
print(f"lp: {H0}x{W0} ranges {100*RANGE.sum()/tot:.1f}% foot {100*FOOT.sum()/tot:.1f}% pass {int(ndi.label(PASS)[1])} rift {100*RIFT.sum()/tot:.1f}% lakes {100*LAKES.sum()/tot:.1f}%")
