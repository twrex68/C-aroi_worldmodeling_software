"""L2 tectonic interpretation (low-volcanism, collision-dominant).
Default: all significant belts = collisional/compressional orogen (tall).
Overlay: a FEW volcanic subduction arcs (most ocean-facing coastal, linear belts)
+ a FEW hotspot chains (isolated). Per Tyler: volcanoes/hotspots in LOW amounts."""
import numpy as np, json
from scipy import ndimage as ndi
comp=np.load("modeling/intermediates/global_feature_hires.npy"); Hh,Ww=comp.shape
OCEAN=(comp==0); LAND=~OCEAN; RANGE=(comp==3)
reg=json.load(open("modeling/intermediates/registration_all.json"))
belts=ndi.binary_closing(RANGE,np.ones((5,5)))
lb,n=ndi.label(belts); sz=ndi.sum(np.ones_like(lb),lb,range(1,n+1))
dist=ndi.distance_transform_edt(LAND)
lat=lambda r:84.375-r/Hh*168.75; lon=lambda c:c/Ww*360
recs=[]
for i in range(1,n+1):
    if sz[i-1]<20: continue
    m=lb==i; ys,xs=np.where(m); cy,cx=ys.mean(),xs.mean()
    md=float(np.median(dist[m]))
    # linearity: elongation from bbox
    h=ys.max()-ys.min()+1; w=xs.max()-xs.min()+1; elong=max(h,w)/max(min(h,w),1)
    recs.append({"id":i,"cells":int(sz[i-1]),"lat":round(lat(cy),1),"lon":round(lon(cx),1),
        "coast_px":round(md,1),"elong":round(elong,1),"cy":cy,"cx":cx})
recs.sort(key=lambda r:-r["cells"])
# volcanic arcs: coastal (coast_px<4.5) AND linear (elong>1.8) AND sizable — take top 5 by size
arc_cand=[r for r in recs if r["coast_px"]<4.5 and r["elong"]>1.7 and r["cells"]>150]
arcs=sorted(arc_cand,key=lambda r:-r["cells"])[:5]
arc_ids={r["id"] for r in arcs}
# hotspots: propose 3 isolated small range clusters (low coast dist not required), far from big belts
# pick small-ish isolated belts (cells 20-120) with high coast dist (mid-plate/interior) as hotspot seeds
hs_cand=[r for r in recs if 20<=r["cells"]<=150 and r["coast_px"]>3]
hotspots=sorted(hs_cand,key=lambda r:-r["coast_px"])[:3]
hs_ids={r["id"] for r in hotspots}
# assign types
TYPE=np.zeros_like(comp)  # 1 collision, 2 volcanic arc, 3 hotspot
for i in range(1,n+1):
    if sz[i-1]<20: continue
    m=lb==i
    TYPE[m]= 2 if i in arc_ids else (3 if i in hs_ids else 1)
ncol=sum(1 for r in recs if r["id"] not in arc_ids|hs_ids)
print(f"belts: {len(recs)} | collision {ncol} | volcanic arcs {len(arcs)} | hotspots {len(hotspots)}")
print("Volcanic arcs (proposed):")
for r in arcs: print(f"  lat{r['lat']:+5.0f} lon{r['lon']:3.0f} coast{r['coast_px']:.1f} {r['cells']}cells")
print("Hotspots (proposed):")
for r in hotspots: print(f"  lat{r['lat']:+5.0f} lon{r['lon']:3.0f} {r['cells']}cells")
np.save("modeling/intermediates/l2_type.npy",TYPE)
json.dump({"belts":recs,"arcs":arcs,"hotspots":hotspots},open("modeling/intermediates/l2_tectonics.json","w"),indent=1)
# render
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, matplotlib.patches as mp
base=np.zeros((Hh,Ww,3),np.uint8); base[OCEAN]=(40,72,120); base[LAND]=(120,140,95)
base[TYPE==1]=(180,40,40)      # collision
base[TYPE==2]=(240,140,20)     # volcanic arc
plt.figure(figsize=(17,8.5)); plt.imshow(base,extent=[0,360,-84.375,84.375])
for r in hotspots: plt.scatter(r['lon'],r['lat'],s=140,c='magenta',marker='^',edgecolor='white',zorder=5)
plt.legend(handles=[mp.Patch(color=(0.7,0.16,0.16),label='collision / compressional (tall)'),
   mp.Patch(color=(0.94,0.55,0.08),label='volcanic subduction arc (few)'),
   plt.Line2D([],[],marker='^',color='magenta',ls='',mec='white',label='hotspot (few)')],loc='lower left')
plt.title("Cëaroi v3 — L2 tectonic interpretation (collision-dominant, low volcanism)")
plt.xlabel("lon E"); plt.ylabel("lat"); plt.tight_layout(); plt.savefig("/tmp/l2_tectonics.png",dpi=95)
print("saved /tmp/l2_tectonics.png")
