"""render_v11a.py -- review figure for v11a: Sironia clearance + the L/P freshwater system."""
import sys, json
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
sys.path.insert(0,'.')
from helpers_v11 import *
land=np.load('g9_land_v11a.npy'); cls=np.load('g9_water_class_v11a.npz')['cls']
rep=json.load(open('build_v11a_report.json'))
C_LAND=np.array([.70,.78,.50]); C_OCEAN=np.array([.78,.85,.90])
C_FRESH=np.array([.25,.55,.85]); C_FALL=np.array([.95,.45,.10])
def rgb(sub):
    img=np.zeros(sub.shape+(3,),float)
    img[sub==0]=C_LAND; img[sub==1]=C_OCEAN; img[sub==2]=C_FRESH; img[sub==3]=C_FALL
    return img
def win(la0,la1,lo0,lo1):
    """Latitude/longitude window of the class raster, seam-aware."""
    r0,r1=int(row_of_lat(la1)),int(row_of_lat(la0))
    c0,c1=int(col_of_lon(lo0)),int(col_of_lon(lo1))
    if c1<=c0:                      # window crosses 0/360
        sub=np.concatenate([cls[r0:r1,c0:],cls[r0:r1,:c1]],axis=1)
    else:
        sub=cls[r0:r1,c0:c1]
    return sub,[lo0,lo1,la0,la1]
fig=plt.figure(figsize=(19,17))
gs=fig.add_gridspec(3,2,height_ratios=[1.05,1.25,1.25],hspace=.22,wspace=.13)

ax=fig.add_subplot(gs[0,:])
ax.imshow(rgb(cls),extent=[0,360,-90,90],origin='upper',interpolation='nearest')
for x in range(0,361,30): ax.axvline(x,color='k',lw=.3,alpha=.2)
for y in range(-90,91,15): ax.axhline(y,color='k',lw=.3,alpha=.2)
ax.axhline(51.43,color='#b35',lw=.8,ls='--',alpha=.7); ax.axhline(-51.43,color='#b35',lw=.8,ls='--',alpha=.7)
ax.set_xlim(0,360); ax.set_ylim(-90,90); ax.set_aspect('equal')
ax.set_xticks(range(0,361,30)); ax.set_yticks(range(-90,91,30))
ax.set_title("v11a — Sironia moved west %.2f° for 100-mile L/P clearance · freshwater system classified"
             %rep['sironia']['shift_deg'],loc='left',fontsize=12,fontweight='bold')
for nm,la,lo in [("Sironia",68,338),("Lishan",28,22),("Palantine",20,58),("Carrand",30,45),
                 ("Ulthwain",-28,18),("Arisca",-27,48),("Alturëasia",-8,122),("Kal Ushar",30,130),
                 ("Kethara",16,196),("Karas Guran",8,285),("Ela Tarëm",-6,343),("Maris",60,95),
                 ("Kal Torith",60,210),("Polnaria",-76,60)]:
    ax.text(lo,la,nm,fontsize=8,ha='center',va='center',fontweight='bold',
            bbox=dict(fc='white',ec='none',alpha=.55,pad=1.1))
ax.add_patch(Rectangle((320,46),62,34,fill=False,ec='#d11',lw=1.8))
ax.add_patch(Rectangle((10,5),75,50,fill=False,ec='#06c',lw=1.8))

ax=fig.add_subplot(gs[1,:])
sub,ext=win(44,80,315,30)
ax.imshow(rgb(sub),extent=[315,390,44,80],origin='upper',interpolation='nearest')
for x in range(315,391,5): ax.axvline(x,color='k',lw=.3,alpha=.25)
for y in range(45,81,5): ax.axhline(y,color='k',lw=.3,alpha=.25)
ax.set_xticks(range(315,391,10)); ax.set_xticklabels([str(v%360) for v in range(315,391,10)])
ax.set_aspect('equal')
ax.set_title("Sironia after the move — minimum separation from L/P %.1f mi (was 0; target 100)"
             %rep['sironia']['separation_mi'],loc='left',fontsize=12,fontweight='bold',color='#d11')
ax.text(340,72,"SIRONIA",fontsize=12,fontweight='bold',ha='center',
        bbox=dict(fc='white',ec='none',alpha=.6))
ax.text(378,56,"Lishan /\nPalantine",fontsize=10,fontweight='bold',ha='center',
        bbox=dict(fc='white',ec='none',alpha=.6))

ax=fig.add_subplot(gs[2,:])
sub,ext=win(5,52,15,85)
ax.imshow(rgb(sub),extent=[15,85,5,52],origin='upper',interpolation='nearest')
for x in range(15,86,5): ax.axvline(x,color='k',lw=.3,alpha=.25)
for y in range(5,53,5): ax.axhline(y,color='k',lw=.3,alpha=.25)
ax.set_aspect('equal')
ax.set_title("Lishan / Palantine freshwater system — blue = fresh, orange = falls reach (brackish → sea)",
             loc='left',fontsize=12,fontweight='bold')
ann=[("Carrand Sea\n1.69 M sq mi",29.0,45.0),("northern great lakes\n(same body)",46.5,37.0),
     ("lake 4\n0.068",32.8,27.4),("lake 5\n0.059",13.7,47.6),("lake 6\n0.068",35.9,72.7),
     ("Riftlands\n(land, −800 ft)",28.3,60.5)]
for t,la,lo in ann:
    ax.text(lo,la,t,fontsize=8.5,ha='center',va='center',fontweight='bold',
            bbox=dict(fc='white',ec='#456',alpha=.8,pad=1.6))
ax.annotate("",xy=(36.5,34.0),xytext=(30.5,33.0),arrowprops=dict(arrowstyle='-|>',color='#d60',lw=2.4))
ax.text(33.0,35.6,"4 → Carrand",fontsize=8.5,color='#d60',fontweight='bold',ha='center')
ax.annotate("",xy=(53.5,43.5),xytext=(57.5,43.5),arrowprops=dict(arrowstyle='-|>',color='#d60',lw=2.4))
ax.text(59.0,44.0,"FALLS → sea",fontsize=9,color='#d60',fontweight='bold',ha='center')
for a in fig.axes: a.set_xlabel("longitude °E",fontsize=9); a.set_ylabel("latitude °N",fontsize=9)
fig.suptitle("Cëaroi v11a — Sironia clearance and the Lishan/Palantine freshwater system · 2026-09-14",
             fontsize=15,fontweight='bold',y=.995)
fig.savefig('CEAROI_v11a_review.png',dpi=105,facecolor='#f2efe9',bbox_inches='tight')
print("wrote CEAROI_v11a_review.png")
