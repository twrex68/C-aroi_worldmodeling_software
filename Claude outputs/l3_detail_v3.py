"""Cëaroi v3 — L3 DETAILED topography & bathymetry (DEM-grade).
Hybrid detail: procedural ridged-multifractal dissection + a flow-accumulation erosion carve for
dendritic valleys, physical coastal cliffs, and coherent realistic bathymetry — inside the locked
canon numbers. Resolution-parameterized:  argv[1]=width (default 4096; 8192 for final).
Full method + constants: derivations/09_l3_topo_bathy.md (updated).
"""
import sys, numpy as np, json
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from numba import njit
np.random.seed(11)
IN="/mnt/user-data/outputs/intermediates"; OUT=IN
U="/mnt/user-data/uploads/Cëaroi Worldbuilding/Review/"
W=int(sys.argv[1]) if len(sys.argv)>1 else 4096
H=int(round(W*3848/8192))
print(f"RES {H}x{W}")
KM=6530.0*1.60934
lat=84.375-(np.arange(H)+0.5)/H*168.75
lon=(np.arange(W)+0.5)/W*360.0
LAT=np.repeat(lat[:,None],W,1).astype(np.float32); LON=np.repeat(lon[None,:],H,0).astype(np.float32)

# ---------- masks at RES ----------
comp=np.load(f"{IN}/global_feature_hires.npy")          # 481x1024 codes
def up(m,order=0):
    return ndi.zoom(m.astype(np.float32),(H/comp.shape[0],W/comp.shape[1]),order=order)
RANGE=up(comp==3)>0.5; FOOT=up(comp==2)>0.5; LAKE=up(comp==4)>0.4; RIFT=up(comp==5)>0.4
# crisp land/ocean from the world map at RES (union lakes+rift as land-interior)
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
wm=Image.open(U+"Cëaroi New World Map no grid.png").convert("RGB")
red=max(1,round(8192/W)); wm=wm.reduce(red) if red>1 else wm
wm=np.asarray(wm.resize((W,H))).astype(np.float32)
WLAND=~((wm[:,:,2]-wm[:,:,0])>15)
WLAND=ndi.binary_opening(WLAND,np.ones((2,2)))
LAND=WLAND|LAKE|RIFT
OCEAN=~LAND
del wm

# ---------- spherical distances ----------
def unit(la,lo):
    la=np.radians(la); lo=np.radians(lo)
    return np.stack([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)],-1).astype(np.float32)
P=unit(LAT,LON).reshape(-1,3)
def sph_to(mask):
    idx=np.where(mask.ravel())[0]; d,_=cKDTree(P[idx]).query(P,k=1,workers=-1)
    return (2*np.arcsin(np.clip(d,0,2)/2)*KM).reshape(H,W).astype(np.float32)
D2SEA=sph_to(OCEAN); D2LAND=sph_to(LAND)
print("distances done")

# ---------- coherent fractal noise ----------
def vnoise(cells_y,cells_x):
    g=np.random.randn(cells_y,cells_x).astype(np.float32)
    return ndi.zoom(g,(H/cells_y,W/cells_x),order=3)
def fbm(oct0=6,base=6,persist=0.55,ridged=False,warp=0.0):
    tot=np.zeros((H,W),np.float32); amp=1.0; norm=0.0; cy=cx=base
    wx=wy=0.0
    if warp>0:
        wy=vnoise(base,base)*warp; wx=vnoise(base,base)*warp
    for o in range(oct0):
        n=vnoise(max(2,int(cy)),max(2,int(cx)))
        if ridged: n=1.0-np.abs(n); n=n*n
        tot+=amp*n; norm+=amp; amp*=persist; cy*=2; cx*=2
    tot/=norm
    return tot
print("building noise...")
ridg=fbm(oct0=9,base=10,persist=0.54,ridged=True)       # dendritic ridge-valley structure (finer)
rough=fbm(oct0=6,base=10,persist=0.5)                    # general roughness
fine=fbm(oct0=6,base=48,persist=0.5)                     # fine texture

