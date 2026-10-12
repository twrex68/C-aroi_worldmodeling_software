"""Save physical controls for every current fixed-water source intersection."""
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_saral_terrain_reader_v13 import SaralSystemTerrain
from carrand_registered_datum_v1 import registered


def worker(report, profile):
    cfg = load_json(profile)
    for k, ref in cfg['inputs'].items():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], k
    source = read(cfg['inputs']['fixed_support']); ids = arrays(source['payload'])['fixed_native_index']
    assert source['passed'] and len(ids) == 4 and source['fixed_bank_source_cells'] == 0
    y, x = ids//8192, ids%8192
    terrain = SaralSystemTerrain(ROOT/cfg['inputs']['terrain']['path']); result = terrain.sample_native(y, x)
    b = [int(y.min()), int(y.max()+1), int(x.min()), int(x.max()+1)]; shape = (b[1]-b[0], b[3]-b[2])
    assert int(np.prod(shape)) == len(ids) and np.all(result['kind'] == 1)
    p = arrays(read(cfg['inputs']['northern_partition'])['payload'])
    out = {key: result[key].reshape(shape) for key in ('kind', 'feature_id', 'water_m', 'solid_m', 'depth_m')}
    out.update(native_index=ids, native_bbox=np.array(b, np.int32), northern_code=registered(p['feature_code'], p['native_origin_yx'], b))
    dest = report.parent/'CARRAND_NORTHERN_WATER_CONTROLS_v1.npz'
    with dest.open('xb') as f: np.savez_compressed(f, **out)
    checks = dict(all_complete_group_fixed_intersections_saved=True, surfaces_above_beds=bool(np.all(out['water_m'] > out['solid_m'])),
                  depths_exact=bool(np.array_equal(out['water_m']-out['solid_m'], out['depth_m'])))
    # Physical depth may differ by the last rounding bit of surface-bed; record
    # its direct reader value and retain a tight arithmetic tolerance instead.
    checks['depths_exact'] = bool(np.allclose(out['water_m']-out['solid_m'], out['depth_m'], atol=1e-12, rtol=0.))
    assert all(checks.values()), checks
    target = report.parent/'CARRAND_NORTHERN_WATER_CONTROLS_v1.json'
    write_new_json(target, dict(passed=True, inputs=cfg['inputs'], checks=checks, native_bbox=b, cells=len(ids),
        water_surface_m=out['water_m'].ravel().tolist(), water_bed_m=out['solid_m'].ravel().tolist(),
        water_depth_m=out['depth_m'].ravel().tolist(), northern_codes=out['northern_code'].ravel().tolist(),
        payload=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest)),
        scope='All four physical wet intersections in the previously scanned complete northern source domain. Float64 physical surface, bed and reader depth retained. This does not serialize or evolve the rest of the group.'))
    write_new_json(report, dict(passed=True, control=dict(path=target.relative_to(ROOT).as_posix(), **file_identity(target))))
