"""L3 topography + bathymetry v2 (corrected features + Tyler ocean spec).
Land: plains/foothills/ranges (crest ∝ belt thickness, collision boost) + Riftlands + hotspots.
Ocean: broad slow shelves, varied abyssal (target mean 2-5% deeper than Earth 3688 -> ~3760-3870),
2-3 trenches 5-10% deeper than Earth's 10935 (~11500-12000), mid-ocean ridges, shallow warm
Libera Sea (W between L/P & U/A), island-arc back-basins, tropical reef shelves. Ceiling 8011 m."""
import numpy as np, json
from scipy import ndimage as ndi
comp=np.load("modeling/intermediates/global_feature_hires.npy"); Hh,Ww=comp.shape
TYPE=np.load("modeling/intermediates/l2_type.npy")
volc=json.load(open("modeling/intermediates/l2_volcanics.json"))
OCEAN=(comp==0); LAND=~OCEAN; RANGE=(comp==3); FOOT=(comp==2); LAKE=(comp==4); RIFT=(comp==5)
CEIL=8011.0
rng=np.random.RandomState(42)
def lon(c): return c/Ww*360
def lat(r): return 84.375-r/Hh*168.75
LON=np.tile(np.arange(Ww),(Hh,1))/Ww*360; LAT=84.375-np.tile(np.arange(Hh),(Ww,1)).T/Hh*168.75

elev=np.full((Hh,Ww),np.nan,np.float32)
# ---------- LAND ----------
din=ndi.distance_transform_edt(LAND)
base=120+np.clip(din*16,0,750)
land_e=base.copy()
land_e=np.where(FOOT, base+np.clip(din*22,300,1700), land_e)
rth=ndi.distance_transform_edt(RANGE)
nth=np.clip(rth/max(np.percentile(rth[RANGE],95),1),0,1) if RANGE.any() else rth
tf=np.where(TYPE==2,0.92,1.0)          # collision 1.0, arc 0.92
crest=CEIL*(0.45+0.55*nth)*tf
land_e=np.where(RANGE, np.maximum(base,crest), land_e)
land_e=np.clip(land_e,None,CEIL)
land_e=np.where(RIFT,450.0,land_e)
land_e=np.where(LAKE,300.0,land_e)
for h in volc["hotspots"]:
    cx=int(h["lon"]/360*Ww); cy=int((84.375-h["lat"])/168.75*Hh)
    yy,xx=np.ogrid[:Hh,:Ww]; d=np.sqrt((xx-cx)**2+(yy-cy)**2)
    land_e=np.where((d<6)&LAND, np.maximum(land_e,300+2600*np.exp(-(d/4)**2)),land_e)
elev=np.where(LAND,land_e,elev)

# ---------- OCEAN ----------
doc=ndi.distance_transform_edt(OCEAN)
# varied abyssal base via smoothed noise
noise=ndi.gaussian_filter(rng.randn(Hh,Ww),sigma=6)
noise=(noise-noise.mean())/noise.std()
abyssal=-5680 + noise*1600
# broad slow shelf then slope
shelf=np.where(doc<=4, -40-doc*70, np.where(doc<=11, -320-(doc-4)*640, abyssal))
bath=np.minimum(shelf,abyssal) if False else shelf
bath=np.where(doc>11, abyssal, shelf)
# mid-ocean ridges: SINUOUS swells (centerline meanders with latitude) + crest noise
import numpy as _np
for (loncen,lat0,lat1,wid,amp,wl,ph) in [(118,-30,55,5,9,42,0.3),(293,-45,42,5,8,52,1.1),
                                          (208,-60,18,4,7,46,2.0),(35,-58,-12,4,6,34,0.7)]:
    cl=loncen+amp*np.sin((LAT-lat0)/wl*2*np.pi+ph)+3*np.sin((LAT-lat0)/13*2*np.pi)
    dist=np.abs(((LON-cl+180)%360)-180)
    band=(dist<wid)&(LAT>lat0)&(LAT<lat1)&OCEAN&(doc>8)
    crestr=-2650+(wid-dist)*75 + noise*250     # slight crest roughness
    bath=np.where(band, np.maximum(bath, crestr), bath)
