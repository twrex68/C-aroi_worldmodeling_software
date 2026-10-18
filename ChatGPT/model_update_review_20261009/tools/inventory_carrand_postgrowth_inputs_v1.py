"""Inventory original post-growth references to earlier driver state.

Static source analysis only. It does not import the driver, read numerical arrays,
or establish that any operand has been reconstructed at full native extent.
"""
import ast
import datetime
import json
import symtable

from prepare_carrand_region143_context_v3 import ROOT, E, read, ref
from carrand_durable_metadata_v1 import save
from carrand_original_postgrowth_v1 import original_nodes


def build():
    readiness_ref = ref(E + 'carrand_whole_fit_readiness_v4.json')
    readiness = read(readiness_ref['path'])
    assert readiness['passed'] and readiness['metadata_only']
    assert not readiness['numerical_execution_admissible']
    driver_ref = readiness['inputs']['driver']
    assert ref(driver_ref['path']) == driver_ref
    source = (ROOT / driver_ref['path']).read_text(encoding='utf-8')
    tree, nodes = original_nodes(source)
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main')
    cut = next(i for i, n in enumerate(main.body) if n is nodes[0])
    wrapper = ast.FunctionDef(name='_original_postgrowth',
        args=ast.arguments(posonlyargs=[], args=[], kwonlyargs=[], kw_defaults=[],
                           defaults=[]), body=nodes, decorator_list=[])
    module = ast.Module(body=[wrapper], type_ignores=[])
    ast.fix_missing_locations(module)
    source_table = symtable.symtable(ast.unparse(module), '<original postgrowth>', 'exec')
    table = source_table.get_children()[0]
    external = sorted(name for name in table.get_identifiers()
                      if table.lookup(name).is_global() and table.lookup(name).is_referenced())
    assigned_before = {}
    for statement in main.body[:cut]:
        for node in ast.walk(statement):
            if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
                assigned_before.setdefault(node.id, []).append(node.lineno)
    parameters = {a.arg for a in main.args.posonlyargs + main.args.args + main.args.kwonlyargs}
    if main.args.vararg:
        parameters.add(main.args.vararg.arg)
    if main.args.kwarg:
        parameters.add(main.args.kwarg.arg)
    rows = []
    for name in external:
        lines = assigned_before.get(name, [])
        rows.append(dict(name=name,
            provenance='earlier_main_assignment' if lines else
                'main_parameter' if name in parameters else 'module_or_builtin',
            earliest_prior_assignment_line=min(lines) if lines else None,
            latest_prior_assignment_line=max(lines) if lines else None))
    counts = {kind: sum(r['provenance'] == kind for r in rows)
              for kind in ('earlier_main_assignment', 'main_parameter', 'module_or_builtin')}
    return dict(schema='carrand-postgrowth-external-symbols-v1', passed=True,
        written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        metadata_only=True, inputs=dict(readiness=readiness_ref, driver=driver_ref),
        original_body_statements=len(nodes), external_symbols=rows, counts=counts,
        full_native_operands_verified=False, numerical_execution_performed=False,
        numerical_equivalence_qualified=False, numerical_execution_admissible=False,
        scope='Static symbol inventory only. Earlier-main assignments may be incomplete or conditional; numerical values and full-sheet coordinate coverage remain unverified.')


if __name__ == '__main__':
    output = E + 'carrand_postgrowth_external_symbols_v1.json'
    inventory = build()
    save(output, inventory)
    print(json.dumps(dict(output=output, counts=inventory['counts'],
                          external=len(inventory['external_symbols']))))
