import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.colors as mc
NY,NX=120,256; lat=84.375-(np.arange(NY)+0.5)*(168.75/NY); lon=(np.arange(NX)+0.5)*(360/NX)
land=np.load("modeling/intermediates/l1_land_grid.npy")
P=np.load("modeling/climate/l6_precip_annual.npy")
PN=np.load("modeling/climate/l6_precip_N.npy"); PS=np.load("modeling/climate/l6_precip_S.npy")
elev=np.load("modeling/intermediates/l3_elevation.npy")
ext=[0,360,-84.375,84.375]
# coastline
from scipy.ndimage import binary_erosion
coast=land & ~binary_erosion(land)
fig,ax=plt.subplots(3,1,figsize=(13,15))
# 1 annual precip
cmap=mc.LinearSegmentedColormap.from_list("p",["#c9a24b","#e8d18a","#d9e88a","#7ec850","#2e8b3d","#1f6f8b","#123f8b"])
Pl=np.where(land,P,np.nan)
im=ax[0].imshow(Pl,extent=ext,origin='upper',cmap=cmap,vmin=0,vmax=2500,aspect='auto')
ax[0].imshow(np.where(~land,0.0,np.nan),extent=ext,origin='upper',cmap=mc.ListedColormap(['#cfe3ee']),aspect='auto')
ax[0].imshow(np.where(coast,1,np.nan),extent=ext,origin='upper',cmap=mc.ListedColormap(['k']),aspect='auto')
plt.colorbar(im,ax=ax[0],label="mm/yr",shrink=.8); ax[0].set_title("L6 Annual precipitation (land), mm/yr")
for L in [0,21.3,-21.3,25.3,-25.3,58,-58]: ax[0].axhline(L,color='k',lw=.3,ls=':')
# 2 aridity classes
Th=np.load("modeling/climate/l45_T_lat.npy"); lh=np.load("modeling/climate/l45_lat.npy")
T=np.repeat(np.interp(lat,lh,Th)[:,None],NX,1)
cls=np.full((NY,NX),np.nan)
cls[land&(P<250)&(T>10)]=0      # hot/warm desert
cls[land&(P<250)&(T<=10)]=1     # cold desert/tundra
cls[land&(P>=250)&(P<600)&(T>10)]=2  # savannah/steppe (warm semi-arid)
cls[land&(P>=250)&(P<600)&(T<=10)]=3 # cold steppe/boreal-dry
cls[land&(P>=600)&(T>16)]=4     # tropical/warm humid
cls[land&(P>=600)&(T>3)&(T<=16)]=5 # comfortable temperate
cls[land&(P>=600)&(T<=3)]=6     # cool wet (boreal/subpolar)
cols=['#d98c3a','#d7c9b0','#e0d060','#bcae72','#146b2f','#4fae4f','#2c6f9e']
labs=['hot/warm desert','cold desert/tundra','warm savannah/steppe','cold steppe','tropical humid','comfortable temperate','cool-wet boreal']
im2=ax[1].imshow(cls,extent=ext,origin='upper',cmap=mc.ListedColormap(cols),vmin=-.5,vmax=6.5,aspect='auto')
ax[1].imshow(np.where(~land,0.0,np.nan),extent=ext,origin='upper',cmap=mc.ListedColormap(['#cfe3ee']),aspect='auto')
cb=plt.colorbar(im2,ax=ax[1],ticks=range(7),shrink=.8); cb.ax.set_yticklabels(labs)
ax[1].set_title("L6 climate-zone preview (precip x temperature)")
# 3 monsoon effect: S-summer minus N-summer (seasonality)
seas=np.where(land,PS-PN,np.nan)
im3=ax[2].imshow(seas,extent=ext,origin='upper',cmap='RdBu',vmin=-800,vmax=800,aspect='auto')
ax[2].imshow(np.where(~land,0.0,np.nan),extent=ext,origin='upper',cmap=mc.ListedColormap(['#eeeeee']),aspect='auto')
plt.colorbar(im3,ax=ax[2],label="S-summer − N-summer (mm)",shrink=.8)
ax[2].set_title("Seasonality (red=S-summer-wet, blue=N-summer-wet) — monsoon signature")
for a in ax: a.set_xlabel("longitude"); a.set_ylabel("latitude")
plt.tight_layout(); plt.savefig("/tmp/l6_precip_map.png",dpi=95); print("saved")
