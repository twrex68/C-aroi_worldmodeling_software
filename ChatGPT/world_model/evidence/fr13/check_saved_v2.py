"""Exercise the new contracts on immutable saved arrays; no terrain execution."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np

p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();R=a.root
import sys,traceback
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)))
from world_model.drainage_contracts import cut_barrier_bound,repair_preflight,fixed_outflow_check
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
D=R/'ChatGPT/world_model/evidence/LP_R04_20261025/lp5012/candidate_r1/out'
entry=read(D/'journal/commit-000001.json');blob=D/'journal'/entry['blob']['path']
assert sha(blob)==entry['blob']['sha256'];report=read(D/'REPORT.json')
with np.load(blob) as f:
 base=f['baseline_m'];fixed=f['authored_fixed']|f['context_fixed'];ports=f['outlets']
 stages={k:f[k] for k in ('initial_m','carved_m','feasibility_floor_m')}
 cap=report['profile']['connectivity']['max_cut_m']
 preflight=repair_preflight(base,stages,fixed,ports,max_cut_m=cap)
 assert not preflight['passed'] and all(x['lost_witnesses']==1 for x in preflight['fixed_outflow'].values())
 assert fixed_outflow_check(base,base,fixed,ports)['passed']
 bound=cut_barrier_bound(stages['carved_m'],fixed,ports,max_cut_m=cap,floor_m=stages['feasibility_floor_m'])
 oracle=R/'ChatGPT/world_model/evidence/fd13/diagnose_r1/out/SINK_BOUNDS.npz'
 verification=R/'ChatGPT/world_model/evidence/fd13/verify_drainage_r1/out/VERIFY.json'
 assert read(verification)['passed']
 with np.load(oracle) as old:
  ids=old['sink_indices'];np.testing.assert_array_equal(bound.ravel()[ids],old['required_lower_bound_m'])
  impossible=int(np.sum(bound.ravel()[ids]>old['height_m']))
  assert impossible==95576
 final_witness=fixed_outflow_check(base,f['height_m'],fixed,ports)
 assert final_witness['lost_witnesses']==1
assert sha(blob)==entry['blob']['sha256']
result=dict(passed=True,cells=base.size,preflight=preflight,final_witness=final_witness,
 independent_oracle='fd13 full-grid union-find, previously verified against all 121671 saved sink costs',
 sink_costs_compared=len(ids),maximum_cost_difference_m=0.,impossible_final_sinks=impossible,
 baseline_witnesses_pass=True,terrain_attempts=0,constructor_calls=0,repair_calls=0,layouts=0,
 files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in (blob,oracle,verification)],
 limitation='A passing necessary constraint is not proof of valid bounded repair, morphology or novelty.')
(a.out/'VERIFY.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(preflight))
