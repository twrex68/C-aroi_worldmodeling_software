"""Trace every outer section back to its installed fairway and independent signed bed source."""
import os
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from world_model.lp_north_waterway import load_north
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json
from extension import HERE, POLICY, dispatch, input_strip, publish_files, save


def main(args):
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0, 0, 7572, 8192], root=data)
    sys.path.insert(0, str(HERE.parent/'nf27'))
    from check import signed_inputs, source_fields

    ctrl = signed_inputs(data)
    course = load_north(data)[0]
    support = np.isfinite(ctrl[2]).astype(float)
    values = np.nan_to_num(ctrl[2], nan=0.).astype(float)
    policy = load_json(POLICY)
    store = Path(policy['destination'])
    pub = load_json(HERE/'extend_r1/out/PUBLISHED.json')
    doc = load_json(store/pub['index'])
    receipt = store/pub['release']['manifest']
    assert file_identity(receipt)['sha256'] == pub['release']['sha256']
    assert file_identity(store/pub['index']) == load_json(receipt)['files'][pub['index']]
    results = {}
    total = Counter()
    t = course.affine
    worst_geometry_error = 0.
    expected_offsets = np.r_[np.arange(-7000,-3999,50), np.arange(4000,7001,50)]
    for row in doc['chunks']:
        key = row['reach']
        summary = results.setdefault(key, Counter())
        assert row['first'] == summary['stations']
        receipt = store/row['release']
        assert file_identity(receipt)['sha256'] == row['sha256']
        assert file_identity(store/row['file']) == load_json(receipt)['files'][row['file']]
        with np.load(store/row['file']) as f, input_strip(store,row['source_chunk']) as centre:
            np.testing.assert_array_equal(f['offset_m'], expected_offsets)
            np.testing.assert_array_equal(f['station_index'], centre['station_index'])
            np.testing.assert_array_equal(f['chainage_m'], centre['chainage_m'])
            y, x = f['native_y'], f['native_x']
            base = centre['native_y'].shape[1]//2
            cy = centre['native_y'][:,base,None]
            cx = centre['native_x'][:,base,None]
            phi = np.radians(t[3]+t[4]*x+t[5]*y)
            phi0 = np.radians(t[3]+t[4]*cx+t[5]*cy)
            dlam = np.radians(t[1]*(x-cx)+t[2]*(y-cy))
            h = np.sin((phi-phi0)/2)**2 + np.cos(phi)*np.cos(phi0)*np.sin(dlam/2)**2
            dist = 2*course.radius_m*np.arcsin(np.sqrt(h))
            err = float(np.max(abs(dist-np.abs(expected_offsets))))
            assert err < 1e-5
            worst_geometry_error = max(worst_geometry_error, err)
            # Reconstruct in small station windows so the geographic evaluator
            # only searches guide arcs near each contiguous stretch.
            regional = np.concatenate([course.common_stage.evaluate(y[i:i+192],x[i:i+192]) for i in range(0,len(y),192)])
            wet, depth, stage, ids = source_fields(ctrl,y,x,regional,values,support)
            np.testing.assert_array_equal(wet,f['wet'])
            np.testing.assert_array_equal(ids,f['named_lake_id'])
            np.testing.assert_allclose(f['stage_m'],stage,rtol=0,atol=1e-8)
            np.testing.assert_allclose(f['bed_m'],stage-depth,rtol=0,atol=3e-8)
            new = np.r_[0:60,62:122]
            for key_field in ('native_y','native_x','bed_m','stage_m','wet','named_lake_id','source_water'):
                np.testing.assert_allclose(f[key_field][:,[60,61]],centre[key_field][:,[0,-1]],rtol=0,atol=1e-8)
            metrics = dict(stations=len(y),new_positions=wet[:,new].size,wet_observations=int(wet[:,new].sum()),
                           signed_lake_observations=int(np.count_nonzero(ids[:,new])),
                           source_water_without_depth=int(np.count_nonzero(f['source_water'][:,new]&~wet[:,new])),
                           shared_face_positions=2*len(y))
            summary.update(metrics)
            total.update(metrics)
    assert total['wet_observations'] == doc['new_wet_observations'] and len(results)==4
    assert total['new_positions']==doc['new_section_positions'] and total['stations']==33574
    evidence = dict(status='PASS', scope='geographic section observations including intersections of adjacent sections',
                    index=pub['index'], index_sha256=file_identity(store/pub['index'])['sha256'],
                    counts=dict(total), by_reach=results, largest_absolute_offset_error_m=worst_geometry_error,
                    current_registry_sha256=declared.record()['registry_sha256'], verifier=file_identity(Path(__file__)))
    file = args.work/'check.json'
    save(file,evidence)
    dest = 'restart/inland/northern-flanks-check-v1.json'
    release = publish_files(store,'inland-northern-flanks-verified-v1',{dest:file},
                            dict(index=pub['index'],verification=dest,wet_section_observations=total['wet_observations']),
                            policy,args.work)
    save(args.out/'CHECK.json',dict(**evidence, release=release))


if __name__ == '__main__':
    dispatch(main)
