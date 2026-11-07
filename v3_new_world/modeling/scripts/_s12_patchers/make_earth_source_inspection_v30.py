"""Accept S23's explicit support hash key in the existing comparison reader.
REUSE CHECK: inspector29, exact same arrays/renderer/plots; only metadata-key
compatibility extends. Legacy payload_sha256 read behavior is unchanged.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'_scratch';s=(p/'earth_source_inspection_20261031_v29.py').read_text(encoding='utf-8')
a="assert sha(sp)==tr['payload_sha256']==r['support_sha256']";b="assert sha(sp)==tr.get('payload_sha256',tr.get('support_sha256'))==r['support_sha256']"
assert s.count(a)==1;t=s.replace(a,b)
funcs=lambda x:{n.name:ast.dump(n) for n in ast.parse(x).body if isinstance(n,ast.FunctionDef)}
before,after=funcs(s),funcs(t);assert all(after[k]==v for k,v in before.items() if k!='inspect_distinct_context')
assert t.replace(b,a)==s
(p/'earth_source_inspection_20261031_v30.py').write_text(t,encoding='utf-8',newline='\n')
