import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
NROW,NCOL=2625,5250
land=np.load("g9_land_v11b.npy"); ocean=~land
A=np.load("l4_thermocline_v13.npz");  B=np.load("l4_thermocline_v13b.npz")
LAT=np.linspace(90-90/NROW,-90+90/NROW,NROW)
COASTS=[("L/P north fjord",56.5,54.0),("Maris",62.0,95.0),("Sironia",61.0,347.0),("Kal Torith",61.0,212.0)]
fig,axes=plt.subplots(2,1,figsize=(19,15),dpi=100)
for ax,(D,tag) in zip(axes,[(A,"v13a  psi=0 on all land (island rule NOT applied)"),
                            (B,"v13b  ISLAND RULE applied")]):
    h=D["h"].astype(float); out=D["outcrop"]
    disp=np.where(ocean&~out,h,np.nan)
    im=ax.imshow(disp,aspect="auto",cmap="viridis",vmin=100,vmax=800,extent=[0,360,-90,90])
    ax.imshow(np.where(out,1.0,np.nan),aspect="auto",cmap="autumn",vmin=0,vmax=1.6,
              extent=[0,360,-90,90],alpha=0.85)
    ax.imshow(np.where(land,1.0,np.nan),aspect="auto",cmap="gray_r",vmin=0,vmax=1.5,
              extent=[0,360,-90,90])
    plt.colorbar(im,ax=ax,shrink=0.8,label="warm-layer thickness h (m)")
    for nm,la,lo in COASTS:
        ax.plot([lo],[la],"o",ms=9,mfc="none",mec="cyan",mew=2)
        ax.annotate(nm,(lo,la),color="cyan",fontsize=10,xytext=(6,8),
                    textcoords="offset points",weight="bold")
    ax.axhline(0,color="w",lw=0.4,alpha=0.4)
    ax.set_title(tag+"    — orange = OUTCROP, the warm layer has surfaced",fontsize=13)
    ax.set_xlabel("longitude"); ax.set_ylabel("latitude")
plt.tight_layout(); plt.savefig("CEAROI_v13_thermocline.png",dpi=100)
print("wrote CEAROI_v13_thermocline.png")
