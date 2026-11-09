"""Static runner-binding observations, never an execution/admission proof.

The runner is parsed with ``ast`` only. It is never imported or executed, so the extraction cannot launch
model work or trip a runner's production hold. The result records literal selection evidence; it is not
integration, scientific validation or acceptance.

Recognised forms (the medium-chain runner family):
- ``step(<stage>, <out>, <why>, <cmd>, ...)`` calls, where ``cmd`` is a list (or list concatenation) whose first
  element is a ``*.py`` literal, a name bound to a conditional chain of literals, or a conditional chain itself;
- other command lists whose first element resolves to ``*.py`` literals (for example a fine-review branch);
- module-level ``if __name__ == "__main__" ...: hold()`` guards whose function only raises ``SystemExit``;
- a module-level ``PRODUCTION_STAGE_DECLARATIONS`` dict literal naming a producer per stage. A declaration is a
  recorded statement in the runner source, weaker than a step observation: it never proves a launch site exists.
Enclosing ``if``/``else`` tests and ordinary branch reassignments retain their conditions.
Other lists are observations, not proven launches. Dynamic expressions, loops/try assignments,
call reachability, wrapper/contract identity and import side effects are not execution proofs.
Unsupported selections are explicitly unresolved; a missing observation is not proof of absence.

REUSE CHECK: the manifest compiler (tools/build_production_manifest_v1.py) records candidate paths but not
runner bindings; the 9 Oct inventory records argparse flags only. No existing tool extracts stage bindings.
"""
from __future__ import annotations

import ast
import copy
import hashlib
from pathlib import Path, PurePosixPath

SCHEMA = 'runner-bindings-v3'
DECLARATIONS_NAME = 'PRODUCTION_STAGE_DECLARATIONS'


def _is_py(value):
    return isinstance(value, str) and value.endswith('.py')


def _alternatives(node, assigned, conditions=(), seen=frozenset()):
    """Yield (producer, conditions) for a literal, a conditional chain, or a name bound to either."""
    if isinstance(node, ast.Constant) and _is_py(node.value):
        yield node.value, list(conditions)
    elif isinstance(node, ast.IfExp):
        test = ast.unparse(node.test)
        yield from _alternatives(node.body, assigned, (*conditions, test), seen)
        yield from _alternatives(node.orelse, assigned, (*conditions, f'not ({test})'), seen)
    elif isinstance(node, ast.Name) and node.id in assigned and node.id not in seen:
        yield from _alternatives(assigned[node.id], assigned, conditions, seen | {node.id})
    else:
        yield None, list(conditions)


def _selection(first, assigned):
    alternatives = list(_alternatives(first, assigned))
    return dict(options=[dict(producer=p, when=c) for p, c in alternatives if p is not None],
                unresolved=[dict(expression=ast.unparse(first), when=c) for p, c in alternatives if p is None])


def _snapshot(value, assigned):
    """Capture aliases at assignment time, so a later reassignment cannot rewrite earlier values."""
    class Names(ast.NodeTransformer):
        def visit_Name(self, node):
            return copy.deepcopy(assigned.get(node.id, node))

        def visit_IfExp(self, node):
            # Conditions remain source expressions; only selected values are captured.
            return ast.IfExp(node.test, self.visit(node.body), self.visit(node.orelse))

        def visit_Attribute(self, node):
            return node
    return Names().visit(copy.deepcopy(value))


def _first_element(node):
    """First element of a list or of the left-most list in a concatenation."""
    while isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        node = node.left
    if isinstance(node, ast.List) and node.elts and not isinstance(node.elts[0], ast.Starred):
        return node.elts[0]
    return None


