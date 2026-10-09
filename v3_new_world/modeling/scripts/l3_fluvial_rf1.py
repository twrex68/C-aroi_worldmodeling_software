"""Cëaroi v3 B1 — fluvial incision at RF1: stream-power on the D8 network + a light droplet pass (author ruling
R-B1-4, 2026-09-17). Replaces droplet-only erosion, which does not bite at 2.15 km/px.

Physics and units (dimensional check written before the code, per project rule):
  filled DEM      priority-flood sink fill (numba binary heap), so every land cell has a downslope path to the sea
  drainage area   A [km^2] = n_upstream_cells * kmpx^2            (D8, steepest descent on the filled DEM)
  slope           S [m/m]  = (h - h_receiver) / (L * kmpx * 1000), L = 1 or sqrt(2) cells
  incision        dz [m]   = K * A^m * S^n         with m = 0.5, n = 1, K in [m / (km^2)^0.5] per pass
                  [K * A^0.5 * S] = K * km * (m/m) -> K carries the metres; K is the swept constant.
  stability       dz is capped at 0.5 * (h - h_receiver) so a cell can never incise below its receiver (no new pits)
  base level      ocean, lakes and the Riftlands floor are held fixed; incision only acts on erodable land
Then a light droplet pass (density 1.5, brush 3 - the settings the approved sweep picked) adds hillslope texture
between the fluvial valleys.
usage: l3_fluvial_rf1.py SLUG [--tile X Y S] [--K 25] [--iters 5] [--droplets 1.5] [--tag T]
"""
import sys, os, json, argparse, time, importlib.util, numpy as np, cv2
def save_atomic(path,arr):
    """write then rename: a timeout mid-write must not leave a truncated state file (see feedback_debugging_patterns)"""
    t=path+".tmp.npy"; np.save(t,arr); os.replace(t,path)
from numba import njit
ap=argparse.ArgumentParser(); ap.add_argument("slug"); ap.add_argument("--root",default=".")
ap.add_argument("--tile",nargs=3,type=int); ap.add_argument("--K",type=float,default=25.0)
ap.add_argument("--iters",type=int,default=5); ap.add_argument("--droplets",type=float,default=1.5)
ap.add_argument("--brush",type=int,default=3); ap.add_argument("--seed-noise",type=float,default=0.0); ap.add_argument("--seed-wl",type=float,default=12.0); ap.add_argument("--seed-wl-km",type=float,default=0.0); ap.add_argument("--acrit",type=float,default=0.0); ap.add_argument("--diff",type=float,default=0.0); ap.add_argument("--diff-iters",type=int,default=0); ap.add_argument("--tag",default=""); ap.add_argument("--metrics-only",action="store_true"); ap.add_argument("--regions",action="store_true"); ap.add_argument("--resume",action="store_true"); ap.add_argument("--passes",type=int,default=0); ap.add_argument("--droplet-chunk",type=int,default=0); ap.add_argument("--droplet-only",action="store_true")
A=ap.parse_args(); SL=A.slug; D=f"{A.root}/intermediates/rf1"; B=f"{D}/b1"
LAP5=np.array([[0,1,0],[1,-4,1],[0,1,0]],np.float32)
t0=time.time(); T=lambda m: print(f"[{time.time()-t0:6.1f}s] {m}",flush=True)