# ---------- Stage 1: base seeds (plains + crest/foothill from the drawn features) ----------
plain=(90+240*(1-np.exp(-D2SEA/450.0))).astype(np.float32)
dens=ndi.gaussian_filter(RANGE.astype(np.float32),sigma=max(2,W/1024*2.2))
dens=np.clip(dens/(np.percentile(dens[dens>0],92) if (dens>0).any() else 1),0,1)
edge=ndi.distance_transform_edt(RANGE); edge_t=np.clip(0.10+edge/(W/1024*3.0),0,1)
def inbox(b): return (LON>=b[0])&(LON<=b[1])&(LAT>=b[2])&(LAT<=b[3])
low_relief=inbox([122.3,146.2,52,80.2])|inbox([322,345.9,53.4,78.8])|inbox([185.6,219.4,45,84.4])|(inbox([18.3,111.1,-9.8,78.8])&(LAT>55))
rift_flank=inbox([2.8,106.9,-61.9,-11.2])
CEIL=np.full((H,W),8424.,np.float32); CEIL[rift_flank]=4640; CEIL[low_relief]=2950
crest=plain+(CEIL-plain)*dens*edge_t
foot_h=plain+(1680-plain)*np.clip(ndi.gaussian_filter(FOOT.astype(np.float32),max(1,W/1024*1.5))*3,0.15,1.0)
seed=plain.copy(); seed[FOOT]=np.maximum(seed[FOOT],foot_h[FOOT]); seed[RANGE]=np.maximum(seed[RANGE],crest[RANGE])
# de-block: resample through composite res with BICUBIC — removes hard mask-cell edges, keeps peak values
seed=ndi.zoom(ndi.zoom(seed,(comp.shape[0]/H,comp.shape[1]/W),order=1),(H/comp.shape[0],W/comp.shape[1]),order=3).astype(np.float32)

# ---------- Stage 2: natural flow — piedmont aprons connect massifs & skirt isolated peaks ----------
# grassfire cone-spread from the high seeds: elevation grades down and outward, merging in the gaps
# between massifs into connecting uplands so the terrain flows (no isolated bumps on flat plain).
kmpx=66030.0/W; G=14.0; s=G*kmpx; r2=np.sqrt(2)         # piedmont drop per px (√2 on diagonals -> round cones)
struct=np.array([[-s*r2,-s,-s*r2],[-s,0.0,-s],[-s*r2,-s,-s*r2]],np.float32)
fp=np.ones((3,3),bool); Niter=int(480.0/kmpx)
apron=seed.copy()
for _ in range(Niter):
    apron=np.maximum(apron, ndi.grey_dilation(apron,footprint=fp,structure=struct))
apron=np.minimum(apron,CEIL)
base=np.where(LAND, np.maximum(apron,plain), 0.0).astype(np.float32)
relief0=np.clip((base-plain)/1000.0,0,None)
base=base + (LAND&~LAKE&~RIFT).astype(np.float32)*np.clip(relief0*90,20,260)*(rough-0.5)  # subtle undulation, not glassy
elev=np.where(LAND, np.clip(base,0,CEIL), 0.0).astype(np.float32)
print("flow base done")

# ---------- flow-routing helpers (numba) — used by the Stage-4 detail valley carve ----------
@njit(cache=True)
def d8_receiver(el,H,W):
    rec=np.full(H*W,-1,np.int64)
    for y in range(H):
        for x in range(W):
            i=y*W+x; e=el[y,x]; best=e; bj=-1
            for dy in (-1,0,1):
                for dx in (-1,0,1):
                    if dy==0 and dx==0: continue
                    ny=y+dy; nx=x+dx
                    if ny<0 or ny>=H or nx<0 or nx>=W: continue
                    ne=el[ny,nx]
                    d=0.70710678 if (dy!=0 and dx!=0) else 1.0
                    slope=(e-ne)/d
                    if slope>best-e+1e-6 and ne<best:
                        best=ne; bj=ny*W+nx
            rec[i]=bj
    return rec
@njit(cache=True)
def accumulate(order,rec,acc):
    for k in range(order.size):
        i=order[k]; r=rec[i]
        if r>=0: acc[r]+=acc[i]
    return acc
def fill_sinks(el):                                     # Planchon-Darboux (vectorised)
    F=np.where(_bnd, el, 1e6).astype(np.float32)
    for _ in range(60):
        mn=ndi.minimum_filter(F,size=3)
        Fn=np.maximum(el, mn); Fn[_bnd]=el[_bnd]
        if np.max(np.abs(Fn-F))<0.5: F=Fn; break
        F=Fn
    return F
def erosion_carve(elc):
    hc,wc=elc.shape
    global _bnd
    _bnd=np.zeros((hc,wc),bool); _bnd[0,:]=_bnd[-1,:]=_bnd[:,0]=_bnd[:,-1]=True
    oc=OCEAN_c
    _bnd=_bnd|oc                                        # ocean = base level
    F=fill_sinks(elc)
    rec=d8_receiver(F.astype(np.float32),hc,wc)
    acc=np.ones(hc*wc,np.float32)
    order=np.argsort(F.ravel())[::-1].astype(np.int64)  # high -> low
    acc=accumulate(order,rec,acc)
    A=acc.reshape(hc,wc)
    # stream power incision along drainage
    slope=np.maximum(F-ndi.minimum_filter(F,3),0.0)
    carve=0.9*(np.log1p(A)**1.6)*(slope**0.4)
    carve=np.clip(carve,0,None); carve/=carve.max()+1e-9
    return carve
