"""S1 A1 — rasterise author-marked pass corridors (R-S1-5) onto the RF1 native frame and write a SEPARATE pass file
(the extraction npz is not modified). Output <slug>_rf1_passes.npz:
  pass_auto  bool   detector passes (R-S1-4: range/lone flanks)
  pass_id    uint8  author corridors, 0 = none, k = manual pass id (junction arms share their pass id)
  _meta
Per-pass stats: corridor area, share already classed range/lone (where the drawn gap was merged into a massif by the
density step, so B1 must carve the saddle there), number of flanking mountain segments. args: SLUG
(Run in the cloud container on 2026-09-17 because the local VM failed to start; pure numpy/cv2, bit-identical locally.)"""
import sys, json, numpy as np, cv2
SL=sys.argv[1]; D="intermediates/rf1"
z=np.load(f"{D}/{SL}_rf1_masks.npz"); H,W=z["land"].shape
mp=json.load(open(f"{D}/{SL}_manual_passes.json"))
pid=np.zeros((H,W),np.uint8); rows=[]
MT=(z["ranges"]|z["lone"]).astype(np.uint8); n,lab=cv2.connectedComponents(MT,connectivity=8)
for p in mp["passes"]:
    polys=[np.array(a,np.int32) for a in p["arms"].values()] if p.get("kind")=="junction" else [cv2.convexHull(np.array(p["hull_xy"],np.int32))]
    m=np.zeros((H,W),np.uint8)
    for poly in polys: cv2.fillPoly(m,[poly.reshape(-1,1,2)],1)
    m=m.astype(bool)&z["land"]; pid[m]=p["id"]
    ring=cv2.dilate(m.astype(np.uint8),np.ones((41,41),np.uint8)).astype(bool)
    fl=np.unique(lab[ring&(MT>0)]); fl=fl[fl>0]
    rows.append({"id":p["id"],"kind":p.get("kind","pair"),"area_px":int(m.sum()),
      "share_range":round(float(z["ranges"][m].mean()),3),"share_lone":round(float(z["lone"][m].mean()),3),
      "n_flank_segments":int(len(fl)),"centroid_xy":p.get("centroid_xy",p.get("junction_xy"))})
meta=f"A1 RF1 pass corridors {SL}: pass_auto from continent_extract_rf1.py (R-S1-4); pass_id = author-marked corridors (R-S1-5, {len(rows)} passes) rasterised from {SL}_manual_passes.json by rf1_pass_masks.py"
np.savez_compressed(f"{D}/{SL}_rf1_passes.npz",pass_auto=z["passes"],pass_id=pid,_meta=np.array(meta))
json.dump(rows,open(f"{D}/{SL}_manual_passes_stats.json","w"),indent=1)
# review render: author corridors (yellow fill 50%) on the extraction classes, half-res
ov=np.zeros((H,W,3),np.uint8); ov[:]=(40,80,120); ov[z["land"]]=(80,130,70)
for k,c in [("foot",(232,178,64)),("ranges",(200,40,40)),("lone",(210,60,210)),("lakes",(40,120,225)),("rift",(150,80,180))]: ov[z[k]]=c
pm=pid>0; ov[pm]=(ov[pm]*0.35+np.array([255,230,0])*0.65).astype(np.uint8)
ov[cv2.dilate(z["passes"].astype(np.uint8),np.ones((9,9),np.uint8)).astype(bool)]=(0,230,60)
sm=cv2.resize(ov,(W//2,H//2),interpolation=cv2.INTER_AREA)
for r in rows:
    x,y=r["centroid_xy"][0]//2+30,r["centroid_xy"][1]//2
    cv2.putText(sm,f"M{r['id']}",(x,y),cv2.FONT_HERSHEY_SIMPLEX,1.0,(0,0,0),6); cv2.putText(sm,f"M{r['id']}",(x,y),cv2.FONT_HERSHEY_SIMPLEX,1.0,(255,255,0),2)
cv2.imwrite(f"{D}/_passes_all_rf1_{SL}.jpg",cv2.cvtColor(sm,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,88])
for r in rows: print(r)
