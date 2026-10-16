"""Independently compare the staged packet with the original enclosing body.

Checks source structure only. Does not import a numerical library or execute
the packet, and cannot qualify the numerical adapter or complete terrain.
"""
import ast
import copy
import hashlib
import json
from plan_carrand_native_assembly_v1 import ROOT, E, ref, read
from carrand_durable_metadata_v1 import save
from carrand_original_postgrowth_v1 import packet

plan_ref = ref(E+'carrand_whole_fit_source_plan_v1.json')
plan = read(plan_ref)
driver_ref = ref(plan['inputs']['driver']['path'])
assert driver_ref == plan['inputs']['driver']
assert ref(plan['inputs']['adapter']['path']) == plan['inputs']['adapter']
source = (ROOT/driver_ref['path']).read_text(encoding='utf-8')
tree = ast.parse(source)
main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main')
original = [n for n in main.body if n.lineno >= 2869 and n.end_lineno <= 4103]
adapted, info = packet(source)
reverted = copy.deepcopy(adapted)
changes = []
for node in ast.walk(reverted):
    for field, value in ast.iter_fields(node):
        if isinstance(value, list):
            for i, child in enumerate(value):
                if isinstance(child, ast.Global):
                    assert child.names == ['n_sec'] and child.lineno == 3626
                    value[i] = ast.copy_location(ast.Nonlocal(names=child.names), child)
                    changes.append(child.lineno)
assert changes == [3626]
expected = ast.Module(body=original, type_ignores=[])
assert ast.dump(reverted, include_attributes=True) == ast.dump(expected, include_attributes=True)
# The unadapted enclosing function must also compile, including its nonlocal.
wrapper = ast.FunctionDef(name='original_scope', args=ast.arguments(posonlyargs=[],args=[],
    kwonlyargs=[],kw_defaults=[],defaults=[]), body=copy.deepcopy(original), decorator_list=[])
compile(ast.fix_missing_locations(ast.Module(body=[wrapper],type_ignores=[])), '<original function scope>', 'exec')
assert not any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in
               ('locals','globals','eval','exec') for root in original for n in ast.walk(root))
checks = dict(entire_original_suffix_present_in_order=len(original)==61,
              only_explicit_counter_scope_declaration_changed=True,
              arithmetic_calls_conditions_and_locations_identical=True,
              original_function_and_adapted_namespace_compile=True,
              no_dynamic_scope_introspection=True,
              source_packet_matches_plan=all(info[k]==v for k,v in plan['source_packet'].items() if k!='stages'),
              full_terrain_execution_still_not_admitted=not plan['numerical_execution_admissible'])
assert all(checks.values())
out = dict(passed=True, checks=checks, inputs=dict(plan=plan_ref,driver=driver_ref,
    adapter=plan['inputs']['adapter']), numerical_execution_performed=False,
    numerical_equivalence_proven=False, whole_fits_complete=False,
    scope='Independent complete AST comparison with only nonlocal-to-private-namespace counter scope adaptation. Numerical scope equivalence, actual state assembly, memory and physical gates remain unproved.')
dest = E+'carrand_postgrowth_packet_verified_v1.json'
save(dest, out)
print(json.dumps(dict(path=dest, passed=True, checks=len(checks), numerical_equivalence_proven=False)))
