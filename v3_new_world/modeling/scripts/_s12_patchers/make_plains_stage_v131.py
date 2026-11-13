"""Append bounded cut-only connectivity repair to the existing plains producer.
REUSE CHECK: drainage_integrity_v14.hybrid_flood supplies protected breaching;
v130.dissect supplies the valley cross-section; E5 supplies raw routing.
Historical functions and the default path remain unchanged.
"""
from pathlib import Path
import ast

EXTENSION=r'''


def repair_district_connectivity(surface_m, fixed=None, outlets=None, *, spacing_m=50.,
                                max_cut_m=None, max_breach_m=None, minimum_grade=None,
                                valley_slope_deg=None, enabled=False):
    """Bounded geometric valley repair, not calibrated erosion or acceptance.

    Reuse the existing hybrid flood with zero allowed filling. One widening
    pass uses the existing dissection profile, followed by one recheck/repair.
    Unresolved pits remain failures. All source/morphology/novelty gates stand.
    """
    src=np.asarray(surface_m)
    if not enabled:
        return src.copy(),{},dict(enabled=False,terrain_changed=False)
    import l3_drainage_integrity_v14 as integrity
    keep=np.asarray(fixed);receiving=np.asarray(outlets)
    if (src.ndim!=2 or src.dtype!=np.float32 or not np.isfinite(src).all()
            or src.size>262144 or min(src.shape)<3 or keep.shape!=src.shape or keep.dtype!=bool
            or receiving.shape!=src.shape or receiving.dtype!=bool or not receiving.any()
            or not keep[receiving].all()):
        raise ValueError('Registered bounded float32 surface and fixed outlets required')
    for name,value in dict(spacing_m=spacing_m,max_cut_m=max_cut_m,max_breach_m=max_breach_m,
                           minimum_grade=minimum_grade,valley_slope_deg=valley_slope_deg).items():
        if type(value) not in (int,float) or not np.isfinite(value) or value<=0:
            raise ValueError('Explicit positive geometric repair parameter: '+name)
    if spacing_m>50 or not 0<valley_slope_deg<90 or minimum_grade>=np.tan(np.radians(valley_slope_deg)):
        raise ValueError('Unsupported cell spacing or channel/valley grade')
    boundary=np.zeros(src.shape,bool);boundary[[0,-1],:]=True;boundary[:,[0,-1]]=True
    if not keep[boundary].all() or np.any(receiving&~boundary):
        raise ValueError('Explicit fixed context boundary required')
    if minimum_grade*spacing_m<4*float(np.spacing(np.float32(np.max(np.abs(src))))):
        raise ValueError('Physical edge drop is below retained float32 resolution')
    ny,nx=src.shape;s=spacing_m/1000.
    geo=np.array([1.,0.,0.,1.,s,s,0.,0.,0.,0.,0.])
    z=src.astype(float);origin=z.copy();floor=origin-max_cut_m;floor[keep]=origin[keep]
    path=np.empty(src.size,np.int32);distance=np.empty(src.size,float);records=[]
    stages={}
    for turn in range(2):
        before=z.copy()
        stats=integrity.hybrid_flood(z.ravel(),origin.ravel(),receiving.ravel().astype(np.uint8),
            keep.ravel().astype(np.uint8),floor.ravel(),ny,nx,geo,minimum_grade,max_cut_m,0.,
            max_breach_m,path,distance,None,True)
        if np.any(z>before) or np.any(z<floor-1e-9) or not np.array_equal(z[keep],origin[keep]):
            raise ValueError('Cut-only bounded fixed-height contract failed')
        records.append(dict(pass_index=turn+1,traces=int(stats[0]),raised_entries=int(stats[1]),
            cut_visits=int(stats[2]),abandoned_traces=int(stats[3]),overlong_traces=int(stats[4])))
        if turn==0:
            stages['breached_m']=z.astype(np.float32)
            cut=origin-z
            width=np.maximum(1.,cut/(np.tan(np.radians(valley_slope_deg))*spacing_m))
            # Receiver-free invocation applies the existing geometric cross-section.
            # Actual connectivity is evaluated by the final raw routing below.
            widened,_,_=dissect(src,src,(cut>0).astype(float),np.full(src.shape,-1,np.int32),
                cut,width,np.zeros(src.shape),.5,1.,1.,keep,np.zeros(src.shape,bool),1.)
            z=np.minimum(z,np.maximum(widened.astype(float),floor))
            z[keep]=origin[keep];stages['widened_m']=z.astype(np.float32)
    result=z.astype(np.float32)
    # A rounded result may not violate the declared cut floor by an ULP.
    lower=floor.astype(np.float32);lower[lower<floor]=np.nextafter(lower[lower<floor],np.float32(np.inf))
    result=np.maximum(result,lower);result[keep]=src[keep]
    vectors=[np.full(src.size,v,np.float32) for v in (s,0.,0.,s)]
    rec,_=E5.steepest_receivers(result.astype(float).ravel(),receiving.ravel(),*vectors,ny,nx,False)
    rec=np.asarray(rec).reshape(src.shape);linked=rec.ravel()>=0
    drops=result.ravel()[linked].astype(float)-result.ravel()[rec.ravel()[linked]]
    delta=result.astype(float)-origin
    if np.any(delta>0) or np.any(delta < -max_cut_m) or not np.array_equal(result[keep],src[keep]):
        raise ValueError('Published cut bounds or fixed-height custody failed')
    pits=(rec<0)&~receiving
    stages.update(receiver=rec,conditioning_delta_m=delta)
    report=dict(enabled=True,method='existing_bounded_breach_valley_profile_breach',
        terrain_changed=bool(np.any(delta)),maximum_cut_m=float(-delta.min()),
        changed_cells=int(np.count_nonzero(delta)),cut_volume_m3=float(-delta.sum()*spacing_m**2),
        maximum_raise_m=float(max(0,delta.max())),raw_interior_terminals=int(pits.sum()),
        raw_edges_downhill=bool(np.all(drops>0)),raw_edges_drop_at_most_1mm=int(np.sum(drops<=.001)),
        declared_max_cut_m=max_cut_m,declared_max_breach_m=max_breach_m,minimum_grade=minimum_grade,
        valley_slope_deg=valley_slope_deg,zero_fill_fallback=True,passes=records,
        fixed_cells=int(keep.sum()),component_drainage_pass=not bool(pits.any()) and bool(np.all(drops>0)),
        scientific_acceptance=False,novelty_qualified=False,physical_erosion_steps=0,
        limitations=['Flood-tree connectivity and bounded cuts do not prove morphology.',
                    'Geometric grade and limits are explicit fixture choices, not calibrated process rates.'])
    return result,stages,report
'''

def main():
    root=Path(__file__).resolve().parents[1];old=(root/'l3_plains_stage_v130.py').read_text(encoding='utf-8')
    new=old+EXTENSION
    assert ast.dump(ast.Module(body=ast.parse(new).body[:-1],type_ignores=[]))==ast.dump(ast.parse(old))
    dest=root/'l3_plains_stage_v131.py';assert not dest.exists();dest.write_bytes(new.encode('utf-8'))
if __name__=='__main__':main()