@njit(cache=True)
def priority_flood(h,land):
    """Barnes-style priority flood: pop the lowest cell on the frontier, raise each unvisited neighbour to at least
    that level. Result has no interior sinks, so D8 routing reaches the coast from every land cell."""
    H,W=h.shape; N=H*W
    out=h.copy(); done=np.zeros((H,W),np.uint8)
    key=np.empty(N,np.float32); idx=np.empty(N,np.int32); ns=0
    def_push=0
    # seed: ocean cells and map edges
    for y in range(H):
        for x in range(W):
            if land[y,x]==0 or y==0 or y==H-1 or x==0 or x==W-1:
                done[y,x]=1
                key[ns]=out[y,x]; idx[ns]=y*W+x; ns+=1
                j=ns-1                                     # sift up
                while j>0:
                    p=(j-1)//2
                    if key[p]>key[j]:
                        key[p],key[j]=key[j],key[p]; idx[p],idx[j]=idx[j],idx[p]; j=p
                    else: break
    while ns>0:
        k=idx[0]; kv=key[0]
        ns-=1; key[0]=key[ns]; idx[0]=idx[ns]
        j=0
        while True:                                        # sift down
            l=2*j+1; r=l+1; s=j
            if l<ns and key[l]<key[s]: s=l
            if r<ns and key[r]<key[s]: s=r
            if s==j: break
            key[s],key[j]=key[j],key[s]; idx[s],idx[j]=idx[j],idx[s]; j=s
        y=k//W; x=k-y*W
        for dy in range(-1,2):
            for dx in range(-1,2):
                if dx==0 and dy==0: continue
                yy=y+dy; xx=x+dx
                if yy<0 or yy>=H or xx<0 or xx>=W: continue
                if done[yy,xx]==1: continue
                done[yy,xx]=1
                if out[yy,xx]<kv: out[yy,xx]=kv             # raise into the filled surface
                key[ns]=out[yy,xx]; idx[ns]=yy*W+xx; ns+=1
                j=ns-1
                while j>0:
                    p=(j-1)//2
                    if key[p]>key[j]:
                        key[p],key[j]=key[j],key[p]; idx[p],idx[j]=idx[j],idx[p]; j=p
                    else: break
    return out

@njit(cache=True)
def d8_route(hf,land,order):
    """receiver index and drainage-area count on the FILLED surface (descending-height sweep)."""
    H,W=hf.shape; acc=np.ones((H,W),np.float32); rec=np.full((H,W),-1,np.int32); ln=np.zeros((H,W),np.float32)
    for t in range(order.size):
        k=order[t]; y=k//W; x=k-y*W
        if land[y,x]==0: continue
        best=-1e30; by=-1; bx=-1; bl=1.0
        for dy in range(-1,2):
            for dx in range(-1,2):
                if dx==0 and dy==0: continue
                yy=y+dy; xx=x+dx
                if yy<0 or yy>=H or xx<0 or xx>=W: continue
                L=1.0 if (dx==0 or dy==0) else 1.4142135
                d=(hf[y,x]-hf[yy,xx])/L
                if d>best: best=d; by=yy; bx=xx; bl=L
        if best>0:
            rec[y,x]=by*W+bx; acc[by,bx]+=acc[y,x]; ln[y,x]=bl
    return acc,rec,ln

@njit(cache=True)
def incise(h,rec,ln,acc,erod,K,m,n,kmpx,cls,acrit_lut):   # per-cell regime via class map + LUT (R-B1-5)
    """dz = K A^m S^n, capped at half the drop to the receiver (keeps the surface monotone -> no new sinks)."""
    H,W=h.shape; hr=h.ravel()
    for y in range(H):
        for x in range(W):
            if erod[y,x]==0: continue
            r=rec[y,x]
            if r<0: continue
            drop=h[y,x]-hr[r]
            if drop<=0: continue
            Akm=acc[y,x]*kmpx*kmpx
            if Akm<acrit_lut[cls[y,x]]: continue        # below the channel-head threshold the slope is hillslope, not river
            S=drop/(ln[y,x]*kmpx*1000.0)
            dz=K*(Akm**m)*(S**n)
            if dz>0.5*drop: dz=0.5*drop
            h[y,x]-=dz
    return h

