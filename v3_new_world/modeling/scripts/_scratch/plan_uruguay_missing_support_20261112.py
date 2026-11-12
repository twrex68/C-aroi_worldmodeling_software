"""Rank already catalogued tiles for the measured retained-window shortfall."""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.warp import transform_geom
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=read(B/'district_qualification_capacity_r2_20261111/out/REPORT.json')['references'][0]
with rasterio.open(R/source['grid']) as ds:valid=ds.read_masks(1)>0;t=ds.transform;crs=ds.crs
full=read(B/'district_uruguay_cog_plan_20261110/out/uruguay_lomadas_expanded.PLAN.json')
assets=full['assets']['uruguay_lomadas_expanded']
target=np.zeros(valid.shape,bool);target[300:2300,300:2300]=True
missing=target&~valid
options=[]
for a in assets:
 geom=transform_geom(4326,crs,a['source_index_feature']['geometry'])
 m=rasterize([(geom,1)],out_shape=valid.shape,transform=t,dtype='uint8').astype(bool)&missing
 if m.any():options.append((a,m))
selected=[];credited=np.zeros(valid.shape,bool)
while options and len(selected)<55 and np.count_nonzero(credited)/1600<1100:
 i=max(range(len(options)),key=lambda k:np.count_nonzero(options[k][1]&~credited))
 a,m=options.pop(i);new=int(np.count_nonzero(m&~credited))
 if new<1600:break
 selected.append(dict(a,estimated_missing_target_km2=new/1600));credited|=m
full.update(campaign='ChatGPT/world_model/evidence/LP_R04_20261025/uruguay_missing_support_20261112',worker_seconds=850)
full['assets']={'uruguay_lomadas_expanded':selected}
full['qualification_basis']='Measured 674.24 km2 screened support and independently bounded 963.30875 km2 maximum from retained sources under unchanged holds. Fill missing data inside the existing approved 50 km view; source context remains the same 65 km frame.'
plan=O/'PLAN.json';plan.write_text(json.dumps(full,indent=2)+'\n',encoding='utf-8')
report=dict(plan=dict(path=plan.relative_to(R).as_posix(),sha256=sha(plan)),tile_count=len(selected),
 missing_numeric_inside_existing_50km_view_km2=int(missing.sum())/1600,
 nominal_new_index_support_km2=int(credited.sum())/1600,
 existing_frame_transform=list(t),existing_frame_crs=crs.to_wkt(),centre_latlon=[-33.25,-56.5],view_km=50,context_km=65,
 numerical_source_cap_seconds=900,source_output_cap_bytes=50000000,
 followup='Qualify native-resolution/overlap lineage, then imagery and existing exclusion methods. Nominal index area is not expected qualified area. One new review layout will require explicit layout allowance.',
 new_provider=False,footprint_move=False)
(O/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
