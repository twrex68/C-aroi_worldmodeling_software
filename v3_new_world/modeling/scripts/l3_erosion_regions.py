"""Cëaroi v3 B1 — erosion-intensity regions (author ruling R-B1-5, 2026-09-17): erosion is not uniform. LP gets
~70% of land at the low-dissection setting, ~25% at the medium setting, ~5% at the high setting, assigned where
erosion is expected to be strongest.

No climate layer exists yet in v3 (L6/L7 come later), so the expectation is built from four transparent proxies,
each documented and each replaceable by real fields once L6 precipitation and L8 discharge exist (tracked debt):
  slope/relief   steeper ground -> more stream power                        weight 0.45
  maritime       within ~300 km of the coast -> wetter, more runoff          weight 0.25
  latitude belt  westerlies 40-60 deg and the equatorial belt wetter; the
                 20-30 deg subtropical high drier                            weight 0.20
  windward       west-facing slopes in the westerly belt, east-facing in
                 the trades -> orographic uplift                             weight 0.10
  arid penalty   Riftlands basin and its rim are canon-arid                  -0.35
Output: <slug>_erosion_class.npy (1 low / 2 medium / 3 high) + smooth fields acrit_field, diff_field + a figure.
args: SLUG [--q2 0.70 --q3 0.95]
"""
import sys, json, argparse, numpy as np, cv2
ap=argparse.ArgumentParser(); ap.add_argument("slug"); ap.add_argument("--root",default=".")
ap.add_argument("--q2",type=float,default=0.70); ap.add_argument("--q3",type=float,default=0.95)
A=ap.parse_args(); SL=A.slug; D=f"{A.root}/intermediates/rf1"; B=f"{D}/b1"
z=np.load(f"{D}/{SL}_rf1_masks.npz"); LAND=z["land"]; H,W=LAND.shape
reg=json.load(open(f"{A.root}/intermediates/registration_all.json"))[SL]
KMPD=113.97*1.60934; latspan=abs(reg["lat_deg"][1]-reg["lat_deg"][0]); kmpx=latspan*KMPD/H
lat=np.repeat((reg["lat_deg"][1]-(np.arange(H)/H)*latspan).astype(np.float32)[:,None],W,1)
# the score is a smooth field (25-px blur), so it is computed at 1/4 resolution and upsampled: 16x less memory
r=4; Hs,Ws=H//r,W//r
ls=cv2.resize(LAND.astype(np.uint8),(Ws,Hs),interpolation=cv2.INTER_NEAREST).astype(bool)
hs=cv2.resize(np.load(f"{B}/{SL}_base_pre_erosion.npy"),(Ws,Hs),interpolation=cv2.INTER_AREA)
lats=cv2.resize(lat,(Ws,Hs),interpolation=cv2.INTER_AREA); del lat
nz=lambda a:(a-np.percentile(a[ls],2))/max(1e-6,(np.percentile(a[ls],98)-np.percentile(a[ls],2)))
gy,gx=np.gradient(cv2.GaussianBlur(hs,(0,0),1.5),kmpx*r*1000.0); del hs
slope=np.clip(nz(np.hypot(gx,gy)),0,1)
d2c=cv2.distanceTransform(ls.astype(np.uint8),cv2.DIST_L2,5)*kmpx*r
maritime=np.clip(np.exp(-d2c/300.0),0,1); del d2c
al=np.abs(lats)
belt=np.clip(1.0-np.abs(al-50)/22.0,0,1)*0.9+np.clip(1.0-al/12.0,0,1)*0.8-np.clip(1.0-np.abs(al-25)/9.0,0,1)*0.6
belt=np.clip(nz(belt),0,1)
west=np.clip(-gx/(np.abs(gx)+np.abs(gy)+1e-6),0,1); east=np.clip(gx/(np.abs(gx)+np.abs(gy)+1e-6),0,1)
windward=np.where(al>35,west,east)*np.clip(slope*2,0,1); del gx,gy,west,east,al
score=(0.45*slope+0.25*maritime+0.20*belt+0.10*windward).astype(np.float32); del slope,maritime,belt,windward
# author 2026-09-17: work high-latitude coasts harder so their valleys are broad and low (habitability)
t_=np.clip((np.abs(lats)-50.0)/30.0,0,1); score=score+0.25*(t_*t_*(3-2*t_))   # R-B1-7c taper 50->80 deg
rifts=cv2.resize(z["rift"].astype(np.uint8),(Ws,Hs),interpolation=cv2.INTER_NEAREST)
score=np.where(cv2.dilate(rifts,np.ones((15,15),np.uint8)).astype(bool),score-0.35,score)
score=cv2.GaussianBlur(np.where(ls,score,0).astype(np.float32),(0,0),25.0/r)
LANDs=ls
q2,q3=np.quantile(score[LANDs],[A.q2,A.q3])
cls_s=np.where(LANDs,np.where(score>=q3,3,np.where(score>=q2,2,1)),0).astype(np.uint8)
cls=np.where(LAND,cv2.resize(cls_s,(W,H),interpolation=cv2.INTER_NEAREST),0).astype(np.uint8)
# smooth per-cell parameter fields from the class map (author-picked settings per class)
ACRIT={1:400.0,2:120.0,3:40.0}; DIFF={1:0.18,2:0.18,3:0.09}
acrit_s=np.zeros((Hs,Ws),np.float32); diff_s=np.zeros((Hs,Ws),np.float32)
for k,v in ACRIT.items(): acrit_s[cls_s==k]=v
for k,v in DIFF.items(): diff_s[cls_s==k]=v
acrit=cv2.resize(cv2.GaussianBlur(acrit_s,(0,0),15.0/r),(W,H),interpolation=cv2.INTER_LINEAR)
diff=cv2.resize(cv2.GaussianBlur(diff_s,(0,0),15.0/r),(W,H),interpolation=cv2.INTER_LINEAR)
np.savez_compressed(f"{B}/{SL}_erosion_regions.npz",cls=cls,acrit=acrit,diff=diff,score=score.astype(np.float32),
  _meta=np.array(f"B1 erosion regions {SL}: proxies slope .45 / maritime .25 / lat-belt .20 / windward .10, Riftlands -0.35; "
                 f"quantiles {A.q2}/{A.q3}; A_crit 400/120/40 km2, D 0.18/0.18/0.09 x6 (R-B1-5)"))
frac=[float((cls==k).sum()/LAND.sum()) for k in (1,2,3)]
json.dump({"slug":SL,"fractions_low_med_high":[round(f,3) for f in frac],"q2":A.q2,"q3":A.q3,
  "acrit":ACRIT,"diff":DIFF,"proxy_weights":{"slope":0.45,"maritime":0.25,"lat_belt":0.20,"windward":0.10,"rift_penalty":-0.35}},
  open(f"{B}/{SL}_erosion_regions.json","w"),indent=1)
vis=np.zeros((Hs,Ws,3),np.uint8); vis[...]=(40,70,110)
vis[cls_s==1]=(90,130,80); vis[cls_s==2]=(215,180,70); vis[cls_s==3]=(210,70,60)
cv2.imwrite(f"{B}/_erosion_regions_{SL}.jpg",cv2.cvtColor(vis,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,88])
print(SL,"fractions low/med/high",[round(f,3) for f in frac])
