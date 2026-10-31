"""Preserve existing basin exits as well as detecting newly formed basins.
REUSE CHECK: installed v13 repair_drainage already restores input receiver
support with a round taper; reuse that operation for a raised existing spill.
Do not fill the original basin or change the original rim. Default stays v13.
"""
import ast,hashlib,os
from pathlib import Path

HELPER='''
def restore_raised_spills(zi, zo, seeds, frozen, dy, dx, pass_no):
    """Apply the existing input-support restoration to operation-raised spills."""
    filled_in=E5.fill_epsilon(zi.astype(np.float64),seeds,1e-4,np.ones(8),False).reshape(zi.shape)
    filled_out=E5.fill_epsilon(zo.astype(np.float64),seeds,1e-4,np.ones(8),False).reshape(zi.shape)
    old_basin=(filled_in-zi)>FILL_DEPTH
    raised=old_basin & ((filled_out-filled_in)>FILL_DEPTH)
    report=dict(raised_spill_cells=int(raised.sum()),restored_cells=0)
    if not raised.any():return zo,report
    labels,_=ndimage.label((filled_out-zo)>FILL_DEPTH,np.ones((3,3),bool))
    ids=np.unique(labels[raised]);ids=ids[ids>0]
    support=np.isin(labels,ids).ravel()
    receivers=d8_receivers(filled_in,dy,dx).ravel();frontier=np.flatnonzero(support)
    for _ in range(20000):
        frontier=frontier[~seeds.ravel()[frontier]]
        nxt=receivers[frontier];nxt=np.unique(nxt[nxt>=0]);frontier=nxt[~support[nxt]]
        if not frontier.size:break
        support[frontier]=True
    else:raise ValueError('Existing spill support failed to terminate')
    distance=ndimage.distance_transform_edt(~support.reshape(zo.shape),sampling=(dy,dx))
    radius=RESTORE_RING*pass_no*max(dy,dx)
    weight=smoothstep(np.clip((distance-radius)/radius,0.,1.))
    allowed=(distance<2*radius)&(zo!=zi)&~frozen
    result=zo.copy();result[allowed]=(zi+(zo-zi)*weight)[allowed].astype(zo.dtype)
    report.update(restored_cells=int(np.count_nonzero(result!=zo)),support_cells=int(support.sum()))
    return result,report

'''

def main():
    here=Path(__file__).resolve().parents[1];p=here/'l3_seam_grade_v13.py'
    assert hashlib.sha256(p.read_bytes()).hexdigest()=='505ecac2f131fbb40acd2c222c3757a81e2a7137b5c374d042b9d71662ba362c'
    parent=p.read_text(encoding='utf8');body=parent;edits=[]
    def change(old,new):
        nonlocal body
        assert body.count(old)==1,old
        body=body.replace(old,new,1);edits.append((old,new))
    change('def repair_drainage(z,',HELPER+'def repair_drainage(z,')
    change('minimum=None, input_descent=False):','minimum=None, input_descent=False, preserve_spill=False):')
    change('        lab, new, zfo, dep_in = _new_basins(zi, zo, seeds)', '''        spill_report={}
        if preserve_spill:
            zo,spill_report=restore_raised_spills(zi,zo,seeds,fz,dy,dx,pass_no)
            z[ya:yb,xa:xb]=zo
        lab, new, zfo, dep_in = _new_basins(zi, zo, seeds)''')
    change('        if new:\n            zfi =', '        row.update(spill_report)\n        if new:\n            zfi =')
    change('    ap.add_argument("--require-joins",', '    ap.add_argument("--preserve-spill",action="store_true",help="Preserve existing basin spills against seam-created deepening")\n    ap.add_argument("--require-joins",')
    change('minimum=native["minimum"] if native is not None else None, input_descent=a.input_descent)', 'minimum=native["minimum"] if native is not None else None, input_descent=a.input_descent, preserve_spill=a.preserve_spill)')
    change('            if sum(r_["new_basins"] for r_ in rows_) == 0:', '            if sum(r_["new_basins"] for r_ in rows_) == 0 and (not a.preserve_spill or sum(r_.get("raised_spill_cells",0) for r_ in rows_)==0):')
    # The existing final fill-test loop independently recomputes both fills.
    change('    fill_rows = []; new_basins = 0; largest_new = 0', '    fill_rows = []; new_basins = 0; largest_new = 0; raised_spill_cells = 0')
    anchor='    say(f"fill test: {new_basins} new closed basins >= {FILL_MIN_CELLS} cells (largest {largest_new})")'
    change(anchor,'''    if a.preserve_spill:
        for sl in ndimage.find_objects(ndimage.label(ndimage.maximum_filter(changed,size=2*ZONE_MERGE+1),np.ones((3,3),bool))[0]):
            if sl is None:continue
            ya,yb=max(0,sl[0].start-ZONE_MARGIN),min(H,sl[0].stop+ZONE_MARGIN)
            xa,xb=max(0,sl[1].start-ZONE_MARGIN),min(W,sl[1].stop+ZONE_MARGIN)
            si=np.s_[ya:yb,xa:xb];seeds=water[si].copy();seeds[[0,-1]]=True;seeds[:,[0,-1]]=True
            fi=E5.fill_epsilon(z_in[si].astype(float),seeds,1e-4,np.ones(8),False).reshape(seeds.shape)
            fo=E5.fill_epsilon(z[si].astype(float),seeds,1e-4,np.ones(8),False).reshape(seeds.shape)
            raised_spill_cells+=int((((fi-z_in[si])>FILL_DEPTH)&((fo-fi)>FILL_DEPTH)).sum())
    '''+anchor.lstrip())
    change('        drainage_no_new_closed_basin=bool(new_basins == 0),','        drainage_no_new_closed_basin=bool(new_basins == 0),\n        existing_spills_preserved=bool(not a.preserve_spill or raised_spill_cells==0),')
    change('        rep["input_descent_repair"] = bool(a.input_descent)','        rep["input_descent_repair"] = bool(a.input_descent)\n        rep["spill_preservation"] = dict(enabled=bool(a.preserve_spill),raised_spill_cells=raised_spill_cells)')
    ast.parse(body);restored=body
    for old,new in reversed(edits):restored=restored.replace(new,old,1)
    assert restored==parent
    out=here/'l3_seam_grade_v14.py';assert not out.exists()
    with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
if __name__=='__main__':main()