def metrics(h,land,kmpx):
    order=np.argsort(-h.ravel()).astype(np.int32)
    acc,rec,ln=d8_route(np.ascontiguousarray(h),land.astype(np.uint8),order)
    ch=(acc>=150)&land; r=rec.ravel(); chf=ch.ravel(); i=np.where(chf&(r>=0))[0]
    cont=float(chf[r[i]].mean()) if i.size else 0.0
    interior=land.copy(); interior[0,:]=interior[-1,:]=interior[:,0]=interior[:,-1]=False
    sl=np.abs(cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3))+np.abs(cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3))
    flat=land&(sl<np.percentile(sl[land],40))
    return {"ch_density":round(float(ch.sum()/land.sum()),4),"ch_continuity":round(cont,4),
            "trunk_acc_p99":round(float(np.percentile(acc[ch],99))) if ch.any() else 0,
            "pit_frac":round(float(((rec<0)&interior).sum()/interior.sum()),5),
            "pitting_m":round(float((h-cv2.GaussianBlur(h,(0,0),3.0))[flat].std()),2),
            "valley_relief_m":round(float(np.percentile(h[land],85)-np.percentile(h[land],15))),
            "mean_m":round(float(h[land].mean())),"max_m":round(float(h[land].max()))}

# ---- inputs ----
reg=json.load(open(f"{A.root}/intermediates/registration_all.json"))[SL]
KMPD=113.97*1.60934; z=np.load(f"{D}/{SL}_rf1_masks.npz"); LAND=z["land"]; H0,W0=LAND.shape
kmpx=abs(reg["lat_deg"][1]-reg["lat_deg"][0])*KMPD/H0
base=np.load(f"{B}/{SL}_base_pre_erosion.npy",mmap_mode='r'); EROD=LAND&~z["lakes"]&~z["rift"]
if A.tile:
    x,y,S=A.tile; sl=(slice(y,y+S),slice(x,x+S))
else: sl=(slice(0,H0),slice(0,W0))
import os
state=f"{B}/{SL}_eroded_state{A.tag}.npy"; prog=state+".progress.json"
if A.resume and os.path.exists(state):
    h=np.ascontiguousarray(np.load(state)); done=json.load(open(prog))["passes"]
else:
    h=np.ascontiguousarray(base[sl].copy()); done=0
land=np.ascontiguousarray(LAND[sl]); erod=np.ascontiguousarray(EROD[sl]); del EROD
T(f"{SL}{' tile' if A.tile else ''} {h.shape} kmpx {kmpx:.3f}  K={A.K} iters={A.iters} droplets={A.droplets} brush={A.brush}")
CLS=np.zeros(h.shape,np.uint8); ACR_LUT=np.array([A.acrit,A.acrit,A.acrit,A.acrit],np.float32); DIF_LUT=np.array([A.diff]*4,np.float32)
if A.regions:                      # per-cell erosion regime from l3_erosion_regions.py (author 70/25/5 split)
    rz=np.load(f"{B}/{SL}_erosion_regions.npz"); CLS=np.ascontiguousarray(rz["cls"][sl])
    j=json.load(open(f"{B}/{SL}_erosion_regions.json"))
    ACR_LUT=np.array([j["acrit"]["1"],j["acrit"]["1"],j["acrit"]["2"],j["acrit"]["3"]],np.float32)
    DIF_LUT=np.array([j["diff"]["1"],j["diff"]["1"],j["diff"]["2"],j["diff"]["3"]],np.float32)
    f=j["fractions_low_med_high"]; T(f"regions: low/med/high {f}  A_crit {ACR_LUT[1:]} km2  D {DIF_LUT[1:]}")
DIFF_FIELD=DIF_LUT[CLS] if A.regions else None
# ---- fine-scale seed noise: band-limited value noise at wavelength seed_wl px, std = seed_noise metres, added on
# erodable land only. Physical role: the sub-grid surface irregularity real drainage organises around; without it a
# smooth slope yields parallel rills, not a dendritic network. Amplitude stays far below the dissection amplitude. ----
if A.seed_noise>0 and done==0:   # seed noise is applied once, on the first call of a resumable run
    Hh,Ww=h.shape; rng=np.random.default_rng(101)
    wl=A.seed_wl_km/kmpx if A.seed_wl_km>0 else A.seed_wl     # wavelength in km -> px, so all sheets match LP
    g=rng.standard_normal((max(2,int(Hh/wl)),max(2,int(Ww/wl)))).astype(np.float32)
    nz=cv2.resize(g,(Ww,Hh),interpolation=cv2.INTER_CUBIC); nz/=nz.std()
    h=(h+np.where(erod,A.seed_noise*nz,0)).astype(np.float32); del nz
    T(f"seed noise applied: {A.seed_noise:g} m std at {wl:.0f} px (~{wl*kmpx:.0f} km) wavelength")
