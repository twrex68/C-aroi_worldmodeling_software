"""Apply Tyler's corrected continent->world-component correspondence and record."""
import numpy as np, json
from scipy import ndimage as ndi
world=np.load("modeling/intermediates/l1_land_grid.npy").astype(bool); CY,CX=world.shape
w2=world.copy(); w2[112:,:]=False
lb,n=ndi.label(w2); sz=ndi.sum(np.ones_like(lb),lb,range(1,n+1))
# corrected: continent -> world component id
corr={"lp":11,"kethara":20,"sironia":15,"maris":6,"kal_torith":1,
      "karas_guran":101,"kal_ushar":41,"arisca_ulthwain":103,"alturasia":84,"ela_tarem":76}
names={"lp":"Lishan & Palantine","maris":"Maris","kethara":"Kethara","karas_guran":"Karas Guran",
"kal_ushar":"Kal Ushar","arisca_ulthwain":"Arisca & Ulthwain","alturasia":"Alturëasia",
"sironia":"Sironia","kal_torith":"Kal Torith","ela_tarem":"Ela Tarëm"}
placements={}
for c,ci in corr.items():
    ys,xs=np.where(lb==ci); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    lon0,lon1=x0*1.40625,x1*1.40625; latN=84.375-y0*1.40625; latS=84.375-y1*1.40625
    placements[c]={"name":names[c],"world_comp":ci,"cols":[int(x0),int(x1)],"rows":[int(y0),int(y1)],
      "lon_deg":[round(lon0,1),round(lon1,1)],"lat_deg":[round(latS,1),round(latN,1)],"cells":int((lb==ci).sum())}
    print(f"{names[c]:20s} comp {ci:3d}  lon {lon0:.0f}-{lon1:.0f}E lat {latS:.0f}-{latN:.0f}N  {(lb==ci).sum()} cells")
placements["polnaria"]={"name":"Polnaria","note":"south polar strip rows 112-120 on world map","lat_deg":[-84.4,-73.6]}
placements["_meta"]={"corrected_by":"Tyler 2026-09-16","world_land_pct":28.56,"grid":[CX,CY]}
json.dump(placements,open("modeling/intermediates/registration_all.json","w"),ensure_ascii=False,indent=1)
np.save("modeling/intermediates/world_components.npy",lb)
print("saved corrected registration")
