"""Bind the four numerical qualifications and reject premature terminal admission."""
import ast
import copy
import json
import traceback
from pathlib import Path
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from plan_carrand_native_assembly_v1 import build

producer_path = T+'return_carrand_large_region_v2.py'
source = (ROOT/producer_path).read_text(encoding='utf-8')
tree = ast.parse(source)
worker = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'worker')
gate = next(n for n in ast.walk(worker) if isinstance(n, ast.Assert) and isinstance(n.msg, ast.Constant)
    and n.msg.value == 'Terminal schedule required before array access')


class NoArrays:
    def __getattr__(self, name):
        raise RuntimeError('Unexpected array access: '+name)


rows = []
for stem in ('carrand_northern_native_return_qualification_v1', 'carrand_region121_native_return_qualification_v1',
    'carrand_region143_native_return_qualification_v2', 'carrand_region012_native_return_qualification_v2'):
    result, rr = passed(stem)
    proof_receipt, pr = passed(stem+'_verified')
    batch = read(result['result']['control']['path'])
    proof = read(proof_receipt['result']['control']['path'])
    assert batch['purpose'] == proof['purpose'] == 'checkpoint_return_qualification'
    assert proof['inputs']['candidate'] == result['result']['control']
    assert proof['passed'] and proof['checkpoint_native_return_verified'] and not proof['raw_native_returns_verified']
    row = proof['regions'][0]
    native = read(row['control']['path'])
    assert not native['raw_native_return_complete'] and not batch['raw_native_return_complete']
    assert native['completed_steps'] < native['inherited_total_steps']
    cfg = copy.deepcopy(read(P+stem+'.json'))
    cfg['purpose'] = 'terminal_return'

    def load(path):
        return cfg if path == 'terminal-profile-probe' else json.loads(Path(path).read_text(encoding='utf-8-sig'))

    env = dict(load_json=load, bound=lambda r: ROOT/r['path'], np=NoArrays())
    exec(compile(ast.Module(body=[worker], type_ignores=[]), producer_path, 'exec'), env)
    rejected = False
    try:
        env['worker'](Path('unused-report.json'), 'terminal-profile-probe')
    except AssertionError as error:
        location = traceback.extract_tb(error.__traceback__)[-1]
        assert location.filename == producer_path and location.lineno == gate.lineno
        rejected = True
    assert rejected
    plan_rejected = False
    try:
        build(proof_receipt['result']['control']['path'])
    except AssertionError as error:
        location = traceback.extract_tb(error.__traceback__)[-1]
        assert location.name == 'build' and "proof['raw_native_returns_verified']" in location.line
        plan_rejected = True
    assert plan_rejected
    rows.append(dict(initial_region=native['initial_region'], completed_steps=native['completed_steps'],
        inherited_total_steps=native['inherited_total_steps'], receipt=rr, verification_receipt=pr,
        candidate=result['result']['control'], verification=proof_receipt['result']['control'],
        native_owned_cells=row['owned_cells'], checks=len(row['checks']),
        water_cells=row['physical_water_cells'], island_cells=row['island_cells'], inner_bank_cells=row['inner_bank_cells'],
        native_floor_cells=row['native_floor_cells'], native_floor_margin_min_m=row['native_floor_margin_min_m'],
        producer_seconds=result['seconds'], verifier_seconds=proof_receipt['seconds'],
        peak_memory_bytes=max(result['accounting']['reported_peak_job_memory_bytes'], proof_receipt['accounting']['reported_peak_job_memory_bytes']),
        diagnostic_cannot_enter_terminal_worker=True, diagnostic_cannot_enter_assembly_plan=True,
        bank_source_schema=native.get('bank_source_schema', 'original_explicit_or_northern'),
        bank_absence_physical_source_tiles=native.get('bank_absence_physical_source_tiles', 0)))
assert {r['initial_region'] for r in rows} == {4, 12, 121, 143}
assert sum(r['native_owned_cells'] for r in rows) == 6382162
result = dict(schema='carrand-large-native-return-qualification-v1', passed=True,
    regions=rows, qualified_native_owned_cells=sum(r['native_owned_cells'] for r in rows),
    independent_return_checks=sum(r['checks'] for r in rows),
    complete_raw_growth_regions_added=0, complete_native_return_regions_added=0,
    terminal_worker_source=ref(producer_path), assembly_plan_source=ref(T+'plan_carrand_native_assembly_v1.py'),
    source_layout_fix=ref(E+'carrand_large_native_layout_fix_v1.json'),
    scope='All four large-region native-return paths qualified on their retained incomplete checkpoints, with independent full-array and direct-stencil comparison. Actual terminal worker and assembly admission reject each incomplete diagnostic. Remaining original erosion schedules and terminal native returns are still required; no complete terrain is claimed.')
save(E+'carrand_large_native_return_qualification_summary_v1.json', result)
print(json.dumps(result))