# ---------- Stage 3: coastal cliffs (physical + stochastic) — on the flowed base, before carving ----------
coast_land=LAND & ndi.binary_dilation(OCEAN,np.ones((3,3)))
inl=ndi.grey_dilation(np.where(LAND,elev,0),size=int(W/1024*7))       # hinterland height
cliffprob=fbm(oct0=4,base=24,persist=0.5)
iscliff=coast_land & ((inl>350)|(cliffprob>0.62))                     # steep where hinterland high OR stochastic
cliff_h=np.where(inl>350, np.clip(inl*0.5,120,700), 120+400*cliffprob)
elev=np.where(iscliff, np.maximum(elev, cliff_h), elev)
print("cliffs:",int(iscliff.sum()))

# ---------- Stage 4 (DETAIL): ridged-multifractal dissection + flow-accum valley/trough carve ----------
relief=np.clip((elev-plain)/1000.0,0,None)
rn=(ridg-ridg.min())/(ridg.max()-ridg.min()+1e-9); d=(rn-0.5)*2.0     # +ridges/-valleys; crests kept by CEIL clamp
plains_only=(LAND&~RANGE&~FOOT&~RIFT).astype(np.float32)
elev=elev + np.clip(relief*260.0,0,1300)*d                            # ridge-valley dissection
elev=elev + FOOT.astype(np.float32)*180.0*d                           # foothill dissection
elev=elev + plains_only*45.0*((rough-0.5)+0.6*(fine-0.5))             # subtle rolling plains
CW=min(2048,W); CH=int(round(CW*H/W))
OCEAN_c=ndi.zoom(OCEAN.astype(np.float32),(CH/H,CW/W),order=0)>0.5
el_c=ndi.zoom(elev,(CH/H,CW/W),order=1)
print("erosion carve...")
carve=ndi.zoom(erosion_carve(el_c),(H/CH,W/CW),order=1)               # dendritic drainage network
elev=elev - carve*np.clip(120+relief*230.0,0,820)*(LAND&~LAKE&~RIFT)  # incise valleys/troughs
lap=ndi.gaussian_filter(elev,1.2)-elev
elev=np.where(LAND&~LAKE&~RANGE, elev+0.18*lap, elev)                 # one light thermal pass off ranges
elev=np.where(LAND, np.minimum(elev,CEIL), elev)
elev=np.where(LAND&~RIFT&~LAKE, np.maximum(elev, plain*0.25), elev)
print("detail carve done")

# ---------- Riftlands: DRY basin -250 m (arid), few salt lakes; Sil craters ----------
salt=np.zeros((H,W),bool)
if RIFT.any():
    rim=ndi.binary_dilation(RIFT,iterations=max(1,int(W/1024*2)))&~RIFT&LAND
    elev[RIFT]=-250.0 + (rough[RIFT]-0.5)*60                          # gently undulating dry floor
    elev[rim]=np.maximum(elev[rim],plain[rim]+300)
    ys,xs=np.where(RIFT); cj,ci=int(ys.mean()),int(xs.mean())
    # a few salt lakes / swamp pockets in the lowest spots (small)
    lowspots=RIFT & (elev< -270)
    salt=lowspots & (fbm(oct0=3,base=30,persist=0.5)>0.62)
    for nm,dep,(dj,di) in [("Eterna",-3630,(-2,-2)),("Noxa",-2500,(2,-1)),("Inferma",-2260,(-1,3)),("Arctinis",-2180,(3,3))]:
        j2,i2=np.clip(cj+int(dj*W/1024),0,H-1),np.clip(ci+int(di*W/1024),0,W-1)
        dd=(np.arange(H)[:,None]-j2)**2+(np.arange(W)[None,:]-i2)**2
        pit=np.exp(-dd/(2*(W/1024*1.4)**2)); elev=elev-(pit*(elev-dep))*(pit>0.3)*RIFT

# ---------- lakes: freshwater surfaces at local altitude ----------
elev[LAKE]=np.maximum(plain[LAKE]-25, 55)

