import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
MR,MC=656,1312
D=np.load("north_geometry_proposals_v13.npz")
land=D["land"]; LAT=np.linspace(90-90/MR,-90+90/MR,MR); LON=np.linspace(0,360,MC,endpoint=False)
from PIL import Image
d0=np.asarray(Image.fromarray(np.load("g9_bathy_v13.npy").astype(np.float32),mode="F").resize((MC,MR),Image.BOX),np.float64)
r1=int(np.argmin(abs(LAT-48)))
panels=[(d0,"P0  as built — nothing enclosed, gateways to 6,400 m","+0 °C"),
        (D["depth_P1"],"P1  full polar ring, crest −600 m — 39.5 M sq mi enclosed","+1.3 °C"),
        (D["depth_P2"],"P2  compact Marisian Sea, crest −600 m — 8.7 M sq mi","+6.2 °C"),
        (D["depth_P3"],"P3  same basin, walls shoaled to −40 m (islands) — MAP CHANGES","+6.0 °C")]
fig,axes=plt.subplots(4,1,figsize=(18,21),dpi=95)
for ax,(dd,title,warm) in zip(axes,panels):
    sub=dd[:r1]; sl=land[:r1]
    im=ax.imshow(np.where(sl,np.nan,sub),cmap="Blues_r",vmin=-6400,vmax=0,extent=[0,360,48,90],aspect="auto")
    ax.imshow(np.where(sl,1.0,np.nan),cmap="gray_r",vmin=0,vmax=1.5,extent=[0,360,48,90],aspect="auto")
    plt.colorbar(im,ax=ax,shrink=0.9,label="depth m")
    for nm,la,lo in [("Maris",62,99),("Sironia",61,349),("Kal Torith",61,213),("L/P north",56,50)]:
        ax.text(lo,la,nm,fontsize=10,weight="bold",ha="center",
                bbox=dict(fc="white",alpha=0.8,ec="none",pad=1.5))
    ax.set_title("%s        basin-mean warming %s"%(title,warm),fontsize=13)
    ax.set_xlabel("longitude"); ax.set_ylabel("latitude")
plt.tight_layout(); plt.savefig("CEAROI_v13_north_proposals.png",dpi=95)
print("ok")
