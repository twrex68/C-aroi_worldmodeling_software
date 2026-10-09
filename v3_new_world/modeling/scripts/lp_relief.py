"""Lishan & Palantine — graded relief-magnitude field (stamp size proxy for L3 heights).
magnitude = texture density x local-contrast amplitude. Isolated-stamp size cross-check.
Verify northern fjord ranges read LOWER than central ranges (Tyler's note).
"""
from PIL import Image
import numpy as np
from scipy import ndimage as ndi
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
Image.MAX_IMAGE_PIXELS=None
base="/mnt/user-data/uploads/Cëaroi Worldbuilding/Review/Lishan and Palantine V2 no grid.png"
im=Image.open(base).convert("RGB"); a=np.asarray(im).astype(np.float32); H0,W0=a.shape[:2]
R,G,B=a[:,:,0],a[:,:,1],a[:,:,2]; br=a.mean(2)
LAND=~((B-G)>-20)
w=5; m=ndi.uniform_filter(br,w); m2=ndi.uniform_filter(br*br,w)
lstd=np.sqrt(np.clip(m2-m*m,0,None))
TEX=(lstd>9)&LAND
ampF=np.where(TEX,lstd,0)                      # contrast amplitude where textured
K=8; Hc,Wc=H0//K,W0//K
bm=lambda x:x[:Hc*K,:Wc*K].astype(np.float32).reshape(Hc,K,Wc,K).mean((1,3))
dens=bm(TEX); amp=bm(ampF)                     # amp = density-weighted mean contrast
landf=bm(LAND); LANDc=landf>0.6
MTN=np.load("modeling/intermediates/lp_mtn.npy")
RIFT=np.load("modeling/intermediates/lp_rift.npy")
# magnitude per cell: density x amplitude, only in mountain cells, smoothed a touch
rr=lambda px:max(1,round(px*Wc/1024))
mag=ndi.uniform_filter(amp,size=rr(6))*MTN*~RIFT
# normalize 0-1
if mag.max()>0: magn=mag/np.percentile(mag[MTN&~RIFT],98)
magn=np.clip(magn,0,1)
np.save("modeling/intermediates/lp_relief_mag.npy",magn)
# region means to verify north<center
def rmean(gy0,gy1,gx0,gx1):
    s=(MTN&~RIFT); s2=np.zeros_like(s); s2[gy0:gy1,gx0:gx1]=True
    v=magn[s&s2]; return v.mean() if v.size else 0
print("relief magnitude (0-1) by region:")
print(f"  CENTRAL west-arc : {rmean(250,400,200,270):.2f}")
print(f"  CENTRAL SW-diag  : {rmean(400,520,280,360):.2f}")
print(f"  CENTRAL rift-arc : {rmean(260,340,750,860):.2f}")
print(f"  NORTH fjord belt : {rmean(60,170,280,880):.2f}")
# render graded
fig,ax=plt.subplots(figsize=(11,10))
ax.imshow(np.asarray(im.reduce(K))[:Hc,:Wc])
ax.imshow(np.where(MTN&~RIFT,magn,np.nan),cmap='inferno',alpha=0.85,vmin=0,vmax=1)
ax.set_title("relief magnitude (stamp-size proxy): bright=high, dark=low"); ax.axis('off')
plt.tight_layout(); plt.savefig("/tmp/lp_relief.png",dpi=85,bbox_inches='tight')
print("saved /tmp/lp_relief.png")
