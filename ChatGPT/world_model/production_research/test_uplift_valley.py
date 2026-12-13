"""Physical-scale tests independent of any world or stamp."""
import numpy as np
from .uplift_valley import prepare_uplift, limit_uplift, transfer


def run_examples():
    results={}
    for dy,dx in ((50,50),(40,32),(25,25)):
        for bend in (0,250):
            for depth in (0,450,750):
                h,w=1+6000//dy,1+5000//dx
                y,x=np.indices((h,w))
                centre=w//2+np.rint(bend/dx*np.sin(y*dy*np.pi/1500)).astype(int)
                path=x==centre
                mask=np.ones_like(path)
                mask[[0,-1]]=False
                mask[:,[0,-1]]=False
                plane=2000.-y*.02*dy
                mass=plane+depth*.05*np.sin(y*dy/410.+x*dx/630.)
                bed=mass-depth
                grade=np.full_like(mass,.68)
                weight,slope,load=prepare_uplift(mass,bed,path,mask,grade,(dy,dx))
                assert np.all((weight>=0)&(weight<=1)) and np.all(slope>0)
                if not depth:
                    np.testing.assert_array_equal(slope,grade)
                else:
                    assert slope.min()<.68 and slope.max()>.68
                lo=np.zeros_like(mass)
                hi=mass.copy()
                hi[path]=lo[path]=bed[path]
                proposal=hi.copy()
                limit_uplift(proposal,mask,lo,hi,slope,weight,dy,dx)
                assert np.all((proposal>=lo)&(proposal<=hi))
                np.testing.assert_array_equal(proposal[path],bed[path])
                np.testing.assert_array_equal(proposal[~mask],hi[~mask])
                # Independent straight drainage tests the floor transfer.
                v=plane+.4*abs(x-w//2)*dx
                to=y*w+x-np.sign(x-w//2)
                to[:,w//2]=np.minimum(h-1,y[:,0]+1)*w+w//2
                result,_,floor=transfer(v,to,mask,(dy,dx),v+35.,proposal-mass,weight,area=2.e6)
                assert floor.any() and np.isfinite(result).all()
                np.testing.assert_array_equal(result[floor|~mask],v[floor|~mask])
                results[str((dy,dx,bend,depth))]=dict(floor=int(floor.sum()),
                    peak_change=float(abs(result-v).max()),grade_range=[float(slope.min()),float(slope.max())])
    return results


def test_limits_and_floor():
    run_examples()


def exercise_bed():
    from .bed_uplift import impose,replace_structure
    for dx in (32,50):
        y,x=np.indices((201,161))
        ref=1900.-y*2.+abs(x-80)*dx*.4
        idx=y*161+x
        to=idx-np.sign(x-80)
        to[:,80]=np.minimum(200,y[:,80]+1)*161+80
        editable=np.ones_like(x,bool)
        editable[[0,-1]]=False
        editable[:,[0,-1]]=False
        paths=x==80
        grade=np.full_like(ref,.68)
        hi=ref+400.
        hi[paths]=ref[paths]-50
        lo=ref-500
        L,H,floor,active,weight,slope,load=impose(ref+440,ref,ref,to,editable,
            paths,grade,(50,dx),lo,hi,area=2.e6)
        assert floor.any() and active.max()>.5 and np.all(H>=L)
        np.testing.assert_array_equal(L[floor],ref[floor])
        np.testing.assert_array_equal(H[floor],ref[floor])
        np.testing.assert_array_equal(replace_structure(ref,ref,(50,dx)),np.zeros_like(ref))
    return True


def test_bed():
    assert exercise_bed()

def exercise_join():
    from .tributary_uplift import tributary_grade
    for dx in (32,50):
        y,x=np.indices((201,161))
        z=1900.-y*2.+abs(x-80)*dx*.62
        to=y*161+x-np.sign(x-80)
        to[:,80]=np.minimum(200,y[:,80]+1)*161+80
        pin=np.ones_like(y,bool)
        pin[[0,-1]]=False
        pin[:,[0,-1]]=False
        floor=abs(x-80)*dx<=180
        v=tributary_grade(z,to,pin,(50,dx),z,z,floor)
        np.testing.assert_array_equal(v[floor|~pin],z[floor|~pin])
        assert np.isfinite(v).all() and np.any(v!=z)
        np.testing.assert_array_equal(tributary_grade(z,to,pin,(50,dx),z,z,~np.ones_like(pin)),z)
    return True


def test_join():
    assert exercise_join()
