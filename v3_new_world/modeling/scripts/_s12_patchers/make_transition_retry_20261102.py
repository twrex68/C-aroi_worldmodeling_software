"""Reuse chain55 unchanged except transition producer78; no solver change."""
import ast,hashlib
from pathlib import Path
p=Path(__file__).resolve().parents[1];s=(p/'c1_s12_medium_chain_v55.py').read_text(encoding='utf-8')
assert s.count("'l3_plains_stage_v77.py' if transition")==1
t=s.replace("'l3_plains_stage_v77.py' if transition","'l3_plains_stage_v78.py' if transition")
f=lambda z:{n.name:ast.dump(n) for n in ast.parse(z).body if isinstance(n,ast.FunctionDef)}
a,b=f(s),f(t);assert {k for k in a if a[k]!=b[k]}=={'_fine_plains_review'}
dest=p/'c1_s12_medium_chain_v56.py';assert not dest.exists();dest.write_text(t,encoding='utf-8',newline='\n')
print('chain56 selects F78 for transition only; lifecycle unchanged')
