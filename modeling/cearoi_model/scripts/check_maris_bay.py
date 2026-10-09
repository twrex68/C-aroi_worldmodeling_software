import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
NROW,NCOL=2625,5250
land=np.load("g9_land_v11b.npy")
depth=np.load("g9_bathy_v13.npy")
LAT=np.linspace(90-90/NROW,-90+90/NROW,NROW); LON=np.linspace(0,360,NCOL,endpoint=False)
r0=int(np.argmin(abs(LAT-80))); r1=int(np.argmin(abs(LAT-50)))
c0=int(np.argmin(abs(LON-55)));  c1=int(np.argmin(abs(LON-115)))
sl=land[r0:r1,c0:c1]; sd=depth[r0:r1,c0:c1]
fig,ax=plt.subplots(figsize=(13,9),dpi=110)
im=ax.imshow(np.where(sl,np.nan,sd),cmap="Blues_r",vmin=-6400,vmax=0,
             extent=[55,115,50,80],aspect="auto")
ax.imshow(np.where(sl,1.0,np.nan),cmap="gray_r",vmin=0,vmax=1.5,extent=[55,115,50,80],aspect="auto")
plt.colorbar(im,ax=ax,shrink=0.8,label="depth m")
ax.add_patch(plt.Rectangle((60,54),20,9,fill=False,ec="red",lw=2))
ax.text(70,53.5,"Sill as built",color="red",ha="center",va="top",weight="bold")
for nm,la,lo in [("bay centre (art)",67.5,86.9),("crescent N (art)",62.7,83.9),
                 ("crescent mid (art)",68.0,74.0),("crescent S (art)",74.1,89.0)]:
    ax.plot([lo],[la],"x",color="magenta",ms=12,mew=3)
    ax.text(lo+0.7,la,nm,color="magenta",fontsize=9,weight="bold")
ax.set_title("v11b mask around Maris — is the crescent island from the art present?")
ax.set_xlabel("longitude"); ax.set_ylabel("latitude")
plt.tight_layout(); plt.savefig("check_maris_bay.png",dpi=110)
print("ok")
