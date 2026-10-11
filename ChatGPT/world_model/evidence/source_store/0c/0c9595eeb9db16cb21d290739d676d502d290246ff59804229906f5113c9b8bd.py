"""Measure spherical subcell volume of the continuous accepted-lake reader."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
import carrand_water_terrain_reader_v1 as water
import carrand_falls_terrain_reader_v1 as falls
import carrand_lake_reconstruction_v1 as reconstruction

PROFILE = PKG/'profiles/carrand_lake_reconstruction_verify_v1.json'


def worker(report):
    p = load_json(PROFILE)
    row = p['control']
    assert file_identity(ROOT/row['path'])['sha256'] == row['sha256']
    reader = water.WaterTerrain(ROOT/row['path'])
    t = reader.falls.t
    radius = reader.falls.radius
    checks = {}
    results = []
    for rec, keys, depth in reader.lakes:
        y = keys//rec['shape'][1] + rec['origin_native_yx'][0]
        x = keys%rec['shape'][1] + rec['origin_native_yx'][1]
        def area(yy, step):
            phi = np.radians(t[3]+t[5]*yy)
            dphi = abs(np.radians(t[5]))*step/2
            return radius**2*abs(np.radians(t[1]))*step*(np.sin(phi+dphi)-np.sin(phi-dphi))
        cell_area = area(y, 1.)
        base_area = float(cell_area.sum())
        base_volume = float(np.dot(cell_area, depth)/1000)
        estimates = []
        for n in (2, 4):
            total = 0.
            smallest = np.inf
            largest = -np.inf
            finite = True
            offsets = (np.arange(n)+.5)/n-.5
            for first in range(0, len(keys), 16384):
                yy = y[first:first+16384]
                xx = x[first:first+16384]
                for oy in offsets:
                    a = area(yy+oy, 1/n)
                    for ox in offsets:
                        d = reconstruction.lake_depth(rec, keys, depth, yy+oy, xx+ox)
                        finite &= bool(np.isfinite(d).all())
                        smallest = min(smallest, float(d.min()))
                        largest = max(largest, float(d.max()))
                        total += float(np.dot(a, d)/1000)
            checks[rec['lake']+f'_{n}x{n}_finite_positive_convex_depth'] = bool(finite and smallest>0 and smallest>=depth.min()-1e-9 and largest<=depth.max()+1e-9)
            estimates.append(dict(subdivision=n, volume_km3=total, mean_depth_m=total*1000/base_area, relative_volume_change=(total-base_volume)/base_volume, minimum_depth_m=smallest, maximum_depth_m=largest))
        checks[rec['lake']+'_native_area_matches_control'] = bool(abs(base_area/rec['area_km2']-1)<1e-10)
        checks[rec['lake']+'_native_volume_matches_control'] = bool(abs(base_volume/rec['volume_km3']-1)<1e-10)
        checks[rec['lake']+'_representation_change_below_screen'] = bool(abs(estimates[-1]['relative_volume_change'])<p['relative_volume_screen'])
        checks[rec['lake']+'_quadrature_convergence_below_screen'] = bool(abs(estimates[-1]['volume_km3']-estimates[0]['volume_km3'])/base_volume<p['relative_convergence_screen'])
        results.append(dict(lake=rec['lake'], cells=len(keys), area_km2=base_area, native_volume_km3=base_volume, native_mean_depth_m=base_volume*1000/base_area, estimates=estimates))
    write_new_json(report, dict(passed=bool(all(checks.values())), checks=checks, check_count=len(checks), lakes=results, screening=p, scope='Same native wet-cell footprint, spherical midpoint quadrature at 2x2 and 4x4. Native source values and physical targets remain approved; subcell volume is a measured representation change, not exact conservation or hydraulic validation. Screening bounds are implementation checks, not author rulings.'))


if __name__ == '__main__':
    raise SystemExit(run(__file__, PROFILE, worker, extra_sources=[Path(m.__file__) for m in [water, falls, reconstruction]]))
