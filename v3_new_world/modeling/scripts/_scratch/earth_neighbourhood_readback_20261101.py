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
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'neighbourhood_saved_readback_20261101';out.mkdir()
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
# Replay only already-rendered fields: independent saved readback and measured
# marginal preparation cost. No new placement or downstream field is built.
receipt=json.loads((ev/'neighbourhood_control_check_20261101_r2/READBACK.json').read_text());saved=np.load(ev/'neighbourhood_control_check_20261101_r2/diagnostic_maps.npz')
assert sha(ev/'neighbourhood_control_check_20261101_r2/diagnostic_maps.npz')==receipt['payload_sha256']
rows=[]
for ident in [b['id'] for b in banks]:
 r=max((r for r in receipt['records'] if r['reference_id']==ident),key=lambda r:r['placement']['qualified_correspondences']['candidate_count'])
 identifier=r['placement_id'];p=plan['placements'][identifier-1];primary=plan['templates'][p['primary_template']];secondary=plan['templates'][p['secondary_template']];bank=banks[primary['bank_index']];other=banks[secondary['bank_index']]
 t=time.perf_counter();updated=F.match_earth_branch_controls(primary,secondary,p,bank['landmarks'],other['landmarks']);updated=F.qualify_earth_neighbourhood_controls(bank,updated,dx,dy,75.);control_seconds=time.perf_counter()-t
 t=time.perf_counter();z,mapped,transport,report=F.sample_earth_placement(bank,primary,updated,dx,dy);sampling_seconds=time.perf_counter()-t
 assert np.array_equal(z,saved[str(identifier)]) and np.array_equal(mapped,saved[str(identifier)+'_map'])
 assert updated==r['placement']
 rows.append(dict(reference_id=ident,placement_id=identifier,qualified_controls_seconds=control_seconds,sampling_transport_seconds=sampling_seconds,candidate_landmarks=updated['qualified_correspondences']['candidate_count'],retained_landmarks=len(updated['qualified_correspondences']['accepted_indices']),saved_fields_bit_exact=True,maximum_effective_source_pitch_m=report['adaptation']['retained_resolution_guard']['effective_source_spacing_m_min_max'][1]))
counts={b['id']:sum(p['reference_id']==b['id'] for p in plan['placements']) for b in banks}
prediction=sum(counts[r['reference_id']]*(r['qualified_controls_seconds']+r['sampling_transport_seconds']) for r in rows)
result=dict(status='SAVED_NEIGHBOURHOOD_READBACK_PASS_NOT_NEW_PLACEMENT',rows=rows,old_plan_placements_by_reference=counts,one_case_per_reference_extrapolation_seconds=prediction,estimate_limitations=['Not a full admission census; other cases may fail correspondence or cost more.','Startup, output, complete target integration, final solve/checks are extra.','Do not promote this extrapolation to a resource guarantee.'],producer_sha256=sha(F.__file__),input_sha256=receipt['payload_sha256'],seconds=time.perf_counter()-started,terrain_attempts=0,layouts=0)
with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(result),flush=True)