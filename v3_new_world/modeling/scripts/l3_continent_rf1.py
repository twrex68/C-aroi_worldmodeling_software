"""Cëaroi v3 Phase B1 — per-continent NATIVE-resolution elevation, pre-erosion base.  v1.0 2026-09-17
Author rulings applied (S1): R-B1-1 lone peaks scale with drawn blob size 1,680->4,640 m (north-of-55N cap 2,950);
R-B1-2 pass saddle crest = approach plain + 0.35 x (flank crest - approach plain), corridor dissection damped;
R-B1-3 Sil craters take canon depths in order of drawn glyph size.
Stage order is the author's: plains -> cluster-density crests + lone peaks + foothills -> piedmont apron flow ->
cliffs -> ridged dissection (damped in pass corridors) -> pass saddles -> Riftlands/Sil -> lake surfaces.
Erosion is a separate step (l3_erode_rf1.py) so its settings can be swept without rebuilding the base.
usage: l3_continent_rf1.py SLUG --stage a|b    (a: plains..apron, b: cliffs..lakes -> base)
Units: elevation m, distances km (kmpx = frame km/px from the sheet's own lat span), noise dimensionless 0..1.
"""
import sys, os, json, argparse, time, re, numpy as np, cv2
np.random.seed(11)
ap=argparse.ArgumentParser(); ap.add_argument("slug"); ap.add_argument("--stage",default="a"); ap.add_argument("--root",default="."); ap.add_argument("--apron-cap",type=float,default=800.0); ap.add_argument("--fjord-lat",type=float,default=50.0); ap.add_argument("--fjord-lat-full",type=float,default=80.0); ap.add_argument("--fjord-shape",type=float,default=1.15); ap.add_argument("--fjord-apron",type=float,default=350.0); ap.add_argument("--fjord-foot",type=float,default=0.55); ap.add_argument("--fjord-shrink",type=int,default=0); ap.add_argument("--fjord-minor-ceil",type=float,default=0.0); ap.add_argument("--fjord-major-q",type=float,default=0.80); ap.add_argument("--ridge-amp",type=float,default=0.0); ap.add_argument("--ridge-wl-km",type=float,default=110.0); ap.add_argument("--tag",default="")
A=ap.parse_args(); SL=A.slug; D=f"{A.root}/intermediates/rf1"; B=f"{D}/b1"
t0=time.time(); T=lambda m: print(f"[{time.time()-t0:5.1f}s] {m}",flush=True)
z=np.load(f"{D}/{SL}_rf1_masks.npz"); LAND=z["land"]; H,W=LAND.shape
reg=json.load(open(f"{A.root}/intermediates/registration_all.json"))[SL]
KMPD=113.97*1.60934                                   # km per degree at the equator (v3 constants)
latspan=abs(reg["lat_deg"][1]-reg["lat_deg"][0]); kmpx=latspan*KMPD/H          # km/px, N-S
lat=(reg["lat_deg"][1]-(np.arange(H)/H)*latspan).astype(np.float32)[:,None]    # deg, row 0 = north
t_=np.clip((np.abs(lat)-A.fjord_lat)/max(1e-6,(A.fjord_lat_full-A.fjord_lat)),0,1)
FJW=(t_*t_*(3-2*t_)).astype(np.float32)   # (H,1) smoothstep 50->80 deg: 0 equatorward, 1 at the pole (R-B1-7c)
FJROW=FJW>0
RANGE=z["ranges"]; LONE=z["lone"]; FOOT=z["foot"]&~RANGE&~LONE; LAKE=z["lakes"]&~RANGE&~LONE
RIFT=z["rift"]; OCEAN=~LAND
CEILV=8424.0 if SL not in ("maris","sironia","kal_torith") else 2950.0
if SL=="arisca_ulthwain": CEILV=4640.0
CEIL=(CEILV-FJW*max(0.0,CEILV-2950.0)).astype(np.float32)   # (H,1), broadcast: band tapers to 2,950 m at the pole
def fbm(oct0,base,persist=0.5,ridged=False):
    tot=np.zeros((H,W),np.float32); amp=1.0; nm=0.0; c=float(base)
    for _ in range(oct0):
        g=np.random.randn(max(2,int(c)),max(2,int(c))).astype(np.float32)
        n=cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC)
        if ridged: n=1.0-np.abs(n); n*=n
        tot+=amp*n; nm+=amp; amp*=persist; c*=2
    return tot/nm
