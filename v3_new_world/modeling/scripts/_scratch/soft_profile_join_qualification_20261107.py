"""F126 equation/default qualification; no Cëaroi terrain attempt.
REUSE CHECK: F125 gradient join, F85 soft height residuals and installed
Clarabel. Verify independent dense least squares and held/unknown semantics.
Synthetic fixtures are solver tests, never terrain seeds or reference banks.
"""
from pathlib import Path
import json, os, contextlib, runpy, ast, hashlib
import numpy as np
root=Path(__file__).resolve().parents[4];s=root/'v3_new_world/modeling/scripts';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'soft_profile_join_qualification_20261107';work=ev/'_w_spjq_20261107';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 runpy.run_path(str(s/'_s12_patchers/make_plains_stage_v126.py'))
 import l3_plains_stage_v125 as OLD
 import l3_plains_stage_v126 as NEW
 y,x=np.indices((7,9));truth=100.-y*2.+.08*(x-4)**2+.15*np.sin(y);base=truth+.3*np.sin(x*y);valid=np.ones(base.shape,bool);held=np.zeros(base.shape,bool);held[0,0]=True
 east=np.diff(truth,axis=1);south=np.diff(truth,axis=0);ce=np.ones(east.shape);cs=np.ones(south.shape);args=(base,valid,held,east,south,ce,cs)
 old,ro=OLD.join_earth_gradients(*args);null,rn=NEW.join_earth_gradients(*args);zero,rz=NEW.join_earth_gradients(*args,profile_guide_m=np.full(base.shape,np.nan),profile_weight=np.zeros(base.shape));assert np.array_equal(old,null) and np.array_equal(old,zero) and ro==rn==rz
 guide=np.full(base.shape,np.nan);weight=np.zeros(base.shape);guide[:,4]=truth[:,4]+.2*np.cos(y[:,4]);weight[:,4]=.7;guide[0,0]=truth[0,0]+12.;weight[0,0]=1.
 fitted,report=NEW.join_earth_gradients(*args,profile_guide_m=guide,profile_weight=weight)
 # Independently assemble the original residual rows, not producer matrices.
 ids=np.arange(base.size).reshape(base.shape);free=np.flatnonzero(~held.ravel());rows=[];targets=[]
 for p,q,g in [(ids[:,:-1],ids[:,1:],east),(ids[:-1],ids[1:],south)]:
  for a,b,t in zip(p.ravel(),q.ravel(),g.ravel()):
   row=np.zeros(base.size);row[a]=-1;row[b]=1;rows.append(row);targets.append(float(t))
 for a in np.flatnonzero(weight):
  row=np.zeros(base.size);row[a]=np.sqrt(weight.ravel()[a]);rows.append(row);targets.append(row[a]*guide.ravel()[a])
 A=np.array(rows);target=np.array(targets);rhs=target-A[:,held.ravel()]@base[held];exact=np.linalg.lstsq(A[:,free],rhs,rcond=None)[0];error=float(abs(exact-fitted.ravel()[free]).max());assert error<1e-7 and fitted[0,0]==base[0,0]
 assert abs(fitted[3,4]-guide[3,4])>1e-6 and report['soft_profile']['exact_height_constraints_added']==0
 refused=[]
 for name,options in [('missing_weight',dict(profile_guide_m=guide)),('negative',dict(profile_guide_m=guide,profile_weight=-weight)),('unknown_positive',dict(profile_guide_m=np.full(base.shape,np.nan),profile_weight=weight)),('direct',dict(profile_guide_m=guide,profile_weight=weight,rectangular_direct=True))]:
  try:NEW.join_earth_gradients(*args,**options)
  except ValueError:refused.append(name)
  else:raise AssertionError(name)
 # Large weights remain soft; no change to exact authored height even when
 # an observation disagrees. Compatible exact field and residuals preserved.
 exactfit,er=NEW.join_earth_gradients(truth,valid,held,east,south,ce,cs,profile_guide_m=truth,profile_weight=np.ones(base.shape));assert np.array_equal(exactfit,truth)
 # Same normal objective enters the existing constrained path, not an
 # unconstrained side solve with profiles silently omitted.
 edges=np.column_stack((ids[:-1].ravel(),ids[1:].ravel()));drops=np.ones(len(edges))*.5
 constrained,qr=NEW.join_earth_gradients(*args,profile_guide_m=guide,profile_weight=weight,drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=truth,constraint_quadratic_solver='clarabel',constraint_generation=True,constraint_all_rows=True)
 constrained_error=float(abs(constrained-fitted).max());assert constrained_error<1e-5
 fn=lambda m:{n.name:ast.dump(n) for n in ast.parse(Path(m.__file__).read_text()).body if isinstance(n,ast.FunctionDef)};a,b=fn(OLD),fn(NEW);assert all(v==b[k] for k,v in a.items() if k!='join_earth_gradients')
 with Path(NEW.__file__).open('rb') as f:producer_sha=hashlib.file_digest(f,'sha256').hexdigest()
 r=dict(status='SOFT_PROFILE_JOIN_EQUATIONS_PASS_PRODUCTION_FIELD_NOT_RUN',independent_dense_maximum_error_m=error,constrained_compatible_objective_error_m=constrained_error,default_and_zero_weight_bit_exact=True,all_other_functions_ast_exact=True,exact_compatible_field_bit_exact=True,held_author_height_exact=True,disagreeing_guide_remains_soft=True,refusals=refused,producer_sha256=producer_sha,terrain_attempts=0,layouts=0,production_weights_selected=False,actual_water_routed=False)
 with (out/'READBACK.json').open('x') as f:json.dump(r,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(r),flush=True)
