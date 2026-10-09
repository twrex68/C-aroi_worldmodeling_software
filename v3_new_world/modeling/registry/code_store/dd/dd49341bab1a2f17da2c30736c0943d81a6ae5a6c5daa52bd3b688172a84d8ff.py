"""Cëaroi v3 Phase A — NATIVE-RESOLUTION (RF1) continent extraction.  v1.0  2026-09-16 (S1/A1)

Method = continent_extract_final.py / lp_extract_final.py / lp_lakes_fix.py (RF2, signed off), ported to
native resolution, cv2 morphology/labelling (fits 3.9 GB VM, <3 min/step), plus S1 author rulings:
  R-S1-1  lstd window + stamp opening stay NATIVE pixels (5 px window, 2x2 opening); all other kernels
          keep their physical size via rr() (= RF2 kernel x2).
  R-S1-2  LONE-PEAK class: range-density blobs with area < LONE_PX (10,000 native px, the natural size
          break in LP + Alturëasia RF2 blob histograms) are lone peaks (1-4 glyphs), not ranges.
          Passes are therefore only sought between RANGE segments (lone peaks don't flank passes).
  R-S1-3  LSTD threshold chosen per sheet by sweep: lowest T with coast/lake-edge stamp FP <= 0.1%.
Freshwater (all sheets): enclosed water (not touching sheet border) = lake; lakes are carried as LAND
(bug #4) with a separate lakes mask.  LP: falls-channel barrier (two largest black annotation marks,
dilated rr(14)) applied before the enclosed test; Riftlands grey-disc detection; yellow drainage line.
Annotations locate/classify only — never define extent.

usage:
  continent_extract_rf1.py SLUG SRC --sweep 8,10,...      stamp/density stage only, stats+montage
  continent_extract_rf1.py SLUG SRC --lstd T [--anno ANNO] full extraction -> intermediates/rf1/
"""
import sys, os, json, argparse, time, numpy as np, cv2
from pathlib import Path
from c1_registration_review_v1 import sha256
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
t0=time.time()
ap=argparse.ArgumentParser(); ap.add_argument("slug"); ap.add_argument("src")
ap.add_argument("--sweep"); ap.add_argument("--lstd",type=float); ap.add_argument("--anno")
ap.add_argument("--root",default=".")
ap.add_argument("--mountain-support", help="Fresh hill-art glyph separation mask; no historical masks")
ap.add_argument("--win",type=int,default=5)      # lstd window px (R-S1-1: 5 native; 10 = RF2 physical size)
ap.add_argument("--erode",type=float)          # override LAND_ER margin (rr units)
ap.add_argument("--lone",type=int); ap.add_argument("--lone-auto",action="store_true")            # LONE_PX override (per-sheet natural break)
ap.add_argument("--close",type=int,default=0)    # optional glyph-silhouette closing (px) of stamp strokes before density
ap.add_argument("--crops",default="")   # "x,y;x,y" native crop centres for montage
A=ap.parse_args()
if A.sweep: raise ValueError("Historical inherited-mask sweep disabled in fresh extraction")
if not A.mountain_support: raise ValueError("R3 requires direct hill-art mountain/hill separation for all sheets")
if A.lstd is None: raise ValueError("Explicit recorded contrast threshold required")
SL=A.slug; OUT=f"{A.root}/intermediates/rf1"; DG=f"{OUT}/diag"; os.makedirs(DG,exist_ok=True)
if list(Path(OUT).glob(f"*{SL}*")): raise FileExistsError("Use a new extraction run directory")
cv2.setNumThreads(1)
LONE_PX_AUTO=[None]
R_TH=0.20; F_TH=0.05; ERODE=2.0 if SL=="lp" else 5.0; LONE_PX=10000
if A.erode is not None: ERODE=A.erode
if A.lone: LONE_PX=A.lone
def T(msg): print(f"[{time.time()-t0:5.1f}s] {msg}",flush=True)
def u8(m): return m.astype(np.uint8)
def dil(m,k): return cv2.dilate(u8(m),np.ones((k,k),np.uint8)).astype(bool)
def ero(m,k): return cv2.erode(u8(m),np.ones((k,k),np.uint8)).astype(bool)
def opn(m,k): return cv2.morphologyEx(u8(m),cv2.MORPH_OPEN,np.ones((k,k),np.uint8)).astype(bool)
def cls(m,k): return cv2.morphologyEx(u8(m),cv2.MORPH_CLOSE,np.ones((k,k),np.uint8)).astype(bool)
def label(m): n,l,st,cen=cv2.connectedComponentsWithStats(u8(m),connectivity=8,ltype=cv2.CV_32S); return n,l,st,cen

