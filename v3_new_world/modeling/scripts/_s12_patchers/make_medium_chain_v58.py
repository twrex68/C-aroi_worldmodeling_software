"""Add the same-line opt-in saved-step integrity review, never auto-erosion.
Reuse chain57/F94/tracker4/completion10; disabled paths remain identical.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'c1_s12_medium_chain_v57.py').read_text(encoding='utf-8')
start=old.index('def _fine_plains_review(');end=old.index('\nif __name__',start);fn=old[start:end]
fn=fn.replace("    physical=cfg.get('scope')", "    repair=cfg.get('scope')=='approved-25m-physical-drainage-repair'\n    physical=cfg.get('scope')",1)
fn=fn.replace('fine25=physical or','fine25=repair or physical or',1)
fn=fn.replace("'approved-25m-holistic-physical-first-step')", "'approved-25m-holistic-physical-first-step','approved-25m-physical-drainage-repair')",1)
fn=fn.replace("command=['l3_plains_stage_v93.py'", "command=['l3_plains_stage_v94.py' if repair else 'l3_plains_stage_v93.py'",1)
fn=fn.replace('    if physical:\n', "    if repair:\n        print('Saved-step connection repair retained; independent drainage, profile and six-source visual review required. No erosion or COMPLETE.',flush=True)\n        return\n    if physical:\n",1)
new=old[:start]+fn+old[end:];target=p/'c1_s12_medium_chain_v58.py';assert not target.exists();target.write_text(new,encoding='utf-8')
functions=lambda s:{n.name:ast.dump(n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
a,b=functions(old),functions(new);assert all(b[k]==v for k,v in a.items() if k!='_fine_plains_review');print(target)
