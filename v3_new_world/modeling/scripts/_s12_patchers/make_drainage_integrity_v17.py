"""Detect adaptive repairs that would disappear at retained float32 precision.
REUSE CHECK: existing hybrid flood, endpoint grade and declared grade floor.
The default strict-pit trigger remains unchanged; no raising is introduced.
"""
from pathlib import Path
import ast
def main():
    root=Path(__file__).resolve().parents[1]
    old=(root/'l3_drainage_integrity_v16.py').read_text(encoding='utf-8')
    before='''            if (repair_trigger is None or repair_trigger[nb]) and locked[nb] == 0 and z[nb] < z[c]:'''
    after='''            needs_repair = z[nb] < z[c]
            if adapt_grade:
                # Equal or sub-resolution positive drops can be raw pits after
                # retention. The existing grade floor already reserves four
                # ULPs; enforce it at entry as well as along a repaired trace.
                step = _step_m(yn, xn, yc-yn, xc-xn, geo)
                needs_repair = z[nb] <= z[c] + grade_floor * step
            if (repair_trigger is None or repair_trigger[nb]) and locked[nb] == 0 and needs_repair:'''
    assert old.count(before)==1;new=old.replace(before,after)
    a={n.name:ast.dump(n) for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)}
    b={n.name:ast.dump(n) for n in ast.parse(new).body if isinstance(n,ast.FunctionDef)}
    assert all(b[k]==v for k,v in a.items() if k!='hybrid_flood')
    target=root/'l3_drainage_integrity_v17.py';assert not target.exists();target.write_bytes(new.encode('utf-8'))
if __name__=='__main__':main()