# ================= BATHYMETRY (coherent features) =================
print("bathymetry...")
Ab=5450.0; Ws=210.0; Db=190.0; pexp=1.20; Ls=80.0    # Ab bumped: ridge system+basins shallow the mean
shelf=Db*np.clip(D2LAND/Ws,0,1)**pexp
deep=Db+(Ab-Db)*(1-np.exp(-(np.clip(D2LAND-Ws,0,None))/Ls))
depth=np.where(D2LAND<=Ws,shelf,deep).astype(np.float32)
# smooth broad abyssal variation (coherent basins, NOT random patches)
basins=fbm(oct0=4,base=6,persist=0.55)
depth=depth+np.where(D2LAND>Ws,(basins-0.5)*300.0,0)
# continental-slope submarine-canyon texture (subtle, on the slope band only)
slopeband=(D2LAND>Ws*0.6)&(D2LAND<Ws*3.5)&OCEAN
depth=np.where(slopeband,depth+(ridg-0.5)*220.0,depth)
# connected spreading-ridge system (coherent, meandering, latitude-scaled, ridge cells only)
ridge=np.zeros((H,W),np.float32)
for (lat0,amp,phase) in [(14,1600,150),(-32,1500,20),(46,1100,250)]:
    wob=9*np.sin(np.radians(LON*2+phase))+6*(fbm(4,8,0.5)-0.5)*10
    ridge+=amp*np.exp(-((LAT-(lat0+wob))**2)/(2*3.4**2))
# fracture-zone offsets crossing ridges (subtle lineations)
frac=np.sin(np.radians(LON*12))* (fbm(3,20,0.5)-0.5)
ridgecells=(D2LAND>Ws*1.6)&(ridge>200)
depth=np.where(ridgecells,depth-ridge*(0.9+0.1*frac),depth)
# hotspot seamount chains (shallow bumps in open ocean)
for (hl,ho) in [(3,188),(-40,300)]:
    for t in range(6):
        jj=hl+ (t-3)*2.2; ii=ho+(t-3)*3.0
        dd=((LAT-jj)/1.0)**2+(((LON-ii+180)%360-180)/1.0)**2
        depth=np.where(OCEAN,np.minimum(depth,depth-(2600-abs(t-3)*350)*np.exp(-dd/(2*1.1**2))),depth)
# trenches at arcs
for (tl,to,td) in [(-6.8,150.0,12000),(58.5,246.0,11800),(65.3,209.0,11500)]:
    dd=((LAT-tl)/2.0)**2+(((LON-to+180)%360-180)/2.0)**2
    line=np.exp(-dd/(2*1.4**2)); depth=np.where(OCEAN&(line>0.25),np.maximum(depth,td*np.clip(line*1.06,0,1)),depth)
# Libera shelf sea (feathered)
wl=np.clip(1-np.clip(LON-40,0,20)/20,0,1)*np.exp(-((LAT-3)/26.0)**2)*OCEAN
depth=depth+wl*(np.minimum(depth,90+620*np.clip(D2LAND/320,0,1))-depth)
# the Sill + a Northern Sea Wall (submarine bars)
for (sl,so,cap) in [(60,100,320),(58,150,380)]:
    dd=((LAT-sl)/1.0)**2+(((LON-so+180)%360-180)/1.0)**2; bar=np.exp(-dd/(2*3.0**2))
    depth=np.where(OCEAN&(bar>0.2),np.minimum(depth,cap+(Ab-cap)*(1-bar)),depth)
# tropical reef shelves
reef=(np.abs(LAT)<24)&OCEAN&(D2LAND<90)
depth=np.where(reef,np.minimum(depth,10+60*np.clip(D2LAND/90,0,1)),depth)
elev[OCEAN]=-depth[OCEAN]

# ---------- merge Polnaria ----------
try:
    pol=ndi.zoom(np.load(f"{IN}/polnaria_elev_hires.npy"),(H/481,W/1024),order=1)
    pmask=ndi.zoom(np.load(f"{IN}/polnaria_hires_mask.npy").astype(np.float32),(H/481,W/1024),order=0)>0.5
    elev[pmask]=pol[pmask].astype(np.float32); LAND=LAND|pmask
except Exception as e: print("Polnaria skip",e)

# ---------- save ----------
np.save(f"{OUT}/l3_elevation_detail_{W}.npy",elev.astype(np.float32))
np.save(f"{OUT}/l3_land_detail_{W}.npy",LAND)
np.save(f"{OUT}/l3_lake_detail_{W}.npy",LAKE)
np.save(f"{OUT}/l3_salt_detail_{W}.npy",salt)
ca=np.repeat(np.cos(np.radians(lat))[:,None],W,1)
ln=elev>0; la_a=(ln*ca).sum()
meta={"res":[H,W],"land_mean":round(float((elev*ln*ca).sum()/la_a),1),"land_max":round(float(elev.max()),1),
 "ocean_mean":round(float(-(elev*(~ln)*ca).sum()/((~ln)*ca).sum()),1),"deepest":round(float(-elev.min()),1),
 "pct_gt3km":round(float(100*((elev>3000)*ca).sum()/la_a),2),"cliffs_px":int(iscliff.sum())}
json.dump(meta,open(f"{OUT}/l3_detail_{W}.json","w"),indent=1); print(json.dumps(meta))
