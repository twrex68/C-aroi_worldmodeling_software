"""Independent descending channel and overlapping relief fixtures at two sizes."""
import numpy as np
from form import MOVES, deposits, flood, routes
from world_model.evidence.wa33.common import dispatch,write


def trial(n):
    y,x=np.indices((n,n),dtype=float)
    q=np.abs(x-(n*.47+2*np.sin(y/16)))*.05-.13
    wet=q<0
    stage=1100.+.011*y
    z=stage+np.maximum(q,0)*22.
    z[n//2,n//4]-=10.
    z[0,0]=np.nan
    ew=np.linspace(49.,50.,n)
    w=flood(z,wet,50.,ew)
    d,inside=routes(w,wet,50.,ew)
    assert (w[np.isfinite(z)]>=z[np.isfinite(z)]).all() and np.array_equal(w[wet],z[wet])
    for yy,xx in zip(*np.where(inside&~wet)):
        a,b=yy,xx
        for _ in range(3*n):
            if wet[a,b]:break
            off=MOVES[d[a,b]];i,j=a+off[0],b+off[1]
            assert w[i,j]<w[a,b]
            a,b=i,j
        assert wet[a,b]
    assert inside.mean()>.85
    def sample(a,b,q):
        return deposits(a*.05+912.3,b*.05+323.2,q,.4,.65,10.6,190.)
    p=sample(y,x,q)
    np.testing.assert_array_equal(p[:,:n//2],sample(y[:,:n//2],x[:,:n//2],q[:,:n//2]))
    for boundary in (0.,.4,.65,10.6):
        assert not np.any(sample(y,x,np.full_like(q,boundary)))
    assert np.all(p>=0.)
    return dict(size=n,drained=int(inside.sum()),raw_pit_repair_m=float(np.nanmax(w-z)))


def signed_brows():
    import os
    from pathlib import Path
    from world_model.evidence.wr35.survey import controls,HERE,WHOLE
    from world_model.evidence.wa33.common import POLICY
    from world_model.obligations import declared
    from world_model.safe_io import load_json
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',WHOLE,root=root)
    course,model,_=controls(root)
    j=load_json(Path(load_json(POLICY)['destination'])/'restart/inland/south/grid.json')
    law=model.banks;chain=law['chainage_km'];ids=np.flatnonzero((chain>=785)&(chain<=920))
    assert len(ids)>70
    bb=load_json(HERE/'build_r3/out/BUILD.json')['native_bbox'];declared.require_inside('lp',bb,root=root)
    affine=j['affine_native_centers_to_lonlat'];y0=(bb[0]+bb[2]-1)/2;x0=(bb[1]+bb[3]-1)/2
    n=(course.native_yx[:,0]-y0)*np.deg2rad(-affine[5])*course.radius_m*.001
    e=(course.native_yx[:,1]-x0)*np.deg2rad(affine[1])*course.radius_m*.001*np.cos(np.deg2rad(affine[3]+y0*affine[5]))
    dn=np.gradient(n)[ids];de=np.gradient(e)[ids];norm=np.hypot(dn,de)
    jumps=[];exact=0.;height=[];orig=[]
    for side,sign in [('left',1.),('right',-1.)]:
        d=law[side+'_distance_from_shore_km'][ids];h=law[side+'_height_above_water_m'][ids]
        terrace,rim,outer=d[:,1:].T
        def sample(q):
            cross=sign*(model.data['width_km'][ids]*.5+q)
            add=deposits(n[ids]+de/norm*cross,e[ids]-dn/norm*cross,q,terrace,rim,outer,h[:,2],h[:,1])
            assert (add>=0).all()
            return add
        for k in range(4):exact=max(exact,float(np.max(abs(sample(d[:,k])))))
        delta=.0002
        left=(h[:,2]-h[:,1])/(rim-terrace)
        taper=delta/(outer-rim)
        post=(h[:,3]-h[:,2])*taper*taper*(3-2*taper)/delta
        pre=left+(sample(rim)-sample(rim-delta))/delta
        post=post+(sample(rim+delta)-sample(rim))/delta
        frac=abs(post-pre)/left
        jumps.extend(frac);height.extend(h[:,2]);orig.extend(left)
    jumps=np.asarray(jumps)
    assert exact<1.e-10 and np.count_nonzero(jumps<.03)>.12*len(jumps)
    return dict(sections_each_bank=len(ids),evaluated_brows=len(jumps),exact_four_break_height_max_error_m=exact,
                rim_height_bounds_above_water_m=[min(height),max(height)],
                old_analytic_cliff_gradient_m_per_km_p50=float(np.median(orig)),
                median_remaining_fraction_of_signed_slope_jump=float(np.median(jumps)),
                brow_sites_at_or_below_three_percent_original_slope_jump=int(np.count_nonzero(jumps<.03)),
                brow_sites_with_less_than_half_original_slope_jump=int(np.count_nonzero(jumps<.5)))
    

def main(args):write(args.out/'TESTS.json',dict(status='PASS',fixtures=[trial(n) for n in (129,257)],signed_brows=signed_brows()))

if __name__=='__main__':dispatch(main)
