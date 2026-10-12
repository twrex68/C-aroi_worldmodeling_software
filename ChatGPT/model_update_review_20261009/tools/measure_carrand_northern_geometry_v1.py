"""Actual registered full-tile geometry only; no source or terrain evolution."""
import ast
import hashlib
import sys
import time
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
sys.path.insert(0, str(ROOT/'v3_new_world/modeling/scripts'))
import cearoi_native_geom_v1 as G
import cearoi_metric_v1 as M


def worker(report, profile):
    cfg = load_json(profile)
    for key, ref in cfg['inputs'].items():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], key
    budget = load_json(ROOT/cfg['inputs']['budget']['path']); assert budget['passed']
    bbox = budget['actual_driver_tile_bbox']; shape = tuple(budget['actual_driver_tile_shape'])
    assert bbox == [104,1730,64,4828] and shape == (1626,4764)
    path = ROOT/cfg['inputs']['geometry_source']['path']; tree = ast.parse(path.read_text(encoding='utf-8'))
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'geom_from_affine')
    env = {'np': np}; exec(compile(ast.Module(body=[node], type_ignores=[]), str(path), 'exec'), env)
    nt = G.NativeTransform.from_json(ROOT/cfg['inputs']['registration']['path'])
    c0, cy, cx = nt.lat_affine(); J = nt.jacobian(); wh, ww = nt.world_shape
    ns = (2*M.WORLD_LAT_MAX/wh)*M.KM_PER_DEG; ew = (360./ww)*M.KM_PER_DEG
    start = time.perf_counter()
    latitude = c0+np.add.outer(cy*np.arange(bbox[0],bbox[1],dtype=np.float64), cx*np.arange(bbox[2],bbox[3],dtype=np.float64))
    geom = env['geom_from_affine'](J, ns, ew, latitude)
    construction_seconds = time.perf_counter()-start
    diagnostics = {}
    for key, value in geom.items():
        assert value.shape == shape and np.isfinite(value).all() and value.flags.c_contiguous
        diagnostics[key] = dict(dtype=value.dtype.str, shape=list(value.shape), bytes=value.nbytes,
            sha256=hashlib.sha256(memoryview(value).cast('B')).hexdigest(), minimum=float(value.min()), maximum=float(value.max()))
    len_y = float(np.median(np.hypot(geom['gyy'],geom['gxy'])))
    len_x = float(np.median(np.hypot(geom['gyx'],geom['gxx'])))
    fiso = len_y/max(len_x,1e-9)
    checks = dict(full_original_geometry_executed=True, whole_group_bbox_unchanged=True,
        finite_all_fields=True, correct_dtypes=all(v['dtype']==('<f8' if k=='area_km2' else '<f4') for k,v in diagnostics.items()),
        positive_area=bool((geom['area_km2']>0).all()), latitude_in_range=bool((np.abs(latitude)<=90).all()),
        returned_bytes_match_preflight=sum(v.nbytes for v in geom.values()) == 7746264*24)
    # Geometry is transient by the approved pilot plan. Save complete byte
    # fingerprints so a separate low-memory strip reconstruction can verify it.
    out = report.parent/'CARRAND_NORTHERN_GEOMETRY_v1.json'
    write_new_json(out, dict(passed=all(checks.values()), inputs=cfg['inputs'], execution=cfg['execution'], checks=checks,
        bbox=bbox, shape=list(shape), cells=7746264, geometry=diagnostics, lat_affine=[c0,cy,cx], jacobian=J.tolist(),
        ns_km=ns, ew_km_equator=ew, latitude_range=[float(latitude.min()),float(latitude.max())],
        len_y_km=len_y, len_x_km=len_x, fiso=fiso, iso_threshold=1.25,
        native_aspect_in_no_resample_band=bool(.8<fiso<1.25), geometry_construction_seconds=construction_seconds,
        geometry_persisted=False, terrain_arrays_modified=False, source_arrays_loaded=False, full_growth_launched=False,
        scope='Measured actual original full-tile geometry and aspect; transient geometry is fingerprinted for independent strip replay. This does not measure mandatory input/solver memory or perform terrain growth.'))
    write_new_json(report, dict(passed=all(checks.values()), control=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))
