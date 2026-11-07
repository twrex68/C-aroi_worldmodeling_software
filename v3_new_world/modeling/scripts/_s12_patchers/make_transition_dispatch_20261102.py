"""Repair inherited inspector standalone dispatch ordering; functions unchanged.
REUSE CHECK: inspector24 moved the context function after its standalone call
while fine-pilot dispatch worked. Inspector26 restores definition-before-use.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'_scratch';s=(p/'earth_source_inspection_20261031_v25.py').read_text(encoding='utf-8')
n=next(n for n in ast.parse(s).body if isinstance(n,ast.FunctionDef) and n.name=='inspect_distinct_context')
lines=s.splitlines(keepends=True);function=''.join(lines[n.lineno-1:n.end_lineno])
t=s.replace(function,'',1);at=t.index("if '--distinct-context-review' in sys.argv:");t=t[:at]+function+'\n\n'+t[at:]
funcs=lambda x:{n.name:ast.dump(n) for n in ast.parse(x).body if isinstance(n,ast.FunctionDef)}
assert funcs(s)==funcs(t)
(p/'earth_source_inspection_20261031_v26.py').write_text(t,encoding='utf-8',newline='\n')
print('Inspector26: all functions AST-identical, standalone dispatch repaired')
