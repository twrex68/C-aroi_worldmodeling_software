"""Static runner-binding extraction: which producer file each runner stage executes, and under which flags.

The runner is parsed with ``ast`` only. It is never imported or executed, so the extraction cannot launch
model work or trip a runner's production hold. The result records executable selection evidence; it is not
integration, scientific validation or acceptance.

Recognised forms (the medium-chain runner family):
- ``step(<stage>, <out>, <why>, <cmd>, ...)`` calls, where ``cmd`` is a list (or list concatenation) whose first
  element is a ``*.py`` literal, a name bound to a conditional chain of literals, or a conditional chain itself;
- other command lists whose first element resolves to ``*.py`` literals (for example a fine-review branch);
- module-level ``if __name__ == "__main__" ...: hold()`` guards whose function only raises ``SystemExit``.
Enclosing ``if``/``else`` tests are recorded as the conditions under which each option is selected.

REUSE CHECK: the manifest compiler (tools/build_production_manifest_v1.py) records candidate paths but not
runner bindings; the 9 Oct inventory records argparse flags only. No existing tool extracts stage bindings.
"""
from __future__ import annotations

import ast
import hashlib
from pathlib import Path, PurePosixPath

SCHEMA = 'runner-bindings-v1'


def _is_py(value):
    return isinstance(value, str) and value.endswith('.py')


def _alternatives(node, assigned, conditions=()):
    """Yield (producer, conditions) for a literal, a conditional chain, or a name bound to either."""
    if isinstance(node, ast.Constant) and _is_py(node.value):
        yield node.value, list(conditions)
    elif isinstance(node, ast.IfExp):
        test = ast.unparse(node.test)
        yield from _alternatives(node.body, assigned, (*conditions, test))
        yield from _alternatives(node.orelse, assigned, (*conditions, f'not ({test})'))
    elif isinstance(node, ast.Name) and node.id in assigned:
        yield from _alternatives(assigned[node.id], assigned, conditions)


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
        self._in_step = set()

    def walk(self, body, function, conditions, assigned):
        assigned = dict(assigned)
        for stmt in body:
            self.stmt(stmt, function, conditions, assigned)

    def stmt(self, node, function, conditions, assigned):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            self.walk(node.body, node.name, [], assigned)
            return
        if isinstance(node, ast.If):
            test = ast.unparse(node.test)
            self.walk(node.body, function, [*conditions, test], assigned)
            self.walk(node.orelse, function, [*conditions, f'not ({test})'], assigned)
            return
        if isinstance(node, (ast.For, ast.While, ast.With, ast.Try)):
            for field in ('body', 'orelse', 'finalbody'):
                self.walk(getattr(node, field, []) or [], function, conditions, assigned)
            for handler in getattr(node, 'handlers', []) or []:
                self.walk(handler.body, function, conditions, assigned)
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name, value = node.targets[0].id, node.value
            if isinstance(value, ast.Lambda):
                self.expr(value.body, f'{function}.{name}<lambda>', conditions, assigned)
                return
            assigned[name] = value
        if not isinstance(node, (ast.For, ast.While, ast.With, ast.Try)):
            self.expr(node, function, conditions, assigned)

    def expr(self, node, function, conditions, assigned):
        for sub in ast.walk(node):
            if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name) and sub.func.id == 'step' and len(sub.args) >= 4:
                options = [dict(producer=p, when=c) for p, c in _alternatives(_first_element(sub.args[3]) or ast.Constant(None), assigned)]
                label = sub.args[0]
                stage = label.value if isinstance(label, ast.Constant) else 'dynamic:' + ast.unparse(label)
                why = sub.args[2].value if isinstance(sub.args[2], ast.Constant) else ast.unparse(sub.args[2])
                self.stages.append(dict(stage=stage, line=sub.lineno, function=function, conditions=list(conditions),
                                        options=options, why=why))
                self._in_step.add(id(sub.args[3]))
                for inner in ast.walk(sub.args[3]):
                    self._in_step.add(id(inner))
        for sub in ast.walk(node):
            if isinstance(sub, ast.List) and id(sub) not in self._in_step:
                first = _first_element(sub)
                if first is None:
                    continue
                options = [dict(producer=p, when=c) for p, c in _alternatives(first, assigned)]
                if options and (len(options) > 1 or isinstance(first, ast.IfExp)):
                    self.commands.append(dict(line=sub.lineno, function=function, conditions=list(conditions), options=options))
                    self._in_step.add(id(sub))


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
                meaning='Static selection evidence only; not integration, validation or acceptance.')


def extract_file(path):
    path = Path(path)
    return extract_bindings(path.read_bytes(), path.name)


def compare_manifest(bindings, manifest):
    """Compare each manifest stage's candidate producer with the producers the runner can actually execute."""
    executable = set(bindings['producers'])
    rows = []
    for stage in manifest.get('stages', []):
        candidate = PurePosixPath(stage.get('candidate_path', '')).name
        rows.append(dict(stage=stage.get('id'), candidate=candidate, state=stage.get('state'),
                         runner_can_execute_candidate=candidate in executable))
    return rows
