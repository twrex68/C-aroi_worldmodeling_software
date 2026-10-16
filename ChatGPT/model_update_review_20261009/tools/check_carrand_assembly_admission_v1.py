"""Exercise both actual assembly entry gates with the incomplete real inventory.

Uses only stdlib. No numerical library is imported and no array can be opened.
This proves admission rejection, not numerical assembly correctness.
"""
import ast
import hashlib
import json
import traceback
from pathlib import Path
from carrand_durable_metadata_v1 import save
from plan_carrand_native_assembly_v1 import ROOT, E, read, ref

T = 'ChatGPT/model_update_review_20261009/tools/'
plan_ref = ref(E+'carrand_native_assembly_plan_v1.json')
plan = read(plan_ref)
assert not plan['assembly_admissible'] and plan['missing_native_return_regions'] == [4, 12, 121, 143]


class ForbiddenArrays:
    def __getattr__(self, name):
        raise RuntimeError('Numerical access before admission: '+name)


checks = []
for name in ('assemble_carrand_owned_native_v1.py', 'verify_carrand_owned_native_v1.py'):
    source_ref = ref(T+name)
    source = (ROOT / source_ref['path']).read_text(encoding='utf-8')
    compile(source, source_ref['path'], 'exec')
    tree = ast.parse(source)
    worker = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'worker')
    gates = [n for n in worker.body if isinstance(n, ast.Assert) and 'assembly_admissible' in ast.unparse(n)]
    assert len(gates) == 1
    reads = []
    profile = dict(inputs=dict(assembly_plan=plan_ref, candidate={'path': 'unavailable-terminal-candidate.json'}))

    def load(path):
        reads.append(path)
        if path == 'profile':
            return profile
        if path == plan_ref['path']:
            return plan
        if path == 'unavailable-terminal-candidate.json':
            return {}
        raise RuntimeError('Unexpected read: '+str(path))

    env = dict(load_json=load, bound=lambda reference: reference['path'], np=ForbiddenArrays())
    exec(compile(ast.Module(body=[worker], type_ignores=[]), source_ref['path'], 'exec'), env)
    rejected = False
    try:
        env['worker'](Path('unused-report.json'), 'profile')
    except AssertionError as failure:
        final = traceback.extract_tb(failure.__traceback__)[-1]
        assert final.filename == source_ref['path'] and final.lineno == gates[0].lineno
        rejected = True
    assert rejected
    checks.append(dict(worker=source_ref, syntax_valid=True, incomplete_inventory_rejected=True,
        rejection_line=gates[0].lineno, no_array_access=True, metadata_reads=reads))

result = dict(schema='carrand-assembly-admission-check-v1', passed=True, assembly_plan=plan_ref,
    checks=checks, rejected_missing_regions=plan['missing_native_return_regions'],
    numerical_assembly_executed=False, complete_input_path_tested=False,
    scope='Actual worker admission statements reject the current incomplete 126-region inventory before numerical access. Full assembly and independent verification must still run under a bounded profile after all terminal native returns exist.')
save(E+'carrand_native_assembly_admission_v1.json', result)
print(json.dumps(dict(passed=True, entry_gates_checked=len(checks), missing_regions=plan['missing_native_return_regions'], numerical_assembly_executed=False)))
