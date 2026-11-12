"""Allow unavailable cells in observed context, never in sampled support.

REUSE CHECK: v128 already integrates masked observations and refuses any
incomplete sampling stencil. Its earlier full-rectangle eligibility check
unnecessarily rejects complete cores with excluded surrounding cells.
Historical producers and the pinned v127 chain remain unchanged.
"""
from pathlib import Path
import ast
root=Path(__file__).resolve().parents[1]
old=(root/'l3_plains_stage_v128.py').read_text(encoding='utf-8')
needle="if min(a,c)<0 or b>z.shape[0] or d>z.shape[1] or not e[a:b,c:d].all():raise ValueError('Context outside author footprint')"
replacement="if min(a,c)<0 or b>z.shape[0] or d>z.shape[1]:raise ValueError('Context outside registered source frame')"
assert old.count(needle)==1
new=old.replace(needle,replacement).replace('l3_plains_stage_v128.py','l3_plains_stage_v129.py')
new=new.replace('    Unknown context is supplied by other observed landform placements. Actual',
    '    Excluded context stays unavailable: observed must be a subset of eligible.\n'
    '    Core support and exact sampled stencils still have to be observed.\n'
    '    Unknown context is supplied by other observed landform placements. Actual')
expected=old.replace(needle,replacement).replace('l3_plains_stage_v128.py','l3_plains_stage_v129.py')
def without_docstrings(text):
    tree=ast.parse(text)
    for node in ast.walk(tree):
        if isinstance(node,(ast.Module,ast.FunctionDef,ast.ClassDef)) and node.body and isinstance(node.body[0],ast.Expr) and isinstance(node.body[0].value,ast.Constant) and isinstance(node.body[0].value.value,str):node.body.pop(0)
    return ast.dump(tree)
assert without_docstrings(new)==without_docstrings(expected)
destination=root/'l3_plains_stage_v129.py';assert not destination.exists()
destination.write_bytes(new.encode('utf-8'))
