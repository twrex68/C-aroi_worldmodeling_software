"""B1 gate render: continent relief (downsampled) + 1:1 crops + hypsometry/acceptance stats. args: SLUG ELEVFILE"""
import sys, os, json, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import l3_integrity as INT
SL,F=sys.argv[1],sys.argv[2]; D="intermediates/rf1"; B=f"{D}/b1"
h=np.load(F); z=np.load(f"{D}/{SL}_rf1_masks.npz"); LAND=z["land"]; H,W=h.shape
reg=json.load(open("intermediates/registration_all.json"))[SL]; kmpx=abs(reg["lat_deg"][1]-reg["lat_deg"][0])*113.97*1.60934/H
def relief(h,land,kmpx,ve=2.6,lake=None):
    """quick review relief: hypsometric ramp incl. below-sea-level land (Riftlands) + strong hillshade.
    (The production look is Phase F's style-C engine; this is a B1 look-test render.)"""
    gy,gx=np.gradient(h.astype(np.float32),kmpx*1000.0)
    s=np.arctan(np.hypot(gx,gy)*ve); a=np.arctan2(-gx,gy)
    v=np.clip(np.sin(np.radians(42))*np.cos(s)+np.cos(np.radians(42))*np.sin(s)*np.cos(np.radians(315)-a),0,1)
    v=0.25+0.95*v
    lv=np.array([-3700,-300,0,300,900,1800,3000,4400,6000,8424],np.float32)
    stops=np.array([[70,45,40],[150,120,85],[120,150,95],[95,140,80],[135,160,85],[170,165,100],
                    [165,135,95],[155,140,130],[225,225,228],[252,252,255]],np.float32)
    col=np.zeros(h.shape+(3,),np.float32)
    for i in range(len(lv)-1):
        m=(h>=lv[i])&(h<lv[i+1])
        if m.any():
            t=((h[m]-lv[i])/(lv[i+1]-lv[i]))[...,None]
            col[m]=stops[i]*(1-t)+stops[i+1]*t
    col[h>=lv[-1]]=stops[-1]
    img=np.clip(col*v[...,None],0,255)
    sea=~land; dd=np.clip(-h[sea]/4000.0,0,1)[...,None]
    img[sea]=np.array([70,115,160])*(1-dd)+np.array([18,35,70])*dd
    if lake is not None and lake.any():
        # lakes are carried as LAND through the elevation build (lessons #4) and must be painted as water here,
        # otherwise every interior freshwater body renders as green ground and looks deleted.
        img[lake]=np.array([60,120,195])
        edge=lake&~cv2.erode(lake.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
        img[edge]=np.array([40,85,150])
    return img.astype(np.uint8)
# whole-continent view at 1/3 resolution (memory: a full-res RGB float buffer is 0.75 GB)
r=3; hs=cv2.resize(h,(W//r,H//r),interpolation=cv2.INTER_AREA); ls=cv2.resize(LAND.astype(np.uint8),(W//r,H//r),interpolation=cv2.INTER_NEAREST).astype(bool)
lks=cv2.resize(z['lakes'].astype(np.uint8),(W//r,H//r),interpolation=cv2.INTER_NEAREST).astype(bool)
img_s=relief(hs,ls,kmpx*r,lake=lks)
cv2.imwrite(f"{B}/_B1_relief_{SL}.jpg",cv2.cvtColor(img_s,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,90]); del hs,ls,img_s
pz=np.load(f"{D}/{SL}_rf1_passes.npz"); PID=pz["pass_id"]

def pick_crops(S=1100, ds=8):
    """R-S4-1: choose the four 1:1 review windows from THIS sheet's own masks.

    Until now the four crop centres were LP's pixel coordinates applied verbatim to all ten sheets,
    so nine sheets' worth of 'west_range_front' and 'riftlands_sil' crops were landing on arbitrary
    ground. Each window is now the argmax of a density map built from the relevant mask, computed at
    1/8 resolution and scaled back, so the names mean what they say on every sheet."""
    def dens(m, k=S // ds):
        a = cv2.resize(m.astype(np.uint8), (W // ds, H // ds), interpolation=cv2.INTER_AREA).astype(np.float32)
        return cv2.boxFilter(a, -1, (k, k), normalize=True)
    def peak(score):
        score = score.copy()
        b = S // (2 * ds) + 1                      # keep the window inside the frame
        score[:b] = 0; score[-b:] = 0; score[:, :b] = 0; score[:, -b:] = 0
        if not np.isfinite(score).any() or score.max() <= 0: return None
        y, x = np.unravel_index(int(np.argmax(score)), score.shape)
        return int(x * ds), int(y * ds)
    MT = z["ranges"] | z["lone"]
    plain = z["land"] & ~MT
    out = {}
    # 1. mountain front: dense range AND dense adjacent plain in the same window
    c = peak(dens(z["ranges"]) * dens(plain))
    if c: out["range_front"] = c
    # 2. pass corridor: author-marked if present, else the detector's
    pm = (PID > 0) if (PID > 0).any() else z["passes"]
    c = peak(dens(pm)) if pm.any() else None
    if c: out["pass_corridor"] = c
    # 3. rift / Sil / largest interior water, whichever this sheet has
    for nm, m in (("rift", z["rift"]), ("sil", z["sil"]), ("lakes", z["lakes"])):
        if m.any():
            c = peak(dens(m))
            if c: out[nm] = c; break
    # 4. most indented coast: coastline length per unit area
    coast = z["land"] & ~cv2.erode(z["land"].astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    c = peak(dens(coast))
    if c: out["indented_coast"] = c
    return out

crops = pick_crops()
print("crop centres (x,y):", crops)
for nm,(cx,cy) in crops.items():
    S=1100; x0=int(np.clip(cx-S//2,0,W-S)); y0=int(np.clip(cy-S//2,0,H-S))
    sub=relief(np.ascontiguousarray(h[y0:y0+S,x0:x0+S]),LAND[y0:y0+S,x0:x0+S],kmpx,lake=z['lakes'][y0:y0+S,x0:x0+S])   # 1:1 per crop
    cv2.imwrite(f"{B}/_B1_crop_{SL}_{nm}.jpg",cv2.cvtColor(sub,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,92])
ln=LAND&~z["lakes"]; hv=h[ln]
st=json.load(open(f"{B}/{SL}_base_stats.json"))
acc={"land_mean_m":round(float(hv.mean())),"max_m":round(float(h.max())),"pct_lt500":round(100*float((hv<500).mean()),1),
     "pct_500_1500":round(100*float(((hv>=500)&(hv<1500)).mean()),1),"pct_1500_3000":round(100*float(((hv>=1500)&(hv<3000)).mean()),1),
     "pct_gt3km":round(100*float((hv>=3000).mean()),2),"ceiling_ok":bool(h.max()<=8424),
     "range_crest_p999_m":round(float(np.percentile(h[z["ranges"]],99.9))),
     "lone_peak_p999_m":round(float(np.percentile(h[z["lone"]],99.9))),
     "rift_floor_median_m":round(float(np.median(h[z["rift"]]))) if z["rift"].any() else None,
     "sil_min_m":round(float(h[z["sil"]].min())) if z["sil"].any() else None}
# pass check: saddle above its approaches, below its flanks
rows=[]
n,lab=cv2.connectedComponents((PID>0).astype(np.uint8),8)
MT=z["ranges"]|z["lone"]
for c in range(1,n):
    m=lab==c
    if m.sum()<500: continue
    ring=cv2.dilate(m.astype(np.uint8),np.ones((41,41),np.uint8)).astype(bool)&~m
    fl=h[ring&MT]; ap=h[ring&~MT&LAND]
    if fl.size<50 or ap.size<50: continue
    rows.append({"pass":int(c),"saddle_low_m":round(float(np.percentile(h[m],5))),"saddle_med_m":round(float(np.median(h[m]))),"approach_p40_m":round(float(np.percentile(ap,40))),
                 "flank_p90_m":round(float(np.percentile(fl,90)))})
acc["author_pass_profile"]=rows
acc["crop_centres_xy"]=crops                      # R-S4-1: derived per sheet, not LP's coordinates
ok,why=INT.verify(F,strict=False) if os.path.exists(INT.sidecar(F)) else (None,"unstamped")
acc["source_integrity"]=why
json.dump(acc,open(f"{B}/{SL}_B1_acceptance.json","w"),indent=1); print(json.dumps(acc,indent=1)[:1200])
