"""Continue endpoint search past editable, unrepresentably shallow endpoints.
REUSE CHECK: v15's existing flood-tree trace and grade bound. No new route,
raised entry, relaxed floor, or changed default behavior.
"""
from pathlib import Path
import ast

def main():
    root=Path(__file__).resolve().parents[1]
    old=(root/'l3_drainage_integrity_v15.py').read_text(encoding='utf-8')
    before='''                            grade = min(grade, 0.5 * (z[nb] - z[probe]) / length)
                            found = True
                            break'''
    after='''                            candidate_grade = min(eps_per_m, 0.5 * (z[nb] - z[probe]) / length)
                            if candidate_grade >= grade_floor:
                                grade = candidate_grade
                                found = True
                                break
                            # A shallow editable endpoint need not terminate
                            # the trace. Seek representable descent farther
                            # along this same route; fixed endpoints still stop.
'''.rstrip()
    assert old.count(before)==1;new=old.replace(before,after)
    a={n.name:ast.dump(n) for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)}
    b={n.name:ast.dump(n) for n in ast.parse(new).body if isinstance(n,ast.FunctionDef)}
    assert all(b[k]==v for k,v in a.items() if k!='hybrid_flood')
    target=root/'l3_drainage_integrity_v16.py';assert not target.exists();target.write_bytes(new.encode('utf-8'))
if __name__=='__main__':main()
