"""Diagnose one multi-branch correspondence method on retained worst pairs.
REUSE CHECK: saved v35 placements, v36 sampled fields, v12 repetition audit;
F v38 calls the unchanged checked map/sampler/transport. Not target terrain.
"""
import os,json,hashlib,time
from pathlib import Path
import numpy as np
import l3_plains_stage_v69 as F
import l3_plains_stage_v68 as OLD
import cearoi_s12_sheet_geom_v3 as G
import cearoi_metric_v1 as M
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'neighbourhood_control_check_20261101_r2';out.mkdir()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();started=time.perf_counter()
plan=json.loads((ev/'earth_placement_20261101/PLACEMENT.json').read_text())
audit=json.loads((ev/'placement_repetition_20261101/READBACK.json').read_text())
assert sha(ev/'earth_placement_20261101/PLACEMENT.json')==audit['source_manifest_sha256']
features=ev/'source_feature_binding_20261031';fr=json.loads((features/'READBACK.json').read_text())
assert sha(features/'feature_bindings.npz')==fr['payload_sha256']==plan['feature_binding_sha256']
ins=json.loads((ev/'source_eligibility_20261031/INSPECTION.json').read_text());banks=[]
with np.load(features/'feature_bindings.npz') as d:
 for ref,binding in zip(ins['references'],fr['references']):
  ident=ref['spec']['id'];assert ident==binding['id'];view=Path(ref['spec']['views']);vr=json.loads((view/'READBACK.json').read_text())
  assert sha(view/'views.npz')==vr['payload_sha256'];key=ref['spec']['key'].replace('_0.075','_0.03125')
  with np.load(view/'views.npz') as v:z=v[key].astype(float)
  y,x=np.indices(z.shape);e=-9000+(x+.5)*31.25;n=9000-(y+.5)*31.25
  e0,n0,e1,n1=np.asarray(ref['spec']['include_boxes_km'][0])*1000;mask=(e>=e0)&(e<e1)&(n>=n0)&(n<n1)
  bank=dict(id=ident,height_m=z,eligible=mask,labels=d[ident+'_31p25_labels'],receivers=d[ident+'_31p25_receivers'],step_m=31.25,features=binding['levels']['31.25']['features'])
  bank['landmarks']=F.earth_branch_landmarks(bank);banks.append(bank)
# Existing map fixtures and exact old default; new resolution guard checked below.
tc=np.array([[0.,0.],[1000.,0.],[1000.,1000.],[0.,1000.],[400.,500.]])
yy,xx=np.mgrid[0:1000:20j,0:1000:20j];xy=np.stack((xx,yy),axis=-1)
mapped,error,proof=F._feature_control_flow_map(tc+[200.,300.],tc,xy,1e-9)
assert np.allclose(mapped,xy+[200.,300.],rtol=0,atol=1e-8)
sc=tc.copy();sc[-1]+=[30.,20.]
mapped,error,proof=F._feature_control_flow_map(sc,tc,xy,1e-9)
assert error<32e-9 and proof['reverse_error_m']<32e-9
F.verify_sampled_feature_map(xy,mapped)
assert np.allclose(F.earth_map_resolution(xy,xy,31.25,75.)['effective_source_spacing_m_min_max'],[31.25,31.25],rtol=32*np.finfo(float).eps,atol=0.) # Jacobian inversion roundoff only; no physical tolerance change
try:F.earth_map_resolution(xy,xy*.2,31.25,75.)
except ValueError:pass
else:raise AssertionError('Lost-resolution fixture admitted')
h=plan['frame']['H'];geometry=G.sheet_geom('lp',frame=plan['frame']);lat,_=geometry.latlon(np.arange(h,dtype=float),np.zeros(h))
dx=1000*M.ew_km_per_deg(lat)*plan['frame']['dlon_deg'];dy=plan['north_step_m'];records=[];arrays={};maps={};pairs=[]
p=plan['placements'][435];primary=plan['templates'][p['primary_template']];bank=banks[primary['bank_index']]
old=OLD.sample_earth_placement(bank,primary,p,dx,dy);new=F.sample_earth_placement(bank,primary,p,dx,dy)
assert np.array_equal(old[0],new[0]) and np.array_equal(old[1],new[1]) and old[3]==new[3]
for selected in audit['selected']:
 for identifier in (selected['first'],selected['second']):
  p=plan['placements'][identifier-1];primary=plan['templates'][p['primary_template']];secondary=plan['templates'][p['secondary_template']]
  bank=banks[primary['bank_index']];other=banks[secondary['bank_index']];record=dict(placement_id=identifier,reference_id=p['reference_id']);last={}
  try:
   updated=F.match_earth_branch_controls(primary,secondary,p,bank['landmarks'],other['landmarks']);updated=F.qualify_earth_neighbourhood_controls(bank,updated,dx,dy,75.);record['placement']=updated
   z,mapped,transport,report=F.sample_earth_placement(bank,primary,updated,dx,dy,observer=lambda event:last.update(event))
   arrays[str(identifier)]=z;maps[str(identifier)+'_map']=mapped;record.update(status='GEOMETRY_PASS_NOT_ADMISSION',report=report)
  except Exception as exc:
   record.update(status='REFUSED',error=repr(exc))
   if last:arrays[str(identifier)+'_unadmitted']=last['means'];maps[str(identifier)+'_unadmitted_map']=last['mapped']
  records.append(record);print(json.dumps(dict(placement_id=identifier,status=record['status'],error=record.get('error'))),flush=True)
 one=str(selected['first']);two=str(selected['second'])
 if one in arrays and two in arrays:
  x=arrays[one]-arrays[one].mean();best=-2.
  for q in range(4):
   y=np.rot90(arrays[two],q);y=y-y.mean();corr=float(np.sum(x*y)/np.sqrt(np.sum(x*x)*np.sum(y*y)))
   if corr>best:best=corr;turn=q;difference=float(np.sqrt(np.mean((x-y)**2)))
  pairs.append(dict(reference_id=selected['reference_id'],first=one,second=two,rotation=turn,correlation=best,difference_rms_m=difference,prior_correlation=selected['correlation']))
payload=out/'diagnostic_maps.npz'
with payload.open('xb') as f:np.savez_compressed(f,**arrays,**maps);f.flush();os.fsync(f.fileno())
with np.load(payload) as d:
 for key,value in {**arrays,**maps}.items():assert np.array_equal(value,d[key])
record=dict(status='MULTIBRANCH_DIAGNOSTIC_NOT_ADMISSION',records=records,pairs=pairs,payload_sha256=sha(payload),producer_sha256=sha(F.__file__),
 script_sha256=sha(__file__),source_manifest_sha256=audit['source_manifest_sha256'],seconds=time.perf_counter()-started,terrain_attempts=0,
 limitations=['One fixed correspondence rule, not a parameter sweep.','Raw D8 landmarks are not naturalness certificates.','No target geography matching or final repetition pass.'])
with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(record,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(dict(status=record['status'],passed=sum(r['status']=='GEOMETRY_PASS_NOT_ADMISSION' for r in records),pairs=pairs)),flush=True)
