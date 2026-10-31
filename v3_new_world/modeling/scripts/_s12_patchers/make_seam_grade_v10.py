"""Preserve a verified input descent in the installed seam breach, opt in.
REUSE CHECK: seam v9 repair_drainage, its saved regression diagnosis and v7
local integrity repair already supply route, bounds and receiver machinery.
Extend that breach, not a second solver. Author approved 30 October 2026.

Derivation: level and input_next are metres. The legacy requested bound is
level - 0.01 m. When input_next < level, max(that bound, input_next) retains
strict descent without cutting below the accepted input. On flat/uphill input
the legacy request remains: an uneditable blocker still rejects the breach.
Only changed, unheld cells may be lowered; widening and fallback stay intact.
No slope target or physical erosion rate is introduced by this numerical fix.
"""
import ast,hashlib,os
from pathlib import Path
HERE=Path(__file__).resolve().parents[1]
EXPECTED='4dd644621aecf850a95549e62c1f99f31bcec7f2ce58fb0159cd63c8b9892da7'
def main():
    p=HERE/'l3_seam_grade_v9.py';assert hashlib.sha256(p.read_bytes()).hexdigest()==EXPECTED
    parent=p.read_text(encoding='utf8');body=parent;edits=[]
    def change(old,new):
        nonlocal body
        assert body.count(old)==1,old
        body=body.replace(old,new,1);edits.append((old,new))
    change('def repair_drainage(z, z_in, changed, water, frozen, ceil, dy, dx, pass_no=1, fill_first=False, fill_lift=False, minimum=None):',
        '''def input_descent_level(level, input_next, preserve=False):
    requested = level - 0.01
    return max(requested, input_next) if preserve and input_next < level else requested


def repair_drainage(z, z_in, changed, water, frozen, ceil, dy, dx, pass_no=1, fill_first=False, fill_lift=False, minimum=None, input_descent=False):''')
    change('                    lev -= 0.01','                    lev = input_descent_level(lev, float(zif[nxt]), input_descent)')
    change('    ap.add_argument("--native-source", action="store_true")','    ap.add_argument("--native-source", action="store_true")\n    ap.add_argument("--input-descent", action="store_true", help="Preserve gentler accepted input descent during seam drainage repair")')
    change('minimum=native["minimum"] if native is not None else None)', 'minimum=native["minimum"] if native is not None else None, input_descent=a.input_descent)')
    change('        rep["native_floor_constraints"] = native_floor_summary','        rep["input_descent_repair"] = bool(a.input_descent)\n        rep["native_floor_constraints"] = native_floor_summary')
    ast.parse(body);restored=body
    for old,new in reversed(edits):restored=restored.replace(new,old,1)
    assert restored==parent
    body='# REUSE CHECK: v10 repairs the existing breach numerical descent; see make_seam_grade_v10.py.\n'+body
    out=HERE/'l3_seam_grade_v10.py'
    if out.exists():assert out.read_text(encoding='utf8')==body
    else:
        with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
