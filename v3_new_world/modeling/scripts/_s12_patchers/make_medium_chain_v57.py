"""Existing tracked fine-review chain: opt-in first physical step, no auto-resume.
Reuses all pre-comparison gates; independent saved-field review is a later owned
phase, so a zero producer exit never becomes COMPLETE or terrain acceptance.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'c1_s12_medium_chain_v56.py').read_text(encoding='utf-8')
s=old.index('def _fine_plains_review(');e=old.index('\nif __name__',s);f=old[s:e]
f=f.replace("    transition=cfg.get('scope')", "    physical=cfg.get('scope')=='approved-25m-holistic-physical-first-step'\n    transition=cfg.get('scope')",1)
f=f.replace("'approved-25m-rolling-plains-transition')", "'approved-25m-rolling-plains-transition','approved-25m-holistic-physical-first-step')",1)
f=f.replace("command=['l3_plains_stage_v78.py'", "command=['l3_plains_stage_v93.py' if physical else 'l3_plains_stage_v78.py'",1)
f=f.replace('fine25=transition or','fine25=physical or transition or',1)
needle='    # Comparison output is prepared'
f=f.replace(needle,"    if physical:\n        print('Retained first physical step; independent readback and six-source visual review required. No continuation or COMPLETE.',flush=True)\n        return\n"+needle,1)
new=old[:s]+f+old[e:];target=p/'c1_s12_medium_chain_v57.py';assert not target.exists();target.write_text(new,encoding='utf-8')
a={n.name:ast.dump(n) for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)};b={n.name:ast.dump(n) for n in ast.parse(new).body if isinstance(n,ast.FunctionDef)}
assert all(b[k]==v for k,v in a.items() if k!='_fine_plains_review');print(target)
