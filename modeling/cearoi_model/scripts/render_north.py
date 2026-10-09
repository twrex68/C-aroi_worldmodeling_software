import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
NROW,NCOL=2625,5250
land=np.load("g9_land_v11b.npy"); ocean=~land
depth=np.load("g9_bathy_v13.npy")
LAT=np.linspace(90-90/NROW,-90+90/NROW,NROW)
r0=0; r1=int(np.argmin(abs(LAT-40)))
sub=depth[r0:r1]; sl=land[r0:r1]
fig,ax=plt.subplots(figsize=(19,7.5),dpi=100)
im=ax.imshow(np.where(sl,np.nan,sub),aspect="auto",cmap="Blues_r",vmin=-6400,vmax=0,
             extent=[0,360,40,90])
ax.imshow(np.where(sl,1.0,np.nan),aspect="auto",cmap="gray_r",vmin=0,vmax=1.5,extent=[0,360,40,90])
plt.colorbar(im,ax=ax,shrink=0.85,label="depth (m)")
# the Sill as built
ax.add_patch(plt.Rectangle((60,54),20,9,fill=False,ec="red",lw=2.5))
ax.annotate("the Sill as built\n(crest -427 m)",(70,54),color="red",fontsize=10,weight="bold",
            ha="center",va="top",xytext=(0,-8),textcoords="offset points")
# the three abyssal gateways at 60N
for lo0,lo1,nm in [(219.9,337.2,"GATEWAY 1  117 deg wide, 6,400 m deep"),
                   (108.7,196.9,"GATEWAY 2  88 deg, 6,400 m"),
                   (1.3,78.6,"GATEWAY 3  78 deg, 6,400 m")]:
    ax.annotate("",xy=((lo0+lo1)/2,68),xytext=((lo0+lo1)/2,52),
                arrowprops=dict(arrowstyle="<->",color="orange",lw=3))
    ax.text((lo0+lo1)/2,70,nm,color="orange",fontsize=10,weight="bold",ha="center")
for nm,la,lo in [("Maris",60.7,99.1),("Sironia",59.6,349.9),("Kal Torith",59.7,213.1),
                 ("L/P north",57.0,50.0)]:
    ax.text(lo,la,nm,color="k",fontsize=11,weight="bold",ha="center",
            bbox=dict(fc="white",alpha=0.75,ec="none",pad=1.5))
ax.set_title("Cëaroi's northern ocean is OPEN — there is no enclosed northern sea for the Sill to gate\n"
             "75–79% of every latitude circle from 52°N to 64°N is open water, and the escape routes run to 6,400 m",
             fontsize=13)
ax.set_xlabel("longitude"); ax.set_ylabel("latitude"); ax.set_ylim(40,90)
plt.tight_layout(); plt.savefig("CEAROI_v13_north_gateways.png",dpi=100)
print("ok")
