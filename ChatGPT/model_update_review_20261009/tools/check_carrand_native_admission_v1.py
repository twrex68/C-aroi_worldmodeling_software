"""Read-only positive and negative checks on the new native admission boundary."""
import copy
from prepare_carrand_region143_context_v3 import P,E,read,ref
from carrand_durable_metadata_v1 import save
from launch_carrand_native_worker_v1 import validate_policy
from launch_carrand_scoped_worker_v5 import validate_policy as old_validate
cfg=read(P+'carrand_native195_prefix025_v2.json');path,extra=validate_policy(cfg)
checks=dict(valid_native_profile_accepted=True,same_approved_policy=path.name==cfg['execution']['policy']['path'].split('/')[-1])
def rejected(c,validator=validate_policy):
    try:validator(c)
    except (ValueError,AssertionError,KeyError):return True
    return False
cases={}
c=copy.deepcopy(cfg);c['initial_region']=196;cases['wrong_region_refused']=c
c=copy.deepcopy(cfg);c['execution']['prerequisites']=[g for g in c['execution']['prerequisites'] if g['stage']!='native_grid'];cases['missing_native_grid_refused']=c
c=copy.deepcopy(cfg);c['execution']['prerequisites']=[g for g in c['execution']['prerequisites'] if g['stage']!='native_trunk'];cases['missing_trunk_refused']=c
c=copy.deepcopy(cfg);c['execution']['prerequisites']=[g for g in c['execution']['prerequisites'] if g['stage']!='checkpoint'];cases['missing_checkpoint_refused']=c
c=copy.deepcopy(cfg);c['execution']['prerequisites'].append(c['execution']['prerequisites'][0]);cases['duplicate_gate_refused']=c
c=copy.deepcopy(cfg);c['execution']['scope_id']='outside-carrand';cases['outside_scope_refused']=c
c=copy.deepcopy(cfg);c['execution']['phase']='policy-check';cases['unrelated_phase_refused']=c
c=copy.deepcopy(cfg);c['inputs']['native_inputs']['sha256']='0'*64;cases['changed_input_refused']=c
checks.update({k:rejected(c) for k,c in cases.items()})
checks['original_launcher_still_requires_resampling']=rejected(cfg,old_validate)
assert all(checks.values()),checks
save(E+'carrand_native195_admission_checked_v1.json',dict(passed=True,checks=checks,profile=ref(P+'carrand_native195_prefix025_v2.json'),policy=cfg['execution']['policy'],scope='Stdlib admission checks only; no terrain run or numerical completion claim.'))
print(checks)
