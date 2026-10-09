import sys, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
sys.path.insert(0,'.')
from helpers_v11 import *
FT=0.3048
e=np.load('g9_elev_v13.npz')['elev']; G=np.load('l3_glyphs_v13.npz')
land=np.load('g9_land_v11b.npy'); LAT,LON=latlon_grids()
cmap=LinearSegmentedColormap.from_list("t",[
 (0.00,"#08132b"),(0.28,"#1b4a7e"),(0.44,"#4f96c4"),(0.495,"#bfe0ea"),
 (0.505,"#2f6b2f"),(0.56,"#7fa23f"),(0.66,"#d8c86a"),(0.78,"#a9713e"),
 (0.90,"#8d5a4a"),(0.97,"#d8d2cc"),(1.0,"#ffffff")])
fig,axes=plt.subplots(3,1,figsize=(20,22),height_ratios=[1.3,1,1])
def deco(ax,t,x0=0,x1=360,y0=-90,y1=90):
    for x in range(0,361,30): ax.axvline(x,color='k',lw=.25,alpha=.2)
    for y in range(-90,91,15): ax.axhline(y,color='k',lw=.25,alpha=.2)
    ax.set_xlim(x0,x1); ax.set_ylim(y0,y1); ax.set_aspect('equal')
    ax.set_title(t,loc='left',fontsize=13,fontweight='bold')
    ax.set_xlabel("longitude °E"); ax.set_ylabel("latitude °N")
ax=axes[0]
im=ax.imshow(e/FT,extent=[0,360,-90,90],origin='upper',cmap=cmap,
   norm=TwoSlopeNorm(vcenter=0,vmin=-34811,vmax=27055),interpolation='nearest')
deco(ax,"Cëaroi L3 v13 — full relief · peak 27,055 ft against the 28,733 ft illiriac ceiling")
for nm,la,lo in [("Carrand",30,45),("Riftlands",28,60),("Libera Sea",-12,18),
                 ("ice dome",-76,60),("THE SILL",58.5,70)]:
    ax.text(lo,la,nm,fontsize=8.5,ha='center',color='#fff',fontweight='bold',
            bbox=dict(fc='#0009',ec='none',pad=1.2))
fig.colorbar(im,ax=ax,fraction=.021,pad=.01,label="elevation, ft")
ax=axes[1]
C=np.zeros(land.shape+(3,),float); C[...]=np.array([.82,.88,.92])
C[land]=np.array([.88,.88,.82])
C[G["ROUGH"]&land]=np.array([.82,.72,.45])
C[G["RANGE"]&land]=np.array([.55,.35,.28])
C[G["PASS"]&land]=np.array([.95,.55,.15])
ax.imshow(C,extent=[0,360,-90,90],origin='upper',interpolation='nearest')
deco(ax,"terrain classes from the drawn glyphs — brown = range · orange = pass · tan = rough/foothill")
ax=axes[2]
ax.imshow(e/FT,extent=[0,360,-90,90],origin='upper',cmap=cmap,
   norm=TwoSlopeNorm(vcenter=0,vmin=-6000,vmax=20000),interpolation='nearest')
deco(ax,"Lishan / Palantine — the Carrand basin, the Riftlands, and the collision ranges",0,95,0,70)
fig.suptitle("Cëaroi L3 land topography v13 · illiriac rock · 2026-09-14",fontsize=15,fontweight='bold',y=.995)
fig.tight_layout(rect=[0,0,1,.985])
fig.savefig('CEAROI_v13_topography.png',dpi=100,facecolor='#f2efe9')
print("wrote CEAROI_v13_topography.png")
