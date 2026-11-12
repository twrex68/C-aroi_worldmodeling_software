from pathlib import Path
import sys,json,subprocess,hashlib
R=Path(__file__).resolve().parents[4];O=R/'ChatGPT/world_model/evidence/LP_R04_20261025/feedback_slice_r2_20261111/out';O.mkdir();O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
from world_model.tests.test_refinement_feedback import build_case
from world_model.safe_io import file_identity
import numpy as np
fixture=O/'fixture';fixture.mkdir();profile,p,z,protect,outlets=build_case(fixture)
result=subprocess.run([sys.executable,'-B',str(R/'v3_new_world/modeling/scripts/c1_s12_medium_chain_v63.py'),'--refinement-feedback',str(profile),'--out',str(O/'generation')],capture_output=True,text=True,timeout=35)
(O/'runner.stdout.txt').write_text(result.stdout);(O/'runner.stderr.txt').write_text(result.stderr);assert result.returncode==0,result.stderr
record=json.loads((O/'generation/journal/commit-000001.json').read_text());blob=O/'generation/journal'/record['blob']['path'];assert file_identity(blob)=={k:record['blob'][k] for k in ('sha256','bytes')}
with np.load(blob) as f:
 evolved=f['height_m'];assert evolved.shape==z.shape and evolved.dtype==np.float32 and np.array_equal(evolved[protect],z[protect]);assert np.array_equal(np.load(fixture/'terrain.npz')['height_m'],z)
 routes=[]
 for key in ['receiver1','receiver2']:
  r=f[key].ravel();active=r>=0;assert (evolved.ravel()[active]>evolved.ravel()[r[active]]).all();routes.append(int(active.sum()))
 changed=int((z!=evolved).sum());volume=float((z.astype(float)-evolved).sum())*.0025
 assert changed>0 and abs(volume-sum(s['eroded_m_km2'] for s in record['state']['erosion']['steps']))<.0011
report=dict(passed=True,fixture='manufactured slope, not Lishan/Palantine terrain',spacing_m=50,shape=list(z.shape),changed_cells=changed,max_lowering_m=float((z-evolved).max()),protected_cells=int(protect.sum()),raw_downhill_branches=routes,true_area_eroded_volume_m_km2=volume,parent_unchanged=True,terrain_blob_sha256=record['blob']['sha256'],pending=record['state']['required_recomputation'],cycle_complete=False,calibrated=False,production_authorized=False)
(O/'READBACK.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
