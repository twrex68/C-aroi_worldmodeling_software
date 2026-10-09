"""S1 A1 diagnostic (not a tuning run): native-resolution (RF1) local-contrast distribution with the
author-chosen NATIVE 5-px window, split by the RF2-baseline classes, so the LSTD threshold sweep can be
proposed with a concrete range + criterion before it is run (empirical-sweep ASK clause).
Also: RF2-baseline range-component size distribution (input to the lone-peak class ruling).
args: SLUG SRC   -> intermediates/rf1/diag/<slug>_lstd_hist.json"""
import sys, json, numpy as np, cv2
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
SL,SRC=sys.argv[1],sys.argv[2]
ROOT=sys.argv[3]
BASE=f"{ROOT}/intermediates/rf2_baseline"
im=np.asarray(Image.open(SRC).convert("RGB")); H,W=im.shape[:2]
R=im[:,:,0].astype(np.int16); B=im[:,:,2].astype(np.int16)
LAND=((B-R)<=15); del R,B
br=im.astype(np.float32).mean(2); del im
m=cv2.boxFilter(br,-1,(5,5),borderType=cv2.BORDER_REFLECT); m2=cv2.boxFilter(br*br,-1,(5,5),borderType=cv2.BORDER_REFLECT); del br
lstd=np.sqrt(np.clip(m2-m*m,0,None)); del m,m2
def up(a):  # RF2 mask -> RF1 frame (nearest)
    return cv2.resize(a.astype(np.uint8),(W,H),interpolation=cv2.INTER_NEAREST).astype(bool)
RG=up(np.load(f"{BASE}/{SL}_ranges.npy")); FT=up(np.load(f"{BASE}/{SL}_foot.npy")); LK=up(np.load(f"{BASE}/{SL}_lakes.npy"))
feat=cv2.dilate((RG|FT).astype(np.uint8),np.ones((41,41),np.uint8)).astype(bool)
coast=cv2.dilate((~LAND).astype(np.uint8),np.ones((21,21),np.uint8)).astype(bool)
plains=LAND&~feat&~coast&~LK
er4=cv2.erode(LAND.astype(np.uint8),np.ones((4,4),np.uint8)).astype(bool)
coastband=er4&coast&~feat   # land just inside the coast, past the RF1 LAND_ER margin (rr(2)=4 px)
lkedge=er4&cv2.dilate(LK.astype(np.uint8),np.ones((21,21),np.uint8)).astype(bool)&~LK&~feat
edges=np.arange(0,80.5,0.5)
out={"slug":SL,"frame":[H,W],"window_px":5,"edges":edges.tolist()}
for nm,mk in [("range",RG&LAND),("foot",FT&LAND),("plains",plains)]:
    h,_=np.histogram(lstd[mk],bins=edges); out[nm]=h.tolist(); out[nm+"_n"]=int(mk.sum())
T=np.arange(4,32,1.0); curve=[]
for t in T:
    curve.append({"T":float(t),"range_hit":round(float((lstd[RG&LAND]>t).mean()),4),
      "foot_hit":round(float((lstd[FT&LAND]>t).mean()),4),"plains_fp":round(float((lstd[plains]>t).mean()),6),"coast_fp":round(float((lstd[coastband]>t).mean()),5),"lakeedge_fp":round(float((lstd[lkedge]>t).mean()),5)})
out["curve"]=curve
# RF2 range components (lone-peak ruling input)
rg2=np.load(f"{BASE}/{SL}_ranges.npy").astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(rg2,connectivity=8)
areas=np.sort(st[1:,cv2.CC_STAT_AREA])[::-1]
out["rf2_range_components"]={"n":int(n-1),"area_px_rf2_pctl":{str(p):float(np.percentile(areas,p)) for p in (10,25,50,75,90,95,99)},
  "top10":areas[:10].tolist(),"n_lt_400px":int((areas<400).sum()),"n_lt_1000px":int((areas<1000).sum()),"n_lt_2500px":int((areas<2500).sum()),
  "area_share_top20":round(float(areas[:20].sum()/areas.sum()),3)}
json.dump(out,open(f"{ROOT}/intermediates/rf1/diag/{SL}_lstd_hist.json","w"))
for c in curve: print(c)
print(out["rf2_range_components"])
