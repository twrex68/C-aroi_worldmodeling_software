"""Cëaroi v3 B1 — hydraulic erosion + stream-power incision at RF1, with a tile mode for the approved settings
sweep (droplet density x brush radius) and its two acceptance metrics.
  channel continuity: share of channel cells (D8 accumulation >= ACC_TH) whose downstream neighbour is also a
                      channel cell -> 1.0 = fully connected dendritic network, low = disconnected pits/segments
  pitting:            std of (h - 3px-blur h) over low-slope ground -> high = granular pitting, low = clean
usage: l3_erode_rf1.py SLUG --tile X Y SIZE --dens D --brush R [--stream] [--tag T]
       l3_erode_rf1.py SLUG --full --dens D --brush R --chunk N --resume
Physics: Lague-style droplet (inertia/capacity/erode/deposit/evaporation) on the pre-erosion base; then optional
stream-power pass dz = K * A^m * S^n on the D8 network (m=0.5, n=1) which pulls trunk valleys into continuity.
"""
import sys, json, argparse, time, numpy as np, cv2
from numba import njit
ap=argparse.ArgumentParser(); ap.add_argument("slug"); ap.add_argument("--root",default=".")
ap.add_argument("--tile",nargs=3,type=int); ap.add_argument("--full",action="store_true")
ap.add_argument("--dens",type=float,default=1.5); ap.add_argument("--brush",type=int,default=2)
ap.add_argument("--stream",action="store_true"); ap.add_argument("--tag",default="")
ap.add_argument("--chunk",type=int,default=8_000_000); ap.add_argument("--resume",action="store_true")
ap.add_argument("--seed",type=int,default=7)
A=ap.parse_args(); SL=A.slug; D=f"{A.root}/intermediates/rf1"; B=f"{D}/b1"
t0=time.time(); T=lambda m: print(f"[{time.time()-t0:5.1f}s] {m}",flush=True)
ACC_TH=150

@njit(cache=True)
def droplet(h,H,W,ndrop,erodable,seed,brush):
    np.random.seed(seed)
    inertia=0.055; cap=5.0; minslope=0.012; erode=0.32; deposit=0.28; evap=0.018; grav=9.0; life=44
    for _ in range(ndrop):
        px=np.random.uniform(1,W-2); py=np.random.uniform(1,H-2)
        dx=0.0; dy=0.0; speed=1.0; water=1.0; sed=0.0
        for _l in range(life):
            xi=int(px); yi=int(py); fx=px-xi; fy=py-yi
            if erodable[yi,xi]==0: break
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
                tot=0.0
                for by in range(-brush,brush+1):
                    for bx in range(-brush,brush+1):
                        yy=yi+by; xx=xi+bx
                        if 0<=yy<H and 0<=xx<W and erodable[yy,xx]:
                            tot+=1.0/(1.0+(bx*bx+by*by)**0.5)
                if tot>0:
                    for by in range(-brush,brush+1):
                        for bx in range(-brush,brush+1):
                            yy=yi+by; xx=xi+bx
                            if 0<=yy<H and 0<=xx<W and erodable[yy,xx]:
                                h[yy,xx]-=er*(1.0/(1.0+(bx*bx+by*by)**0.5))/tot
                sed+=er
            speed=(max(0.0,speed*speed+dh*grav))**0.5; water*=(1-evap)
    return h

@njit(cache=True)
def d8_acc(h,land,order):
    H,W=h.shape; acc=np.ones((H,W),np.float32); rec=np.full((H,W),-1,np.int64)
    for idx in range(order.size):                 # descending height: a cell drains before its receiver is used
        k=order[idx]; y=k//W; x=k-y*W
        if land[y,x]==0: continue
        best=-1e30; by=-1; bx=-1
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                if dx==0 and dy==0: continue
                yy=y+dy; xx=x+dx
                if yy<0 or yy>=H or xx<0 or xx>=W: continue
                d=(h[y,x]-h[yy,xx])/((dx*dx+dy*dy)**0.5)
                if d>best: best=d; by=yy; bx=xx
        if best>0:
            rec[y,x]=by*W+bx; acc[by,bx]+=acc[y,x]
    return acc,rec