# Libera Sea: shallow warm shelf sea (natural elliptical falloff), W between LP(N) & U/A(S)
rlib=np.sqrt(((((LON-20+180)%360)-180)/25.0)**2 + ((LAT-4)/18.0)**2)
libwob=rlib + 0.10*np.sin(LAT/4.0) + 0.08*ndi.gaussian_filter(rng.randn(Hh,Ww),4)
libera=OCEAN&(libwob<1.15)
lib_depth=np.clip(-110 - libwob*430 - doc*12, -720, -85)
bath=np.where(libera, np.maximum(bath, lib_depth), bath)
# island-arc back-arc basins: near arcs but between islands slightly deeper than open shelf; leave abyssal
# tropical reef shelves: shallow shelf within 23.5 deg get reef flag (elev ~ -20..-60) - mark as class later
reef=OCEAN&(doc<=3)&(np.abs(LAT)<24)
bath=np.where(reef, np.clip(bath,-70,-10), bath)
# 3 deep trenches at chosen arcs (ocean side): 11500-12000 m
arc=(TYPE==2)
arc_oc=ndi.binary_dilation(arc,np.ones((5,5)))&OCEAN&(doc<=5)
al,an=ndi.label(arc_oc); asz=ndi.sum(np.ones_like(al),al,range(1,an+1)) if an else np.array([])
big=[i+1 for i in range(an) if asz[i]>=8]
big=sorted(big,key=lambda i:-asz[i-1])[:3]
depths=[-12000,-11800,-11500]
for k,i in enumerate(big):
    tr=ndi.binary_dilation(al==i,np.ones((3,3)))&OCEAN
    bath=np.where(tr, depths[k], bath)
bath=np.clip(bath,-12000,-8)
elev=np.where(OCEAN,bath,elev)

# stats
oc=elev[OCEAN]; ld=elev[LAND]
mean_depth=-oc.mean()
print(f"OCEAN mean depth {mean_depth:.0f} m (Earth 3688; target 3760-3870) | deepest {oc.min():.0f} m (Earth -10935; target -11500..-12000)")
print(f"LAND mean {ld.mean():.0f} m  max {ld.max():.0f}  >3000m {100*(ld>3000).mean():.0f}%")
np.save("modeling/intermediates/l3_elevation_hires.npy",elev)
CY,CX=120,256; Kx=Ww//CX; Ky=Hh//CY
np.save("modeling/intermediates/l3_elevation.npy",elev[:Ky*CY,:Kx*CX].reshape(CY,Ky,CX,Kx).mean((1,3)).astype(np.float32))
# render
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, matplotlib.colors as mc
terr=mc.LinearSegmentedColormap.from_list("t",[(0,"#05204a"),(0.30,"#1f6aa5"),(0.44,"#7fbfe0"),
 (0.49,"#cfeaf5"),(0.5,"#2e6b3f"),(0.60,"#7bb661"),(0.72,"#d8c471"),(0.85,"#a9744f"),(1,"#fff")])
norm=mc.TwoSlopeNorm(vmin=-12000,vcenter=0,vmax=8011)
plt.figure(figsize=(17,8.5)); im=plt.imshow(elev,cmap=terr,norm=norm,extent=[0,360,-84.375,84.375])
plt.colorbar(im,fraction=0.03,label="m"); plt.title("Cëaroi v3 — L3 topography + bathymetry v2")
plt.xlabel("lon E"); plt.ylabel("lat"); plt.tight_layout(); plt.savefig("/tmp/l3_v2.png",dpi=95)
print("saved /tmp/l3_v2.png")
