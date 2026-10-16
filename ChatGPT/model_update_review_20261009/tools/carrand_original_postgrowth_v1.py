"""Extract the unchanged original post-growth sequence for a scoped executor.

This is source preparation, not a terrain worker. The eventual executor must
admit verified terminal raw returns and complete numerical context separately.
No driver, NumPy module, array or numerical worker is imported here.
"""
import ast
import copy
import hashlib


STAGES = (
    ('raw_snapshot', 2869, 2870),
    ('range_envelopes', 2872, 2942),
    ('nearest_range_margins', 2943, 2985),
    ('upland_groups_and_followers', 2986, 3527),
    ('lone_setup_and_deferral', 3528, 3669),
    ('ordinary_hills', 3672, 3685),
    ('plateau_hills', 3689, 3712),
    ('pass_approaches', 3719, 3758),
    ('lone_prominence_and_cones', 3765, 4006),
    ('soft_ceiling_and_held_cells', 4010, 4039),
    ('pass_ramps', 4047, 4076),
    ('guarded_texture', 4077, 4102),
    ('restore_authored_water_and_banks', 4103, 4103),
)


def digest(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def original_nodes(source):
    tree = ast.parse(source)
    main = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main']
    assert len(main) == 1
    body = main[0].body
    starts = [i for i, n in enumerate(body) if ast.unparse(n) == 'z_raw = z.copy()']
    assert len(starts) == 1
    start = starts[0]
    ends = [i for i in range(start, len(body))
            if ast.unparse(body[i]) == 'z = SARAL.restore(z, saral_controls)']
    assert len(ends) == 1
    nodes = body[start:ends[0] + 1]
    assert (nodes[0].lineno, nodes[-1].end_lineno) == (2869, 4103)
    assert ast.unparse(nodes[1]) == 'zz = z.astype(np.float64)'
    imports = [n for root in nodes for n in ast.walk(root)
               if isinstance(n, (ast.Import, ast.ImportFrom))]
    assert [(n.lineno, ast.unparse(n)) for n in imports] == [(3477, 'from scipy.interpolate import PchipInterpolator')]
    return tree, nodes


class NamespaceScope(ast.NodeTransformer):
    """Match the original enclosing-function counter in a private namespace.

    Nested functions originally close over main's locals. An exec namespace
    holds those same names. Only the explicit nonlocal declaration needs to
    become global; all arithmetic and control flow remains unchanged.
    """
    def __init__(self):
        self.changes = []

    def visit_Nonlocal(self, node):
        assert node.names == ['n_sec'] and node.lineno == 3626
        self.changes.append(dict(line=node.lineno, names=node.names,
                                 before='nonlocal', after='global'))
        return ast.copy_location(ast.Global(names=node.names), node)


def packet(source):
    tree, nodes = original_nodes(source)
    original = ast.Module(body=nodes, type_ignores=[])
    adapter = NamespaceScope()
    adapted = adapter.visit(copy.deepcopy(original))
    assert len(adapter.changes) == 1
    ast.fix_missing_locations(adapted)
    compile(adapted, '<original Carrand post-growth sequence>', 'exec')
    stages = []
    covered = []
    for name, lo, hi in STAGES:
        chosen = [n for n in nodes if lo <= n.lineno and n.end_lineno <= hi]
        assert chosen, name
        covered.extend(chosen)
        stages.append(dict(name=name, start_line=chosen[0].lineno,
                           end_line=chosen[-1].end_lineno, statements=len(chosen),
                           ast_sha256=digest(ast.dump(ast.Module(body=chosen, type_ignores=[]))),
                           text_sha256=digest('\n'.join(source.splitlines()[lo-1:hi]))))
    assert len(covered) == len(nodes) and all(a is b for a, b in zip(covered, nodes))
    helpers = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    calls = {n.func.id for root in nodes for n in ast.walk(root)
             if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
    needed = set(calls) & helpers.keys()
    while True:
        more = {n.func.id for name in needed for n in ast.walk(helpers[name])
                if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)} & helpers.keys()
        if more <= needed:
            break
        needed |= more
    helper_rows = [dict(name=name, start_line=helpers[name].lineno,
                        end_line=helpers[name].end_lineno,
                        ast_sha256=digest(ast.dump(helpers[name]))) for name in sorted(needed)]
    return adapted, dict(original_source_text_sha256=digest(source),
                         original_ast_sha256=digest(ast.dump(original)),
                         adapted_ast_sha256=digest(ast.dump(adapted)),
                         stages=stages, original_statements=len(nodes),
                         scope_changes=adapter.changes, transitive_driver_helpers=helper_rows,
                         compile_passed=True, numerical_execution_performed=False,
                         complete_input_numerical_qualification=False)