def metrics(h,land):
    H,W=h.shape
    order=np.argsort(-h.ravel()).astype(np.int64)
    acc,rec=d8_acc(np.ascontiguousarray(h),land.astype(np.uint8),order)
    ch=(acc>=ACC_TH)&land
    r=rec.ravel(); chf=ch.ravel(); idx=np.where(chf&(r>=0))[0]
    cont=float(chf[r[idx]].mean()) if idx.size else 0.0
    dens=float(ch.sum()/max(1,land.sum()))
    sl=np.abs(cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3))+np.abs(cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3))
    flat=land&(sl<np.percentile(sl[land],40))
    hp=h-cv2.GaussianBlur(h,(0,0),3.0)
    interior=land.copy(); interior[0,:]=interior[-1,:]=interior[:,0]=interior[:,-1]=False
    pit=float(((rec<0)&interior).sum()/max(1,interior.sum()))
    trunk=float(np.percentile(acc[ch],99)) if ch.any() else 0.0
    return {"channel_continuity":round(cont,4),"channel_density":round(dens,4),"pit_frac":round(pit,5),"trunk_acc_p99":round(trunk),
            "pitting_m":round(float(hp[flat].std()),2),
            "relief_p99":round(float(np.percentile(h[land],99))),"mean_m":round(float(h[land].mean()))}

def stream_power(h,land,K=0.55,m=0.5,n=1.0,iters=3):
    """dz = K A^m S^n, applied on the D8 network (A in cells, S dimensionless); pulls trunks into continuity."""
    for _ in range(iters):
        order=np.argsort(-h.ravel()).astype(np.int64)
        acc,rec=d8_acc(np.ascontiguousarray(h),land.astype(np.uint8),order)
        r=rec.ravel(); hf=h.ravel(); S=np.zeros_like(hf)
        ok=r>=0; S[ok]=np.maximum(0.0,(hf[ok]-hf[r[ok]]))
        dz=K*(acc.ravel()**m)*(S/np.maximum(1.0,1.0))**n*1e-3
        hf-=np.where(ok&land.ravel(),np.minimum(dz,S*0.5),0.0)
        h=hf.reshape(h.shape)
    return h

base=np.load(f"{B}/{SL}_base_pre_erosion.npy")
z=np.load(f"{D}/{SL}_rf1_masks.npz"); LAND=z["land"]; ER=(LAND&~z["lakes"]&~z["rift"])
if A.tile:
    x,y,S=A.tile; h=np.ascontiguousarray(base[y:y+S,x:x+S].copy()); er=np.ascontiguousarray(ER[y:y+S,x:x+S]); ld=np.ascontiguousarray(LAND[y:y+S,x:x+S])
    nd=int(A.dens*S*S); T(f"tile {x},{y},{S} droplets {nd/1e6:.2f}M brush {A.brush}")
    m0=metrics(h,ld)
    h=droplet(h,S,S,nd,er.astype(np.uint8),A.seed,A.brush); T("droplets done")
    if A.stream: h=stream_power(h,ld); T("stream-power done")
    m1=metrics(h,ld)
    out=f"{B}/tile_{SL}_d{A.dens}_b{A.brush}{'_sp' if A.stream else ''}{A.tag}"
    np.save(out+".npy",h.astype(np.float32))
    json.dump({"tile":[x,y,S],"dens":A.dens,"brush":A.brush,"stream":bool(A.stream),"before":m0,"after":m1},open(out+".json","w"),indent=1)
    print(json.dumps({"dens":A.dens,"brush":A.brush,"stream":bool(A.stream),"after":m1}))
else:
    H,W=base.shape; st=f"{B}/{SL}_eroded{A.tag}.npy"
    import os
    h=np.load(st) if (A.resume and os.path.exists(st)) else base.copy()
    done=json.load(open(st+".progress.json"))["done"] if (A.resume and os.path.exists(st+".progress.json")) else 0
    target=int(A.dens*H*W); nd=min(A.chunk,target-done)
    if nd>0:
        h=droplet(np.ascontiguousarray(h),H,W,nd,ER.astype(np.uint8),A.seed+done,A.brush)
        np.save(st,h.astype(np.float32)); json.dump({"done":done+nd,"target":target},open(st+".progress.json","w"))
        T(f"droplets {done+nd}/{target}")
    else: T("droplet target already reached")
