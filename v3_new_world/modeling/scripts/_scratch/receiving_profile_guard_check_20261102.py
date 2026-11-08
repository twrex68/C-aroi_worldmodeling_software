"""Regression: block the demonstrated flattener; preserve exact diagnostics.
REUSE CHECK: F83/F84 same producer, existing owner, synthetic numerical fixture.
No source sampling, source field, empirical calibration, layout or terrain run.
"""
import os,json,subprocess,sys,contextlib,ast
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'receiving_profile_guard_check_20261102';work=ev/'_w_rpg';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 subprocess.run([sys.executable,'-B','_s12_patchers/make_plains_stage_v84.py'],check=True)
 import l3_plains_stage_v83 as old
 import l3_plains_stage_v84 as new
 funcs=lambda p:{n.name:ast.dump(n) for n in ast.parse(Path(p).read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)}
 a,b=funcs(old.__file__),funcs(new.__file__);assert all(a[k]==b[k] for k in a if k!='prepare_earth_connected_bed')
 try:new.prepare_earth_connected_bed(None,None,None,None,None,None)
 except ValueError as exc:assert 'terrain solve blocked' in str(exc)
 else:raise AssertionError('Unqualified solve was allowed')
 yy,xx=np.mgrid[:11,:11];z=20.-.1*yy-.1*xx;z[5,5]=5.;z[-1,-1]=0.
 analysis=np.zeros(z.shape,bool);analysis[4:7,4:7]=True;fixed=np.zeros(z.shape,bool)
 metric={k:np.full(z.shape,v) for k,v in (('gyy',.025),('gxx',.025),('gxy',0.),('gyx',0.))}
 snapshots=[];reports=[];original=z.copy()
 for module in (old,new):
  data={}
  result,report=module.prepare_earth_connected_bed(z,analysis,fixed,(10,10),metric,[str(i) for i in range(6)],profile_only=True,checkpoint=lambda arrays,r:data.update(arrays))
  assert result is None;snapshots.append(data);reports.append(report)
 assert reports[0]==reports[1]
 assert snapshots[0].keys()==snapshots[1].keys()
 assert all(np.array_equal(snapshots[0][k],snapshots[1][k]) for k in snapshots[0])
 assert np.array_equal(z,original)
 report=dict(status='PASS',unqualified_solve_refused_before_allocation=True,diagnostic_checkpoint_bit_exact=True,inherited_function_asts_exact=len(a)-1,layouts=0,terrain_attempts=0,
  limitations=['This is a safety repair, not a repaired terrain-generating method.','F82/F83 historical files remain preserved and are not approved launch targets.'])
 with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(report))