m0=metrics(h,land,kmpx) if done==0 else {"resumed_at_pass":done}
T("before "+json.dumps(m0))
# ---- stream-power passes ----
npass=0 if A.droplet_only else (A.passes if A.passes>0 else A.iters)
for it in range(npass):
    hf=priority_flood(h,land.astype(np.uint8))
    order=np.argsort(-hf.ravel()).astype(np.int32)
    acc,rec,ln=d8_route(hf,land.astype(np.uint8),order)
    h=incise(h,rec,ln,acc,erod.astype(np.uint8),A.K,0.5,1.0,kmpx,CLS,ACR_LUT)
    if A.diff>0 or A.regions:                       # hillslope diffusion between channels: dh/dt = D * laplacian(h); smooths
        for _ in range(max(1,A.diff_iters)):          # interfluves so the fluvial network reads as valleys, not hachure
            lap=cv2.filter2D(h,cv2.CV_32F,LAP5)   # explicit 5-point stencil; cv2.Laplacian(ksize=3) is Sobel-scaled and unstable here
            h=np.where(erod,h+(DIFF_FIELD if DIFF_FIELD is not None else A.diff)*lap,h).astype(np.float32)
    T(f"  sp pass {done+it+1}/{A.iters}: mean {h[land].mean():.0f} m")
# ---- light droplet pass for hillslope texture (settings from the approved sweep) ----
if not A.tile and A.passes:
    save_atomic(state,h.astype(np.float32)); json.dump({"passes":done+npass,"target":A.iters},open(prog,"w"))
    T(f"state saved at pass {done+npass}/{A.iters}")
    if A.droplets<=0 or done+npass<A.iters: sys.exit()   # a stream-power chunk stops here; the closing metrics pass is memory-heavy and belongs to the final call
if A.droplets>0:
    src=open("scripts/l3_erode_rf1.py").read().replace("cache=True","cache=False"); ns={}
    a=src.index("def droplet"); b=src.index("def d8_acc")
    exec("@njit(cache=False)\n"+src[a:b].rsplit("@njit",1)[0],{"njit":njit,"np":np},ns)
    Hh,Ww=h.shape; total=int(A.droplets*Hh*Ww)
    dprog=state+".droplets.json" if not A.tile else None
    ddone=json.load(open(dprog))["done"] if (dprog and A.resume and os.path.exists(dprog)) else 0
    nd=min(A.droplet_chunk,total-ddone) if A.droplet_chunk else total-ddone
    if nd>0:
        h=ns["droplet"](np.ascontiguousarray(h),Hh,Ww,nd,erod.astype(np.uint8),7+ddone%1000,A.brush)
        T(f"droplet texture {ddone+nd}/{total}")
        if dprog:
            save_atomic(state,h.astype(np.float32)); json.dump({"done":ddone+nd,"total":total},open(dprog,"w"))
            if ddone+nd<total: T("droplet chunk saved; rerun to continue"); sys.exit()
m1=metrics(h,land,kmpx)
tag=f"K{A.K:g}_i{A.iters}_n{A.seed_noise:g}w{A.seed_wl:g}_a{A.acrit:g}D{A.diff:g}x{A.diff_iters}_d{A.droplets:g}{A.tag}"
out=f"{B}/tile_fluv_{SL}_{tag}" if A.tile else f"{B}/{SL}_eroded_{tag}"
np.save(out+".npy",h.astype(np.float32))
json.dump({"slug":SL,"tile":A.tile,"K":A.K,"iters":A.iters,"seed_noise_m":A.seed_noise,"seed_wl_px":A.seed_wl,"acrit_km2":A.acrit,"diff":A.diff,"diff_iters":A.diff_iters,"droplets":A.droplets,"brush":A.brush,"kmpx":kmpx,
           "before":m0,"after":m1},open(out+".json","w"),indent=1)
T("after  "+json.dumps(m1)); print(json.dumps({"tag":tag,"after":m1}))
