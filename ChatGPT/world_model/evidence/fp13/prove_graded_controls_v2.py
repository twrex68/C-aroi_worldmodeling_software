"""Full real-control interval proof, never select or construct a real height field."""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();R=a.root
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)))
sys.path.insert(0,str(Path(__file__).parent))
from graded_interval_prototype import prepare_intervals
import l3_plains_stage_v141 as plains
import cearoi_erosion_v4 as erosion
import cearoi_route_v3 as route
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(arr):return hashlib.sha256(memoryview(np.ascontiguousarray(arr))).hexdigest()
D=R/'ChatGPT/world_model/evidence/LP_R04_20261025/lp5012/candidate_r1/out'
entry=read(D/'journal/commit-000001.json');blob=D/'journal'/entry['blob']['path'];assert sha(blob)==entry['blob']['sha256']
report=read(D/'REPORT.json');frame=report['profile']['metric_frame']
with np.load(blob) as f:base=f['baseline_m'];fixed=f['authored_fixed']|f['context_fixed'];ports=f['outlets']
_,geom=plains.district_latlon_geometry(frame,base.shape)
vectors=[np.ascontiguousarray(geom[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
receiver,lengths=erosion.steepest_receivers(base.astype(float).ravel(),ports.ravel(),*vectors,*base.shape,False)
del geom,vectors
assert np.all((lengths[receiver>=0]>15)&(lengths[receiver>=0]<75)), "Receiver distances must already be metres"
order,acyclic=route.kahn_order(receiver,np.ones(base.size,bool));assert acyclic
roots=route.destinations(order,receiver,ports.ravel());assert np.all(ports.ravel()[roots])
del roots
ids=np.flatnonzero(receiver>=0);parent=receiver[ids]
assert np.all(base.ravel()[ids]>base.ravel()[parent])
drops=np.zeros(base.size);drops[ids]=np.minimum(.005*lengths[ids],.5*(base.ravel()[ids].astype(float)-base.ravel()[parent]))
settings=[('illustrative_initial_intervals',report['generation']['targets']['relief_1km_mw_m'],report['generation']['targets']['relief_1km_mw_m']),
 ('unchanged_control_cut_intervals',report['profile']['connectivity']['max_cut_m'],0.)]
rows=[]
for name,down,up in settings:
 lo,hi=prepare_intervals(base,fixed,ports,receiver,order,down,up,drops)
 # Independently inspect every edge of the resulting interval system. The
 # closure implementation uses loops; this verifier uses indexed inequalities.
 assert np.all(lo[ids].astype(float)-lo[parent]>=drops[ids])
 assert np.all(hi[ids].astype(float)-hi[parent]>=drops[ids])
 assert np.all(lo<=hi) and np.array_equal(lo[fixed.ravel()],hi[fixed.ravel()])
 width=hi[~fixed.ravel()].astype(float)-lo[~fixed.ravel()].astype(float)
 rows.append(dict(name=name,down_m=down,up_m=up,nonempty_intervals=int(np.sum(lo<=hi)),
  editable_cells=int((~fixed).sum()),positive_width_editable_cells=int(np.sum(width>0)),
  interval_width_quantiles_m={str(q):float(np.percentile(width,q)) for q in (0,1,25,50,75,99,100)},
  lower_sha256=digest(lo),upper_sha256=digest(hi),all_edge_lower_and_upper_constraints_pass=True,
  fixed_heights_exact=True,selection_called=False))
 del lo,hi,width
anchor=4466903;path=[];node=anchor
while node>=0 and len(path)<12:
 path.append(dict(index=int(node),baseline_m=float(base.ravel()[node]),fixed=bool(fixed.ravel()[node])))
 node=int(receiver[node])
assert sha(blob)==entry['blob']['sha256']
result=dict(passed=True,cells=base.size,witness_edges=len(ids),ports=int(ports.sum()),fixed_cells=int(fixed.sum()),
 baseline_raw_reachability_complete=True,receiver_sha256=digest(receiver),rows=rows,receiver_length_unit='metres',receiver_length_range_m=[float(lengths[ids].min()),float(lengths[ids].max())],anchor_downstream_witness_prefix=path,
 proposed_grade_rule='min(0.005, half the registered baseline edge grade), rounded inward to float32',
 adaptive_edges_below_requested=int(np.sum(drops[ids]<.005*lengths[ids])),
 fully_fixed_edges_below_requested=int(np.sum((base.ravel()[ids].astype(float)-base.ravel()[parent]<.005*lengths[ids])&fixed.ravel()[ids]&fixed.ravel()[parent])),
 physical_edge_grade_min=float(np.min((base.ravel()[ids].astype(float)-base.ravel()[parent])/(lengths[ids]))),
 supersedes='graded_controls_r1 physical-grade diagnostics multiplied metre distances by 1000. Preserve that report but do not use its grade field or interval bounds.',
 interpretation='A nonempty feasible family is proved on the registered controls. No desired field is selected, generated or repaired on this real frame.',
 real_field_selection_calls=0,real_constructor_calls=0,real_repair_calls=0,new_terrain_attempts=0,new_layouts=0,
 limits=['Illustrative initial bounds are a proof envelope, not a new approved amplitude or calibrated recipe.',
 'Explicit local positive grades are guaranteed on witness edges. The global .005 target is not guaranteed; fixed controls contain incompatible edges and must remain exact. Morphology and later carving/widening remain open.',
 'A baseline witness forest can impose aligned geometry; independence from recognizable Earth terrain is necessary but not sufficient for novelty.'],
 files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in (blob,D/'REPORT.json',Path(__file__).with_name('graded_interval_prototype.py'))])
(a.out/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(cells=base.size,rows=rows)))
