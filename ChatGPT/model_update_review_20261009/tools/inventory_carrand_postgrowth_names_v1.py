"""Retained failed source-only inventory candidate; do not execute.

The five held attempts are recorded in
evidence/carrand_postgrowth_name_inventory_failure_v1.json. The source-only
Python AST path is unqualified after an access violation and inconsistent
stdlib exceptions. It neither loaded arrays nor executed the fit.
"""
import ast
import builtins
import datetime
import hashlib

from carrand_original_postgrowth_v1 import original_nodes
from carrand_durable_metadata_v1 import save
from plan_carrand_whole_fit_v2 import ROOT, DRIVER, E, read, ref


CHAIN = E + 'carrand_continuation_chain_v5/'
HOLD = CHAIN + 'HOLD_postgrowth_names_v1.json'
ACK = CHAIN + 'ACK_postgrowth_names_v1.json'
OUT = E + 'carrand_postgrowth_name_inventory_v1.json'


def top_level_bindings(tree):
    names = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                names.add(alias.asname or alias.name.split('.')[0])
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            names.update(n.id for n in ast.walk(node)
                         if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store))
    return names


def read_before_first_assignment(module):
    """Retain inputs such as z that the packet also assigns later."""
    seen = set()
    required = set()
    for statement in module.body:
        required.update(n.id for n in ast.walk(statement)
                        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)
                        and n.id not in seen)
        seen.update(n.id for n in ast.walk(statement)
                    if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store))
        if isinstance(statement, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            seen.add(statement.name)
    return required


def main():
    hold = ref(HOLD)
    ack = read(ref(ACK))
    assert ack['controller_pid'] == 65868
    assert ack['hold'] == hold and not ack['worker_active']
    assert not ack['numerical_job_interrupted']
    assert ack['next_task']['region'] == 143
    assert not (ROOT / CHAIN / 'RELEASE_postgrowth_names_v1.json').exists()

    driver = ref(DRIVER)
    source = (ROOT / DRIVER).read_text(encoding='utf-8')
    print('source loaded', flush=True)
    tree, nodes = original_nodes(source)
    print('original nodes parsed', flush=True)
    original = ast.Module(body=nodes, type_ignores=[])
    source_plan_ref = ref(E + 'carrand_whole_fit_source_plan_v3.json')
    source_plan = read(source_plan_ref)
    assert source_plan['passed'] and source_plan['metadata_only']
    assert source_plan['inputs']['driver'] == driver
    source_packet = source_plan['source_packet']
    assert hashlib.sha256(source.encode('utf-8')).hexdigest() == source_packet['original_source_text_sha256']
    print('bound post-growth source validated', flush=True)
    assigned = {n.id for n in ast.walk(original)
                if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
    assigned.update(n.name for n in original.body
                    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)))
    all_reads = {n.id for n in ast.walk(original)
                 if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    driver_globals = top_level_bindings(tree)
    builtin_names = set(dir(builtins))
    early_reads = read_before_first_assignment(original)
    external = ((all_reads - assigned) | early_reads) - driver_globals - builtin_names
    print('candidate external names', len(external), flush=True)
    loads = {}
    for node in ast.walk(original):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            loads.setdefault(node.id, set()).add(node.lineno)
    lines = {name: sorted(loads.get(name, ())) for name in external}
    assert all(lines.values())
    assert {'z', 'zs', 'ceil', 'cls', 'dom', 'prot'} <= external
    assert source_packet['original_statements'] == 61

    result = dict(schema='carrand-postgrowth-name-inventory-v1', passed=True,
        source_only=True, written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        inputs=dict(driver=driver, source_plan=source_plan_ref,
                    adapter=ref('ChatGPT/model_update_review_20261009/tools/carrand_original_postgrowth_v1.py'),
                    hold=hold, ack=ref(ACK)),
        original_ast_sha256=source_packet['original_ast_sha256'],
        adapted_ast_sha256=source_packet['adapted_ast_sha256'],
        original_statements=source_packet['original_statements'],
        stages=[s['name'] for s in source_packet['stages']],
        assigned_in_postgrowth=sorted(assigned),
        read_before_first_assignment=sorted(early_reads),
        candidate_enclosing_context=[dict(name=name, read_source_lines=lines[name])
                                    for name in sorted(external)],
        driver_module_globals_used=sorted((all_reads - assigned) & driver_globals),
        builtins_used=sorted((all_reads - assigned) & builtin_names),
        numerical_execution_performed=False, complete_input_numerical_qualification=False,
        scope='Conservative AST name inventory for the original13-stage post-growth source. Nested local and comprehension symbols may be overincluded; exact name binding, values, operator equivalence and complete fitting state require separate proofs.')
    save(OUT, result)
    print(dict(output=OUT, external_names=len(external), source_only=True))


if __name__ == '__main__':
    raise SystemExit('REFUSED: retained failed candidate; see carrand_postgrowth_name_inventory_failure_v1.json')