T(f"{SL} {H}x{W} kmpx {kmpx:.3f} land {100*LAND.mean():.1f}% ceil {CEILV:.0f}")

if A.stage=="a":
    # ---- 1. plains: gentle inland rise (author formula; D2SEA in km) ----
    D2SEA=cv2.distanceTransform(LAND.astype(np.uint8),cv2.DIST_L2,5)*kmpx
    plain=(90+240*(1-np.exp(-D2SEA/450.0))).astype(np.float32); del D2SEA
    # ---- 2a. crests from drawn stamp density (cluster shape, not per-stamp) ----
    RANGE_S=RANGE
    if A.fjord_shrink>0:
        # fjordland only: the drawn chains are narrowed for the CREST SEED (masks are untouched), so the high ground
        # is a spine rather than a slab and the ground between the peaks stays low and usable
        k=np.ones((A.fjord_shrink,A.fjord_shrink),np.uint8)
        RANGE_S=np.where(FJW>0.5,cv2.erode(RANGE.astype(np.uint8),k).astype(bool),RANGE)   # narrow the seed only where the taper is strong
        del k
    sig=W/1024*4.0                                     # px; same physical smoothing as the RF2 build
    dens=cv2.GaussianBlur(RANGE_S.astype(np.float32),(0,0),sig)
    dens=np.clip(dens/np.percentile(dens[dens>1e-3],90),0,1)
    # crest PROFILE, not a plateau: the drawn footprint sets where high ground is, and within each massif the
    # height rises from the edge to the axis. Without the shape term the normalised density saturates across a big
    # massif and the whole footprint sits at the band ceiling (a 6-8 km plateau), which is what v2 got wrong.
    dedge=cv2.distanceTransform(RANGE_S.astype(np.uint8),cv2.DIST_L2,5)
    nR,labR,stR,_=cv2.connectedComponentsWithStats(RANGE_S.astype(np.uint8),connectivity=8)
    dmaxR=np.zeros(nR,np.float32); np.maximum.at(dmaxR,labR.ravel(),dedge.ravel())
    # crest seed, computed in row bands: the full-frame temporaries (profile, exponent and ceiling planes) do not
    # fit beside the masks in 3.9 GB at 8K, and banding costs nothing because every term is local.
    seed=np.maximum(plain,plain).astype(np.float32)
    areasR=stR[1:,4]; thrR=np.percentile(areasR,100*A.fjord_major_q) if areasR.size else 0
    minorR=np.zeros(nR,bool); minorR[1:]=areasR<thrR
    BAND=1024
    for y in range(0,H,BAND):
        y1=min(H,y+BAND); sl_=slice(y,y1)
        lab_b=labR[sl_]; prof_b=(dedge[sl_]/np.maximum(dmaxR[lab_b],1e-3)).astype(np.float32)
        fj_b=FJW[sl_]; minor_b=minorR[lab_b].astype(np.float32)
        # R-B1-7b (author 2026-09-17): high-latitude smoothing applies to MINOR chains only, so a shield keeps real
        # mountains on its major drawn massifs - low, but mountains.
        ex_b=(0.55+fj_b*minor_b*(A.fjord_shape-0.55)).astype(np.float32)
        shape_b=np.where(RANGE_S[sl_],prof_b**ex_b,0).astype(np.float32)
        shape_b=cv2.GaussianBlur(shape_b,(0,0),sig*0.5)
        ceil_b=CEIL[sl_]        # CEIL is (H,1) since 02:14; sl_ is already the row slice
        if A.fjord_minor_ceil>0:
            ceil_b=(ceil_b-fj_b*minor_b*(ceil_b-np.float32(A.fjord_minor_ceil))).astype(np.float32)
        seed[sl_]=np.maximum(seed[sl_],plain[sl_]+(ceil_b-plain[sl_])*np.clip(dens[sl_]**0.9,0,1)*np.clip(shape_b*1.25,0,1))
    del dedge,labR,stR,dens
    # ---- 2b. lone peaks: height from drawn blob area (R-B1-1), peak profile from the blob's own shape ----
    m_=re.search(r"LONE_PX (\d+)",str(z["_meta"]))     # the sheet's own lone-peak break, as used by the extractor
    LONE_REF=float(m_.group(1)) if m_ else 10000.0
    n,lab,st,_=cv2.connectedComponentsWithStats(LONE.astype(np.uint8),connectivity=8)
    hl=np.zeros(n,np.float32); hl[1:]=1680+(4640-1680)*np.clip(np.sqrt(st[1:,4]/LONE_REF),0,1)
    dl=cv2.distanceTransform(LONE.astype(np.uint8),cv2.DIST_L2,5)
    dmax=np.zeros(n,np.float32)
    np.maximum.at(dmax,lab.ravel(),dl.ravel())         # per-blob max distance = its radius in px
    exl=np.where(FJROW,1.35,0.8).astype(np.float32)
    prof=np.where(LONE,(dl/np.maximum(dmax[lab],1e-3))**exl,0).astype(np.float32); del dl
    lone_t=np.minimum(hl[lab],CEIL)                    # north cap applies
    seed=np.maximum(seed,np.where(LONE,plain+(lone_t-plain)*prof,0)); del prof,lone_t,hl,lab,st
    # ---- 2c. foothills / roughland ----
    fd=cv2.GaussianBlur(FOOT.astype(np.float32),(0,0),sig*0.6)
    fd=np.clip(fd/max(1e-6,np.percentile(fd[fd>1e-3],90)),0,1)
    fband=(1680*(1-FJW*(1-A.fjord_foot))).astype(np.float32)
    seed=np.maximum(seed,plain+(fband-plain)*fd).astype(np.float32); del fd
    # ---- 2d. HILL / BADLAND / FOOTHILL COUNTRY (R-B1-9). Superseded the derived upland field of R-B1-8 on
    #      2026-09-18: the author drew a second, brown stamp type marking hill extent on ten new sheets, so the
    #      extent is now AUTHORED, not inferred from mountain-glyph spacing. hill_extract_rf1.py turns those
    #      stamps into W (membership, 0-1, feathered at the belt margin) and lift_m (300 m where a belt is
    #      sparse, 900 m in the densest clusters - R-B1-9b, height by stamp density). The derived foothill
    #      class FOOT is kept and the two are combined by maximum (R-B1-9c).
    hp=f"{D}/{SL}_rf1_hills.npz"
    if os.path.exists(hp):
        # held to two full-frame planes at a time: kethara is 66.8 M cells, so four would OOM the 3.9 GB VM
        hz=np.load(hp)
        U=hz["s"].astype(np.float32); U*=0.4; U+=0.6        # roughness driver: U = W*(0.6+0.4*s) -
        HW=hz["W"].astype(np.float32); U*=HW                # all hill country is broken, the dense more so
        belt=float((HW[LAND]>0.5).mean()); msk=HW>0.5; del HW
        np.save(f"{B}/{SL}_upland.npy",U); del U            # kept: the dissection stage and L6 both want this field
        HL=hz["lift_m"].astype(np.float32)
        print(f"  hill country (authored): land W>0.5 {100*belt:.1f}%, "
              f"mean lift in belt {HL[msk].mean() if msk.any() else 0:.0f} m, max {HL.max():.0f} m")
        del msk
        HL+=plain; np.maximum(seed,HL,out=seed); del HL,hz
    else:
        sys.exit(f"missing {hp} - run hill_extract_rf1.py for {SL} first (R-B1-9)")
    # ---- 3. piedmont apron: isotropic grassfire h(x)=max_src(h_src - s*dist), run at 1/4 res (the apron is a
    #        smooth field; 8.6 km cells) then bicubic-upsampled, so terrain grades away from every massif ----
    # skirt cap: the apron is a piedmont/bajada skirt around drawn features, not a crest-high plateau. Its source is
    # the seed CLIPPED to plain+APRON_CAP, so a massif sheds a skirt of bounded height (reach = CAP / slope), and
    # isolated peaks still grade into the plain instead of standing as bumps. CAP is an author-chosen constant.
    s_per_km=14.0                                      # m fall per km (1.4% piedmont grade, author value)
    CAP=float(A.apron_cap)
    cap_f=(CAP-FJW*(CAP-A.fjord_apron)).astype(np.float32)
    src=np.minimum(seed,plain+cap_f)      # smaller skirt in the fjordland: flat ground reaches the massif toe
    r=4; hs=cv2.resize(src,(W//r,H//r),interpolation=cv2.INTER_AREA)
    step=s_per_km*kmpx*r                               # m per 1-cell step at 1/4 res
    cross=np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8); diag=np.array([[1,0,1],[0,1,0],[1,0,1]],np.uint8)
    it=int(CAP/step)+2   # steps needed to exhaust the largest skirt                                 # just enough steps to exhaust the skirt
    for _ in range(it):                                # isotropic grassfire: sqrt(2)-weighted diagonals (no diamond)
        hs=np.maximum(hs,np.maximum(cv2.dilate(hs,cross)-step,cv2.dilate(hs,diag)-step*np.sqrt(2)))
    apron=cv2.resize(hs,(W,H),interpolation=cv2.INTER_CUBIC)
    base=np.where(LAND,np.minimum(np.maximum(np.maximum(apron,seed),plain),CEIL),0).astype(np.float32)
    np.save(f"{B}/{SL}_stageA{A.tag}.npy",base); np.save(f"{B}/{SL}_plain.npy",plain)
    ln=LAND&~LAKE; h=base[ln]
    print("  hypsometry: mean %.0f m | <500 m %.1f%% | 500-1500 %.1f%% | 1.5-3k %.1f%% | >3k %.1f%% | max %.0f"%(
      h.mean(),100*(h<500).mean(),100*((h>=500)&(h<1500)).mean(),100*((h>=1500)&(h<3000)).mean(),100*(h>=3000).mean(),h.max()))
    T(f"stage a saved: cap {CAP:.0f} apron iters {it}, land mean {base[LAND].mean():.0f} max {base.max():.0f}")
    sys.exit()

# ================= stage b =================
base=np.load(f"{B}/{SL}_stageA{A.tag}.npy"); plain=np.load(f"{B}/{SL}_plain.npy")
MTN=RANGE|LONE
# ---- 4. cliffs: steep coast where the hinterland is high, or by stochastic variation ----
coast=LAND&cv2.dilate(OCEAN.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
inl=cv2.dilate(np.where(LAND,base,0),np.ones((max(3,int(W/1024*7)),)*2,np.uint8))
cliffp=fbm(4,24,0.5)  # stochastic cliff selector
iscliff=coast&((inl>350)|(cliffp>0.62))
base=np.where(iscliff,np.maximum(base,np.where(inl>350,np.clip(inl*0.5,120,700),120+400*cliffp)),base); del inl,cliffp
OCEAN=None
T(f"cliffs {int(iscliff.sum())}")
# ---- pass corridors (R-B1-2): author-marked + detector passes ----
pz=np.load(f"{D}/{SL}_rf1_passes.npz"); PID=pz["pass_id"]; PAUTO=pz["pass_auto"]
CORR=(PID>0)|PAUTO
# ---- 5. ridged dissection; amplitude scales with relief, damped x0.45 inside pass corridors ----
def nrm(a):   # IN PLACE - returns the same buffer
    # Robust, ZERO-MEAN normalisation of a ridged field. The old min-max version divided by the tail of a heavy-
    # tailed field ((1-|g|)^2 reaches ~2.8 while the bulk sits near 0.15), so the "texture" came out with mean
    # -0.663 and p99 -0.018 (measured on LP, 2026-09-18): the dissection was a uniform -0.66*amp downshift, up to
    # -1,700 m in the highest country, carrying only +-0.16 of actual grain. That bias was cancelling the R-B1-8
    # upland lift and cutting the peaks. p2-p98 stretch + de-mean gives grain with no net change in elevation.
    sm=a[::7,::7]; p0,p1=np.percentile(sm,2),np.percentile(sm,98)
    a-=p0; a/=max(1e-9,float(p1-p0)); np.clip(a,0,1,out=a)
    a-=float(a[::7,::7].mean()); return a
relief=np.clip((base-plain)/1000.,0,None)
# multi-scale ridge/valley texture, built one octave at a time and normalised in place (3.9 GB workspace)
tex=nrm(fbm(10,5,0.58,ridged=True)); tex*=0.62
t=nrm(fbm(9,18,0.56,ridged=True)); t*=0.38; tex+=t; del t
tex*=2.0
UP=np.load(f"{B}/{SL}_upland.npy") if os.path.exists(f"{B}/{SL}_upland.npy") else None
# broken country where U is high, but NOT inside the drawn chains: the dissection texture is zero-mean, so a 1.9x
# gain there cut LP's highest peak from 8,285 to 7,302 m. The upland gain roughens the ground between the peaks.
fa=np.clip(relief*160.+220.,0,600); fa*=FOOT                  # foothill addend, built before relief is reused
relief*=430.; np.clip(relief,0,2600,out=relief)               # relief becomes the massif amplitude in place
if UP is not None:
    g=UP*0.9; g+=1.0; g[MTN]=1.0; relief*=g; del g            # broken country outside the drawn chains only
relief+=fa; del fa
relief[CORR]*=0.45                                            # pass corridors keep a quieter floor
tex*=relief; del relief
base+=tex; del tex
if A.ridge_amp>0:
    # ridge/ravine grain at 2-20 px (4-40 km): ridged fBm keyed to relief, inside the mountain classes only. It is
    # added before erosion so the stream-power pass organises valleys around it instead of cutting parallel rills.
    rg=fbm(5,max(4,W*kmpx/A.ridge_wl_km),0.62,ridged=True)   # base wavelength in km -> px per sheet; rg=(rg-rg.mean())/rg.std()
    m_=np.clip((MTN|FOOT).astype(np.float32)+(0.7*UP if UP is not None else 0),0,1)*np.clip((base-plain)/1200.,0,1)
    base+=(A.ridge_amp*m_*np.clip(rg,-2.5,2.5)*0.4).astype(np.float32); del rg,m_
plains_only=(LAND&~MTN&~FOOT&~RIFT).astype(np.float32)
rough=fbm(6,10,0.5)
base+=(plains_only*(55.+260.*(UP if UP is not None else 0))*(rough-0.5)).astype(np.float32)
t=fbm(7,44,0.5); base+=(plains_only*33.*(t-0.5)).astype(np.float32); del t,plains_only,UP
np.minimum(base,CEIL,out=base); del CEIL          # in place: a np.where here doubled the frame and OOM'd the 3.9 GB VM
# ---- 6. pass saddles: crest = approach plain + 0.35 x (flank crest - approach plain), blended over ~100 px ----
F_SAD=0.35; sad_rows=[]
n1,comp=cv2.connectedComponents(((PID>0)).astype(np.uint8),connectivity=8)
n2,l2=cv2.connectedComponents((PAUTO&(PID==0)).astype(np.uint8),connectivity=8)
m_=l2>0; comp[m_]=l2[m_]+n1; del l2,m_; ncomp=n1+n2
for c in range(1,ncomp):
    m=comp==c
    if not m.any(): continue
    ys,xs=np.where(m); y0,y1=max(0,ys.min()-450),min(H,ys.max()+450); x0,x1=max(0,xs.min()-450),min(W,xs.max()+450)
    sl=(slice(y0,y1),slice(x0,x1)); mm=m[sl]; b=base[sl]
    ring=cv2.dilate(mm.astype(np.uint8),np.ones((41,41),np.uint8)).astype(bool)&~mm
    fl=b[ring&MTN[sl]]
    if fl.size<50: continue
    flank=float(np.percentile(fl,90))
    app=b[ring&~MTN[sl]&LAND[sl]]
    appr=float(np.percentile(app,40)) if app.size>50 else float(np.percentile(plain[sl][mm],50))
    sad=appr+F_SAD*(flank-appr)
    d=cv2.distanceTransform(mm.astype(np.uint8),cv2.DIST_L2,5)
    w=np.clip(d/(215.0/kmpx),0,1)                             # blend to the full saddle 215 km into the corridor
    newb=np.where(mm,np.maximum(np.minimum(b,sad*w+b*(1-w)),np.minimum(b,appr+120)),b)
    base[sl]=newb.astype(np.float32)
    sad_rows.append({"comp":int(c),"kind":"author" if c<n1 else "detector","approach_m":round(appr),"flank_p90_m":round(flank),"saddle_m":round(sad),"px":int(mm.sum())})
T(f"pass saddles set: {len(sad_rows)} corridors")
# ---- 7. Riftlands floor, rim scarp, Sil craters (R-B1-3: canon depths by drawn glyph size) ----
if RIFT.any():
    SIL=z["sil"]
    rim=cv2.dilate(RIFT.astype(np.uint8),np.ones((5,5),np.uint8),iterations=max(1,int(W/1024*2))).astype(bool)&~RIFT&LAND
    base[RIFT]=-250.0+(rough[RIFT]-0.5)*60
    base[rim]=np.maximum(base[rim],plain[rim]+300)
    sil=json.load(open(f"{D}/{SL}_rf1_stats.json"))["sil_xy_area"]
    depths=[-3630.0,-2500.0,-2260.0,-2180.0]; names=["Sil Eterna","Sil Noxa","Sil Inferma","Sil Arctinis"]
    widths_km=[8.0,6.0,5.0,4.0]          # author 2026-09-17: canon crater-canyons, drawn oversized (R-B1-3b)
    sil_rows=[]
    for (x,y,a),dep,nm,wk in zip(sorted(sil,key=lambda t_:-t_[2]),depths,names,widths_km):
        rad=max(1.0,0.5*wk/kmpx)                              # true width from canon, not the drawn glyph size
        R=int(6*rad); y0,y1=max(0,y-R),min(H,y+R); x0,x1=max(0,x-R),min(W,x+R)   # windowed: no full-frame temporaries
        wy=np.arange(y0,y1)[:,None].astype(np.float32); wx=np.arange(x0,x1)[None,:].astype(np.float32)
        pit=np.exp(-(((wy-y)**2+(wx-x)**2)/(2*rad*rad))).astype(np.float32)
        b=base[y0:y1,x0:x1]; base[y0:y1,x0:x1]=(b+(dep-b)*pit).astype(np.float32)
        sil_rows.append({"name":nm,"xy":[x,y],"drawn_px":a,"radius_px":round(rad,1),"radius_km":round(rad*kmpx,1),"floor_m":dep})
        T(f"  {nm} at {x},{y} r={rad:.0f}px ({rad*kmpx:.0f} km) floor {dep:.0f} m")
else: sil_rows=[]
del rough
# ---- 8. lake surfaces (refined in L8) ----
base[LAKE]=np.maximum(plain[LAKE]-25,55)
base[~LAND]=0
np.save(f"{B}/{SL}_base_pre_erosion.npy",base)
ln=LAND&~LAKE
stats={"slug":SL,"frame":[H,W],"kmpx":round(kmpx,4),"ceiling_m":CEILV,"land_mean_m":round(float(base[ln].mean())),
 "max_m":round(float(base.max())),"pct_gt3km":round(100*float((base>3000).sum()/ln.sum()),2),
 "pct_lt500m":round(100*float((base[ln]<500).mean()),1),"cliff_px":int(iscliff.sum()),
 "pass_saddles":sad_rows,"sil":sil_rows,"rulings":["R-B1-1 lone scale by size","R-B1-2 saddle 0.35","R-B1-3 Sil by size"]}
json.dump(stats,open(f"{B}/{SL}_base_stats.json","w"),indent=1)
T("stage b done "+json.dumps({k:v for k,v in stats.items() if k not in ("pass_saddles","sil")}))
