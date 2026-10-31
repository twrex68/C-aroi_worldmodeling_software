"""REUSE CHECK: tracker v3 owns code/inputs/output provenance but discovers only
top-level generations. Owner v3 needs one bounded output tree. Add an explicit
fresh nested --out admission, leaving discovery/default execution unchanged.
The failed v13 stage and its ledger are retained; no provenance is fabricated.
"""
import ast,hashlib,os
from pathlib import Path

def main():
    here=Path(__file__).resolve().parents[1];p=here/'c1_tracked_run_v3.py'
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='3352d3d3785dddefb321f04e80b2eabfdeafbea45671c4c5a806e3c2bb858f81'
    parent=p.read_text(encoding='utf8');body=parent;edits=[]
    def change(old,new):
        nonlocal body
        assert body.count(old)==1,old
        body=body.replace(old,new,1);edits.append((old,new))
    change('    ap.add_argument("cmd", nargs=argparse.REMAINDER)', '''    ap.add_argument("--declared-output", help="Exact fresh producer --out inside a bounded generation tree")
    ap.add_argument("cmd", nargs=argparse.REMAINDER)''')
    change('    pargs = cmd[1:]\n    retained_scratch = None', '''    pargs = cmd[1:]
    declared = None
    if a.declared_output is not None:
        outs=[pargs[i+1] for i,t in enumerate(pargs[:-1]) if t=="--out"]
        if len(outs)!=1:raise SystemExit("REFUSED: declared output needs exactly one --out")
        declared=(PV.SCRIPTS/Path(a.declared_output)).resolve()
        selected=(PV.SCRIPTS/Path(outs[0])).resolve()
        if declared!=selected or declared.exists() or not declared.is_relative_to(MOD/"intermediates/rf1"):
            raise SystemExit("REFUSED: declared output must match a fresh rf1 generation")
        if any(p.is_symlink() for p in [declared,*declared.parents]):
            raise SystemExit("REFUSED: symlink in declared output ancestry")
    retained_scratch = None''')
    change('        new = [Path(k) for k in after if k not in before]', '''        new = [Path(k) for k in after if k not in before]
        if declared is not None:
            if declared.is_dir():
                # Prevent a newly discovered ancestor from claiming this stage.
                new=[p for p in new if not declared.is_relative_to(p)]
                new.append(declared)
            elif rc==0:raise SystemExit("REFUSED: successful producer omitted declared output")''')
    ast.parse(body);restored=body
    for old,new in reversed(edits):restored=restored.replace(new,old,1)
    assert restored==parent
    out=here/'c1_tracked_run_v4.py'
    with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
