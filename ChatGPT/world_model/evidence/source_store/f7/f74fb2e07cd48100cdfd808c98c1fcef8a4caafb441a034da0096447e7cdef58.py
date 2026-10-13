"""Evaluate original native geometry and independently replay every byte."""
import ast
import hashlib
import json
from types import SimpleNamespace
import sys
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v4 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for ref in cfg['inputs'].values(): bound(ref)
    prep = load_json(bound(cfg['inputs']['preparation']))
    assert prep['passed'] and prep['full_driver_prepared']
    box = prep['native_bbox']; shape = tuple(prep['native_shape'])
    assert shape == (box[1]-box[0], box[3]-box[2])
    sys.path.insert(0, str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_native_geom_v1 as G
    import cearoi_metric_v1 as M
    path = bound(cfg['inputs']['geometry_source']); tree = ast.parse(path.read_text(encoding='utf-8'))
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'geom_from_affine')
    env = {'np': np}; exec(compile(ast.Module(body=[node], type_ignores=[]), str(path), 'exec'), env)
    nt = G.NativeTransform.from_json(bound(cfg['inputs']['registration']))
    c0, cy, cx = nt.lat_affine(); J = nt.jacobian(); wh, ww = nt.world_shape
    ns = 2*M.WORLD_LAT_MAX/wh*M.KM_PER_DEG; equator = 360./ww*M.KM_PER_DEG
    latitude = c0+np.add.outer(cy*np.arange(box[0], box[1], dtype=np.float64), cx*np.arange(box[2], box[3], dtype=np.float64))
    geom = env['geom_from_affine'](J, ns, equator, latitude)
    diagnostics = {k: dict(dtype=v.dtype.str, shape=list(v.shape), bytes=v.nbytes,
                   sha256=hashlib.sha256(memoryview(v).cast('B')).hexdigest(), minimum=float(v.min()), maximum=float(v.max())) for k, v in geom.items()}
    len_y = float(np.median(np.hypot(geom['gyy'], geom['gxy'])))
    len_x = float(np.median(np.hypot(geom['gyx'], geom['gxx'])))
    fiso = len_y/max(len_x, 1e-9)
    checks = dict(actual_preparation_tile_used=True, all_fields_finite=all(np.isfinite(v).all() for v in geom.values()),
                  all_native_shapes_exact=all(v.shape == shape for v in geom.values()),
                  original_dtypes=all(v.dtype.str == ('<f8' if k == 'area_km2' else '<f4') for k, v in geom.items()),
                  positive_area=bool((geom['area_km2'] > 0).all()), latitude_in_range=bool((np.abs(latitude) <= 90).all()),
                  original_native_aspect_positive=fiso > 0)
    del geom
    sums = {k: hashlib.sha256() for k in diagnostics}
    mins = {k: np.inf for k in sums}; maxs = {k: -np.inf for k in sums}
    # Independent analytic strip oracle, preserving the inherited operation order.
    for y in range(box[0], box[1], 48):
        lat = c0+cy*np.arange(y, min(y+48, box[1]), dtype=np.float64)[:, None]+cx*np.arange(box[2], box[3], dtype=np.float64)[None, :]
        ew = equator*np.cos(np.radians(lat)); yy = np.full(ew.shape, ns*J[0, 0]); yx = np.full(ew.shape, ns*J[0, 1])
        xy = ew*J[1, 0]; xx = ew*J[1, 1]
        oracle = dict(gyy=yy.astype('f4'), gyx=yx.astype('f4'), gxy=xy.astype('f4'), gxx=xx.astype('f4'), area_km2=np.abs(yy*xx-yx*xy))
        for key, a in oracle.items():
            sums[key].update(memoryview(a).cast('B')); mins[key] = min(mins[key], float(a.min())); maxs[key] = max(maxs[key], float(a.max()))
    for key, ref in diagnostics.items():
        checks['independent_every_geometry_byte_'+key] = sums[key].hexdigest() == ref['sha256']
        checks['independent_geometry_extrema_'+key] = mins[key] == ref['minimum'] and maxs[key] == ref['maximum']
    driver_path=bound(cfg['inputs']['driver']);driver_ast=ast.parse(driver_path.read_text(encoding='utf-8'))
    plan_node=next(n for n in driver_ast.body if isinstance(n,ast.FunctionDef) and n.name=='_iso33_plan')
    plan_env=dict(np=np,json=json,E5=SimpleNamespace(geom_from_affine=env['geom_from_affine']),ISO_INV=.8,ISO33_CHUNK_PX=4000000)
    exec(compile(ast.Module(body=[plan_node],type_ignores=[]),str(driver_path),'exec'),plan_env)
    iso_plan=plan_env['_iso33_plan']((0,shape[0],0,shape[1]),(box[0],box[2]),(c0,cy,cx),J,(ns,equator),'fine')
    checks['original_planner_aspect_matches_every_cell_geometry']=iso_plan['fiso']==fiso
    if fiso >= 1.25 and shape[0] >= 16:
        branch='rows_up';model_shape=[max(8,int(round(shape[0]*fiso))),shape[1]]
    elif fiso >= 1.25 and shape[1] >= 16:
        branch='cols_down';model_shape=[shape[0],max(8,int(round(shape[1]/fiso)))]
    elif iso_plan['axis'] is not None:
        branch=iso_plan['axis'];model_shape=iso_plan['model_hw']
    else:
        branch='native';model_shape=list(shape)
    checks['inverse_plan_matches_original_thresholds']=iso_plan['axis']==('cols_up' if fiso<=.8 and shape[1]>=16 else 'rows_down' if fiso<=.8 and shape[0]>=16 else None)
    args=load_json(bound(cfg['inputs']['inherited_args']))['sheets']['lp']['driver']['args']
    checks['original_fine_mode_retained']=args[args.index('--iso-mode')+1]=='fine'

    memory = load_json(bound(cfg['inputs']['memory_witness']))
    lower = memory['retained_native_bytes_per_cell']*int(np.prod(shape))+memory['retained_model_bytes_per_cell']*int(np.prod(model_shape))
    dest = report.parent/'CARRAND_FIT_REGION_GEOMETRY_v2.json'
    write_new_json(dest, dict(passed=all(checks.values()), checks={k: bool(v) for k, v in checks.items()}, inputs=cfg['inputs'],
                   bbox=box, shape=list(shape), cells=int(np.prod(shape)), geometry=diagnostics,
                   lat_affine=[c0, cy, cx], jacobian=J.tolist(), ns_km=ns, ew_km_equator=equator,
                   latitude_range=[float(latitude.min()), float(latitude.max())], len_y_km=len_y, len_x_km=len_x, fiso=fiso,
                   branch=branch,original_inverse_plan=iso_plan,model_shape=model_shape, model_cells=int(np.prod(model_shape)),
                   inherited_pre_sediment_memory_lower_bound_bytes=lower,
                   model_checkpoint_float64_uncompressed_bytes=int(np.prod(model_shape))*8,
                   full_growth_memory_measured=False, geometry_persisted=False, terrain_grown=False,
                   scope='Actual native geometry evaluated and all five arrays independently replayed analytically in strips. Working shape follows the actual original fine-mode branch and original inverse planner. Memory number reuses the preserved allocation witness and is a lower bound, not a measured solver peak. Geometry is reproducible transient data with full byte fingerprints.'))
    write_new_json(report, dict(passed=all(checks.values()), control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
