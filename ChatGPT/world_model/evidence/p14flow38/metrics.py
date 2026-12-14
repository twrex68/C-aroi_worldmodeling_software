"""Independent indicators on the full review square. Thresholds are diagnostics."""
import numpy as np
from scipy.ndimage import maximum_filter,minimum_filter,binary_dilation,label,distance_transform_edt


def square(data,g):
    y,x=np.divmod(data['ids'],int(data['shape'][1]))
    y=y+data['lo'][0]+320
    x=x+data['lo'][1]+320
    k=(y>=0)&(x>=0)&(y<=640)&(x<=640)
    assert k.sum()==641**2
    return g[k].reshape(641,641)


def describe(data,ground):
    z=square(data,ground)
    wet=np.isfinite(square(data,data['water']))
    stage=data['stage'][square(data,data['station'])]
    dry=~wet
    edge=dry&binary_dilation(wet)
    rise=z[edge]-stage[edge]
    coast=distance_transform_edt(dry)*50
    plain=(coast<=2400)&(coast>=200)
    span=maximum_filter(z,5)-minimum_filter(z,5)
    def patches(mask):
        regions,n=label(mask,np.ones((3,3)))
        sizes=np.bincount(regions.ravel())[1:]
        return dict(cells=int(mask.sum()),largest=int(sizes.max(initial=0)),count=int(n))
    return dict(bank_cells=int(edge.sum()),rise_m=np.percentile(rise,[5,25,50,95]).tolist(),
                low_bank=patches(edge&(z-stage<3)),plain_cells=int(plain.sum()),
                flat=patches(plain&(span<.25)),smooth=patches(plain&(span<1.0)),
                span_m=np.percentile(span[plain],[5,25,50,95]).tolist())
