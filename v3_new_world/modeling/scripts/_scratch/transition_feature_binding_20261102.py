"""Read-only authored-control census; no terrain or routing changes.
REUSE CHECK: S23 connected support/geometry3, retained native partition/range
IDs, district loader2 and prior receiving-profile screen. Extend those exact
receipts, not a new feature extractor. Numerical locks are not authored IDs.
"""
import os,json,hashlib
from pathlib import Path
import numpy as np
import cearoi_s12_sheet_geom_v3 as G
import cearoi_districts_loader_v2 as D
import l3_plains_stage_v78 as F
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';rf=root/'v3_new_world/modeling/intermediates/rf1'
out=ev/'transition_feature_binding_20261102';work=ev/'_w_transition_feature_binding_20261102';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
q=read(ev/'transition_connected_support_20261102/READBACK.json');support=ev/'transition_connected_support_20261102/support.npz';assert sha(support)==q['support_sha256']
with np.load(support) as z:free=z['editable'];core=z['core_owner'];added=z['approved_edge_extension']
fine=G.sheet_geom('lp',frame=q['frame']);native=G.sheet_geom('lp');h,w=free.shape;sets={}
for name,mask in [('proposed_editable',free),('additional_edge',added),('accepted_cores',core>0)]:
 y,x=np.nonzero(mask);lat,lon=fine.latlon(y,x);ny,nx=native.inverse(lat,lon);iy=np.floor(ny).astype(int);ix=np.floor(nx).astype(int)
 sets[name]=np.unique(np.concatenate([np.column_stack((iy+dy,ix+dx)) for dy in (0,1) for dx in (0,1)]),axis=0)
profile=read(ev/'transition_receiving_profile_20261102/READBACK.json')
for r in profile['records']:sets['receiving_'+r['id']]=np.asarray(r['native_path_yxz'],int)[:,:2]
files={'uplift':rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz','partition':rf/'partition_20260924_v17d_lp/lp_partition.npz','ranges':rf/'ranges_20260918_v3/lp_ranges.npz'}
fields={'uplift':['source_cls','source_lake_id','source_selected_water','source_water_island','source_water_feature_id','source_water_body_code','protect','outlets','source_design_fixed','source_fixed_bank','source_bank_active','source_valley_active','source_inner_bank','pass_col','canyon_trunk','region_id','upl_type','upl_group','family','lone_target'],'partition':['cls','valley_id','corridor_id','lake_id'],'ranges':['range_id','range_mnt','lone_mnt','amb_mnt','owner']}
result={name:dict(native_points=len(points),native_yx=points.tolist(),fields={}) for name,points in sets.items()};hashes={}
for label,path in files.items():
 hashes[str(path)]=sha(path)
 with np.load(path) as src:
  for key in fields[label]:
   a=src[key];assert a.shape==(7572,8192)
   for name,points in sets.items():
    vals=a[points[:,0],points[:,1]];v,c=np.unique(vals,return_counts=True);row=dict(values={str(x.item()):int(n) for x,n in zip(v,c)})
    if name.startswith('receiving_'):
     row['samples']=vals.tolist()
     active=np.flatnonzero(vals!=0);row['first_nonzero_index']=int(active[0]) if len(active) else None
    result[name]['fields'][label+'.'+key]=row
   del a
district=D.load_districts('lp',purpose='terrain');dh,dw=district['district'].shape
for name,points in sets.items():
 by=np.minimum(points[:,0]//F.BLOCK,dh-1);bx=np.minimum(points[:,1]//F.BLOCK,dw-1)
 for key in ('district','instance'):
  vals=district[key][by,bx];v,c=np.unique(vals,return_counts=True);result[name]['fields']['district.'+key]=dict(values={str(x.item()):int(n) for x,n in zip(v,c)})
ids=set(int(x) for r in result.values() for x in r['fields']['district.instance']['values'])
records=[r for r in district['records'] if r['district_instance_id'] in ids]
part=read(rf/'partition_20260924_v17d_lp/lp_partition.json')
report=dict(status='CONTROL_BINDING_CENSUS_NOT_FIT_ADMISSION',support_sha256=q['support_sha256'],source_hashes=hashes,sets=result,district_records=records,partition_inputs=part['inputs'],partition_valleys=part['valleys'],partition_pass_corridors=part['pass_corridors'],layouts=0,terrain_attempts=0,limitations=['Receiving-path census follows the coarse screening route, not a proposed carved corridor.','IDs and classes must be interpreted with their rulings; zero IDs alone do not certify all authored drawings absent.','Fine raw receiver identity and frozen coarse heights are implementation conditions, not automatically authored courses.'])
with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps({k:dict(native_points=v['native_points'],fields=v['fields']) for k,v in result.items() if not k.startswith('receiving_')}),flush=True)
