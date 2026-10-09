"""Cëaroi v3 — L3 topography + bathymetry from the flat-art composite.
Elevation (positive up, metres). Method summary — full derivation in derivations/09_l3_topo_bathy.md:
 LAND: gentle inland plains rise; range crests from a mountain-density massif field tapered to
   the massif edge (spine-high, edge-low) so stamp-size => magnitude and edges aren't ruled ribbons;
   REGIONAL ORDERING (Option A, author-locked): northern shields (Maris/Sironia/Kal Torith) and
   LP's far-north (>55N) capped at the dissected-upland band (2,950 m); heartland/southern collision
   reach typical/major bands up to the 8,424 m ceiling by density. Foothills ~1,680 m band. Passes
   raised to high cols (plain < pass < flanking crest). L2 specials: 5 arc volcanoes (moderate cones),
   3 hotspots, Arisca/Ulthwain treated as rift-flank (capped secondary, not suture-tall).
   Riftlands: sunken basin floor -250 m + rim scarp + Num Ri on N/E rim + 4 Sil craters (markers at
   this grid; true canon depths in _meta — width is sub-grid, flagged for hi-res). Polnaria merged
   from prebuilt polnaria_elev_hires (capped ~3,200 m). Lakes carried as positive local water surfaces.
 OCEAN: spherical KD-tree distance-to-land (NO raster EDT); power-law shelf ramp -> slope -> abyssal
   (mean ~3,800 m); 3 trenches at arc margins (-12,000/-11,800/-11,500); subtle latitude-scaled
   irregular ridge swells (ridge cells only); natural shallow-warm Libera Sea; tropical reef shelves;
   the Sill + Northern Sea Walls as submarine bars.
Ceiling LOCKED 8,424 m.  Grid 481x1024 (model working res); a 256x120 mean also saved.
"""
import numpy as np, json
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
np.random.seed(7)
IN="/mnt/user-data/outputs/intermediates"; OUT=IN
comp=np.load(f"{IN}/global_feature_hires.npy")          # 0 ocean 1 land 2 foot 3 range 4 lake 5 rift
passes=np.load(f"{IN}/global_passes_hires.npy")
H,W=comp.shape
lat=84.375-(np.arange(H)+0.5)/H*168.75
lon=(np.arange(W)+0.5)/W*360.0
LAT=np.repeat(lat[:,None],W,1); LON=np.repeat(lon[None,:],H,0)
Rmi=6530.0; KM=Rmi*1.60934                               # planet radius km
def unit(latd,lond):
    la=np.radians(latd); lo=np.radians(lond)
    return np.stack([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)],-1)
CELL_KM=2*np.pi*KM/W*np.cos(np.radians(0))/1.0          # ~ equatorial cell width (ref)

LAND=comp>=1
OCEAN=~LAND
RANGE=comp==3; FOOT=comp==2; LAKE=comp==4; RIFT=comp==5

# ---------- spherical distances ----------
P=unit(LAT,LON).reshape(-1,3)
def sph_dist_to(maskflat):
    """great-circle km from every cell to nearest True cell in maskflat."""
    idx=np.where(maskflat)[0]
    tree=cKDTree(P[idx])
    d,_=tree.query(P,k=1)                                # chord length on unit sphere
    d=np.clip(d,0,2.0)
    arc=2*np.arcsin(d/2)                                 # chord->arc (radians)
    return (arc*KM).reshape(H,W)
D2SEA=sph_dist_to(OCEAN.ravel())                         # land->ocean
D2LAND=sph_dist_to(LAND.ravel())                         # ocean->land

