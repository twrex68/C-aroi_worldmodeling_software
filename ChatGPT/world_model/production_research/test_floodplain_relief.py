"""Cross-geometry fixtures on the same 8 km physical footprint."""
import numpy as np
from scipy.ndimage import distance_transform_edt, maximum_filter, minimum_filter
from .floodplain_relief import refine
from .valley_landscape import drain


def fixtures():
    for pitch in (25., 50., 100.):
        v = np.arange(-4000.,4001.,pitch)
        y,x = np.meshgrid(v,v,indexing='ij')
        for name, width, offset in (
            ('straight',150.,y), ('vertical',250.,x),
            ('diagonal',180.,(x-y)/np.sqrt(2.)),
            ('bends',320.,y-650*np.sin(x/900.)),
            ('confluence',200.,np.minimum(abs(y),np.hypot(np.minimum(y,0),x)))):
            wet = abs(offset)<=width
            d = distance_transform_edt(~wet)*pitch
            water = np.zeros_like(d)
            z = np.where(wet,-3.,1.+.0002*d+.08*np.sin(x/380)*np.cos(y/510))
            active = (d<3000.).astype(float)
            p,g = refine(z,wet,water,pitch,active)
            fixed = wet | (active==0)
            assert np.array_equal(p[fixed],z[fixed])
            assert np.array_equal(p,refine(z,wet,water,pitch,active)[0])
            def route(a,step):
                return drain(np.pad(np.where(wet,water,a),1),
                             np.pad(np.ones_like(wet),1), np.pad(wet,1),
                             np.pad(step,1))[1:-1,1:-1]
            before = route(z,np.full_like(z,.0005))
            after = route(p,g)
            plain = (d>300)&(d<2300)
            edge = d==pitch
            n = 1+2*round(100/pitch)
            def typical(a):
                return float(np.median((maximum_filter(a,n)-minimum_filter(a,n))[plain]))
            assert np.isfinite(after).all() and np.all(after[~wet]>minimum_filter(after,3)[~wet])
            assert typical(after)>typical(before)
            assert np.median(after[edge])>np.median(before[edge])
            yield dict(shape=name,pitch_m=pitch,half_width_m=width,
                       old_span_m=typical(before),new_span_m=typical(after),
                       bank_m=float(np.median(after[edge])))


def test_transfer():
    assert len(list(fixtures())) == 15
