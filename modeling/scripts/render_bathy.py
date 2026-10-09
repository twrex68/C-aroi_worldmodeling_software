import sys, json, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
sys.path.insert(0,'.')
from helpers_v11 import *
e=np.load('g9_bathy_v13.npy'); cls=np.load('g9_water_class_v11b.npz')['cls']
LAT,LON=latlon_grids()
cmap=LinearSegmentedColormap.from_list("bath",[
 (0.00,"#08132b"),(0.20,"#12305c"),(0.42,"#1f5b96"),(0.62,"#3e8fc0"),
 (0.78,"#7cc3dc"),(0.90,"#b9e3ea"),(0.955,"#e6f3e0"),(1.0,"#cdd8b0")])
img=np.clip(e,-10600,200)
fig,axes=plt.subplots(3,1,figsize=(20,21),height_ratios=[1.25,1,1])
def deco(ax,t,x0=0,x1=360,y0=-90,y1=90):
    for x in range(0,361,30): ax.axvline(x,color='w',lw=.25,alpha=.25)
    for y in range(-90,91,15): ax.axhline(y,color='w',lw=.25,alpha=.25)
    ax.set_xlim(x0,x1); ax.set_ylim(y0,y1); ax.set_aspect('equal')
    ax.set_title(t,loc='left',fontsize=13,fontweight='bold')
    ax.set_xlabel("longitude °E"); ax.set_ylabel("latitude °N")
ax=axes[0]
im=ax.imshow(img,extent=[0,360,-90,90],origin='upper',cmap=cmap,
             norm=TwoSlopeNorm(vcenter=-3000,vmin=-10600,vmax=200),interpolation='nearest')
ax.contour(np.linspace(0,360,NCOL),np.linspace(90,-90,NROW),e,levels=[-180],colors='#ff2',linewidths=.5)
deco(ax,"Cëaroi v13 ocean floor — yellow = 180 m shelf break · reef-capable 15.98 M sq mi (4.30% of ocean)")
for nm,la,lo in [("Libera Sea (shallow)",-12,18),("east basin (deep)",-12,62),("THE SILL",58.5,70),
                 ("Carrand",30,45),("Riftlands",28,60)]:
    ax.text(lo,la,nm,fontsize=8.5,ha='center',color='#fff',fontweight='bold',
            bbox=dict(fc='#0008',ec='none',pad=1.3))
fig.colorbar(im,ax=ax,fraction=.021,pad=.01,label="depth, m")
ax=axes[1]
ax.imshow(img,extent=[0,360,-90,90],origin='upper',cmap=cmap,
          norm=TwoSlopeNorm(vcenter=-3000,vmin=-10600,vmax=200),interpolation='nearest')
deco(ax,"north — warm-water steering for the four Norway/Scotland coasts",0,360,40,80)
for nm,la,lo in [("L/P fjord coast",50,45),("Maris",60,97),("Sironia",64,338),("Kal Torith",60,212),
                 ("SILL",58.5,70)]:
    ax.text(lo,la,nm,fontsize=8.5,ha='center',color='#fff',fontweight='bold',
            bbox=dict(fc='#0008',ec='none',pad=1.2))
ax=axes[2]
ax.imshow(img,extent=[0,360,-90,90],origin='upper',cmap=cmap,
          norm=TwoSlopeNorm(vcenter=-1500,vmin=-5000,vmax=200),interpolation='nearest')
ax.contour(np.linspace(0,360,NCOL),np.linspace(90,-90,NROW),e,levels=[-60],colors='#f60',linewidths=.6)
deco(ax,"the inter-continental sea — orange = 60 m photic contour (reef line) · Libera shallow, east deep",0,95,-25,0)
fig.suptitle("Cëaroi L3 ocean floor v13 · 2026-09-14",fontsize=15,fontweight='bold',y=.995)
fig.tight_layout(rect=[0,0,1,.985])
fig.savefig('CEAROI_v13_bathymetry.png',dpi=100,facecolor='#f2efe9')
print("wrote CEAROI_v13_bathymetry.png")
