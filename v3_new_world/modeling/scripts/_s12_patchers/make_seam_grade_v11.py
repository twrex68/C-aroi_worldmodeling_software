"""Use actual accepted descent for the opt-in seam breach.
REUSE CHECK: v10 repairs the decrement but its inherited epsilon-filled
receivers can climb the unfilled source. Reuse d8_receivers on the actual
input for this branch. A dead-end is success only at an existing seed;
flat/uphill blockers are never lowered or certified as outlets.
"""
import ast,hashlib,os
from pathlib import Path
def main():
    here=Path(__file__).resolve().parents[1];p=here/'l3_seam_grade_v10.py'
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='3ddadba86f1a181d4f17c6d023a4bc53e627250b0a0f8a5f0e8cb47c007b5ed2'
    parent=p.read_text(encoding='utf8');body=parent;edits=[]
    for old,new in [('rec = d8_receivers(zfi, dy, dx).ravel()','rec = d8_receivers(zi if input_descent else zfi, dy, dx).ravel()'),
        ('                    if nxt < 0:\n                        ok = True; break','                    if nxt < 0:\n                        ok = bool(seeds.ravel()[cur]) if input_descent else True\n                        break')]:
        assert body.count(old)==1;body=body.replace(old,new,1);edits.append((old,new))
    ast.parse(body);restored=body
    for old,new in reversed(edits):restored=restored.replace(new,old,1)
    assert restored==parent
    body='# REUSE CHECK: actual input descent, no false flat-terminal success; see make_seam_grade_v11.py.\n'+body
    out=here/'l3_seam_grade_v11.py'
    if out.exists():assert out.read_text(encoding='utf8')==body
    else:
        with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
