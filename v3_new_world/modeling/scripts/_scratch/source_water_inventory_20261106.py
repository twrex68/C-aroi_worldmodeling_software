"""Official waterbody overlap inventory for approved US source footprints.
REUSE CHECK: acquisition-v6 durable catalogue downloads, exact source masks,
rasterio registered source readback. No new downloader or adopted source mask.
"""
from pathlib import Path
import os,json,hashlib,contextlib,subprocess,sys,zipfile,time
from urllib.parse import urlencode
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_water_inventory_20261106';work=ev/'_w_swi_20261106';out.mkdir();work.mkdir();scripts=root/'v3_new_world/modeling/scripts';start=time.monotonic()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x') as f:json.dump(j,f,indent=2);f.flush();os.fsync(f.fileno())
def fetch(name,assets):
 save(name+'.catalog.json',dict(purpose='raw-gis-discovery',max_download_bytes=64*2**20,max_asset_bytes=16*2**20,assets=assets));dest=out/name;budget=min(120,int(280-(time.monotonic()-start)));assert budget>10
 with (work/(name+'.log')).open('x') as log:subprocess.run([sys.executable,'-B',str(scripts/'c1_etopo_windows_v6.py'),'--raw-gis-catalog',str(out/(name+'.catalog.json')),'--out',str(dest),'--budget-seconds',str(budget)],check=True,stdout=log,stderr=log)
 m=read(dest/'manifest.json');assert m['download_complete'] and sha(dest/'raw_gis_assets.zip')==m['archive_sha256'];res={}
 with zipfile.ZipFile(dest/'raw_gis_assets.zip') as z:
  for a in m['assets']:
   b=z.read(a['member']);assert hashlib.sha256(b).hexdigest()==a['sha256'];res[a['id']]=json.loads(b)
 return res
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 from rasterio.features import rasterize
 from rasterio.warp import transform_geom
 from rasterio.transform import Affine
 refs=read(ev/'source_variety_readback_20261105_r2/READBACK.json')['references'];us=[r for r in refs if r['source']['members'][0]['crs']=='EPSG:4326'];assert len(us)==3;layer='https://3dhp.nationalmap.gov/arcgis/rest/services/usgs_3dhp_all/MapServer/60';assets=[dict(id='layer',url=layer+'?f=pjson')]
 for r in us:
  b=r['geometry']['sampled_centre_bounds'];q=dict(f='json',where='1=1',geometry=','.join(map(str,b)),geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects',returnIdsOnly='true');assets.append(dict(id=r['id'],url=layer+'/query?'+urlencode(q)))
 meta=fetch('metadata',assets);pages=[];expected={}
 for r in us:
  ids=sorted(meta[r['id']].get('objectIds') or []);assert not meta[r['id']].get('error') and len(ids)<10000;expected[r['id']]=ids
  for k in range(0,len(ids),500):pages.append(dict(id=r['id']+f'_page_{k//500:03d}',reference_id=r['id'],url=layer+'/query?'+urlencode(dict(f='geojson',objectIds=','.join(map(str,ids[k:k+500])),outFields='*',returnGeometry='true',outSR=4326,returnZ='false'))))
 results=fetch('waterbodies',pages);bindings=read(ev/'source_context_repair_20261106/INPUTS.json')['references'];comp=read(ev/'source_context_repair_20261106/COMPOSITION.json');arrays={};rows=[]
 with np.load(ev/'source_context_repair_20261106/branch_graph.npz') as f:graph={k:f[k] for k in f.files}
 with np.load(ev/'source_context_repair_20261106/source_field.npz') as f:field={k:f[k] for k in f.files}
 for r in us:
  ident=r['id'];features=[f for a in pages if a['reference_id']==ident for f in results[a['id']]['features']];assert len(features)==len(expected[ident]);seen=[int(f['properties']['OBJECTID']) for f in features];assert sorted(seen)==expected[ident]
  entry=next(e for e in bindings if e['id']==ident)
  with np.load(entry['binding']) as f:eligible=f['eligible']
  geo=r['geometry'];trans=Affine(*geo['target_transform'][:6]);shapes=[(transform_geom('EPSG:4326',geo['target_crs_wkt'],f['geometry']),i+1) for i,f in enumerate(features)];labels=rasterize(shapes,out_shape=eligible.shape,transform=trans,fill=0,all_touched=True,dtype='int32') if shapes else np.zeros(eligible.shape,np.int32);water=labels>0
  u=next(u for u in comp['units'] if u['reference_id']==ident);nodes=graph['source_indices'][graph['unit_ids']==u['unit_id']];owned=field['owner']==u['unit_id'];sy,sx=field['source_y'][owned],field['source_x'][owned];touched=np.unique(np.r_[labels.ravel()[nodes],labels[sy,sx]]);touched=touched[touched>0]
  record=dict(id=ident,queried_feature_count=len(features),approved_cells=int(eligible.sum()),mapped_water_cells_in_approval=int(np.sum(water&eligible)),retained_branch_cells_on_water=int(np.sum(water.ravel()[nodes])),owned_gradient_cells_on_water=int(np.sum(water[sy,sx])),touched_features=[features[i-1]['properties'] for i in touched],georeferencing=geo,all_touched=True,geometry_source=layer)
  rows.append(record);arrays[ident+'_mapped_water']=water;arrays[ident+'_waterbody_labels']=labels;arrays[ident+'_approved']=eligible;save(ident+'_features.geojson',dict(type='FeatureCollection',features=features));print(ident,record['owned_gradient_cells_on_water'],flush=True)
 with (out/'water_overlap.npz').open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
 save('READBACK.json',dict(status='SOURCE_WATER_OVERLAP_DIAGNOSTIC_NO_MASK_ADOPTED',references=rows,payload_sha256=sha(out/'water_overlap.npz'),source_metadata_sha256=sha(out/'metadata/raw_gis_assets.zip'),physical_steps=0,terrain_attempts=0,layouts=0,limitations=['3DHP may include legacy NHD and does not certify25mshoreline accuracy or complete current water coverage.','Water-surface elevations are not submerged bare-earth terrain.','No new Cëaroi lake/dam or source exclusion is adopted.','Only three US references screened here; other reference countries remain separately qualified.']))
