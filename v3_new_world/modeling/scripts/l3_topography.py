"""L3 topography + first-pass bathymetry on the hires grid (1024x481), then downsample.
Land elevation: base + interior rise + foothills + ranges (crest ∝ belt thickness = stamp-size
proxy, so thin northern belts are lower; type factors for collision/arc/hotspot). Riftlands =
flat plain with deep Sil crater cuts. Bathymetry: shelf/slope/abyssal + trenches by arcs.
Ceiling 8,011 m. Heights in metres."""
import numpy as np, json
from scipy import ndimage as ndi
comp=np.load("modeling/intermediates/global_feature_hires.npy"); Hh,Ww=comp.shape
TYPE=np.load("modeling/intermediates/l2_type.npy")
volc=json.load(open("modeling/intermediates/l2_volcanics.json"))
OCEAN=(comp==0); LAND=~OCEAN; RANGE=(comp==3); FOOT=(comp==2); LAKE=(comp==4); RIFT=(comp==5)
CEIL=8011.0
elev=np.full((Hh,Ww),np.nan,np.float32)

# ---- LAND ----
# base + gentle interior rise (distance from coast)
din=ndi.distance_transform_edt(LAND)
base=120 + np.clip(din*18,0,700)          # up to ~800 m interior plains
land_e=base.copy()
# foothills: add rolling relief
land_e=np.where(FOOT, base+ np.clip(din*25,300,1600), land_e)
# ranges: crest scales with belt thickness (distance to range edge) -> thin belts lower
rth=ndi.distance_transform_edt(RANGE)     # thickness proxy (px to range edge)
if rth.max()>0:
    nth=rth/np.percentile(rth[RANGE],96)  # normalize to ~1 at thick cores
    nth=np.clip(nth,0,1)
# type factor
tf=np.ones((Hh,Ww),np.float32)
tf[TYPE==2]=0.9    # volcanic arc slightly lower crest but volcanic
crest = CEIL*(0.40+0.60*nth)*tf           # crest 40-100% of ceiling by thickness
land_e=np.where(RANGE, np.maximum(base, crest), land_e)
land_e=np.clip(land_e,None,CEIL)
# Riftlands: flat cracked plain ~450 m (canon: not below sea level)
land_e=np.where(RIFT, 450.0, land_e)
# lakes: surface a bit above sea level (inland), set 300 m placeholder (refine at L8)
land_e=np.where(LAKE, 300.0, land_e)
# hotspots: raise a small peak cluster at each placed hotspot (few cells)
for h in volc["hotspots"]:
    cx=int(h["lon"]/360*Ww); cy=int((84.375-h["lat"])/168.75*Hh)
    yy,xx=np.ogrid[:Hh,:Ww]; d=np.sqrt((xx-cx)**2+(yy-cy)**2)
    peak=np.where((d<6)&LAND, 2600*np.exp(-(d/4)**2),0)
    land_e=np.where((d<6)&LAND, np.maximum(land_e,300+peak),land_e)
elev=np.where(LAND, land_e, elev)

# ---- OCEAN (bathymetry first pass) ----
doc=ndi.distance_transform_edt(OCEAN)      # distance from coast into ocean
# shelf (0-2px): -60..-200; slope (2-6): to -4200; abyssal: -5200
bath=np.where(doc<=2, -60-doc*70, np.where(doc<=6, -200-(doc-2)*1000, -5200.0))
bath=np.clip(bath,-6500,-40)
# trenches: ocean cells just seaward of a volcanic arc -> deep
arc=(TYPE==2)
arc_coast=ndi.binary_dilation(arc,np.ones((3,3)))&OCEAN
trench=ndi.binary_dilation(arc_coast,np.ones((3,3)))&OCEAN&(doc<=4)
bath=np.where(trench,-8800.0,bath)
elev=np.where(OCEAN,bath,elev)

np.save("modeling/intermediates/l3_elevation_hires.npy",elev)
# stats
land=elev[LAND]
print(f"LAND elevation m: mean {land.mean():.0f}  p50 {np.percentile(land,50):.0f}  p90 {np.percentile(land,90):.0f}  max {land.max():.0f}")
print(f"  <500m {100*(land<500).mean():.0f}%  >3000m {100*(land>3000).mean():.0f}%  >6000m {100*(land>6000).mean():.1f}%")
oc=elev[OCEAN]; print(f"OCEAN depth m: mean {oc.mean():.0f} min {oc.min():.0f}")
# downsample to 256x120 (mean)
CY,CX=120,256; Kx=Ww//CX; Ky=Hh//CY
lo=elev[:Ky*CY,:Kx*CX].reshape(CY,Ky,CX,Kx).mean((1,3))
np.save("modeling/intermediates/l3_elevation.npy",lo.astype(np.float32))
# render hypsometric
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import matplotlib.colors as mc
terr=mc.LinearSegmentedColormap.from_list("terr",[(0,"#08306b"),(0.35,"#4292c6"),(0.48,"#c6dbef"),
  (0.5,"#3b7a57"),(0.62,"#a7c957"),(0.75,"#e9d8a6"),(0.88,"#a9744f"),(1,"#ffffff")])
norm=mc.TwoSlopeNorm(vmin=-8800,vcenter=0,vmax=8011)
plt.figure(figsize=(17,8.5)); im=plt.imshow(elev,cmap=terr,norm=norm,extent=[0,360,-84.375,84.375])
plt.colorbar(im,fraction=0.03,label="elevation (m)"); plt.title("Cëaroi v3 — L3 topography + first-pass bathymetry")
plt.xlabel("lon E"); plt.ylabel("lat"); plt.tight_layout(); plt.savefig("/tmp/l3_topo.png",dpi=95)
print("saved /tmp/l3_topo.png")
