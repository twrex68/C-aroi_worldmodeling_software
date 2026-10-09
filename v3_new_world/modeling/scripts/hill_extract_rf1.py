"""Cëaroi v3 Phase A — authored HILL-EXTENT layer (R-B1-9).  v1.0  2026-09-18

The author drew a second, brown stamp type on ten new sheets (`Review/*hill extent.png`) marking hill /
badland / foothill extent and location.  Those sheets are re-exports of the extraction sheets with the
brown layer added, so the stamps are recovered by DIFFERENCING the two exports and keeping brown ink that
was not brown before: a colour rule on the hill sheet alone picks up ~20% contamination from mountain-glyph
shading, the difference picks up none (LP: 920 stamps, no glyph, no coast, verified by eye 2026-09-18).

Author rulings this implements:
  R-B1-9a  extent = SOFT DENSITY FIELD.  Stamps are ~22 km across and ~108 km apart, so a footprint reading
           leaves plain between them and a hard dilation puts a step at the belt margin.  The stamp mask is
           smoothed at 90 km, normalised per sheet by the density of a cluster interior, and turned into a
           membership W that feathers out over ~50 km.
  R-B1-9b  HEIGHT BY STAMP DENSITY: 300 m above the local plain where a belt is sparse, 900 m in the densest
           clusters, so the belts read as unevenly elevated country rather than one terrace.
  R-B1-9c  the derived foothill class (FOOT) is KEPT; the two are combined by maximum downstream.
  R-B1-9d  Ela Tarëm's hill sheet was exported at a different width; it is registered to the extraction
           frame by matching the two exports' land masks (scale + offset) before differencing.

out: intermediates/rf1/<slug>_rf1_hills.npz  {hill, W, lift_m, s, _meta}
usage: hill_extract_rf1.py SLUG BASE_SHEET HILL_SHEET [--reg] [--sigma-km 90] [--lo 300] [--hi 900]
"""
import sys,os,json,argparse,time,numpy as np,cv2
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
t0=time.time()
ap=argparse.ArgumentParser(); ap.add_argument("slug"); ap.add_argument("base"); ap.add_argument("hill")
ap.add_argument("--root",default="."); ap.add_argument("--reg",action="store_true")
ap.add_argument("--sigma-km",type=float,default=90.0); ap.add_argument("--lo",type=float,default=300.0)
ap.add_argument("--hi",type=float,default=900.0); ap.add_argument("--w0",type=float,default=0.10)
ap.add_argument("--w1",type=float,default=0.45); ap.add_argument("--min-px",type=int,default=200)
A=ap.parse_args(); SL=A.slug; OUT=f"{A.root}/intermediates/rf1"
def T(m): print(f"[{time.time()-t0:5.1f}s] {m}",flush=True)

def brown(x):
    r=x[...,0].astype(np.int16); g=x[...,1].astype(np.int16); b=x[...,2].astype(np.int16)
    return (r>b+25)&(g>b+8)&(r>g)&(r<215)&(r>55)&(b<125)
def landish(im,n=1400):
    w,h=im.size; s=im.resize((n,max(1,int(n*h/w))),Image.BILINEAR).convert("RGB")
    a=np.asarray(s).astype(np.int16); return ((a[...,2]-a[...,0])<=15)   # same B-R>15 water test as A1