im=np.asarray(Image.open(A.src).convert("RGB")); H0,W0=im.shape[:2]
SUPPORT = np.load(A.mountain_support, allow_pickle=False) if A.mountain_support else None
if SUPPORT is not None and (SUPPORT.shape != (H0,W0) or SUPPORT.dtype != bool):
    raise ValueError("Mountain support must match authoritative art native frame")
rr=lambda px:max(1,int(round(px*W0/4096)))
Rc=im[:,:,0].astype(np.int16); Bc=im[:,:,2].astype(np.int16); Gc=im[:,:,1].astype(np.int16)
OCEAN=(Bc-Rc)>15; LANDraw=~OCEAN
green=(Gc-(Rc+Bc)/2).astype(np.float32); del Rc,Bc,Gc
br=im.astype(np.float32).mean(2)
m=cv2.boxFilter(br,-1,(A.win,A.win),borderType=cv2.BORDER_REFLECT); m2=cv2.boxFilter(br*br,-1,(A.win,A.win),borderType=cv2.BORDER_REFLECT)
lstd=np.sqrt(np.clip(m2-m*m,0,None)); del m,m2
# ---- glyph pin-hole fix (S1 bug fix): blue-grey shading inside mountain glyphs passes B-R>15 and was read as
# ~20k tiny water specks (LP) -> LAND pin-holes -> LAND_ER erosion shredded glyphs (why LP needed ERODE=2).
# Rule: a water component < PIN_PX that touches the provisional glyph zone AND is not flat (drawn water is a flat
# fill: <50% of its pixels with lstd<3) is glyph shading -> land. Flat small bodies stay water (possible tarns).
PIN_PX=400
n,l,st,_=label(OCEAN)
gz=dil((lstd>8)&~OCEAN,9)
touch=np.bincount(l[gz&OCEAN],minlength=n)>0
flat=np.bincount(l[OCEAN&(lstd<3)],minlength=n)/np.maximum(st[:,4],1)
pin=(st[:,4]<PIN_PX)&touch&(flat<0.5); pin[0]=False
kept_small_flat=int(((st[:,4]<PIN_PX)&touch&(flat>=0.5)).sum()-(0 if st[0,4]>=PIN_PX else 0))
OCEAN=OCEAN&~pin[l]; LANDraw=~OCEAN; del l
PIN_STATS={"pinholes_filled":int(pin.sum()),"pin_px":int(st[pin,4].sum()),"small_flat_water_kept_near_glyphs":kept_small_flat}
LAND_ER=ero(LANDraw,rr(ERODE)); T(f"{SL} {H0}x{W0} loaded, lstd done, {PIN_STATS}")

RIFT=np.zeros_like(LANDraw)
if SL=="lp":
    RIFT=(np.abs(green)<10)&(br>60)&(br<190)&(lstd<6)&LANDraw
    RIFT=opn(RIFT,rr(5)); n,l,st,_=label(RIFT)
    if n>1:
        big=1+int(np.argmax(st[1:,4])); RIFT=(l==big) if st[big,4]>rr(15)**2 else np.zeros_like(RIFT)
        RIFT=cls(RIFT,rr(10))
        from scipy.ndimage import binary_fill_holes
        RIFT=binary_fill_holes(RIFT)   # S1 fix: Sil crater glyphs punched holes in the disc and were read as lone peaks
        cs_,_=cv2.findContours(u8(RIFT),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)   # ...and a rim notch (drawn disc is convex)
        hull=np.zeros((H0,W0),np.uint8); cv2.fillPoly(hull,[cv2.convexHull(max(cs_,key=cv2.contourArea))],1)
        RIFT=hull.astype(bool)&LANDraw
