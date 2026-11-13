"""Repair the opt-in connectivity function, preserving prior producer functions.
REUSE CHECK: v131 wrapper, v15's same hybrid solver, raw E5 routing and existing
valley profile. Rejected candidate r1 retains v131 and all original identities.
"""
from pathlib import Path
import ast

def main():
    root=Path(__file__).resolve().parents[1];old=(root/'l3_plains_stage_v131.py').read_text(encoding='utf-8')
    pos=old.index('\ndef repair_district_connectivity(');prefix=old[:pos];body=old[pos:]
    body=body.replace('import l3_drainage_integrity_v14 as integrity','import l3_drainage_integrity_v15 as integrity',1)
    body=body.replace('max_breach_m,path,distance,None,True)',
        'max_breach_m,path,distance,None,True,None,True,grade_floor)',1)
    body=body.replace('stages={}','stages={}\n    grade_floor=4*float(np.spacing(np.float32(np.max(np.abs(src)))))/spacing_m',1)
    needle='    result=z.astype(np.float32)\n'
    extra='''    # If a fixed endpoint blocks the original front, search again from
    # lower fixed points that already have proven raw receiving continuation.
    # These are numerical ports, never extra published outlets.
    vectors=[np.full(src.size,v,np.float32) for v in (s,0.,0.,s)]
    attempted=set();port_records=[]
    for port_pass in range(16):
        current=z.astype(np.float32)
        r,_=E5.steepest_receivers(current.astype(float).ravel(),receiving.ravel(),*vectors,ny,nx,False)
        roots=np.full(src.size,-1,np.int64);roots[receiving.ravel()]=np.flatnonzero(receiving)
        for cell in np.argsort(current.ravel()):
            if r[cell]>=0: roots[cell]=roots[r[cell]]
        pits=np.flatnonzero((r<0)&~receiving.ravel()&~keep.ravel())
        candidates=[int(c) for c in pits[np.argsort(current.ravel()[pits])] if int(c) not in attempted]
        if not candidates: break
        target=candidates[0];attempted.add(target)
        seeds=keep.ravel()&(roots>=0)&(z.ravel()<z.ravel()[target])
        if not seeds.any():
            port_records.append(dict(target=target,status='NO_LOWER_PROVEN_FIXED_PORT'));continue
        barriers=keep.ravel()&~seeds
        before=z.copy()
        stats=integrity.hybrid_flood(z.ravel(),origin.ravel(),seeds.astype(np.uint8),
            keep.ravel().astype(np.uint8),floor.ravel(),ny,nx,geo,minimum_grade,max_cut_m,0.,
            max_breach_m,path,distance,None,True,barriers,True,grade_floor)
        if np.any(z>before) or np.any(z<floor-1e-9) or not np.array_equal(z[keep],origin[keep]):
            raise ValueError('Alternate-port fixed-height/cut bounds failed')
        port_records.append(dict(target=target,lower_fixed_ports=int(seeds.sum()),
            changed_cells=int(np.count_nonzero(z!=before)),abandoned_traces=int(stats[3])))
    result=z.astype(np.float32)
'''
    assert body.count(needle)==1;body=body.replace(needle,extra)
    body=body.replace("method='existing_bounded_breach_valley_profile_breach'","method='endpoint_graded_breach_with_proven_receiving_ports'",1)
    body=body.replace('valley_slope_deg=valley_slope_deg,zero_fill_fallback=True,passes=records,',
        'valley_slope_deg=valley_slope_deg,zero_fill_fallback=True,passes=records,\n        endpoint_adaptive_grade=True,retained_grade_floor=grade_floor,alternate_ports=port_records,',1)
    new=prefix+body
    a=ast.parse(old);b=ast.parse(new)
    assert ast.dump(ast.Module(body=a.body[:-1],type_ignores=[]))==ast.dump(ast.Module(body=b.body[:-1],type_ignores=[]))
    target=root/'l3_plains_stage_v132.py';assert not target.exists();target.write_bytes(new.encode('utf-8'))
if __name__=='__main__':main()
