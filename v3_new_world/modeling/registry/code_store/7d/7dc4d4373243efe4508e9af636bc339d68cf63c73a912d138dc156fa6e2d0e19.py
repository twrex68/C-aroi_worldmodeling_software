"""Cëaroi v3 — PER-CONTINENT high-detail elevation, computed in the continent's own native frame
(~4096-8192 px) so erosion/valleys/cliffs resolve at full source detail. Output arrays are kept at
this native detail; a separate stitch step assembles them onto the world grid + adds bathymetry.
  args: SLUG
Pipeline: plains rise -> cluster-density crests -> isotropic piedmont-apron flow -> cliffs ->
ridged-multifractal dissection + flow-accumulation valley carve -> (LP) dry Riftlands + Sil craters
-> freshwater lakes. Ceiling per author regional ordering. Saves cont_elev_<slug>.npy + masks."""
import sys, numpy as np, json, os
from scipy import ndimage as ndi
from numba import njit
np.random.seed(11)
M="/mnt/user-data/outputs/masks"; IN="/mnt/user-data/outputs/intermediates"; REG="/mnt/user-data/outputs/reg"
SL=sys.argv[1]
reg=json.load(open(f"{REG}/registration_all.json"))[SL]
LAND=np.load(f"{M}/{SL}_land.npy"); RANGE=np.load(f"{M}/{SL}_ranges.npy")
FOOT=np.load(f"{M}/{SL}_foot.npy"); LAKE=np.load(f"{M}/{SL}_lakes.npy")
RIFT=np.load(f"{M}/{SL}_rift.npy") if os.path.exists(f"{M}/{SL}_rift.npy") else np.zeros_like(LAND)
FOOT=FOOT&~RANGE; LAKE=LAKE&~RANGE&~RIFT
H,W=LAND.shape
latspan=abs(reg["lat_deg"][1]-reg["lat_deg"][0]); KMPD=113.97*1.60934
kmpx=latspan*KMPD/H                                      # continent-frame km per pixel (N-S scale)
OCEAN=~LAND
print(f"{SL}: {H}x{W}  km/px {kmpx:.2f}  land {100*LAND.mean():.1f}%")

# ceiling regime (author regional ordering)
CEILV=8424.0
if SL in ("maris","sironia","kal_torith"): CEILV=2950.0
elif SL=="arisca_ulthwain": CEILV=4640.0
CEIL=np.full((H,W),CEILV,np.float32)
if SL=="lp":                                            # LP far-north fjord coast lower
    yy=np.arange(H)[:,None]; latrow=reg["lat_deg"][1]-(yy/H)*latspan
    CEIL=np.where(np.repeat(latrow,W,1)>55,2950.0,8424.0).astype(np.float32)

# ---------- coherent fractal noise ----------
def vnoise(cy,cx):
    g=np.random.randn(max(2,cy),max(2,cx)).astype(np.float32); return ndi.zoom(g,(H/max(2,cy),W/max(2,cx)),order=3)
def fbm(oct0,base,persist=0.5,ridged=False):
    tot=np.zeros((H,W),np.float32); amp=1.0; nm=0.0; c=base
    for o in range(oct0):
        n=vnoise(int(c),int(c))
        if ridged: n=1.0-np.abs(n); n=n*n
        tot+=amp*n; nm+=amp; amp*=persist; c*=2
    return tot/nm
ridg=fbm(10,5,0.58,ridged=True); ridg2=fbm(9,18,0.56,ridged=True); rough=fbm(6,10,0.5); fine=fbm(7,44,0.5)

# ---------- distances (planar, frame-local) ----------
D2SEA=ndi.distance_transform_edt(LAND)*kmpx
plain=(90+240*(1-np.exp(-D2SEA/450.0))).astype(np.float32)

# ---------- Stage 1: cluster-shaped seed ----------
dsig=max(3,W/1024*4.0)
dens=ndi.gaussian_filter(RANGE.astype(np.float32),dsig); dens=np.clip(dens/(np.percentile(dens[dens>1e-3],90) if (dens>1e-3).any() else 1),0,1)
footd=ndi.gaussian_filter(FOOT.astype(np.float32),dsig*0.6); footd=np.clip(footd/(np.percentile(footd[footd>1e-3],90) if (footd>1e-3).any() else 1),0,1)
mtn=plain+(CEIL-plain)*np.clip(dens**0.9,0,1)
seed=np.maximum.reduce([plain,mtn,plain+(1680-plain)*footd]).astype(np.float32)

