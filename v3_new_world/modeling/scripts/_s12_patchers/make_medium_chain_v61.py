"""v61: the plains_fit binding adopts l3_plains_stage_v127 (the typed slice).
REUSE CHECK: v60 owns the held chain, opt-in binding verification and every
hold; v127 is v126 plus the supported profile CLI with the kernel unchanged
(make_plains_stage_v127; the unit-1 replay reproduced the accepted attempt-7
payload bit for bit). v61 changes exactly the three v126 literals on the
OPT-IN bound branch (declaration, signature check, bound command selection);
the null path with no --bind flag remains v59's selections, unchanged.
Binding is selection evidence, never qualification, acceptance or launch.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'c1_s12_medium_chain_v60.py').read_text(encoding='utf-8')
def replace(a,b):
 global text
 assert text.count(a)==1,a
 text=text.replace(a,b)
text=old
replace('"""c1_s12_medium_chain_v60.py - manifest-bound production integration candidates.',
 '"""c1_s12_medium_chain_v61.py - the plains_fit binding adopts the typed slice producer.\nREUSE CHECK: v60 unchanged except the three opt-in plains_fit literals, which move\nfrom l3_plains_stage_v126.py to l3_plains_stage_v127.py (v126 plus the supported\n--receiving-join-profile route, kernel byte-identical; unit-1 replay bit-exact to\nthe accepted attempt-7 payload). No --bind flag still presents exactly runner\nv59\'s selections. See _s12_patchers/make_medium_chain_v61.py.\n\nc1_s12_medium_chain_v60.py - manifest-bound production integration candidates.')
replace('    "plains_fit": "l3_plains_stage_v126.py",','    "plains_fit": "l3_plains_stage_v127.py",')
replace('    if cmd[0] != ("l3_plains_stage_v126.py" if "plains_fit" in _BOUND else "l3_plains_stage_v11.py") or os.environ.get("CEAROI_PROJECT"):',
 '    if cmd[0] != ("l3_plains_stage_v127.py" if "plains_fit" in _BOUND else "l3_plains_stage_v11.py") or os.environ.get("CEAROI_PROJECT"):')
replace('    plains_script = "l3_plains_stage_v126.py" if "plains_fit" in bound else "l3_plains_stage_v11.py"',
 '    plains_script = "l3_plains_stage_v127.py" if "plains_fit" in bound else "l3_plains_stage_v11.py"')
ast.parse(text)
fn=lambda t:{n.name:ast.dump(n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
aa,bb=fn(old),fn(text)
changed={k for k,v in aa.items() if bb[k]!=v}
assert changed=={'_plains_signatures','main'},changed
assert set(bb)==set(aa)
dest=p/'c1_s12_medium_chain_v61.py';assert not dest.exists();dest.write_text(text,encoding='utf-8');print(dest)
