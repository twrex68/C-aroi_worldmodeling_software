"""render_v11_map.py -- stitched world map of the v11 mask for author review.

Panel 1: v11 land with graticule, continent labels, the two reported collisions ringed,
         and the Austral pinch marked.
Panel 2: change map against v10 -- green = land added in v11, red = land removed.
"""
import sys, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
from scipy import ndimage
sys.path.insert(0,'.')
from helpers_v11 import *

v11=np.load('g9_land_v11.npy')
v10=np.load('/mnt/user-data/uploads/Cëaroi Worldbuilding/reference/data-archive/v12/g9_land_v10.npy')
rep=json.load(open('build_v11_report.json'))

LABELS=[("Lishan",  28, 22),("Palantine", 20, 58),("Carrand Sea", 30, 41),
        ("Ulthwain",-28, 18),("Arisca",   -27, 48),("Riftlands", 34, 63),
        ("Alturëasia",-8,122),("Kal Ushar",30,130),("Kethara",  16,196),
        ("Karas Guran",8,285),("Ela Tarëm",-6,343),("Maris",     60, 95),
        ("Kal Torith",60,210),("Sironia",  66,352),("Polnaria", -76, 60)]

def base(ax,title):
    ax.set_xlim(0,360); ax.set_ylim(-90,90); ax.set_aspect('equal')
    for x in range(0,361,30): ax.axvline(x,color='k',lw=.3,alpha=.25)
    for y in range(-90,91,15): ax.axhline(y,color='k',lw=.3,alpha=.25)
    ax.axhline(51.43,color='#b35',lw=.9,ls='--',alpha=.8)
    ax.axhline(-51.43,color='#b35',lw=.9,ls='--',alpha=.8)
    ax.set_xticks(range(0,361,30)); ax.set_yticks(range(-90,91,30))
    ax.set_xlabel("longitude °E"); ax.set_ylabel("latitude °N")
    ax.set_title(title,loc='left',fontsize=13,fontweight='bold')

ext=[0,360,-90,90]
fig,axes=plt.subplots(2,1,figsize=(20,19))

ax=axes[0]
img=np.zeros(v11.shape+(3,),float); img[...]= np.array([0.82,0.88,0.92])
img[v11]=np.array([0.70,0.78,0.50])
ax.imshow(img,extent=ext,origin='upper',interpolation='nearest')
base(ax,"Cëaroi — v11 land mask  ·  %d cells  ·  land fraction %.4f"%(v11.sum(),v11.mean()))
for name,la,lo in LABELS:
    ax.text(lo,la,name,fontsize=9,ha='center',va='center',
            fontweight='bold',color='#222',
            bbox=dict(fc='white',ec='none',alpha=.55,pad=1.2))
for c in rep["collisions"]:
    la=sum(c["lat"])/2; lo=sum(c["lon"])/2
    w=abs(c["lon"][1]-c["lon"][0])+9; h=abs(c["lat"][1]-c["lat"][0])+9
    ax.add_patch(Ellipse((lo,la),w,h,fill=False,ec='#d11',lw=2.2))
    ax.text(lo,la+h/2+2.5,"COLLISION",color='#d11',fontsize=8,ha='center',fontweight='bold')
ax.plot([38.5,38.5],[-65.3,-56.0],color='#06c',lw=2.5)
ax.text(44,-60.5,"Austral pinch 38.5°E\n≈1,047 mi (canon 939)",color="#06c",fontsize=8,va="center")
ax.text(363,51.43,"+51.43° belt",color='#b35',fontsize=8,va='center',rotation=90)

ax=axes[1]
add=v11&~v10; rem=v10&~v11; keep=v11&v10
img=np.zeros(v11.shape+(3,),float); img[...]=np.array([0.94,0.95,0.96])
img[keep]=np.array([0.78,0.80,0.78])
img[rem]=np.array([0.85,0.25,0.25])
img[add]=np.array([0.15,0.60,0.25])
ax.imshow(img,extent=ext,origin='upper',interpolation='nearest')
base(ax,"change vs v10  ·  added %d (green)  ·  removed %d (red)  ·  unchanged %d (grey)"
        %(add.sum(),rem.sum(),keep.sum()))
for name,la,lo in LABELS:
    ax.text(lo,la,name,fontsize=8,ha='center',va='center',color='#111',
            bbox=dict(fc='white',ec='none',alpha=.6,pad=1.0))

fig.suptitle("Cëaroi v11 mask — built from registered reference art, anchored to CEAROI_L7_koppen_v2  ·  2026-09-14",
             fontsize=15,fontweight='bold',y=0.995)
fig.tight_layout(rect=[0,0,1,0.985])
fig.savefig('CEAROI_v11_world_review.png',dpi=110,facecolor='#f2efe9')
print("wrote CEAROI_v11_world_review.png")
print("added %d  removed %d  net %+d"%(add.sum(),rem.sum(),int(v11.sum())-int(v10.sum())))