class _Walker:
    def __init__(self):
        self.stages, self.commands, self.holds = [], [], []
        self.launch_sites = []
        self._in_step = set()

    def walk(self, body, function, conditions, assigned):
        assigned = dict(assigned)
        for stmt in body:
            self.stmt(stmt, function, conditions, assigned)
        return assigned

    def stmt(self, node, function, conditions, assigned):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            self.walk(node.body, node.name, [], assigned)
            return
        if isinstance(node, ast.If):
            test = ast.unparse(node.test)
            yes = self.walk(node.body, function, [*conditions, test], assigned)
            no = self.walk(node.orelse, function, [*conditions, f'not ({test})'], assigned)
            for name in yes.keys() | no.keys():
                left, right = yes.get(name, ast.Constant(None)), no.get(name, ast.Constant(None))
                assigned[name] = left if ast.dump(left) == ast.dump(right) else ast.IfExp(node.test, left, right)
            return
        if isinstance(node, (ast.For, ast.While, ast.With, ast.Try)):
            for field in ('body', 'orelse', 'finalbody'):
                self.walk(getattr(node, field, []) or [], function, conditions, assigned)
            for handler in getattr(node, 'handlers', []) or []:
                self.walk(handler.body, function, conditions, assigned)
            # No loop/exception data-flow proof: never retain a stale unconditional value.
            for child in ast.walk(node):
                if isinstance(child, ast.Name) and isinstance(child.ctx, ast.Store):
                    assigned[child.id] = ast.Constant(None)
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name, value = node.targets[0].id, node.value
            if isinstance(value, ast.Lambda):
                self.expr(value.body, f'{function}.{name}<lambda>', conditions, assigned)
                return
            assigned[name] = _snapshot(value, assigned)
        if not isinstance(node, (ast.For, ast.While, ast.With, ast.Try)):
            self.expr(node, function, conditions, assigned)

    def expr(self, node, function, conditions, assigned):
        for sub in ast.walk(node):
            if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name) and sub.func.id == 'step' and len(sub.args) >= 4:
                selection = _selection(_first_element(sub.args[3]) or ast.Constant(None), assigned)
                label = sub.args[0]
                stage = label.value if isinstance(label, ast.Constant) else 'dynamic:' + ast.unparse(label)
                why = sub.args[2].value if isinstance(sub.args[2], ast.Constant) else ast.unparse(sub.args[2])
                self.stages.append(dict(stage=stage, line=sub.lineno, function=function, conditions=list(conditions),
                                        **selection, why=why))
                self._in_step.add(id(sub.args[3]))
                for inner in ast.walk(sub.args[3]):
                    self._in_step.add(id(inner))
        for sub in ast.walk(node):
            if isinstance(sub, ast.List) and id(sub) not in self._in_step:
                first = _first_element(sub)
                if first is None:
                    continue
                selection = _selection(first, assigned)
                if selection['options']:
                    self.commands.append(dict(line=sub.lineno, function=function, conditions=list(conditions),
                                              kind='list_observation_not_proven_launch', **selection))
                    self._in_step.add(id(sub))
            if isinstance(sub, ast.Call) and ast.unparse(sub.func) in ('subprocess.run', 'subprocess.Popen',
                                                                      'subprocess.call', 'subprocess.check_call'):
                self.launch_sites.append(dict(line=sub.lineno, function=function, conditions=list(conditions),
                    expression=ast.unparse(sub.args[0]) if sub.args else '<keyword/unknown command>',
                    status='unresolved_wrapper_and_reachability'))


def _holds(tree):
    raisers = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            body = [s for s in node.body if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant))]
            if len(body) == 1 and isinstance(body[0], ast.Raise) and isinstance(body[0].exc, ast.Call) \
                    and getattr(body[0].exc.func, 'id', None) == 'SystemExit':
                args = body[0].exc.args
                message = ''.join(a.value for a in ast.walk(args[0]) if isinstance(a, ast.Constant) and isinstance(a.value, str)) if args else ''
                raisers[node.name] = message
    holds = []
    for node in tree.body:
        if isinstance(node, ast.If) and '__name__' in ast.unparse(node.test):
            for stmt in node.body:
                if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call) and getattr(stmt.value.func, 'id', None) in raisers:
                    holds.append(dict(function=stmt.value.func.id, line=node.lineno, condition=ast.unparse(node.test),
                                      message=raisers[stmt.value.func.id]))
    return holds


def _declarations(tree):
    """Module-level PRODUCTION_STAGE_DECLARATIONS = {'stage': 'producer.py', ...} literals only."""
    found = {}
    for node in tree.body:
        if (isinstance(node, ast.Assign) and len(node.targets) == 1
                and isinstance(node.targets[0], ast.Name) and node.targets[0].id == DECLARATIONS_NAME
                and isinstance(node.value, ast.Dict)):
            for key, value in zip(node.value.keys, node.value.values):
                if (isinstance(key, ast.Constant) and isinstance(key.value, str)
                        and isinstance(value, ast.Constant) and _is_py(value.value)):
                    found[key.value] = dict(producer=value.value, line=node.lineno)
    return found


