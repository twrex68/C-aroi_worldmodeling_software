"""Measure exact tile geometry and source-defined memory lower bounds, safely.

No full tile geometry or growth allocation is attempted. The real geometry
function is traced on two tiny grids to count distinct live ndarray storage.
"""
import ast
import ctypes
import sys
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from adopt_saral_feature_cuts_v2 import read, arrays
sys.path.insert(0, str(ROOT/'v3_new_world/modeling/scripts'))
import cearoi_native_geom_v1 as G
import cearoi_metric_v1 as M


class MemoryStatus(ctypes.Structure):
    _fields_ = [('length', ctypes.c_ulong), ('load', ctypes.c_ulong),
                ('total_physical', ctypes.c_ulonglong), ('available_physical', ctypes.c_ulonglong),
                ('total_pagefile', ctypes.c_ulonglong), ('available_pagefile', ctypes.c_ulonglong),
                ('total_virtual', ctypes.c_ulonglong), ('available_virtual', ctypes.c_ulonglong), ('available_extended', ctypes.c_ulonglong)]


def worker(report, profile):
    cfg = load_json(profile)
    for k, ref in cfg['inputs'].items():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], k
    manifest = read(cfg['inputs']['source_manifest']); plan = read(manifest['inputs']['plan']); group = read(plan['inputs']['group'])
    a = arrays(group['payload']); b = group['native_bbox']
    mask = np.unpackbits(a['packed_target_growth_domain'], axis=1, bitorder='little')[:, :b[3]-b[2]].astype(bool); del a
    y = np.flatnonzero(mask.any(1)); x = np.flatnonzero(mask.any(0))
    ownbox = [int(y[0]+b[0]), int(y[-1]+b[0]+1), int(x[0]+b[2]), int(x[-1]+b[2]+1)]
    assert int(mask.sum()) == manifest['complete_movable_source_cells']; del mask
    path = ROOT/cfg['inputs']['driver']['path']; tree = ast.parse(path.read_text(encoding='utf-8'))
    constants = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id in ('BUFFER_PX','GROUP_PX','SMALL_PX','BUCKET_PX'):
            constants[node.targets[0].id] = ast.literal_eval(node.value)
    tile = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'make_tiles')
    expressions = [ast.unparse(n) for n in ast.walk(tile) if isinstance(n, ast.Assign)]
    assert any("max(0, y0 - BUFFER_PX)" in s and "min(W, x1 + BUFFER_PX)" in s for s in expressions)
    h, w = 7572, 8192; pad = constants['BUFFER_PX']
    bbox = [max(0, ownbox[0]-pad), min(h, ownbox[1]+pad), max(0, ownbox[2]-pad), min(w, ownbox[3]+pad)]
    shape = (bbox[1]-bbox[0], bbox[3]-bbox[2]); n = int(np.prod(shape))
    assert shape[0] > constants['SMALL_PX'] or shape[1] > constants['SMALL_PX']
    # Exact original geometry body; no import of the numerical engine/JIT.
    geom_path = ROOT/cfg['inputs']['geometry_source']['path']; gt = ast.parse(geom_path.read_text(encoding='utf-8'))
    node = next(n for n in gt.body if isinstance(n, ast.FunctionDef) and n.name == 'geom_from_affine')
    env = {'np': np}; exec(compile(ast.Module(body=[node], type_ignores=[]), str(geom_path), 'exec'), env)
    geom = env['geom_from_affine']; nt = G.NativeTransform.from_json(ROOT/cfg['inputs']['registration']['path'])
    c0, cy, cx = nt.lat_affine(); J = nt.jacobian(); wh, ww = nt.world_shape
    ns = (2*M.WORLD_LAT_MAX/wh)*M.KM_PER_DEG; ew = (360./ww)*M.KM_PER_DEG
    samples = []
    for sh in ((3,5),(7,11)):
        latitude = c0+np.add.outer(cy*np.arange(bbox[0], bbox[0]+sh[0]), cx*np.arange(bbox[2], bbox[2]+sh[1]))
        live = []
        def trace(frame, event, arg):
            if frame.f_code is geom.__code__ and event == 'return':
                roots = {}; names = {}
                for name, value in list(frame.f_locals.items())+[(f'return.{key}', value) for key, value in arg.items()]:
                    if isinstance(value, np.ndarray) and value.shape == sh:
                        root = value
                        while isinstance(root.base, np.ndarray): root = root.base
                        roots[id(root)] = root; names.setdefault(id(root), []).append(name)
                live.extend(dict(names=names[key], dtype=value.dtype.str, bytes=value.nbytes) for key, value in roots.items())
            return trace
        old = sys.gettrace(); sys.settrace(trace)
        try: result = geom(J, ns, ew, latitude)
        finally: sys.settrace(old)
        returned = sum(v.nbytes for v in result.values()); total = sum(v['bytes'] for v in live)
        samples.append(dict(shape=sh, live_arrays=live, live_bytes_per_cell=total/int(np.prod(sh)), returned_bytes_per_cell=returned/int(np.prod(sh))))
    assert samples[0]['live_bytes_per_cell'] == samples[1]['live_bytes_per_cell'] == 72.
    assert samples[0]['returned_bytes_per_cell'] == samples[1]['returned_bytes_per_cell'] == 24.
    # Conservative mandatory job inputs only; omit trunk, current fixed-control
    # arrays, source-parent copies, runtime, prepared copies, engine and fits.
    input_fields = dict(zs=4, km=4, dmf=4, u=4, accf=4, own=1, outl=1, cls=1)
    retained = n*(sum(input_fields.values())+24); geometry_phase = n*(sum(input_fields.values())+72)
    policy = read(cfg['inputs']['policy'])['limits']
    status = MemoryStatus(); status.length = ctypes.sizeof(status)
    success = bool(ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)))
    host = {k:int(getattr(status,k)) for k in ('load','total_physical','available_physical','total_pagefile','available_pagefile')} if success else None
    checks = dict(complete_group_count_matches_manifest=True, actual_driver_buffer_constant=pad == 24,
        one_large_connected_driver_tile=True, live_geometry_footprint_linear=True,
        mandatory_input_and_returned_geometry_alone_exceed_cap=retained > policy['memory_bytes'],
        pre_growth_geometry_phase_alone_exceeds_cap=geometry_phase > policy['memory_bytes'])
    out = report.parent/'CARRAND_NORTHERN_DRIVER_BUDGET_v1.json'
    write_new_json(out, dict(passed=all(checks.values()), inputs=cfg['inputs'], checks=checks, constants=constants,
        source_own_bbox=ownbox, actual_driver_tile_bbox=bbox, actual_driver_tile_shape=shape, driver_tile_cells=n,
        movable_source_cells=manifest['complete_movable_source_cells'], tiny_geometry_samples=samples,
        mandatory_input_bytes_per_cell=input_fields, retained_inputs_and_geometry_lower_bound_bytes=retained,
        pre_growth_geometry_live_lower_bound_bytes=geometry_phase, retained_lower_bound_mib=retained/1048576.,
        pre_growth_lower_bound_mib=geometry_phase/1048576., current_limits=policy, host_memory_observation=host,
        full_tile_growth_launched=False, proposed_larger_limits_authorized=False,
        exclusions=['Python/NumPy/Numba runtime','SARAL prepared/fixed arrays','geometry expression temporaries','isotropic resampling','erosion engine arrays','whole fits and checkpoint compression'],
        scope='Exact whole-group tile bbox and conservative source-defined memory lower bounds. Tiny calls execute the actual geometry function and trace distinct live storage; this is not a measured full-job peak or permission to increase limits. Under the current cap, the unchanged whole-tile driver cannot reach growth.'))
    write_new_json(report, dict(passed=all(checks.values()), control=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))
