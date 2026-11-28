"""Recognize the auditable callback pattern used by retained geographic workers."""
import ast
import hashlib
from pathlib import Path


def entry_helper(source, declaration, directory, sibling_jobs):
    """Return the checked guard source, or None if any link cannot be established."""
    module = ast.parse(source)
    imports = [n for n in module.body if isinstance(n, ast.ImportFrom) and any(a.name == '*' for a in n.names)]
    if len(imports) != 1 or imports[0].level:
        return None
    name = imports[0].module
    if not name or not name.isidentifier():
        return None
    script = directory / (name + '.py')
    # Refuse a mutable or unrecorded helper, even if its current text looks adequate.
    witnesses = [j for j in sibling_jobs if Path(j['worker']).name == script.name
                 and Path(j['worker']).parent.name == directory.name]
    if not witnesses or not script.is_file():
        return None
    raw = script.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if not any(j['sha256'] == digest and (directory / (j['id']+'_source.py')).is_file()
               and (directory / (j['id']+'_source.py')).read_bytes() == raw for j in witnesses):
        return None
    main = module.body[-1]
    if not isinstance(main, ast.If) or ast.unparse(main.test) != "__name__ == '__main__'" or len(main.body) != 1:
        return None
    call = getattr(main.body[0], 'value', None)
    if not isinstance(call, ast.Call) or ast.unparse(call.func) != 'dispatch' or len(call.args) != 1:
        return None
    target = [n for n in module.body if isinstance(n, ast.FunctionDef) and n.name == ast.unparse(call.args[0])]
    if len(target) != 1 or ast.unparse(getattr(target[0].body[0], 'value', ast.Pass())) != 'gate()':
        return None
    # The fixed dispatcher and guard names must resolve to the witnessed import.
    for n in ast.walk(module):
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in ('gate','dispatch'):
            return None
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and n.id in ('gate','dispatch'):
            return None
        if isinstance(n, ast.alias) and (n.asname or n.name) in ('gate','dispatch'):
            return None
    helper = ast.parse(raw.decode('utf-8-sig'))
    defs = {n.name:n for n in helper.body if isinstance(n,ast.FunctionDef)}
    guard, dispatcher = defs.get('gate'), defs.get('dispatch')
    if not guard or not dispatcher or len(guard.body) != 3 or not dispatcher.args.args:
        return None
    # A conditional, unreachable or post-read assertion cannot certify the entry.
    if ast.unparse(guard.body[0]) != "root = Path(os.environ['CEAROI_ROOT'])" or ast.unparse(guard.body[-1]) != 'return root':
        return None
    named = any(isinstance(n,ast.ImportFrom) and n.module=='world_model.obligations' and
                any(a.name=='declared' and a.asname is None for a in n.names) for n in helper.body)
    check = getattr(guard.body[1],'value',None)
    if not named or not isinstance(check,ast.Call) or ast.unparse(check.func)!='declared.require_inside' or len(check.args)!=2:
        return None
    if len(check.keywords)!=1 or check.keywords[0].arg!='root' or ast.unparse(check.keywords[0].value)!='root':
        return None
    try:
        region = dict(sheet=ast.literal_eval(check.args[0]),bbox=ast.literal_eval(check.args[1]))
    except (ValueError,TypeError):
        return None
    if region not in declaration.get('regions',[]):
        return None
    handler=dispatcher.body[-1]
    if not isinstance(handler,ast.Try) or not handler.body:
        return None
    invoke=getattr(handler.body[0],'value',None)
    if not isinstance(invoke,ast.Call) or ast.unparse(invoke.func)!=dispatcher.args.args[0].arg:
        return None
    if any(isinstance(n,(ast.Return,ast.Raise)) for statement in dispatcher.body[:-1] for n in ast.walk(statement)):
        return None
    return ast.unparse(guard)
