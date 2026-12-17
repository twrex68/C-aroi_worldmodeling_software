"""Independent test of unaligned hollow pairs using rotated height profiles."""
import numpy as np
from scipy.ndimage import rotate, minimum_filter1d, maximum_filter1d


def inspect(h, mask):
    result = {}
    for angle in range(15,180,15):
        if angle%45 == 0:
            continue
        # Retain a fully supported footprint in the original editable area.
        a = rotate(np.where(mask,h,np.nan),angle,order=1,cval=np.nan)
        low = np.zeros_like(a,dtype=bool)
        low[:,2:-2] = np.minimum(a[:,:-4],a[:,4:])-a[:,2:-2] > .50
        # A 400 m path must stay below both banks 100 m away.
        centres = minimum_filter1d(low,9,axis=0,mode='constant')
        complete = maximum_filter1d(centres,9,axis=0,mode='constant')
        match = np.zeros_like(complete)
        for offset in range(5,13):
            paired = complete[:,:-offset]&complete[:,offset:]
            match[:,:-offset] |= paired
            match[:,offset:] |= paired
        result[angle]=int(match.sum())
    return dict(by_angle=result,total=sum(result.values()))


def measure(D,read,digest,save):
    from transfer import source,BUILD
    path=D/BUILD/'out/SURFACE.npz'
    assert digest(path)==read(path.with_name('VERIFY.json'))['surface_sha256']
    with source(D,digest) as parent,np.load(path) as candidate:
        save('OBLIQUE.json',{k:{label:inspect(f[k+'_ground'],candidate[k+'_mobile'])
            for label,f in [('prior',parent),('final',candidate)]}
            for k in ('rolling','level')})