B=Image.open(A.base); Hm=Image.open(A.hill); W,H=B.size
T(f"{SL} base {B.size} hill {Hm.size}")
reg=None
if Hm.size!=B.size or A.reg:
    # R-B1-9d: recover scale+offset from the two exports' land masks. Both sheets show the same continent on
    # open ocean, so area and centroid give the transform in closed form; a local IoU refine fixes the rest.
    # (Kal Ushar's hill sheet is a ~2.2x zoom, so a template search over a narrow scale band cannot find it.)
    n=1600
    lb=landish(B,n=n); sc=n/W                                   # base mask at 1/sc, hill mask at its own 1/sch
    lh=landish(Hm,n=n); sch=n/Hm.size[0]
    ab,ah=float(lb.sum()),float(lh.sum())
    f0=np.sqrt(ab/max(1.0,ah))                                  # hill-mask px -> base-mask px
    yb,xb=np.nonzero(lb); yh,xh=np.nonzero(lh)
    cb=(xb.mean(),yb.mean()); ch=(xh.mean(),yh.mean())
    def iou(f,dx,dy):
        w2,h2=int(round(lh.shape[1]*f)),int(round(lh.shape[0]*f))
        if w2<8 or h2<8 or w2>6000 or h2>6000: return -1
        r=cv2.resize(lh.astype(np.uint8),(w2,h2),interpolation=cv2.INTER_NEAREST).astype(bool)
        cv_=np.zeros_like(lb); x0,y0=int(round(dx)),int(round(dy))
        xs,ys=max(0,x0),max(0,y0); xe,ye=min(lb.shape[1],x0+w2),min(lb.shape[0],y0+h2)
        if xe<=xs or ye<=ys: return -1
        cv_[ys:ye,xs:xe]=r[ys-y0:ye-y0,xs-x0:xe-x0]
        return float((cv_&lb).sum())/max(1.0,float((cv_|lb).sum()))
    best=(-1,f0,cb[0]-ch[0]*f0,cb[1]-ch[1]*f0)
    for f in f0*np.arange(0.90,1.101,0.005):
        dx0=cb[0]-ch[0]*f; dy0=cb[1]-ch[1]*f
        for ddx in (-12,-6,-2,0,2,6,12):
            for ddy in (-12,-6,-2,0,2,6,12):
                v=iou(f,dx0+ddx,dy0+ddy)
                if v>best[0]: best=(v,f,dx0+ddx,dy0+ddy)
    v,f,dx,dy=best
    # mask px -> sheet px:  base_sheet = hill_sheet * (f*sch/sc) + dx/sc
    scale_sheet=f*sch/sc
    reg={"scale":round(float(scale_sheet),5),"dx_px":int(round(dx/sc)),"dy_px":int(round(dy/sc)),"iou":round(float(v),4)}
    T(f"registration: hill-sheet scale {reg['scale']:.4f} offset ({reg['dx_px']},{reg['dy_px']}) px  land IoU {v:.4f}")
    if v<0.97: T("  *** WARNING: weak land-mask match; check before trusting this sheet ***")
    del lb,lh

M=np.zeros((H,W),bool); band=1024; k5=np.ones((5,5),np.uint8)
HSRC=np.asarray(Hm.convert("RGB")) if reg is not None else None   # warped sheet is small enough to hold whole
for y0 in range(0,H,band):
    y1=min(H,y0+band)
    a=np.asarray(B.crop((0,y0,W,y1)).convert("RGB"))
    if reg is None: b=np.asarray(Hm.crop((0,y0,W,y1)).convert("RGB"))
    else:                                                          # hill px -> base px: x*scale+dx, y*scale+dy
        Mw=np.array([[reg["scale"],0,reg["dx_px"]],[0,reg["scale"],reg["dy_px"]-y0]],np.float32)
        b=cv2.warpAffine(HSRC,Mw,(W,y1-y0),flags=cv2.INTER_NEAREST)
    M[y0:y1]=brown(b)&~cv2.dilate(brown(a).astype(np.uint8),k5).astype(bool)
del HSRC
T(f"new-brown ink {int(M.sum())} px ({100*M.mean():.2f}% of frame)")

z=np.load(f"{OUT}/{SL}_rf1_masks.npz"); LAND=z["land"]
rg=json.load(open(f"{A.root}/intermediates/registration_all.json"))[SL]
kmpx=abs(rg["lat_deg"][1]-rg["lat_deg"][0])*113.97*1.60934/H      # same km/px as l3_continent_rf1.py
Mc=cv2.morphologyEx(M.astype(np.uint8),cv2.MORPH_CLOSE,k5)
n,l,st,cen=cv2.connectedComponentsWithStats(Mc,8); keep=st[1:,4]>=A.min_px
Mc=np.isin(l,np.nonzero(np.r_[False,keep])[0])
T(f"stamps >= {A.min_px} px: {int(keep.sum())}, median area {int(np.median(st[1:,4][keep])) if keep.any() else 0} px")

