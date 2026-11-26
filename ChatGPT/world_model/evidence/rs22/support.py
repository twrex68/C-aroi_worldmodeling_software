"""Test whether interpolating the coarse shelf stencil would cross native land."""
import sys
import numpy as np
from approach import HERE, FM, archived, geom, metric, output, save, sources, tiles
from mouth import read
from world_model.evidence.rs22.verify import spans as station_ranges

sys.path.insert(0,str(FM.parent/'mp22'))
from native_edges import spans


def wet_ray(native, start, dest):
    delta = dest-start
    events = np.unique([0., *spans(start,delta,native.shape), 1.])
    probes = np.r_[0., (events[:-1]+events[1:])/2, 1.]
    iy,ix = np.floor(start[:,None]+delta[:,None]*probes+.5).astype(int)
    if np.any((iy<0)|(iy>=native.shape[0])|(ix<0)|(ix>=native.shape[1])):
        return False
    return bool((native[iy,ix]==0).all())


def run(out):
    land,bed = archived()
    lat,lon = metric.world_latlon(bed.shape)
    with np.load(sources()['partition']) as z:
        native = z['cls']
    frame = geom.sheet_geom('lp', *native.shape)
    trial = np.zeros((3,3),int)
    assert wet_ray(trial,np.array([1.,0.]),np.array([1.,2.]))
    trial[1,1]=4
    assert not wet_ray(trial,np.array([1.,0.]),np.array([1.,2.]))
    root = HERE/'build_r1/out'
    results = {}
    for body,modes in read(root/'APPROACH.json').items():
        results[body]={}
        for name,row in modes.items():
            f,meta = tiles.read_tile(root/row['tile']['file'])
            s,p = f['station_m'],f['native_yx']
            la,lo = frame.latlon(*p.T)
            rr = len(lat)-np.searchsorted(lat[::-1],la)-1
            cc = np.searchsorted(lon,lo,side='right')-1
            full = f['four_wet'] & np.isnan(f['fixed_bed_m'])
            passed = np.zeros(s.shape,bool)
            for i in np.flatnonzero(full):
                sy,sx = [],[]
                for a,b in ((0,0),(1,0),(0,1),(1,1)):
                    r,c = rr[i]+a,(cc[i]+b)%len(lon)
                    assert not land[r,c] and np.isfinite(bed[r,c])
                    y,x = frame.inverse(lat[r],lon[c])
                    sy.append(y); sx.append(x)
                passed[i] = all(wet_ray(native,p[i],q) for q in np.column_stack((sy,sx)))
            assert np.all(~passed | full)
            np.savez_compressed(out/f'fj{body}_{name}_support.npz',station_m=s,
                four_regional_wet=full,water_only_stencil=passed,
                regional_water_only_bed_m=np.where(passed,f['regional_bilinear_m'],np.nan))
            ranges=station_ranges(s,passed)
            results[body][name]=dict(wet_only_stations=int(passed.sum()),
                four_regional_wet_stations=int(full.sum()),sampled_water_only_km=ranges,
                sampled_water_only_four_deeper_km=station_ranges(s,passed & f['four_deeper']),
                regional_depth_range_m=None if not passed.any() else
                [float(f['regional_bilinear_m'][passed].min()),float(f['regional_bilinear_m'][passed].max())])
    save(out/'SUPPORT.json',results)


if __name__=='__main__':
    run(output())
