"""Add explicit native-grid admission without changing any approved resource policy."""
from prepare_carrand_region143_context_v3 import ROOT,T,E,ref
from carrand_durable_metadata_v1 import save

def write(name,s):
    compile(s,name,'exec')
    with (ROOT/T/name).open('xb') as f:f.write(s.encode('utf-8'))

s=(ROOT/T/'launch_carrand_scoped_worker_v4.py').read_text(encoding='utf-8')
s=s.replace("'growth': {'native_source', 'driver_preparation', 'resampling', 'checkpoint'}", "'growth': {'native_source', 'driver_preparation', 'native_grid', 'native_trunk', 'checkpoint'}")
needle="    gates = execution['prerequisites']; stages = [r['stage'] for r in gates]"
assert needle in s
s=s.replace(needle,"    if phase not in ('growth','recovery') or cfg.get('initial_region') != 195:\n        raise ValueError('Native admission is scoped to region195 growth/recovery')\n    native = load_json(bound(cfg['inputs']['native_inputs']))\n    if not (native['passed'] and native.get('native_working_inputs_verified') and native.get('branch') == 'native' and native.get('initial_region') == 195 and native['model_shape'] == native['native_shape'] == [2569,1974] and native['native_floor_cells'] == 0):\n        raise ValueError('Verified native195 identity-grid inputs required')\n"+needle)
needle="        if gate['stage'] == 'checkpoint' and not control.get('exact_recovery_verified'):"
assert needle in s
s=s.replace(needle,"        if gate['stage'] == 'native_grid' and (gate['control'] != cfg['inputs']['native_inputs'] or not control.get('native_working_inputs_verified') or control.get('branch') != 'native'):\n            raise ValueError('Native grid receipt does not prove the selected inputs')\n        if gate['stage'] == 'native_trunk' and gate['control'] != cfg['inputs']['native_trunk_proof']:\n            raise ValueError('Native trunk proof binding differs')\n"+needle)
write('carrand_native_scope_validation_v1.py',s)
s=(ROOT/T/'launch_carrand_scoped_worker_v5.py').read_text(encoding='utf-8')
s=s.replace('from launch_carrand_scoped_worker_v4 import bound, validate_policy as previous_validate','from carrand_native_scope_validation_v1 import bound, validate_policy as previous_validate')
write('launch_carrand_native_worker_v1.py',s)
s=(ROOT/T/'prepare_carrand_native195_growth_v1.py').read_text(encoding='utf-8')
s=s.replace('from launch_carrand_scoped_worker_v5 import validate_policy','from launch_carrand_native_worker_v1 import validate_policy')
s=s.replace("dict(stage='resampling',receipt=nr", "dict(stage='native_grid',receipt=nr")
s=s.replace('# The legacy prerequisite name is resampling; this receipt proves the native\n# identity branch explicitly, and does not claim interpolation was performed.', '# Explicit native-grid gate: no interpolation or Gaussian-return claim.')
for a,b in (('carrand_native195_prefix025_v1','carrand_native195_prefix025_v2'),('carrand_native195_reference050_v1','carrand_native195_reference050_v2'),("stem='carrand_native195_recovery_v1'","stem='carrand_native195_recovery_v2'"),("'prepare_carrand_native195_growth_v1','grow_carrand_native195_v1'","'prepare_carrand_native195_growth_v2','carrand_native_scope_validation_v1','launch_carrand_native_worker_v1','stage_carrand_native195_admission_v1','grow_carrand_native195_v1'")):
    assert a in s,a;s=s.replace(a,b)
write('prepare_carrand_native195_growth_v2.py',s)
save(E+'carrand_native195_admission_issue_v1.json',dict(numerical_job_launched=False,issue='Legacy growth gate requires full_resampling_verified and rejected native195 before a profile or numerical launch.',failed_dependency_record=ref('ChatGPT/world_model/profiles/carrand_native195_prefix025_v1_dependencies.json'),
    fix='Separate native-grid growth/recovery validator requires native_grid and native_trunk proofs for exact region195. All original scope, limits, approval-chain, receipt-binding and checkpoint checks retained. No policy file or author limit changed.',
    validator=ref(T+'carrand_native_scope_validation_v1.py'),launcher=ref(T+'launch_carrand_native_worker_v1.py'),implementation_test_pending=True))
print('Explicit native admission sources written; no resource policy changed.')
