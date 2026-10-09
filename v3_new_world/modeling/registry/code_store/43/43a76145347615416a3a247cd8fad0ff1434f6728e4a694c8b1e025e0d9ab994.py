"""S1 A1 — author-marked passes (R-S1-5). Reads the author's edited pass map (yellow parallel strokes drawn on the
half-res RF1 overlay), isolates the strokes by differencing against the unedited map, groups each stroke pair into
one pass, and exports per-pass corridor geometry in NATIVE sheet pixels (x2):
  hull polygon (corridor between/along the strokes), axis (principal direction of the strokes = route direction),
  width (stroke-pair spacing across the axis), length, centroid.
args: SLUG EDITED UNEDITED OUT_JSON [MERGE_PX]"""
import sys, json, numpy as np, cv2
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
SL,ED,OR,OUT=sys.argv[1:5]; MERGE=int(sys.argv[5]) if len(sys.argv)>5 else 22   # half-res px
e=np.asarray(Image.open(ED).convert("RGB")).astype(np.int16); o=np.asarray(Image.open(OR).convert("RGB")).astype(np.int16)
chg=np.abs(e-o).sum(2)>60
yel=(e[:,:,0]>190)&(e[:,:,1]>160)&(e[:,:,2]<120)
S=(chg&yel).astype(np.uint8)
S=cv2.morphologyEx(S,cv2.MORPH_OPEN,np.ones((2,2),np.uint8))
n,l,st,_=cv2.connectedComponentsWithStats(S,8); keep=np.zeros(n,bool); keep[1:]=st[1:,4]>=25; S=keep[l].astype(np.uint8)
# --- group strokes into passes: each stroke (component after a small merge) is paired with its nearest roughly
# parallel neighbour (angle < 35 deg); strokes can meet at junctions (e.g. Alturëasia P8 = three passes meeting),
# so grouping by proximity alone is wrong. Leftover strokes join the pass whose strokes are nearest.
Sm=cv2.dilate(S,np.ones((7,7),np.uint8))
ns,sl_,sst,_=cv2.connectedComponentsWithStats(Sm,8)
strokes=[]
for k in range(1,ns):
    ys,xs=np.where((sl_==k)&(S>0))
    if len(xs)<40: continue
    P=np.stack([xs,ys],1).astype(np.float64); c=P.mean(0); _,_,Vt=np.linalg.svd(P-c,full_matrices=False)
    strokes.append({"P":P,"c":c,"ax":Vt[0],"len":float(np.ptp((P-c)@Vt[0]))})
def sdist(a,b):  # min point distance (subsampled)
    A=a["P"][::5]; B=b["P"][::5]; return float(np.sqrt(((A[:,None,:]-B[None,:,:])**2).sum(2)).min())
# proximity groups first (MERGE-px dilation of the strokes); only a group whose strokes point in clearly different
# directions (a junction of several drawn passes) is split by parallel pairing inside that group.
G=cv2.dilate(S,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(MERGE,MERGE)))
_,gl=cv2.connectedComponents(G,8)
bygrp={}
for k,st_ in enumerate(strokes):
    x,y=st_["P"][0].astype(int); bygrp.setdefault(int(gl[y,x]),[]).append(k)
groups=[]; SPLITS=[]
for gid,ks in bygrp.items():
    axs=np.array([strokes[k]["ax"] for k in ks])
    spread=max(np.degrees(np.arccos(min(1,abs(float(axs[i]@axs[j]))))) for i in range(len(ks)) for j in range(len(ks))) if len(ks)>1 else 0
    if len(ks)<4 or spread<35: groups.append(ks); continue
    used={k:False for k in ks}; sub=[]; cand=[]
    for ii,i in enumerate(ks):
        for j in ks[ii+1:]:
            ang=np.degrees(np.arccos(min(1,abs(float(strokes[i]["ax"]@strokes[j]["ax"])))))
            if ang<35: cand.append((sdist(strokes[i],strokes[j])+ang,i,j))
    for _,i,j in sorted(cand):
        if not used[i] and not used[j]: used[i]=used[j]=True; sub.append([i,j])
    for i in ks:
        if not used[i]:
            g=min(range(len(sub)),key=lambda gi:min(sdist(strokes[i],strokes[k]) for k in sub[gi])); sub[g].append(i)
    SPLITS.append({"strokes":len(ks),"spread_deg":round(spread,1),"into":len(sub)}); groups+=sub
passes=[]
for g in groups:
    P=np.concatenate([strokes[k]["P"] for k in g]); c=P.mean(0)
    _,_,Vt=np.linalg.svd(P-c,full_matrices=False); ax=Vt[0]; nrm=Vt[1]
    along=(P-c)@ax; across=(P-c)@nrm
    hull=cv2.convexHull(P.astype(np.int32)).reshape(-1,2)
    passes.append({"id":len(passes)+1,"centroid_xy":[round(2*c[0]),round(2*c[1])],
      "axis_unit":[round(float(ax[0]),4),round(float(ax[1]),4)],"n_strokes":len(g),
      "length_px":round(2*float(np.ptp(along))),"width_px":round(2*float(np.percentile(across,95)-np.percentile(across,5))),
      "hull_xy":(2*hull).tolist()})
json.dump({"slug":SL,"source":ED,"frame_note":"native sheet px (edited map was half-res, x2)","merge_px_halfres":MERGE,"junction_splits":SPLITS,
           "rule":"R-S1-5 author-marked passes: saddle raised above approaches on both sides, lower and smoother than flanking mountains",
           "passes":passes},open(OUT,"w"),indent=1)
# check render (half-res)
vis=o.astype(np.uint8).copy()
for p in passes:
    h=(np.array(p["hull_xy"])//2).astype(np.int32); cv2.polylines(vis,[h],True,(255,255,0),3)
    cx,cy=p["centroid_xy"][0]//2,p["centroid_xy"][1]//2
    cv2.putText(vis,f"P{p['id']}",(cx+14,cy),cv2.FONT_HERSHEY_SIMPLEX,0.9,(0,0,0),6); cv2.putText(vis,f"P{p['id']}",(cx+14,cy),cv2.FONT_HERSHEY_SIMPLEX,0.9,(255,255,0),2)
vis[S>0]=(255,140,0)
Image.fromarray(vis).save(OUT.replace(".json","_check.jpg"),quality=88)
print(SL,len(passes),"passes:",[(p["id"],p["centroid_xy"],p["width_px"],p["length_px"]) for p in passes])