# ---------- Stage 2: piedmont-apron flow (isotropic grassfire) ----------
s=14.0*kmpx; r2=np.sqrt(2)
struct=np.array([[-s*r2,-s,-s*r2],[-s,0.,-s],[-s*r2,-s,-s*r2]],np.float32); fp=np.ones((3,3),bool)
apron=seed.copy()
for _ in range(int(480.0/kmpx)):
    apron=np.maximum(apron,ndi.grey_dilation(apron,footprint=fp,structure=struct))
apron=np.minimum(apron,CEIL)
base=np.where(LAND,np.maximum(apron,plain),0.).astype(np.float32)
relief0=np.clip((base-plain)/1000.,0,None)
base=base+(LAND&~LAKE&~RIFT).astype(np.float32)*np.clip(relief0*90,20,260)*(rough-0.5)
elev=np.where(LAND,np.clip(base,0,CEIL),0.).astype(np.float32)

# ---------- Stage 3: cliffs ----------
coast=LAND&ndi.binary_dilation(OCEAN,np.ones((3,3)))
inl=ndi.grey_dilation(np.where(LAND,elev,0),size=max(3,int(W/1024*7)))
cliffprob=fbm(4,24,0.5)
iscliff=coast&((inl>350)|(cliffprob>0.62))
elev=np.where(iscliff,np.maximum(elev,np.where(inl>350,np.clip(inl*0.5,120,700),120+400*cliffprob)),elev)

# ---------- Stage 4: STRONG multi-scale ridge-valley dissection + flow-accum valley carve ----------
relief=np.clip((elev-plain)/1000.,0,None)
rn=(ridg-ridg.min())/(ridg.max()-ridg.min()+1e-9)
rn2=(ridg2-ridg2.min())/(ridg2.max()-ridg2.min()+1e-9)
tex=(0.62*(rn-0.5)+0.38*(rn2-0.5))*2.0                   # -1..1 multi-scale ridge/valley
plains_only=(LAND&~RANGE&~FOOT&~RIFT).astype(np.float32)
# mountains: carve deep ridge-valley across the whole massif (amplitude a large fraction of relief)
elev=elev + np.clip(relief*430.,0,2600)*tex
elev=elev + FOOT.astype(np.float32)*np.clip(relief*160.+220.,0,600)*tex   # foothill roughness
elev=elev + plains_only*55.*((rough-0.5)+0.6*(fine-0.5))                  # rolling plains
@njit(cache=True)
def droplet_erode(h,H,W,ndrop,erodable,seed):
    """Sebastian-Lague-style hydraulic erosion: droplets flow downhill, erode & deposit,
    carving dendritic valley networks. erodable[i] gates land (no erosion in ocean/lake/rift)."""
    np.random.seed(seed)
    inertia=0.055; cap=5.0; minslope=0.012; erode=0.32; deposit=0.28; evap=0.018; grav=9.0; life=44
    for _ in range(ndrop):
        px=np.random.uniform(1,W-2); py=np.random.uniform(1,H-2)
        dx=0.0; dy=0.0; speed=1.0; water=1.0; sed=0.0
        for _l in range(life):
            xi=int(px); yi=int(py); fx=px-xi; fy=py-yi
            i00=yi*W+xi; i10=i00+1; i01=i00+W; i11=i01+1
            if erodable[i00]==0: break
            # bilinear height + gradient
            h00=h[yi,xi]; h10=h[yi,xi+1]; h01=h[yi+1,xi]; h11=h[yi+1,xi+1]
            gx=(h10-h00)*(1-fy)+(h11-h01)*fy; gy=(h01-h00)*(1-fx)+(h11-h10)*fx
            hh=(h00*(1-fx)+h10*fx)*(1-fy)+(h01*(1-fx)+h11*fx)*fy
            dx=dx*inertia-gx*(1-inertia); dy=dy*inertia-gy*(1-inertia)
            mag=(dx*dx+dy*dy)**0.5
            if mag<1e-8: break
            dx/=mag; dy/=mag; px+=dx; py+=dy
            if px<1 or px>=W-2 or py<1 or py>=H-2: break
            nxi=int(px); nyi=int(py); nfx=px-nxi; nfy=py-nyi
            n00=h[nyi,nxi]; n10=h[nyi,nxi+1]; n01=h[nyi+1,nxi]; n11=h[nyi+1,nxi+1]
            nh=(n00*(1-nfx)+n10*nfx)*(1-nfy)+(n01*(1-nfx)+n11*nfx)*nfy
            dh=nh-hh
            c=max(-dh,minslope)*speed*water*cap
            if sed>c or dh>0:
                dep=min(dh,sed) if dh>0 else (sed-c)*deposit
                sed-=dep
                h[yi,xi]+=dep*(1-fx)*(1-fy); h[yi,xi+1]+=dep*fx*(1-fy)
                h[yi+1,xi]+=dep*(1-fx)*fy; h[yi+1,xi+1]+=dep*fx*fy
            else:
                er=min((c-sed)*erode,-dh)
                # distribute erosion over a small brush (3x3) for smooth channels
                tot=0.0
                for by in range(-1,2):
                    for bx in range(-1,2):
                        yy=yi+by; xx=xi+bx
                        if 0<=yy<H and 0<=xx<W and erodable[yy*W+xx]:
                            w=1.0 if (bx==0 and by==0) else 0.5
                            tot+=w
                if tot>0:
                    for by in range(-1,2):
                        for bx in range(-1,2):
                            yy=yi+by; xx=xi+bx
                            if 0<=yy<H and 0<=xx<W and erodable[yy*W+xx]:
                                w=1.0 if (bx==0 and by==0) else 0.5
                                h[yy,xx]-=er*w/tot
                sed+=er
            speed=(max(0.0,speed*speed+dh*grav))**0.5; water*=(1-evap)
    return h
