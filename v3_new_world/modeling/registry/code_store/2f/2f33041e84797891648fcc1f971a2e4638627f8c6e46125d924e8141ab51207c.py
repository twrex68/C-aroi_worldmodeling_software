# RF2 REBASELINE COPY (2026-09-16 S1): verbatim logic of lp_lakes_fix.py, paths repointed to local disk because the original RF2 masks were lost with the cloud container.

"""LP freshwater — final rules (author-confirmed):
 R1 Carrand system: the two black falls marks cut ONE channel. Sever the water there; the water still
    connected on the SW side (Carrand Sea + all great lakes joined to it) is one freshwater system;
    the NE side past the falls is sea. Implemented as a LOCAL barrier across that one channel, then
    the normal enclosed-water test — the system loses its only sea outlet and reads as freshwater.
 R2 Everything else: enclosed water (not connected to the open sea) = freshwater; sea-connected = salt.
 R3 Drainage: lakes drain to nearest coast via valleys the erosion pass carves (not drawn here).
 R4 Exception: the western lake joined to the Carrand by the yellow line drains to the Carrand (noted).
No red-fill: red/yellow/black are used only to LOCATE the falls, never to define water extent.
Writes masks/lp_lakes.npy, lp_land.npy, and a fresh/sea check overlay."""
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
Image.MAX_IMAGE_PIXELS=None
U="/sessions/rcw-01ytjbabbpvotnzrqtl68mkv/mnt/Cëaroi Worldbuilding/Review/"
BASE=U+"Lishan and Palantine V2 flat no grid.png"
ANNO=U+"Lishan and Palantine V2 no grid - freshwater lakes, drainage.png"
M="/sessions/rcw-01ytjbabbpvotnzrqtl68mkv/mnt/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf2_baseline"; RF=2
im=Image.open(BASE).convert("RGB")
if RF>1: im=im.reduce(RF)
a=np.asarray(im).astype(np.float32); H0,W0=a.shape[:2]
R,G,B=a[:,:,0],a[:,:,1],a[:,:,2]
rr=lambda px:max(1,int(round(px*W0/4096)))
OCEANc=((B-R)>15)
RANGE=np.load(f"{M}/lp_ranges.npy"); RIFT=np.load(f"{M}/lp_rift.npy")
# locate the two falls marks (pure-black annotation ink, away from mountains)
imA=Image.open(ANNO).convert("RGB")
if RF>1: imA=imA.reduce(RF)
aA=np.asarray(imA).astype(np.float32)
if aA.shape[:2]!=a.shape[:2]:
    imA=imA.resize((W0,H0)); aA=np.asarray(imA).astype(np.float32)
Ra,Ga,Ba=aA[:,:,0],aA[:,:,1],aA[:,:,2]
black=(Ra<55)&(Ga<55)&(Ba<55)&~ndi.binary_dilation(RANGE,np.ones((rr(6),rr(6))))
blbl,bn=ndi.label(ndi.binary_dilation(black,np.ones((rr(2),rr(2)))))
bsz=ndi.sum(np.ones_like(blbl),blbl,range(1,bn+1)); top=1+np.argsort(bsz)[::-1][:2]
falls=np.isin(blbl,top)
yf,xf=[int(v) for v in ndi.center_of_mass(falls)]
print(f"falls channel at (x={xf}, y={yf})")
# R1: local barrier across the one channel = dilate the falls marks just enough to span the neck
barrier=ndi.binary_dilation(falls,np.ones((rr(14),rr(14))))
water_cut=OCEANc & ~barrier
# normal enclosed-water test on the cut field: non-border components = freshwater
oc=ndi.binary_opening(water_cut,np.ones((rr(3),rr(3)))); lb,_=ndi.label(oc)
border=set(np.unique(np.concatenate([lb[0],lb[-1],lb[:,0],lb[:,-1]]))); border.discard(0)
LAKES=(~np.isin(lb,list(border)))&oc
LAKES&=~ndi.binary_dilation(RANGE,np.ones((rr(3),rr(3))))&~ndi.binary_dilation(RIFT,np.ones((rr(3),rr(3))))
llb,ln=ndi.label(LAKES)
lsz=ndi.sum(np.ones_like(llb),llb,range(1,ln+1))
LAKES=np.isin(llb,1+np.where(lsz>=rr(5)**2)[0]) if ln else LAKES
# report the Carrand system size (largest enclosed body)
llb,ln=ndi.label(LAKES); lsz=ndi.sum(np.ones_like(llb),llb,range(1,ln+1))
carr=1+int(np.argmax(lsz)); carr_pct=100*lsz.max()/((~OCEANc)|LAKES).sum()
LAND=(~OCEANc)|LAKES
np.save(f"{M}/lp_lakes.npy",LAKES); np.save(f"{M}/lp_land.npy",LAND)
tot=LAND.sum()
print(f"LP freshwater: {100*LAKES.sum()/tot:.2f}% of land · {ln} bodies · Carrand system {carr_pct:.2f}%")
# overlay: fresh (blue) vs sea (kept out, faint), falls (yellow)
base=np.asarray(im).astype(np.uint8); ov=(base*0.6).astype(np.uint8); ov[LAND]=(base[LAND]*0.82).astype(np.uint8)
sea=OCEANc&~LAKES; ov[sea]=(70,105,150)
ov[LAKES]=(40,120,225); ov[RANGE]=(200,60,40); ov[RIFT]=(150,90,175)
ov[ndi.binary_dilation(falls,np.ones((rr(6),rr(6))))]=(255,235,0)
plt.figure(figsize=(13,13*H0/W0)); plt.imshow(ov); plt.axis('off')
plt.title(f"LP freshwater — falls-channel cut + enclosed rule · fresh {100*LAKES.sum()/tot:.1f}% · Carrand sys {carr_pct:.1f}% · Riftlands dry",fontsize=10)
plt.tight_layout(); plt.savefig("/sessions/rcw-01ytjbabbpvotnzrqtl68mkv/mnt/Cëaroi Worldbuilding/v3_new_world/modeling/intermediates/rf2_baseline/review/_lp_lakes_fixed.png",dpi=100,bbox_inches='tight')
print("saved _lp_lakes_fixed.png")
