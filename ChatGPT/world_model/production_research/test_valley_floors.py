"""Distributed floor tests, independent of the world model."""
import numpy as np
from .valley_floors import continuous_floors


def run_examples():
    results = {}
    for pitch in ((50,50),(40,32),(25,25)):
        dy,dx=pitch
        h,w=2*int(3500/dy)+1,2*int(2000/dx)+1
        yy,xx=np.indices((h,w))
        s=yy*dy
        x=(xx-w//2)*dx
        grid=yy*w+xx
        to=grid-np.sign(x)
        to[:,w//2]=np.minimum(yy[:,w//2]+1,h-1)*w+w//2
        mask=np.ones_like(x,bool)
        mask[h//2,w//2+7]=False
        rock=np.sin(s/360+x/520)*np.cos(x/430-s/620)
        for kind in ('scoops','treads','parallel','fork','plane','small'):
            t=np.abs(x)
            if kind=='scoops':
                t=t*(1+.13*np.cos(s/225))
            if kind=='treads':
                t=np.floor(t/130)*100+.24*t
            if kind=='fork':
                t=t*(1-.52*np.exp(-((s-3000)/310)**2)*(x>0))
            z=1900-.065*s+.59*np.minimum(1200,t)+.04*abs(x)
            receiver=to.copy()
            if kind=='plane':
                z=1900-.065*s+.33*x
                receiver=grid-(xx>0)
            area=1e9 if kind=='small' else 2.e6
            v,d=continuous_floors(z,receiver,mask,pitch,area=area,resistance=rock)
            np.testing.assert_array_equal(v[~mask],z[~mask])
            # Check the full cross section after channel initiation.
            # Assess the change of grade across the low point
            # outside the influence of source and outlet edges.
            main_rows=(np.arange(h)+1)*w*dx*dy>=area
            if kind not in ('plane','small'):
                middle = main_rows & (yy[:,0]>=h//3) & (yy[:,0]<2*h//3)
                def bend(q):
                    return np.median(abs(np.diff(q[middle,w//2-1:w//2+2],n=2,axis=1)))
                d['floor_turn_m']=[float(bend(q)) for q in (z,v)]
                assert bend(v)<bend(z),d
                if kind=='parallel':
                    assert np.all(np.diff(v[middle,w//2])<0)
            assert np.isfinite(v).all()
            if kind in ('plane','small'):
                np.testing.assert_array_equal(v,z)
            else:
                assert d['changed']>0
            if kind=='parallel':
                assert np.max(abs(v-v[:,::-1]))>1
            if kind=='treads':
                def steps(a):
                    return np.mean(abs(np.diff(a[h//3:2*h//3,w//2+4:w//2+int(1000/dx)],n=2,axis=1)))
                d['relative_step']=float(steps(v)/steps(z))
                assert d['relative_step']<1
            rot=np.argsort(np.rot90(grid).ravel())[np.rot90(receiver)]
            other,_=continuous_floors(np.rot90(z),rot,np.rot90(mask),pitch[::-1],
                              area=area,resistance=np.rot90(rock))
            d['rotation_error_m']=float(abs(other-np.rot90(v)).max())
            assert d['rotation_error_m']<1.e-6,d
            results[str(pitch)+' '+kind]=d
    return results


def test_floors():
    run_examples()
