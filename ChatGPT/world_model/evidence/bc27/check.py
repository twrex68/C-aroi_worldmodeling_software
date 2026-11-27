"""Read back raw relief, registry basin membership and actual shore contacts independently."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from scipy.ndimage import label
from cearoi_native_geom_v1 import NativeTransform
from cearoi_metric_v1 import gc_km
from world_model.completion import canonical_bytes
from world_model.lp_district_window import grid_window
from world_model.obligations import declared

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'mr27'))
from current_inputs import verify_inputs
sys.path.insert(0, str(HERE.parent/'tf27'))
from check_feeders import downhill, terminals


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def panel(folder):
    journal = folder/'journal'
    record = json.loads((journal/'commit-000001.json').read_bytes())
    assert hashlib.sha256(canonical_bytes(record['state'])).hexdigest() == record['signature']
    asset = journal/record['blob']['path']
    assert sha(asset) == record['blob']['sha256']
    with np.load(asset, allow_pickle=False) as data:
        return record['state'], {key:data[key] for key in data.files}


def verify(state, fields, native):
    box = state['native_bbox']
    assert state['system_bbox'] == box
    src = state['sources']
    def asset(name):
        ref = src[name]
        path = native/ref['path']
        assert sha(path) == ref['sha256']
        return path
    transform = NativeTransform.from_json(asset('transform'))
    part = asset('partition')
    lake = grid_window(part, 'lake_id', box)
    cls = grid_window(part, 'cls', box)
    with np.load(asset('basin_labels'), allow_pickle=False) as source:
        a,b,c,d=box
        source_mask = source['labels'][a:c,b:d] == state['native_label']
    np.testing.assert_array_equal(source_mask, fields['source_basin'])
    leg = state['ruled_leg']
    water = ((cls == 2) & (lake == leg['partition_lake_id'])) if leg['receiver_kind']=='lake' else ((cls==0)&(lake==0))
    np.testing.assert_array_equal(water, fields['receiving_water'])
    z = fields['drainage_elevation_m']
    native_route = fields['raw_route_yx']
    route = native_route - box[:2]
    index = np.ravel_multi_index(route.T, z.shape)
    wet = np.flatnonzero(np.isfinite(z) & water)
    np.testing.assert_array_equal(wet, index[-1:])
    np.testing.assert_array_equal(z.ravel()[index], fields['route_elevation_m'])
    assert np.all(np.diff(z.ravel()[index]) < 0)
    assert source_mask.ravel()[index[0]] and np.abs(route[-1]-route[-2]).sum() == 1
    finite = np.isfinite(z)
    assert (fields['admissible_plain'][finite & ~water]).all()
    assert (cls[finite & ~water] == 12).all()
    if 'rough_regions' in src:
        assert (grid_window(asset('rough_regions'),'region_id',box)[finite & ~water]==0).all()
        assert (grid_window(asset('ranges'),'range_id',box)[finite & ~water]==0).all()
    dest, _ = downhill(z, box, transform)
    np.testing.assert_array_equal(dest[index[:-1]], index[1:])
    assert np.all(terminals(dest)[finite.ravel()] == index[-1])
    length = gc_km(*transform.latlon(*native_route[:-1].T), *transform.latlon(*native_route[1:].T))
    np.testing.assert_allclose(np.r_[0.,length.cumsum()*1000], fields['chainage_m'], rtol=1e-12)
    expected = state['request']['receiver_stage_m']
    assert z.ravel()[index[-1]] == expected
    components, _ = label(water)
    witness = np.array(leg['ledger_point_yx']) - box[:2]
    assert components[tuple(witness)] == components[tuple(route[-1])] > 0
    return dict(basin=state['request']['basin'], native_label=state['native_label'],
                origin_yx=native_route[0].tolist(), receiving_yx=native_route[-1].tolist(),
                routed_km=float(length.sum()), finite_corridor_cells=int(finite.sum()), receiver_stage_m=expected,
                strictly_downhill_edges=len(index)-1, unexpected_terminal_cells=0)


def run(args):
    native = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=native)
    verify_inputs()
    qualified = args.out.parent.name.startswith('final_')
    folder = HERE/('extend_r1/out' if qualified else 'build_r1/out')
    report_path = folder/('EXTENDED.json' if qualified else 'BASINS.json')
    report = json.loads(report_path.read_bytes())
    results = []
    for index, row in enumerate(report['cases']):
        if row['status'] != 'PASS':
            continue
        folder_index = row.get('full_folder',str(index)+'f')[:-1]
        state, whole = panel(folder/(folder_index+'f'))
        result = verify(state,whole,native)
        assert row['basin'] == result['basin']
        for suffix in ('s','l'):
            sub, patch = panel(folder/(folder_index+suffix))
            a,b,c,d = np.array(sub['native_bbox'])-np.tile(state['native_bbox'][:2],2)
            for key in ('receiving_water','admissible_plain','drainage_elevation_m','source_basin'):
                np.testing.assert_array_equal(patch[key],whole[key][a:c,b:d],strict=True)
            np.testing.assert_array_equal(patch['raw_route_yx'],whole['raw_route_yx'],strict=True)
        results.append(result)
    assert results
    scope = ('Plain routes outside mapped ranges and rough-country provinces.' if qualified else
             'Initial plain-only corridors, with subsequent rough-country exclusions checked in the extension.')
    (args.out/'READBACK.json').write_text(json.dumps(dict(cases=results,source=sha(report_path),
        status='PASS', scope=scope), indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for k in ('root','out','work'):
        p.add_argument('--'+k,type=Path,required=True)
    args = p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
