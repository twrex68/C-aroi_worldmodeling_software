import numpy as np
from .alluvial_corridor import rebuild,contributing_cells,grade_contact
from .valley_landscape import contact_grade


def test_corridor():
    for n in (151,301):
        y,x=np.indices((n,n))
        mid=n//2
        axis=np.column_stack((np.full(n,mid),np.arange(n)))
        stage=20.-np.arange(n)*.002
        radius=np.full(n,90.)
        wet=abs(y-mid)<2
        z=stage[x]+np.where(wet,-1.,abs(y-mid)*.38+2.)
        area=contributing_cells(np.where(wet,stage[x],z),wet)
        assert area[wet].sum()==z.size
        args=(z,wet,axis,x,stage,radius,np.full(n,2.5),mid,50.,15012)
        raw=rebuild(*args)
        np.testing.assert_array_equal(raw,rebuild(*args))
        np.testing.assert_array_equal(raw[wet],z[wet])
        assert np.any(raw!=z)
        steep=z.copy()
        steep[:,:mid]-=7
        joined=grade_contact(steep,wet,abs(y-mid)*50.,mid,50.)
        assert abs(joined[0,mid-2]-joined[0,mid])<abs(steep[0,mid-2]-steep[0,mid])
        valid=np.ones_like(wet)
        surface=np.where(wet,stage[x],raw)
        fixed=contact_grade(np.pad(surface,1),np.pad(valid,1),np.pad(wet,1),mid+1)
        np.testing.assert_array_equal(fixed[1:-1,1:-1][wet],stage[x][wet])
        np.testing.assert_array_equal(fixed[1:-1,mid][~wet[:,0]],fixed[1:-1,mid+1][~wet[:,0]])
        from .alluvial_corridor import retain_outlets
        blocked=np.zeros_like(valid)
        blocked[5,mid//2]=True
        # The parent must already drain. An ungraded proposal can contain
        # internal pits and is not an admissible outlet reference.
        with np.testing.assert_raises(AssertionError):
            retain_outlets(surface.copy(),np.ones_like(surface),valid,wet,blocked,mid)
        surface=fixed[1:-1,1:-1].copy()
        barrier=surface.copy()
        barrier[10,:]+=4.
        assert retain_outlets(barrier,surface,valid,wet,blocked,mid)>0
        assert np.any(barrier[10]==surface[10])