def extract_bindings(source, name='runner.py'):
    """Return the static binding record for runner source text (str or bytes)."""
    raw = source.encode('utf-8') if isinstance(source, str) else source
    tree = ast.parse(raw, filename=name)
    walker = _Walker()
    walker.walk(tree.body, '<module>', [], {})
    producers = sorted({o['producer'] for s in walker.stages for o in s['options']} |
                       {o['producer'] for c in walker.commands for o in c['options']})
    return dict(schema=SCHEMA, runner=name, sha256=hashlib.sha256(raw).hexdigest(), holds=_holds(tree),
                stages=walker.stages, other_commands=walker.commands, producers=producers,
                launch_sites=walker.launch_sites, declarations=_declarations(tree),
                unresolved_metadata=['tracked_run_version', 'contract_file', 'reachability', 'import_safety'],
                meaning='Static selection evidence only; not integration, validation or acceptance.')


def extract_file(path):
    path = Path(path)
    return extract_bindings(path.read_bytes(), path.name)


def compare_manifest(bindings, manifest, *, producer_root=None, stage_map=None, stage_roots=None):
    """Compare exact stage/path observations, with explicit aliases and command-directory binding.

    None means unresolved; False means no match in the resolved observations, never non-executability.
    ``stage_roots`` overrides the command directory per manifest stage id; the empty string means the
    runner states the producer path repository-relative. A stage with no step observation may resolve
    through a module-level declaration; a declared match is a recorded statement, weaker than a step
    observation and never a launch proof. These records cannot establish integration, even with a
    match and no detected hold.
    """
    def identity(path):
        path = PurePosixPath(path.replace('\\', '/'))
        if path.is_absolute() or '..' in path.parts or ':' in str(path) or str(path) == '.':
            raise ValueError('Producer identities must be nonempty repository-relative paths')
        return path.as_posix()

    def resolved(stage_id, producer):
        root = roots.get(stage_id, default_root)
        if root is None:
            return None
        producer = identity(producer)
        return producer if root == '' else identity(f'{root}/{producer}')

    stage_map = stage_map or {}
    default_root = identity(producer_root) if producer_root is not None else None
    roots = {}
    for stage_id, raw in (stage_roots or {}).items():
        roots[stage_id] = '' if raw == '' else identity(raw)
    declarations = bindings.get('declarations') or {}
    rows = []
    for stage in manifest.get('stages', []):
        candidate = identity(stage['candidate_path'])
        aliases = stage_map.get(stage['id'], [stage['id']])
        if isinstance(aliases, str):
            raise ValueError('Stage aliases must be a list, not a string')
        selections = [s for s in bindings['stages'] if s['stage'] in aliases]
        observations = []
        for selection in selections:
            for option in selection['options']:
                observations.append(dict(path=resolved(stage['id'], option['producer']),
                    producer=identity(option['producer']), stage=selection['stage'], function=selection['function'],
                    conditions=selection['conditions'] + option['when']))
        declared = declarations.get(stage['id']) if not selections else None
        if declared is not None:
            observations.append(dict(path=resolved(stage['id'], declared['producer']),
                producer=identity(declared['producer']), stage=stage['id'], function='<declaration>',
                conditions=['declared_not_launched']))
        matches = [o for o in observations if o['path'] == candidate]
        root_unresolved = roots.get(stage['id'], default_root) is None
        unresolved = root_unresolved or (not selections and declared is None) \
            or any(s['unresolved'] for s in selections)
        observed = True if matches and not root_unresolved else None if unresolved else False
        if matches and not root_unresolved:
            status = 'observed_static_match' if selections else 'declared_static_match'
        elif unresolved:
            status = 'unresolved'
        else:
            status = 'no_static_match'
        rows.append(dict(stage=stage['id'], candidate=candidate, state=stage.get('state'),
                         candidate_observed=observed,
                         status=status,
                         observations=observations, unresolved=unresolved, holds=bindings['holds'],
                         integration_proven=False))
    return rows
