"""Qualify missing-observation handling in the existing fitting line.
REUSE CHECK: F122 exact retained samples and F123 pair-gradient completion;
existing gradient solver and prior cached-replay identity protocol. No Earth
gap reconstruction, resampling, target height solve or terrain attempt.
"""
from pathlib import Path
import json,hashlib,os,runpy,contextlib,traceback,sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';s=root/'v3_new_world/modeling/scripts';src=ev/'production_receiving_sampling_20261107';out=ev/'production_receiving_observations_20261107';work=ev/'_w_pro_20261107';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x') as f:json.dump(j,f,indent=2);f.flush();os.fsync(f.fileno())
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 runpy.run_path(str(s/'_s12_patchers/make_plains_stage_v123.py'))
 import l3_plains_stage_v122 as old
 import l3_plains_stage_v123 as F
 yy,xx=np.indices((9,11));expected=2*xx-3*yy+17.;valid=np.ones(expected.shape,bool);held=np.zeros_like(valid);held[0,0]=True;base=np.full(expected.shape,17.);gx=np.diff(expected,axis=1);gy=np.diff(expected,axis=0);cx=np.ones_like(gx);cy=np.ones_like(gy)
 a,_=old.join_earth_gradients(base,valid,held,gx,gy,cx,cy);b,_=F.join_earth_gradients(base,valid,held,gx,gy,cx,cy);assert np.array_equal(a,b)
 gx=gx.copy();cx=cx.copy();gx[4,4]=np.nan;cx[4,4]=0
 z,_=F.join_earth_gradients(base,valid,held,gx,gy,cx,cy,observed_edges_only=True);assert np.max(abs(z-expected))<1e-7
 try:F.join_earth_gradients(base,valid,held,gx,gy,cx,cy)
 except ValueError:pass
 else:raise AssertionError('Default failed to reject absent observation')
 cut=cx.copy();cut[:,4]=0
 try:F.join_earth_gradients(base,valid,held,gx,gy,cut,cy,observed_edges_only=True)
 except ValueError as error:assert 'Unanchored observed-gradient' in str(error)
 else:raise AssertionError('Disconnected observation graph admitted')
 save('SOLVER_CHECK.json',dict(default_arrays_bit_exact=True,known_affine_solution_recovered_with_absent_edge=True,disconnected_observation_component_refused=True,default_requires_complete_edges=True,target_terrain_generated=False))
 sr=read(src/'READBACK.json');assert sha(src/'target_guidance.npz')==sr['payload_sha256'];comp=read(ev/'production_receiving_arrangement_20261107/COMPOSITION.json')
 with np.load(src/'target_guidance.npz') as f:d={k:f[k] for k in f.files}
 pairs=ev/'production_receiving_edge_coverage_20261107/retained_pairs.npz'
 with np.load(pairs) as f:known=f['known'];samples=f['sampled_m']
 receipts=[]
 for i,u in enumerate(comp['units']):
  uid=u['unit_id'];rp=src/('source_%02d.json'%uid);receipt=read(rp);sp=src/('source_%02d.npz'%uid);assert sha(sp)==receipt['payload_sha256']
  with np.load(sp) as f:assert np.array_equal(samples[i],f['sampled_m'][1:-1,1:-1],equal_nan=True)
  receipts.append(dict(unit_id=uid,reference_id=u['reference_id'],sample_sha256=receipt['payload_sha256'],receipt_sha256=sha(rp)))
 data,report=F.complete_connected_observations(d,samples,known,comp['units']);assert data['valid'].sum()==213656 and np.array_equal(data['valid'],d['required'])
 assert np.array_equal(data['seed'][d['valid']],d['seed'][d['valid']]) and np.array_equal(data['owner'][d['valid']],d['owner'][d['valid']])
 for key in ('east_difference_m','south_difference_m'):
  finite=np.isfinite(d[key]);assert np.array_equal(data[key][finite],d[key][finite])
 v=data['valid'];indices=np.arange(v.size).reshape(v.shape);ps=[];qs=[]
 for a,b,c in ((indices[:,:-1],indices[:,1:],data['east_conductance']),(indices[:-1],indices[1:],data['south_conductance'])):
  take=c>0;ps.append(a[take]);qs.append(b[take])
 p=np.concatenate(ps);q=np.concatenate(qs);graph=coo_matrix((np.ones(2*len(p)),(np.r_[p,q],np.r_[q,p])),shape=(v.size,v.size)).tocsr();_,labels=connected_components(graph,directed=False)
 anchor=np.flatnonzero(data['authored_fixed']);assert len(anchor)==1 and np.all(labels[v.ravel()]==labels[anchor[0]])
 with (out/'target_guidance.npz').open('xb') as f:np.savez_compressed(f,**data);f.flush();os.fsync(f.fileno())
 with np.load(out/'target_guidance.npz') as f:assert all(np.array_equal(f[k],value,equal_nan=True) for k,value in data.items())
 save('INPUTS.json',dict(original_sampling=str(src),original_sampling_sha256=sha(src/'READBACK.json'),original_guidance_sha256=sr['payload_sha256'],retained_pairs_sha256=sha(pairs),producer_sha256=sha(F.__file__),source_receipts=receipts))
 report.update(payload_sha256=sha(out/'target_guidance.npz'),known_centres=int(v.sum()),unobserved_edge_count=sum(r['unobserved_edges'] for r in report['edges']),all_target_nodes_connected_to_authored_anchor_by_measured_edges=True,prior_valid_observations_bit_exact=True,sampler_calls=0,layouts=0)
 save('READBACK.json',report);print(json.dumps(report),flush=True)
