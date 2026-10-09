import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
NROW,NCOL=2625,5250
land=np.load("g9_land_v11b.npy"); ocean=~land
LAT=np.linspace(90-90/NROW,-90+90/NROW,NROW)
new=np.load("sst_overturning_v14.npz"); old=np.load("sst_feedback_v13.npz")
r1=int(np.argmin(abs(LAT-45)))
fig,axes=plt.subplots(3,1,figsize=(18,16),dpi=95)
for ax,(f,title,cm,vm) in zip(axes,[
    (old["sst"],"v13 — wind-driven only. Coasts −1.2 to +4.0 °C (Labrador-like)","RdYlBu_r",(-2,14)),
    (new["sst"],"v14 — three walled seas with overturning. Coasts +4.4 to +6.7 °C (Norway-like)","RdYlBu_r",(-2,14)),
    (new["dT_overturning"],"the overturning contribution alone (°C)","magma",(0,7))]):
    sub=f[:r1]; sl=land[:r1]
    im=ax.imshow(np.where(sl,np.nan,sub),cmap=cm,vmin=vm[0],vmax=vm[1],extent=[0,360,45,90],aspect="auto")
    ax.imshow(np.where(sl,1.0,np.nan),cmap="gray_r",vmin=0,vmax=1.5,extent=[0,360,45,90],aspect="auto")
    plt.colorbar(im,ax=ax,shrink=0.9,label="°C")
    for lo in (35,115,180,250,310,30): ax.axvline(lo,color="k",lw=0.9,ls=":",alpha=0.6)
    ax.axhline(56,color="k",lw=1.1,ls="--",alpha=0.7)
    for nm,la,lo in [("Maris",63,99),("Sironia",62,349),("Kal Torith",62,213),("L/P north",57,50)]:
        ax.text(lo,la,nm,fontsize=10,weight="bold",ha="center",
                bbox=dict(fc="white",alpha=0.8,ec="none",pad=1.5))
    ax.set_title(title,fontsize=13); ax.set_xlabel("longitude"); ax.set_ylabel("latitude")
plt.tight_layout(); plt.savefig("CEAROI_v14_north_sst.png",dpi=95)
print("ok")
