"""Control and grid diagnostic views through the existing inspector line.
REUSE CHECK: inspector43->44; saved native inventory and source24 geometry.
No terrain, source-reference extraction, editable support or feature change.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,subprocess
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'production_interface_views_20261103';work=ev/'_w_pifview_20261103';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from numba import njit
import cearoi_route_v3 as R
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 subprocess.run([sys.executable,'-B','_s12_patchers/make_earth_source_inspection_v44.py'],check=True,stdout=log,stderr=log)
 src=ev/'production_geography_review_20261103';receipt=read(src/'READBACK.json');assert sha(src/'native_inventory.npz')==receipt['inventory_sha256']
 with np.load(src/'native_inventory.npz') as data:a={k:data[k] for k in data.files}
 interfaces=read(ev/'production_receiving_interfaces_20261103/READBACK.json');j=interfaces['first_confluences_after_parent'][0];h,w=a['height_m'].shape;oy,ox=a['origin_yx'];r=a['receivers'].ravel();mask=np.zeros(h*w,bool);mask[(j['native_yx'][0]-oy)*w+j['native_yx'][1]-ox]=True
 order,ok=njit(cache=False)(R.kahn_order.py_func)(r,np.ones(r.size,bool));assert ok
 for node in order[::-1]:
  q=r[node]
  if q>=0 and mask[q]:mask[node]=True
 a['next_confluence_catchment']=mask.reshape(h,w);a['incoming_to_next_confluence']=a['next_confluence_catchment']&~a['parent_tributary']
 assert int(mask.sum())==j['upstream_cells'] and int(np.sum(a['protect']&a['next_confluence_catchment']))==489
 np.savez_compressed(out/'native_inventory.npz',**a);receipt['inventory_sha256']=sha(out/'native_inventory.npz');box=j['bbox_yxyx'];receipt['interface_review']=dict(junction_yx=j['native_yx'],overview_bbox=[box[0]-5,box[1]+5,box[2]-5,box[3]+5],junction=j,proposed_headwater_edits=False)
 (out/'READBACK.json').write_text(json.dumps(receipt,indent=2))
 script='_scratch.earth_source_inspection_20261031_v44';art=root/'Review/Cearoi reference images/Lishan and Palantine V2 flat hill extent.png'
 subprocess.run([sys.executable,'-B','-m',script,'--production-geography',str(out),'--flat-art',str(art),'--out',str(out/'controls')],check=True,stdout=log,stderr=log)
 subprocess.run([sys.executable,'-B','-m',script,'--registered-ownership',str(ev/'production_registered_ownership_20261103'),'--out',str(out/'registration')],check=True,stdout=log,stderr=log)
 summary=dict(status='CONTROL_AND_REGISTRATION_DIAGNOSTICS_NOT_TERRAIN',layouts=2,terrain_attempts=0,controls=read(out/'controls/READBACK.json'),registration=read(out/'registration/READBACK.json'))
 with (out/'SUMMARY.json').open('x') as f:json.dump(summary,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(summary),flush=True)