sg=A.sigma_km/kmpx
d=cv2.GaussianBlur(Mc.astype(np.float32),(0,0),sg)                       # local stamp-ink coverage at 90 km
dref=float(np.percentile(d[Mc],75)) if Mc.any() else 1.0                 # cluster-interior density, per sheet
s=np.clip(d/max(1e-9,dref),0,1).astype(np.float32); del d
# R-B1-9a membership ramp, derived per sheet rather than chosen: the ground MIDWAY BETWEEN two stamps at the
# sheet's own median spacing is by definition inside the belt, so that density is where W reaches 1. One stamp of
# area a contributes a/(2*pi*sg^2)*exp(-r^2/2sg^2) at range r; two flanking stamps at sp/2 give d_mid. W then
# feathers to 0 at 15% of d_mid, which puts the half-strength contour ~1 sigma outside the outermost stamp.
ar=st[1:,4][keep]; cc=cen[1:][keep]
if cc.shape[0]>3:
    from scipy.spatial import cKDTree
    sp=float(np.median(cKDTree(cc).query(cc,k=2)[0][:,1]))
else: sp=2*sg
amed=float(np.median(ar)) if ar.size else 1.0
d_mid=2.0*amed/(2*np.pi*sg*sg)*np.exp(-(sp/2)**2/(2*sg*sg))
s_mid=float(np.clip(d_mid/max(1e-9,dref),0.03,0.95)); w1=s_mid; w0=0.15*s_mid
T(f"ramp: spacing {sp*kmpx:.0f} km, stamp {np.sqrt(amed/np.pi)*kmpx:.0f} km radius -> d_mid {d_mid:.4f}, "
  f"dref {dref:.4f}, s_mid {s_mid:.3f}; W = smoothstep(s; {w0:.3f} -> {w1:.3f})")
t=np.clip((s-w0)/max(1e-6,w1-w0),0,1); Wt=(t*t*(3-2*t)).astype(np.float32); del t
Wt=np.where(LAND,Wt,0).astype(np.float32); s=np.where(LAND,s,0).astype(np.float32)
lift=(Wt*(A.lo+(A.hi-A.lo)*s)).astype(np.float32)
meta=(f"L3 R-B1-9 authored hill extent: diff({os.path.basename(A.hill)} - {os.path.basename(A.base)}) brown ink; "
      f"sigma {A.sigma_km:.0f} km, dref(p75 in-stamp) {dref:.4f}, spacing {sp*kmpx:.0f} km, W smoothstep {w0:.3f}-{w1:.3f} of s, "
      f"lift {A.lo:.0f}-{A.hi:.0f} m by density; land W>0.5 {100*(Wt[LAND]>0.5).mean():.1f}%")
np.savez_compressed(f"{OUT}/{SL}_rf1_hills.npz",hill=Mc,W=Wt,s=s,lift_m=lift,
    _meta=np.array(meta),reg=np.array(json.dumps(reg) if reg else "none"))
print(json.dumps({"slug":SL,"stamps":int(keep.sum()),"ink_pct_land":round(100*float(Mc[LAND].mean()),2),
  "dref":round(dref,4),"spacing_km":round(sp*kmpx),"s_mid":round(s_mid,3),"ramp":[round(w0,3),round(w1,3)],"land_W_gt_half_pct":round(100*float((Wt[LAND]>0.5).mean()),1),
  "land_W_gt_0_pct":round(100*float((Wt[LAND]>0.02).mean()),1),
  "lift_mean_in_belt_m":round(float(lift[Wt>0.5].mean()) if (Wt>0.5).any() else 0),
  "lift_max_m":round(float(lift.max())),"registration":reg}))
T("hills saved")