del green,br

def lone_break(R0):
    """Lone-peak cut-off from the sheet's own glyph size, not from an absolute pixel number: most density blobs are
    single glyphs, so the MODE of the log-area distribution is one glyph, and the author's reading of a lone peak is
    a cluster of up to ~3 glyphs. Reproduces the hand-picked values (LP 10,000 px, Alturasia 30,000 px)."""
    n,l,st,_=label(R0); a=st[1:,4]; a=a[a>=500]
    if a.size<6: return 10000
    la=np.log(a); h,e=np.histogram(la,bins=12)
    mode=float(np.exp((e[int(np.argmax(h))]+e[int(np.argmax(h))+1])/2))
    cut=3.0*mode
    # guard rails: on sheets with few, merged massifs the mode is a whole chain, and on sheets of small stamps it is
    # a speck. The cut must leave the big chains as ranges and let some blobs be lone peaks.
    cut=min(max(cut,np.percentile(a,25)),np.percentile(a,60))
    return int(round(min(max(cut,2000),150000)))

def classify(t):
    STAMP=opn((lstd>t)&LAND_ER&~RIFT,2)
    if SUPPORT is not None: STAMP &= SUPPORT
    if A.close: STAMP=cls(STAMP,A.close)&LAND_ER&~RIFT
    dens=cv2.boxFilter(STAMP.astype(np.float32),-1,(rr(16),rr(16)),borderType=cv2.BORDER_REFLECT)
    np.savez_compressed(f"{OUT}/{SL}_mountain_density_v3.npz",density=dens,
        _meta=np.array(json.dumps({"producer":"continent_extract_v3.py","source_sha256":sha256(A.src),
        "method":"Native local coverage of mountain contrast ink", "kernel_native_px":rr(16),
        "units":"fraction", "status":"Extraction evidence, not height; individual-stamp size must be resolved separately"})))
    R0=(dens>R_TH)&LAND_ER&~RIFT
    FOOT=((dens>F_TH)|STAMP)&~R0&LAND_ER&~RIFT
    global LONE_PX
    AUTHOR_LONE={"lp":10000,"alturasia":30000}          # signed off at the A1 gate; the rule is used for the rest
    if A.lone_auto and LONE_PX_AUTO[0] is None and SL in AUTHOR_LONE:
        LONE_PX_AUTO[0]=AUTHOR_LONE[SL]; LONE_PX=LONE_PX_AUTO[0]; T(f"lone-peak break (author-set): {LONE_PX} px")
    if A.lone_auto and LONE_PX_AUTO[0] is None:
        LONE_PX_AUTO[0]=lone_break(R0); LONE_PX=LONE_PX_AUTO[0]; T(f"lone-peak natural break: {LONE_PX} px")
    n,l,st,_=label(R0); small=np.zeros(n,bool); small[1:]=st[1:,4]<LONE_PX
    LONE=small[l]; RANGE=R0&~LONE
    # S1 cleanup: isolated foothill specks (no mountain class within rr(8), area < rr(10)^2) are paint noise
    n,l,st,_=label(FOOT); near=np.bincount(l[dil(R0,rr(8))&FOOT],minlength=n)>0
    spk=(~near)&(st[:,4]<rr(10)**2); spk[0]=False; FOOT=FOOT&~spk[l]
    return STAMP,RANGE,LONE,FOOT