# ================= LAND ELEVATION =================
elev=np.zeros((H,W),np.float32)
# gentle plains: ~90 m at coast rising to a low interior plateau (~330 m)
plain=90+240*(1-np.exp(-D2SEA/450.0))
# mountain massif density (coherent), 0..1
mtn=(RANGE|FOOT).astype(np.float32)
dens=ndi.gaussian_filter(RANGE.astype(np.float32),sigma=2.2)
dens=np.clip(dens/ (np.percentile(dens[dens>0],92) if (dens>0).any() else 1),0,1)
# taper from massif edge: distance (cells) inside the range mask
edge=ndi.distance_transform_edt(RANGE)
edge_t=np.clip(0.10+edge/3.0,0,1)                        # natural flanks: low at massif edge, full at spine
# regional ceiling (Option A)
def inbox(b): return (LON>=b[0])&(LON<=b[1])&(LAT>=b[2])&(LAT<=b[3])
BOX={"maris":[122.3,146.2,52.0,80.2],"sironia":[322.0,345.9,53.4,78.8],
     "kal_torith":[185.6,219.4,45.0,84.4],"lp":[18.3,111.1,-9.8,78.8],
     "arisca_ulthwain":[2.8,106.9,-61.9,-11.2]}
low_relief=inbox(BOX["maris"])|inbox(BOX["sironia"])|inbox(BOX["kal_torith"])|(inbox(BOX["lp"])&(LAT>55))
rift_flank=inbox(BOX["arisca_ulthwain"])                 # B6 active rift -> capped
CEIL=np.full((H,W),8424.0)                               # major collision
CEIL[rift_flank]=4640.0                                  # secondary (rift-flank, not suture)
CEIL[low_relief]=2950.0                                  # dissected upland / northern shields
# range crest: spine-high, edge-low, big-massif-high
crest=plain+(CEIL-plain)*dens*edge_t                    # massif strength × flank taper (natural hypsometry)
# foothills band
foot_h=plain+(1680-plain)*np.clip(ndi.gaussian_filter(FOOT.astype(np.float32),1.5)*3,0.15,1.0)
elev[LAND]=plain[LAND]
elev[FOOT]=np.maximum(elev[FOOT],foot_h[FOOT])
elev[RANGE]=np.maximum(elev[RANGE],crest[RANGE])
# coherent multi-scale relief texture, amplitude ∝ local relief (never flat-plain noise)
def cnoise(scale):
    n=np.random.randn(max(2,H//scale),max(2,W//scale)).astype(np.float32)
    return ndi.zoom(n,(H/n.shape[0],W/n.shape[1]),order=1)
relief_amp=np.clip((elev-plain)/1000.0,0,None)          # only where mountains rise
tex=(0.6*cnoise(24)+0.3*cnoise(12)+0.1*cnoise(6))
elev=elev+relief_amp*tex*650.0
elev=np.maximum(elev, plain*(LAND))                      # keep plains at/above baseline
# passes: high cols (plain < pass < flanking crest); dilate crest to get local flank height
loc_crest=ndi.maximum_filter(np.where(RANGE,elev,0),size=7)
pass_h=plain+0.40*(np.maximum(loc_crest,plain+400)-plain)
elev[passes]=pass_h[passes]

# ---- L2 specials: arc volcanoes (moderate cones, low count) ----
arcs=[(73.0,264.4),(58.5,251.0),(64.7,77.6),(-6.8,156.6),(65.3,203.2)]
def nearest_cell(latd,lond):
    j=int(round((84.375-latd)/168.75*H-0.5)); i=int(round(lond/360*W-0.5))
    return np.clip(j,0,H-1),np.clip(i,0,W-1)
for (vl,vo) in arcs:
    j,i=nearest_cell(vl,vo)
    s=6; y0,x0=max(0,j-s),max(0,i-s); reg=LAND[y0:min(H,j+s+1),x0:min(W,i+s+1)]
    if reg.any():                                       # snap to nearest land cell
        ys,xs=np.where(reg); k=np.argmin((ys-(j-y0))**2+(xs-(i-x0))**2); j,i=y0+ys[k],x0+xs[k]
    dd=(np.arange(H)[:,None]-j)**2+(np.arange(W)[None,:]-i)**2
    cone=np.exp(-dd/(2*3.0**2))*3500.0                  # ~3.5 km stratovolcano
    elev=np.maximum(elev, np.where((cone>30)&LAND, plain+cone, -1e9))

# ---- Riftlands: sunken basin ----
if RIFT.any():
    rim=ndi.binary_dilation(RIFT,iterations=2)&~RIFT&LAND
    elev[RIFT]=-250.0
    elev[rim]=np.maximum(elev[rim],plain[rim]+300)      # rim scarp
    # Num Ri already in RANGE on N/E rim (kept). 4 Sil craters near rift centroid (markers).
    ys,xs=np.where(RIFT); cj,ci=int(ys.mean()),int(xs.mean())
    sil=[("Eterna",-3630,(-2,-2)),("Noxa",-2500,(2,-1)),("Inferma",-2260,(-1,3)),("Arctinis",-2180,(3,3))]
    for nm,dep,(dj,di) in sil:
        j2,i2=np.clip(cj+dj,0,H-1),np.clip(ci+di,0,W-1)
        dd=(np.arange(H)[:,None]-j2)**2+(np.arange(W)[None,:]-i2)**2
        pit=np.exp(-dd/(2*1.3**2))
        elev=elev-(pit*(elev-dep))*(pit>0.3)*RIFT       # carve toward canon depth within rift only

# ---- lakes: positive local water surface (freshwater at altitude) ----
lake_surf=ndi.grey_erosion(np.where(LAKE,9e9,plain),size=5)
lake_surf=np.where(np.isinf(lake_surf)|(lake_surf>1e8),plain,lake_surf)
elev[LAKE]=np.maximum(plain[LAKE]-20, 60)               # lake surface a touch below local plain, >0

# enforce regional relief ceilings (texture/cones must not exceed the locked bands)
elev=np.where(LAND, np.minimum(elev,CEIL), elev)

# ================= BATHYMETRY =================
Ab=5150.0                                                # abyssal-plain floor (m); area-mean lands ~3800 (canon 3760-3870) after ridge/shelf-sea shallowing
Ws=210.0                                                 # shelf width km
Db=190.0                                                 # shelf-break depth m
p=1.20                                                   # shelf exponent
Ls=80.0                                                  # slope e-fold km (steep continental slope)
shelf=Db*np.clip(D2LAND/Ws,0,1)**p
deep=Db+(Ab-Db)*(1-np.exp(-(np.clip(D2LAND-Ws,0,None))/Ls))
depth=np.where(D2LAND<=Ws,shelf,deep)
# subtle large-scale abyssal variation (NOT mottled): low-freq only, ±180 m, ocean+deep only
lowf=0.6*cnoise(40)+0.4*cnoise(20)
depth=depth+np.where(D2LAND>Ws,lowf*180.0,0)
# ridges: 2 coherent swells in big basins, latitude-scaled irregular, ridge cells only (raise floor)
ridge=np.zeros((H,W),np.float32)
for (lat0,amp,base_lon) in [(15,650,150),(-30,550,30)]:
    wob=20*np.sin(np.radians(LON*2+base_lon))+8*cnoise(30)  # meander
    band=np.exp(-((LAT-(lat0+wob))**2)/(2*4.2**2))
    ridge+=amp*band
ridge_cells=(D2LAND>Ws*1.5)&(ridge>150)
depth=np.where(ridge_cells,depth-ridge,depth)            # shallower over ridge
# trenches: 3, on ocean side of arc margins
trench=[( -6.8,150.0,12000),(58.5,246.0,11800),(65.3,209.0,11500)]
for (tl,to,td) in trench:
    dd=((LAT-tl)/2.0)**2+(((LON-to+180)%360-180)/2.0)**2
    line=np.exp(-dd/(2*1.4**2))
    depth=np.where((OCEAN)&(line>0.25),np.maximum(depth,td*np.clip(line*1.06,0,1)),depth)
# Libera Sea: natural shallow warm shelf sea between LP and Arisca/Ulthwain — FEATHERED (no box).
# weight ramps smoothly to 0 at the region edges; cap depth follows D2LAND so it's not a flat fill.
wl_lon=np.clip(1-np.clip(LON-40,0,20)/20,0,1)           # fade out 40->60E
wl_lat=np.exp(-((LAT-3)/26.0)**2)                        # centred ~3N, ~±26° falloff
w_lib=np.clip(wl_lon*wl_lat,0,1)*OCEAN
lib_target=90+620*np.clip(D2LAND/320,0,1)               # shelf-sea depth, varies with distance
depth=depth+w_lib*(np.minimum(depth,lib_target)-depth)  # pull toward shelf depth by weight
# The Sill (~60N,100E) + a Northern Sea Wall bar: submarine ridges (shallow, still ocean)
for (sl,so,wj,wi,cap) in [(60,100,4,10,320),(58,150,4,12,380)]:
    dd=((LAT-sl)/1.0)**2+(((LON-so+180)%360-180)/1.0)**2
    bar=np.exp(-dd/(2*3.0**2))
    depth=np.where(OCEAN&(bar>0.2),np.minimum(depth,cap+ (Ab-cap)*(1-bar)),depth)
# tropical reef shelves emerge from the shelf ramp; ensure very shallow band |lat|<24 near coast
reef=(np.abs(LAT)<24)&OCEAN&(D2LAND<90)
depth=np.where(reef,np.minimum(depth,10+60*np.clip(D2LAND/90,0,1)),depth)

elev[OCEAN]=-depth[OCEAN]

# ---- merge Polnaria (prebuilt) ----
try:
    pol=np.load(f"{IN}/polnaria_elev_hires.npy"); pmask=np.load(f"{IN}/polnaria_hires_mask.npy")
    elev[pmask]=pol[pmask].astype(np.float32)
    LAND=LAND|pmask
except Exception as e:
    print("Polnaria merge skipped:",e)

# ---- masks + save ----
lake_mask=LAKE.copy()
np.save(f"{OUT}/l3_elevation_hires.npy",elev)
np.save(f"{OUT}/l3_lake_mask_hires.npy",lake_mask)
np.save(f"{OUT}/l3_land_mask_hires.npy",LAND)
# 256x120 mean
CY,CX=120,256; Ky=H/CY; Kx=W/CX
lo=np.zeros((CY,CX),np.float32)
for j in range(CY):
    for i in range(CX):
        lo[j,i]=elev[int(j*Ky):int((j+1)*Ky),int(i*Kx):int((i+1)*Kx)].mean()
np.save(f"{OUT}/l3_elevation.npy",lo)

# ---- stats ----
la=lat; ca=np.repeat(np.cos(np.radians(la))[:,None],W,1)
land_now=elev>0
land_area=(land_now*ca).sum(); oc_area=((~land_now)*ca).sum()
land_mean=(elev*land_now*ca).sum()/land_area
ocean_mean=-(elev*(~land_now)*ca).sum()/oc_area
frac_gt3km=100*(( (elev>3000)*ca).sum())/land_area
meta={"ceiling_m":8424,"land_mean_m":round(float(land_mean),1),"land_max_m":round(float(elev.max()),1),
 "ocean_mean_depth_m":round(float(ocean_mean),1),"deepest_m":round(float(-elev.min()),1),
 "pct_land_gt3km":round(float(frac_gt3km),2),"grid":[H,W],
 "_meta":"L3 v3-flat: regional-ordering crests (Option A) + L2 arc/hotspot specials; spherical KD-tree bathy, power-law shelf, 3 trenches, irregular ridges, Libera shelf sea, Sill bar; ceiling 8424 m",
 "sil_craters_true_depth_m":{"Eterna":-3630,"Noxa":-2500,"Inferma":-2260,"Arctinis":-2180,
   "note":"width sub-grid at 481x1024; markers only, true widths need hi-res re-extract"}}
json.dump(meta,open(f"{OUT}/l3_topo_bathy.json","w"),indent=1)
print(json.dumps(meta,indent=1))
