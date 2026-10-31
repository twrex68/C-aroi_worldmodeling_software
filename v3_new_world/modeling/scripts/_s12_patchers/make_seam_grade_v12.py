"""Restore the complete input drainage support in the existing seam fallback.
REUSE CHECK: v11's eight circular restoration passes still truncate the exit
support. Extend the existing restoration seed to its input receiver paths;
reuse the same distance, round blend, frozen mask and input heights. No new
terrain formula or radius. Filled receivers here only select rollback support;
they cannot certify drainage. Actual saved-output closure remains the gate.
"""
import ast,hashlib,os
from pathlib import Path
def main():
    here=Path(__file__).resolve().parents[1];p=here/'l3_seam_grade_v11.py'
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='7f3a0a5ef0d23bfae01993f85cba627e299e9f27d7d77fa0444958df05895be3'
    parent=p.read_text(encoding='utf8')
    old='                d3 = ndimage.distance_transform_edt(~np.isin(lab3, new3), sampling=(dy, dx))'
    new='''                restore_seed = np.isin(lab3, new3)
                if input_descent:
                    # A bounded round ring can omit the very exit it must retain.
                    # Follow the input's existing receiver graph to the established
                    # seed boundary, then apply the SAME restoration/blend around
                    # that connected support. Only changed unheld cells are touched.
                    support = restore_seed.ravel().copy()
                    frontier = np.flatnonzero(support)
                    support_rec = d8_receivers(zfi, dy, dx).ravel()
                    for _ in range(20000):
                        frontier = frontier[~seeds.ravel()[frontier]]
                        nxt = support_rec[frontier]
                        nxt = np.unique(nxt[nxt >= 0])
                        frontier = nxt[~support[nxt]]
                        if not frontier.size: break
                        support[frontier] = True
                    else: raise ValueError("Input restoration support did not terminate")
                    restore_seed = support.reshape(zo.shape)
                    row["input_support_cells"] = int(support.sum())
                d3 = ndimage.distance_transform_edt(~restore_seed, sampling=(dy, dx))'''
    assert parent.count(old)==1;body=parent.replace(old,new,1);assert body.replace(new,old)==parent;ast.parse(body)
    body='# REUSE CHECK: complete input support for existing fallback; see make_seam_grade_v12.py.\n'+body
    out=here/'l3_seam_grade_v12.py'
    if out.exists():assert out.read_text(encoding='utf8')==body
    else:
        with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
