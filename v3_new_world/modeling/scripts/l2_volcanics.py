"""Finalize L2 volcanic arcs (keep 2 + add ocean-facing coastal belts) and place 3 hotspots."""
import numpy as np, json
from scipy import ndimage as ndi
comp=np.load("modeling/intermediates/global_feature_hires.npy"); Hh,Ww=comp.shape
OCEAN=(comp==0); LAND=~OCEAN; RANGE=(comp==3)
belts=ndi.binary_closing(RANGE,np.ones((5,5))); lb,n=ndi.label(belts)
sz=ndi.sum(np.ones_like(lb),lb,range(1,n+1)); dist=ndi.distance_transform_edt(LAND)
lat=lambda r:84.375-r/Hh*168.75; lon=lambda c:c/Ww*360
recs=[]
for i in range(1,n+1):
    if sz[i-1]<20: continue
    m=lb==i; ys,xs=np.where(m); h=ys.max()-ys.min()+1; w=xs.max()-xs.min()+1
    recs.append({"id":i,"cells":int(sz[i-1]),"lat":round(lat(ys.mean()),1),"lon":round(lon(xs.mean()),1),
        "coast":round(float(np.median(dist[m])),1),"elong":round(max(h,w)/max(min(h,w),1),1)})
# volcanic arcs: most ocean-facing linear coastal belts (coast<6, elong>1.6, size>150), top 5
arcs=sorted([r for r in recs if r["coast"]<6 and r["elong"]>1.6 and r["cells"]>150],key=lambda r:(r["coast"],-r["cells"]))[:5]
arc_ids={r["id"] for r in arcs}
# hotspots (placed): mid-ocean island chain, mid-plate continental swell, southern ocean
hotspots=[{"name":"Meridian Isles (oceanic chain)","lon":188,"lat":3},
          {"name":"Kethara interior swell","lon":270,"lat":50},
          {"name":"Southern Ocean seamounts","lon":300,"lat":-40}]
TYPE=np.zeros_like(comp)
for i in range(1,n+1):
    if sz[i-1]<20: continue
    TYPE[lb==i]= 2 if i in arc_ids else 1
np.save("modeling/intermediates/l2_type.npy",TYPE)
json.dump({"arcs":arcs,"hotspots":hotspots,"n_collision":len(recs)-len(arcs)},open("modeling/intermediates/l2_volcanics.json","w"),indent=1)
print(f"collision {len(recs)-len(arcs)} | volcanic arcs {len(arcs)} | hotspots {len(hotspots)}")
for r in arcs: print(f"  arc: lat{r['lat']:+.0f} lon{r['lon']:.0f} coast{r['coast']} {r['cells']}c")
for h in hotspots: print(f"  hotspot: {h['name']} lon{h['lon']} lat{h['lat']}")