erodable=(LAND&~LAKE&~RIFT).ravel().astype(np.uint8)
ndrop=int(0.7*H*W)                                       # ~0.7 droplets per cell
print("droplet erosion...",ndrop,"droplets")
elev=droplet_erode(np.ascontiguousarray(elev),H,W,ndrop,erodable,7)
lap=ndi.gaussian_filter(elev,1.0)-elev
elev=np.where(LAND&~LAKE,elev+0.12*lap,elev)             # light thermal to smooth spikes
elev=np.where(LAND,np.minimum(elev,CEIL),elev)
elev=np.where(LAND&~RIFT&~LAKE,np.maximum(elev,plain*0.2),elev)

# ---------- Riftlands (LP): dry -250 m basin + Sil craters ----------
salt=np.zeros((H,W),bool)
if RIFT.any():
    rim=ndi.binary_dilation(RIFT,iterations=max(1,int(W/1024*2)))&~RIFT&LAND
    elev[RIFT]=-250.0+(rough[RIFT]-0.5)*60; elev[rim]=np.maximum(elev[rim],plain[rim]+300)
    ys,xs=np.where(RIFT); cj,ci=int(ys.mean()),int(xs.mean())
    salt=(RIFT&(elev<-270))&(fbm(3,30,0.5)>0.62)
    for dep,(dj,di) in [(-3630,(-2,-2)),(-2500,(2,-1)),(-2260,(-1,3)),(-2180,(3,3))]:
        j2,i2=np.clip(cj+int(dj*W/1024),0,H-1),np.clip(ci+int(di*W/1024),0,W-1)
        dd=(np.arange(H)[:,None]-j2)**2+(np.arange(W)[None,:]-i2)**2
        pit=np.exp(-dd/(2*(W/1024*1.4)**2)); elev=elev-(pit*(elev-dep))*(pit>0.3)*RIFT
elev[LAKE]=np.maximum(plain[LAKE]-25,55)

np.save(f"{IN}/cont_elev_{SL}.npy",elev.astype(np.float32))
np.save(f"{IN}/cont_salt_{SL}.npy",salt)
ca=1.0; ln=elev>0
print(f"  land mean {elev[ln].mean():.0f}  max {elev.max():.0f}  >3km {100*(elev>3000).sum()/max(1,ln.sum()):.1f}%  cliffs {int(iscliff.sum())}")
