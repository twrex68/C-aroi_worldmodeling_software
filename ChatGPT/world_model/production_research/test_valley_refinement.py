"""Manufactured geometry tests independent of terrain files or reference labels."""
import numpy as np
from .valley_refinement import refine_valleys, round_banks


def example(kind,pitch):
    dy,dx=pitch
    h,w=2*int(4000/dy)+1,2*int(2700/dx)+1
    yy,xx=np.indices((h,w))
    s=(yy-h//2)*dy
    x=(xx-w//2)*dx
    shift=np.zeros_like(s,float)
    if kind=='bend':shift=.48*abs(s)
    if kind=='fork':shift=np.maximum(-s*.6,0)*np.where(x<0,-1,1)
    if kind=='sinuous':shift=380*np.sin(s/1000)+100*np.sin(s/460)
    centre=np.rint(shift/dx).astype(int)+w//2
    distance=(xx-centre)*dx
    grade=.26
    profile=grade*abs(distance)
    if kind=='slot':profile+=np.where(distance!=0,45,0)
    if kind=='offset':
        profile*=1+.52*np.tanh(distance/90)*np.sin(s/420)
    z=1800-.085*s+profile
    ii=yy*w+xx
    to=ii+np.sign(centre-xx)
    on=xx==centre
    y2=np.minimum(yy+1,h-1)
    to[on]=(y2*w+centre[y2,xx])[on]
    mask=np.ones_like(on)
    mask[:4]=False
    mask[-4:]=False
    mask[:,[0,-1]]=False
    mask[h//3,w//2]=False
    return z,to,mask


def run_examples():
    results={}
    for pitch in ((50,50),(40,32),(25,25)):
        for kind in ('straight','offset','bend','fork','slot','sinuous'):
            z,to,mask=example(kind,pitch)
            original=z.copy()
            v,stats=refine_valleys(z,to,mask,pitch)
            assert np.isfinite(v).all()
            np.testing.assert_array_equal(z,original)
            np.testing.assert_array_equal(v[~mask],z[~mask])
            if kind=='straight':
                np.testing.assert_allclose(v,z,rtol=0,atol=1.e-8)
            else:
                assert stats['changed']>0,kind
            # Rotate the receiver graph and swap metric spacing, not just the display.
            grid=np.arange(z.size).reshape(z.shape)
            lookup=np.argsort(np.rot90(grid).ravel())
            rot=lookup[np.rot90(to)]
            vr,_=refine_valleys(np.rot90(z),rot,np.rot90(mask),pitch[::-1])
            err=float(abs(vr-np.rot90(v)).max())
            assert err<1.e-6,(kind,pitch,err)
            stats['rotation_error_m']=err
            def centreline(a):
                return (np.argmin(a,axis=1)-a.shape[1]//2)*pitch[1]
            def lip(a):
                return float(np.median(np.minimum(a[:,a.shape[1]//2-1],a[:,a.shape[1]//2+1])-a[:,a.shape[1]//2]))
            if kind=='slot':
                stats['rise_m']=[lip(z),lip(v)]
                assert 0<lip(v)<lip(z)
            if kind=='offset':
                stats['lateral_shift_m']=int(abs(centreline(v)).max())
            if kind=='bend':
                c=v.shape[0]//2
                stats['bend_shift_m']=int(centreline(v)[c]-centreline(z)[c])
                assert stats['bend_shift_m']>0
            if kind=='offset':
                assert stats['lateral_shift_m']>0
            if kind=='slot':
                x=z.shape[1]//2
                mask[:,x]=False
                eased=round_banks(z,mask,pitch)
                np.testing.assert_array_equal(eased[~mask],z[~mask])
                assert 0<lip(eased)<lip(z)
                assert np.all(eased[5:-5,x+1]<z[5:-5,x+1])
                y,x=np.indices(z.shape)
                plane=.71*y*pitch[0]+1.13*x*pitch[1]
                np.testing.assert_array_equal(round_banks(plane,mask,pitch),plane)
                stats['locked_rise_m']=lip(eased)
            results[str(pitch)+' '+kind]=stats
    # A slit ends beneath a broad shoulder. Opening it must not leave
    # a new transverse notch across the end of the lowered bank.
    shelf=np.full((13,13),100.)
    shelf[6,6]=0
    free=np.ones_like(shelf,bool)
    free[6,6]=False
    eased=round_banks(shelf,free,(50,50))
    assert eased[6,6]==0 and eased[6,7]==17
    assert eased[6,8]<100 and eased[8,6]<100
    np.testing.assert_array_equal(np.rot90(eased),eased)
    z,to,mask=example('straight',(50,50))
    v,_=refine_valleys(z,to,np.zeros_like(mask),(50,50))
    np.testing.assert_array_equal(v,z)
    for bad in (-1,to.size,0):
        rec=to.copy()
        rec[10,10]=bad
        try:refine_valleys(z,rec,mask,(50,50))
        except ValueError:continue
        raise AssertionError('invalid link accepted')
    return results


def test_valley_refinement():
    run_examples()
