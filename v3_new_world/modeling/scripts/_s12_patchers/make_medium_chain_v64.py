"""Add one opt-in component dispatch; all v63 functions and defaults retained.
REUSE CHECK: existing refinement-feedback dispatcher and component checkpoint
adapter. No second runner or default terrain-stage substitution.
"""
from pathlib import Path
import ast

EXTRA='''\n\ndef _district_carver():
    from world_model.district_carver import execute
    ap=argparse.ArgumentParser()
    ap.add_argument('--district-carver',required=True)
    ap.add_argument('--out',required=True)
    ap.add_argument('--resume',action='store_true')
    a=ap.parse_args()
    result=execute(Path(a.district_carver).resolve(),PV.PROJECT,Path(a.out).resolve(),resume=a.resume)
    print(json.dumps(dict(status=result['status'],real_unit_generated=False,scientific_acceptance=False)))
'''

def main():
    root=Path(__file__).resolve().parents[1]
    old=(root/'c1_s12_medium_chain_v63.py').read_text(encoding='utf-8')
    needle='if __name__ == "__main__":'
    assert old.count(needle)==1
    new=old.replace(needle,EXTRA+'\n\n'+needle)
    before='    elif "--refinement-feedback" in sys.argv: _refinement_feedback()'
    assert new.count(before)==1
    new=new.replace(before,before+'\n    elif "--district-carver" in sys.argv: _district_carver()')
    guard='and "--refinement-feedback" not in sys.argv:'
    assert new.count(guard)==1
    new=new.replace(guard,'and "--refinement-feedback" not in sys.argv and "--district-carver" not in sys.argv:')
    a={n.name:ast.dump(n) for n in ast.parse(old).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    b={n.name:ast.dump(n) for n in ast.parse(new).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    assert all(b[k]==v for k,v in a.items())
    dest=root/'c1_s12_medium_chain_v64.py';assert not dest.exists()
    dest.write_bytes(new.encode('utf-8'))

if __name__=='__main__':main()