coastband=LAND_ER&dil(OCEAN,21)
def crops_png(tag,rows):
    cs=[tuple(int(v) for v in c.split(",")) for c in A.crops.split(";") if c]
    if not cs: return
    S=600; tiles=[]
    for lab_,(STAMP,RANGE,LONE,FOOT) in rows:
        row=[]
        for cx,cy in cs:
            x0=int(np.clip(cx-S//2,0,W0-S)); y0=int(np.clip(cy-S//2,0,H0-S)); sl=(slice(y0,y0+S),slice(x0,x0+S))
            b=im[sl].astype(np.float32); o=b.copy()
            for mk,col,al in [(FOOT,(232,178,64),.45),(RANGE,(200,40,40),.45),(LONE,(200,40,200),.5)]:
                mm=mk[sl]; o[mm]=o[mm]*(1-al)+np.array(col)*al
            o[STAMP[sl]]=(255,255,255)
            o[(LANDraw[sl]&~ero(LANDraw[sl],3))]=(20,20,20)
            t_=Image.fromarray(o.astype(np.uint8)).resize((300,300),Image.LANCZOS)
            row.append(np.asarray(t_))
        r=np.concatenate(row,1); r=np.ascontiguousarray(r)
        cv2.putText(r,lab_,(6,22),cv2.FONT_HERSHEY_SIMPLEX,0.7,(255,255,0),2)
        tiles.append(r)
    Image.fromarray(np.concatenate(tiles,0)).save(f"{DG}/{SL}_{tag}.png")

if A.sweep:
    ts=[float(v) for v in A.sweep.split(",")]; res=[]; rows=[]
    b2=f"{A.root}/intermediates/rf2_baseline"
    up=lambda a: cv2.resize(u8(a),(W0,H0),interpolation=cv2.INTER_NEAREST).astype(bool)
    FEAT_FIXED=dil(up(np.load(f"{b2}/{SL}_ranges.npy"))|up(np.load(f"{b2}/{SL}_foot.npy")),41)
    tot=LANDraw.sum()
    for t in ts:
        STAMP,RANGE,LONE,FOOT=classify(t)
        feat=FEAT_FIXED   # T-independent exclusion: RF2-baseline range|foot dilated 41 px (else the metric drifts with T)
        cfp=float((STAMP&coastband&~feat).sum()/max(1,(coastband&~feat).sum()))
        r={"lstd":t,"ranges_pct":round(100*RANGE.sum()/tot,2),"lone_pct":round(100*LONE.sum()/tot,2),
           "foot_pct":round(100*FOOT.sum()/tot,2),"stamp_pct":round(100*STAMP.sum()/tot,2),
           "coast_stamp_fp_pct":round(100*cfp,3),"n_lone":int(label(LONE)[0]-1),"n_range":int(label(RANGE)[0]-1)}
        n_,l_,st_,_=label((RANGE|LONE)); a_=st_[1:,4]; a_=a_[a_>=200]
        e_=np.array([200,1000,2500,5000,7500,10000,15000,20000,30000,45000,70000,120000,10**7])
        r["blob_hist_px"]=list(zip(e_[:-1].tolist(),np.histogram(a_,e_)[0].tolist()))
        res.append(r); T(str({k:v for k,v in r.items() if k!="blob_hist_px"})); print("   blobs:",r["blob_hist_px"]); rows.append((f"LSTD {t:g}",(STAMP,RANGE,LONE,FOOT)))
    json.dump({"slug":SL,"frame":[H0,W0],"pinholes":PIN_STATS,"erode":ERODE,"win":A.win,"rulings":"R-S1-1,R-S1-2","results":res},open(f"{DG}/{SL}_lstd_sweep_w{A.win}_c{A.close}_e{ERODE:g}.json","w"),indent=1)
    crops_png(f"lstd_sweep_montage_w{A.win}_c{A.close}_e{ERODE:g}",rows); T("sweep done"); sys.exit()

# ---------------- full extraction ----------------
t=A.lstd; STAMP,RANGE,LONE,FOOT=classify(t); T("classified")
# passes between substantial RANGE segments (vectorised)
# R-S1-4 (author, S1 gate): passes are sought between ANY two mountain segments - ranges AND lone peaks.
# Each pass records its flank type (range-range / range-lone / lone-lone) so B1 can treat them separately.
BIG=opn(RANGE|LONE,rr(3)); n,l,st,_=label(BIG); keep=np.zeros(n,bool); keep[1:]=st[1:,4]>=rr(10)**2
BIG=keep[l]; nB,rlB,_,_=label(BIG)
seg_is_range=np.zeros(nB,bool)
if nB>1: seg_is_range[np.unique(rlB[BIG&RANGE])]=True; seg_is_range[0]=False
gaps=cls(BIG,rr(12))&~BIG&LAND_ER&~dil(OCEAN,rr(6))
ng,gl,gst,gcen=label(gaps); ok=np.zeros(ng,bool)
if ng>1:
    szok=np.zeros(ng,bool); szok[1:]=(gst[1:,4]>=rr(2)**2)&(gst[1:,4]<=rr(12)**2)
    gl=np.where(szok[gl],gl,0).astype(np.float32)
    gld=cv2.dilate(gl,np.ones((rr(3),rr(3)),np.uint8)).astype(np.int64)
    sel=(gld>0)&BIG
    pairs=np.unique(gld[sel]*(nB+1)+rlB[sel])
    g_of=pairs//(nB+1); s_of=pairs%(nB+1); cnt=np.bincount(g_of,minlength=ng); ok=cnt>=2; ok[0]=False
    nr=np.bincount(g_of,weights=seg_is_range[s_of].astype(float),minlength=ng)
PASS=ok[gl.astype(np.int64) if ng>1 else gl]
ptype=lambda i: "range-range" if nr[i]>=2 else ("range-lone" if nr[i]==1 else "lone-lone")
pass_pts=[[int(gcen[i,0]),int(gcen[i,1]),ptype(i)] for i in np.where(ok)[0]]
pass_types={t:sum(1 for p_ in pass_pts if p_[2]==t) for t in ("range-range","range-lone","lone-lone")}
T(f"passes {len(pass_pts)} {pass_types}")
del gl
# freshwater
barrier=np.zeros_like(OCEAN); DRAIN=np.zeros_like(OCEAN); falls_xy=None
if A.anno:
    aa=np.asarray(Image.open(A.anno).convert("RGB"))
    if aa.shape[:2]!=(H0,W0): raise ValueError("Annotation frame mismatch; explicit registration required")
    Ra,Ga,Ba=[aa[:,:,i].astype(np.int16) for i in range(3)]
    black=(Ra<55)&(Ga<55)&(Ba<55)&~dil(RANGE|LONE,rr(6))&~dil(RIFT,rr(20))   # Sil pit glyphs in the Riftlands are also black
    yel=(Ra>205)&(Ga>195)&(Ba<100); del aa,Ra,Ga,Ba
    n,l,st,cen=label(dil(black,rr(2)))
    el=np.maximum(st[:,2],st[:,3])/np.maximum(1,np.minimum(st[:,2],st[:,3]))   # falls marks are drawn as strokes
    cand=np.where((el>=2.0)&(np.arange(n)>0))[0]
    top=cand[np.argsort(st[cand,4])[::-1][:2]]; falls=np.isin(l,top)
    assert np.hypot(*(cen[top[0]]-cen[top[1]]))<rr(60), "falls marks not adjacent - check annotation sheet"
    falls_xy=[int(cen[top,0].mean()),int(cen[top,1].mean())]
    barrier=dil(falls,rr(14)); DRAIN=dil(yel,rr(2)); del l
    T(f"falls channel at native x,y={falls_xy} (RF2 ref ~x2300,y779 x2 = 4600,1558)")
oc=opn(OCEAN&~barrier,rr(3)); n,l,st,_=label(oc)
bl=np.unique(np.concatenate([l[0],l[-1],l[:,0],l[:,-1]])); isb=np.zeros(n,bool); isb[bl]=True; isb[0]=True
LAKES=(~isb[l])&oc&~dil(RANGE|LONE,rr(3))&~dil(RIFT,rr(3))
n,l,st,_=label(LAKES); big=np.zeros(n,bool); big[1:]=st[1:,4]>=(rr(5) if SL=="lp" else rr(6))**2
LAKES=big[l]; n,l,st,_=label(LAKES)
# glyph-face fix (S1): flat blue-grey faces of mountain stamps survive the pin-hole rule, and because RANGE is
# built on the eroded land mask they sit >rr(3) inside a range hole. Small (<GLYPH_FACE_PX) water bodies touching
# the mountain classes within the erosion margin are stamp faces -> land. Drawn lakes are >=8k px on both sheets.
GLYPH_FACE_PX=2000
near=dil(RANGE|LONE,rr(ERODE)+rr(4))
tch=np.bincount(l[near&LAKES],minlength=n)>0
face=(st[:,4]<GLYPH_FACE_PX)&tch; face[0]=False
FACES=face[l]; OCEAN=OCEAN&~FACES; LANDraw=LANDraw|FACES; LAKES=LAKES&~FACES
PIN_STATS["glyph_faces_to_land"]=int(face.sum())
n,l,st,_=label(LAKES)
LAND=LANDraw|LAKES; tot=LAND.sum()
lake_bodies=int(n-1); largest=float(100*st[1:,4].max()/tot) if n>1 else 0.0
stats={"slug":SL,"frame":[H0,W0],"lstd":t,"land_frame_pct":round(100*LAND.mean(),3),
  "ranges_pct":round(100*RANGE.sum()/tot,2),"lone_pct":round(100*LONE.sum()/tot,2),"foot_pct":round(100*FOOT.sum()/tot,2),
  "lakes_pct":round(100*LAKES.sum()/tot,2),"lake_bodies":lake_bodies,"largest_lake_pct":round(largest,2),
  "rift_pct":round(100*RIFT.sum()/tot,2),"passes":len(pass_pts),"pass_types":pass_types,"n_range_segments":int(label(RANGE)[0]-1),
  "n_lone":int(label(LONE)[0]-1),"falls_xy":falls_xy,"pass_xy":pass_pts,
  "pinholes":PIN_STATS,"rulings":["R-S1-1 native lstd window","R-S1-2 lone<10000px","R-S1-3 lstd per-sheet sweep","R-S1-4 passes flanked by ranges or lone peaks"]}
SIL=np.zeros_like(RIFT); sil_xy=[]
if RIFT.any():   # Sil crater glyphs: dark stamp clusters inside the Riftlands disc -> drawn crater positions for B1
    dark=RIFT&(np.asarray(Image.open(A.src).convert("L"))<90)
    n,l,st,cen=label(dil(dark,rr(8))&RIFT)          # merge fragments of one crater glyph
    keep=np.zeros(n,bool); keep[1:]=st[1:,4]>=rr(8)**2; SIL=keep[l]&dil(dark,rr(2))
    pts=[[float(cen[i,0]),float(cen[i,1]),float(st[i,4])] for i in np.where(keep)[0]]
    merged=True
    while merged:                                   # one crater stamp = several rock fragments; merge within rr(40)
        merged=False
        for a in range(len(pts)):
            for b in range(a+1,len(pts)):
                if np.hypot(pts[a][0]-pts[b][0],pts[a][1]-pts[b][1])<rr(40):
                    wa,wb=pts[a][2],pts[b][2]; pts[a]=[(pts[a][0]*wa+pts[b][0]*wb)/(wa+wb),(pts[a][1]*wa+pts[b][1]*wb)/(wa+wb),wa+wb]
                    pts.pop(b); merged=True; break
            if merged: break
    sil_xy=[[int(x),int(y),int(a_)] for x,y,a_ in sorted(pts,key=lambda q:-q[2])]
stats["sil_xy_area"]=sil_xy
json.dump(stats,open(f"{OUT}/{SL}_rf1_stats.json","w"),indent=1)
meta=(f"A1 RF1 native extraction {SL} {H0}x{W0}: continent_extract_rf1.py v1.0, LSTD {t:g} (5px native window), "
      f"R_TH {R_TH} F_TH {F_TH} ERODE {ERODE} LONE_PX {LONE_PX}; land=B-R<=15 minus glyph pin-holes, plus lakes; win {A.win}px; pinholes {PIN_STATS['pinholes_filled']}; ranges {stats['ranges_pct']}% "
      f"lone {stats['lone_pct']}% foot {stats['foot_pct']}% lakes {stats['lakes_pct']}% passes {len(pass_pts)}")
provenance = {"producer": "continent_extract_v3.py", "status": "R3 direct hill-art extraction; pending visual review; no inherited terrain",
    "field_semantics":{"foot":"Mountain-ink fringe only, NOT physical foothills; R3 prohibits automatic rough-country lift from this field",
                       "ranges":"Dense mountain ink group", "lone":"Small mountain ink groups; lone/scattered mountains or small ranges"},
    "source": str(Path(A.src).resolve()), "source_sha256": sha256(A.src),
    "script_sha256": sha256(__file__), "mountain_support": A.mountain_support,
    "support_sha256": sha256(A.mountain_support) if A.mountain_support else None,
    "annotation_sha256": sha256(A.anno) if A.anno else None, "parameters": vars(A), "method": meta}
meta = json.dumps(provenance)
np.savez_compressed(f"{OUT}/{SL}_rf1_masks.npz",land=LAND,ocean=OCEAN&~LAKES,ranges=RANGE,lone=LONE,foot=FOOT,
    lakes=LAKES,passes=PASS,rift=RIFT,sil=SIL,drain=DRAIN,stamp=STAMP,_meta=np.array(meta))
T("saved npz: "+meta)
# overlay (full native -> half-res JPEG) + stamps at 1:1 crops
del coastband
ov=(im.astype(np.uint16)*55//100).astype(np.uint8)
lm=LAND; ov[lm]=(im[lm].astype(np.uint16)*80//100).astype(np.uint8)
for mk,col in [(FOOT,(232,178,64)),(RANGE,(200,40,40)),(LONE,(210,60,210)),(RIFT,(150,80,180)),(LAKES,(40,120,225)),(DRAIN,(0,210,220))]:
    ov[mk]=col
ov[dil(PASS,rr(2))]=(0,230,60); ov[barrier&OCEAN]=(255,235,0)
ov[LAND&~ero(LAND,rr(1)+1)]=(15,15,15)
Image.fromarray(ov).reduce(2).save(f"{OUT}/_extraction_rf1_{SL}.jpg",quality=90)
cs=[tuple(int(v) for v in c.split(",")) for c in A.crops.split(";") if c]
if not cs:
    def peak(mask,box=900):
        f=cv2.boxFilter(mask.astype(np.float32),-1,(box,box),normalize=True)
        y,x=np.unravel_index(int(np.argmax(f)),f.shape); return (int(x),int(y))
    cs=[peak(RANGE),peak(LONE),peak(LAND&dil(OCEAN,31)),peak(LAKES) if LAKES.any() else peak(FOOT)]
    T(f"auto crops: {cs}")
for k,(cx,cy) in enumerate(cs):
    S=1200; x0=int(np.clip(cx-S//2,0,W0-S)); y0=int(np.clip(cy-S//2,0,H0-S))
    a=im[y0:y0+S,x0:x0+S]; b=ov[y0:y0+S,x0:x0+S]
    Image.fromarray(np.concatenate([a,b],1)).save(f"{OUT}/_crop1to1_{SL}_{k}.png")
T(f"done {json.dumps({k:v for k,v in stats.items() if k!='pass_xy'})}")
