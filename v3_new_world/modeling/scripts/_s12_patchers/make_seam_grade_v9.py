"""Carry the existing native dry-shore floor through seam grading and repair.
REUSE CHECK: v8 binds source masks but inherited grading bounds omit the source
minimum. Extend the same ramp/erosion lower-bound and drainage write path;
no new erosion equation, parameter, final-only restoration, or new solver.
The failed v8 owner/log/source remain immutable. Scope: approved downstream
preflight native floor binding; all attempts retain the same aggregate budget.
"""
import ast,hashlib,os
from pathlib import Path
HERE=Path(__file__).resolve().parents[1]
EXPECTED='d6541aadca48de5e6abf53270e928ff74f5f05c26cf0b73c5875baa7abaa1314'
def main():
    p=HERE/'l3_seam_grade_v8.py';assert hashlib.sha256(p.read_bytes()).hexdigest()==EXPECTED
    parent=p.read_text(encoding='utf8');body=parent;edits=[]
    def change(old,new):
        nonlocal body
        assert body.count(old)==1,old
        body=body.replace(old,new,1);edits.append((old,new))
    change('def repair_drainage(z, z_in, changed, water, frozen, ceil, dy, dx, pass_no=1, fill_first=False, fill_lift=False):',
           'def repair_drainage(z, z_in, changed, water, frozen, ceil, dy, dx, pass_no=1, fill_first=False, fill_lift=False, minimum=None):')
    change('            z[ya:yb, xa:xb] = zo\n        rows.append(row)',
           '            if minimum is not None: zo = np.maximum(zo, minimum[ya:yb, xa:xb]).astype(zo.dtype)\n            z[ya:yb, xa:xb] = zo\n        rows.append(row)')
    change('    changed0 = z != z_in\n    z_ramp = z.copy() if changed0.any() else None',
           '''    native_floor_summary = None
    if native is not None:
        minimum = native["minimum"]
        low = z < minimum
        yy, xx = np.where(low)
        native_floor_summary = dict(ramp_below_source_minimum_cells=int(low.sum()),
            worst_prebound_shortfall_m=float(np.max(minimum[low]-z[low])) if low.any() else 0.0,
            bbox=[int(yy.min()),int(xx.min()),int(yy.max()+1),int(xx.max()+1)] if low.any() else None)
        # Apply the prescribed bound before erosion and drainage analysis, so
        # their connected landscape is the actual constrained ramp surface.
        z = np.maximum(z, minimum).astype(z.dtype)
        del low, yy, xx
    changed0 = z != z_in
    z_ramp = z.copy() if changed0.any() else None''')
    change('            hi_ = zr_c\n            ze = np.where(own, np.clip(ze, lo_, hi_), zc)',
           '            if native is not None: lo_ = np.maximum(lo_, native["minimum"][ya:yb, xa:xb])\n            hi_ = zr_c\n            ze = np.where(own, np.clip(ze, lo_, hi_), zc)')
    old='fill_first=(a.repair == "fill"), fill_lift=a.fill_lift)'
    change(old,'fill_first=(a.repair == "fill"), fill_lift=a.fill_lift, minimum=native["minimum"] if native is not None else None)')
    change('        rep["native_source"] = native["summary"]',
           '        rep["native_floor_constraints"] = native_floor_summary\n        rep["native_source"] = native["summary"]')
    ast.parse(body);restored=body
    for old,new in reversed(edits):assert restored.count(new)==1;restored=restored.replace(new,old,1)
    assert restored==parent
    body='# REUSE CHECK: v9 carries native source minima into existing v8 bounds before drainage; see make_seam_grade_v9.py.\n'+body
    out=HERE/'l3_seam_grade_v9.py'
    if out.exists():assert out.read_text(encoding='utf8')==body
    else:
        with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
