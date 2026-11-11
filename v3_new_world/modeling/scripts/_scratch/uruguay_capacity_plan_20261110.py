"""Plan an approved anchor expansion from the retained official native-tile index.
REUSE CHECK: national_gis_index/tiles_20261031 and c1_etopo_windows_v8 provide
the catalogue, original Point-registered tiles and verified archive recovery.
"""
from pathlib import Path
import hashlib,json,os,zipfile
import numpy as np
from pyproj import CRS,Transformer
root=Path(__file__).resolve().parents[4];b=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=b/'uruguay_capacity_plan_20261110/out';out.mkdir();out.with_name('work').mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x') as f:json.dump(j,f,indent=2);f.flush();os.fsync(f.fileno())
index=b/'national_gis_index_20261031';meta=read(index/'manifest.json');archive=index/'raw_gis_assets.zip';assert sha(archive)==meta['archive_sha256'];row=next(a for a in meta['assets'] if a['id']=='national_dtm_index')
with zipfile.ZipFile(archive) as z:raw=z.read(row['member'])
assert hashlib.sha256(raw).hexdigest()==row['sha256'];features=json.loads(raw)['features']
old=read(b/'national_gis_tiles_20261031_r2/manifest.json');known={a['id']:a for a in old['assets']}
target=CRS.from_proj4('+proj=aeqd +lat_0=-33.25 +lon_0=-56.5 +datum=WGS84 +units=m');to_geo=Transformer.from_crs(target,4326,always_xy=True)
def points(x):
 if len(x)==2 and all(isinstance(v,(int,float)) for v in x):yield x
 else:
  for item in x:yield from points(item)
options=[]
for km in [40,50]:
 half=(km+3)*500+250;xy=[to_geo.transform(x,y) for q in np.linspace(-half,half,101) for x,y in [(q,-half),(q,half),(-half,q),(half,q)]];bbox=[min(p[0] for p in xy),min(p[1] for p in xy),max(p[0] for p in xy),max(p[1] for p in xy)]
 selected=[]
 for f in features:
  coords=list(points(f['geometry']['coordinates']));w,s,e,n=min(p[0] for p in coords),min(p[1] for p in coords),max(p[0] for p in coords),max(p[1] for p in coords)
  if w<bbox[2] and e>bbox[0] and s<bbox[3] and n>bbox[1]:
   props=f['properties'];selected.append(dict(id=props['nombre_hoja'],url=props['mdt_geotiff'],bbox_wgs84=[w,s,e,n],source_index_feature=f))
 selected.sort(key=lambda a:a['id']);assert len({a['id'] for a in selected})==len(selected)
 options.append(dict(view_km=km,support_km=km+3,bbox_wgs84=bbox,tiles=len(selected),already_retained=sum(a['id'] in known for a in selected),estimated_native_bytes=len(selected)*max(a['bytes'] for a in old['assets']),estimated_native_mosaic_cells=((km+3)*1000/2.5)**2,assets=selected))
choice=options[1];assert all(k in {a['id'] for a in choice['assets']} for k in known)
save('tiles.catalog.json',dict(purpose='raw-gis-discovery',max_download_bytes=4*2**30,max_asset_bytes=32*2**20,assets=choice['assets']))
save('PLAN.json',dict(status='BOUNDED_ANCHOR_EXPANSION_PLAN',basis='Author-confirmed masks leave 853.803125 km2 deficit; 9 November roster explicitly allows anchor expansion attempts.',centre=[-33.25,-56.5],choice_view_km=50,options=[{k:v for k,v in a.items() if k!='assets'} for a in options],native_product='2.5 m photogrammetric DTM, EPSG:5382, Point registration, EGM2008 per retained lineage',index_sha256=row['sha256'],recovery_archive=str(b/'national_gis_tiles_20261031_r2/raw_gis_assets.zip'),recovery_sha256=old['archive_sha256'],sampler_issue='A monolithic native mosaic exceeds the existing 80 million cell guard; qualify bounded tiles before full readback, without weakening the guard.',limits=dict(wall_seconds=1500,output_bytes=5*2**30,memory_bytes=32*2**30,cpu_count=4,min_free_bytes=64*2**30),layouts=0,terrain_attempts=0,physical_steps=0))
print([{k:v for k,v in o.items() if k!='assets'} for o in options],flush=True)
