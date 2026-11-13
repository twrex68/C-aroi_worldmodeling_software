"""Read-only real-unit authority and geometry registration; no new terrain.

REUSE CHECK: unit1_50m_support, unit1_preconditions, first_build_target
registration and production_geography_inventory/review supply retained data.
Geometry v3 supplies transforms; no routing or rasterization is rerun here.
The streaming reader bounds memory for the existing 267 MB S13 control file.
"""
from pathlib import Path
import argparse
import hashlib
import json
import math
import time
import numpy as np
import cearoi_s12_sheet_geom_v3 as G
import cearoi_metric_v1 as M

R = Path(__file__).resolve().parents[4]
B = R / 'ChatGPT/world_model/evidence/LP_R04_20261025'
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def ident(p):
    return dict(path=p.relative_to(R).as_posix(), sha256=sha(p))


def features(p):
    """Read the top-level feature array one object at a time, fail if cut off."""
    decoder = json.JSONDecoder()
    with p.open(encoding='utf-8-sig') as f:
        prefix = ''
        while '"features": [' not in prefix:
            chunk = f.read(65536)
            if not chunk:
                raise ValueError('Missing features array')
            prefix += chunk
            if len(prefix) > 1048576:
                raise ValueError('Unexpected control header')
        header, buffer = prefix.split('"features": [', 1)
        yield 'header', json.loads(header + '"features": []}')
        while True:
            buffer = buffer.lstrip()
            if buffer.startswith(','):
                buffer = buffer[1:].lstrip()
            if buffer.startswith(']'):
                return
            try:
                value, end = decoder.raw_decode(buffer)
            except json.JSONDecodeError:
                chunk = f.read(65536)
                if not chunk:
                    raise ValueError('Truncated feature array')
                buffer += chunk
                continue
            yield 'feature', value
            buffer = buffer[end:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(exist_ok=False)
    start = time.perf_counter()
    support = B / 'unit1_50m_support_20261111/out/read_support.npz'
    srp = support.with_name('READBACK.json'); sr = read(srp)
    gr = B / 'production_geography_review_20261103/READBACK.json'
    gp = gr.with_name('native_inventory.npz'); g = read(gr)
    assert sha(support) == sr['payload_sha256']
    assert sha(gp) == g['inventory_sha256']
    sources = {}
    for rel, expected in (g['source_hashes'] | g['extra_source_hashes']).items():
        p = Path(rel)
        actual = sha(p)
        assert actual == expected, str(p)
        sources[p.relative_to(R).as_posix()] = actual
    f = sr['frame']; native = G.sheet_geom('lp'); fine = G.sheet_geom('lp', frame=f)
    h, w = f['H'], f['W']
    corners = np.array([[-.5, -.5], [-.5, w-.5], [h-.5, w-.5], [h-.5, -.5]])
    lat, lon = fine.latlon(corners[:, 0], corners[:, 1])
    ny, nx = native.inverse(lat, lon)
    bounds = [math.floor(ny.min()), math.floor(ny.max())+2,
              math.floor(nx.min()), math.floor(nx.max())+2]
    with np.load(gp, allow_pickle=False) as d:
        oy, ox = d['origin_yx'].tolist(); ih, iw = d['height_m'].shape
        y0, y1, x0, x1 = bounds
        assert oy <= y0 < y1 <= oy+ih and ox <= x0 < x1 <= ox+iw
        sl = np.s_[y0-oy:y1-oy, x0-ox:x1-ox]
        fields = ('protect', 'source_cls', 'source_selected_water', 'source_water_feature_id',
                  'source_design_fixed', 'source_fixed_bank', 'source_valley_active',
                  'source_bank_active', 'pass_col', 'canyon_trunk', 'lone_target',
                  'partition_lake_id', 'partition_valley_id', 'partition_corridor_id',
                  'partition_canyon_id', 'partition_lone_id', 'partition_hill_id',
                  'partition_range_id', 'legacy_protection_bits', 'district', 'instance')
        census = {}; missing = []
        for key in fields:
            if key not in d.files:
                missing.append(key); continue
            values, counts = np.unique(d[key][sl], return_counts=True)
            census[key] = {str(v.item()): int(n) for v, n in zip(values, counts)}
    with np.load(support, allow_pickle=False) as d:
        counts = {k: int(np.count_nonzero(d[k])) for k in
                  ('valid', 'authored_protected', 'water', 'native_basin_locator')}
        anchor_height = float(d['baseline_m'][tuple(f['anchor_yx'])])
    parent = B / 'tributary_inventory_20261031_v3/TRIBUTARY.json'; p = read(parent)
    receiving = B / 'holistic_receiving_qualification_20261102/READBACK.json'; q = read(receiving)
    target = B / 'first_build_target_registration_20261109/READBACK.json'; t = read(target)
    image = R / t['image']; assert sha(image) == t['image_sha256']
    assert sha(target.with_name('registration.npz')) == t['payload_sha256']
    assert t['terminal_shares_region_with'] == ['Palan Sea']
    path = np.array(q['representative_native_path_yxz'])
    la, lo = native.latlon(path[:, 0], path[:, 1]); fy, fx = fine.inverse(la, lo)
    inside = (fy >= -.5) & (fy <= h-.5) & (fx >= -.5) & (fx <= w-.5)
    ala, alo = f['anchor_latlon']; any_, anx = native.inverse(ala, alo)
    cut = p['cut_yx']; cla, clo = native.latlon(*cut)
    separation = float(M.gc_km(np.array([ala]), np.array([alo]), np.array([cla]), np.array([clo]))[0])
    terminal_distance = float(M.gc_km(np.array([ala]), np.array([alo]), la[-1:], lo[-1:])[0])
    assert np.allclose([la[-1], lo[-1]], t['terminal']['lat_lon'], atol=1e-10, rtol=0)
    terminal_inside = bool(inside[-1])
    extent = dict(lat_range=[float(lat.min()), float(lat.max())],
                  lon_range=[float(lon.min()), float(lon.max())],
                  native_stencil_bbox_yxyx=bounds, native_stencil_cells=(y1-y0)*(x1-x0))
    fjord = R / 'Review/overlays and ai output/S13_compositions/control_LPF-b1_full.json'
    feature_count = 0; coordinate_keys = {}; unknown = []; candidates = []
    min_y, max_y, min_x, max_x = math.inf, -math.inf, math.inf, -math.inf
    # A generous 50 km screen is a diagnostic collar, not a feature boundary.
    nstep = native.step_at(float(any_), float(anx))
    collar = 50. / min(nstep)
    for kind, item in features(fjord):
        if kind == 'header':
            header = item; continue
        feature_count += 1
        coords = []
        for key, value in item.items():
            if key.endswith('_native') and isinstance(value, list):
                coordinate_keys[key] = coordinate_keys.get(key, 0) + 1
                if value and all(isinstance(v, dict) and 'y' in v and 'x' in v for v in value):
                    coords.extend((float(v['y']), float(v['x'])) for v in value)
                elif value:
                    unknown.append(dict(id=item.get('id'), key=key))
        if not coords:
            unknown.append(dict(id=item.get('id'), reason='no recognized native coordinates'))
            continue
        c = np.asarray(coords); cy0, cx0 = c.min(axis=0); cy1, cx1 = c.max(axis=0)
        min_y, max_y, min_x, max_x = min(min_y, cy0), max(max_y, cy1), min(min_x, cx0), max(max_x, cx1)
        if not (cy1+collar < y0 or cy0-collar > y1 or cx1+collar < x0 or cx0-collar > x1):
            candidates.append(item['id'])
    pcpath = B / 'unit1_preconditions_20261109/READBACK.json'; pc = read(pcpath)
    rim = next(v for v in g['protected_components'] if v['cells'] == 1168)
    rb = rim['bbox_yxyx']
    rim_disjoint = rb[1] < y0 or rb[0] > y1 or rb[3] < x0 or rb[2] > x1
    rows = np.arange(h, dtype=float)
    steps = fine.geom_grid(rows, np.array([0.]))
    dy = np.hypot(steps['gyy'], steps['gyx']) * 1000
    dx = np.hypot(steps['gxy'], steps['gxx']) * 1000
    component = read(B / 'dcr12/candidate_r6_owner.result.json')
    ratio = h*w/65536
    report = dict(schema='real-unit-authority-registration-v1',
        status='REGISTERED_EVIDENCE_NOT_EXECUTION_PROFILE',
        inputs={k: ident(v) for k, v in dict(support=support, support_receipt=srp,
            geography=gp, geography_receipt=gr, parent=parent, receiving=receiving,
            target=target, target_image=image, fjord=fjord, preconditions=pcpath).items()},
        source_hashes=sources, frame=f, extent=extent, saved_mask_counts=counts,
        native_control_census=census, missing_native_fields=missing,
        authority=dict(earth_course_is_authored=False, coarse_receiver_is_authored=False,
            locator_is_fixed_divide=False, accepted_anchor_retained=True,
            absent_raster_flags_prove_no_authored_feature=False),
        anchor=dict(lat_lon=[ala, alo], native_yx=[float(any_), float(anx)],
            fine_yx=f['anchor_yx'], retained_height_m=anchor_height,
            accepted_height_m=sr['retained_physical_anchor_height_m'],
            parent_basin_cut_native_yx=cut, anchor_to_parent_cut_km=separation,
            anchor_is_parent_basin_cut=bool(np.allclose([any_, anx], cut, atol=1e-7, rtol=0))),
        receiving=dict(name='Palan Sea', name_registered=True, shore_in_support=terminal_inside,
            terminal_native_yx=path[-1, :2].tolist(), terminal_lat_lon=[float(la[-1]), float(lo[-1])],
            terminal_height_m=float(path[-1, 2]), terminal_fine_yx=[float(fy[-1]), float(fx[-1])],
            anchor_to_terminal_km=terminal_distance, coarse_path_nodes=len(path),
            coarse_path_nodes_in_support=int(inside.sum()),
            fine_shore_bound=False, full_downstream_course_bound=False),
        authored_screen=dict(fjord_feature_count=feature_count, coordinate_keys=coordinate_keys,
            feature_coordinate_bbox_yxyx=[min_y, max_y, min_x, max_x],
            diagnostic_collar_km=50., candidates_with_collar=candidates,
            unrecognized_geometry=unknown, header_window=header['window'],
            rift_rim_disjoint=rim_disjoint, rift_rim_bbox=rb,
            r138_previous_check=pc['p3'],
            interpretation='This screen does not declare absent drawing/ruling features from empty raster flags.'),
        scaling=dict(cells=h*w, component_cells=65536, component_cap=262144,
            compared_to_component=ratio, compared_to_cap=h*w/262144,
            cardinal_dx_m=[float(dx.min()), float(dx.max())],
            cardinal_dy_m=[float(dy.min()), float(dy.max())],
            float32_field_bytes=h*w*4, four_float64_metric_fields_bytes=h*w*32,
            component_owner_seconds=component['elapsed_seconds'],
            component_peak_bytes=component['accounting']['reported_peak_job_memory_bytes'],
            linear_time_diagnostic_seconds=ratio*component['elapsed_seconds'],
            linear_memory_diagnostic_bytes=ratio*component['accounting']['reported_peak_job_memory_bytes'],
            diagnostic_is_measured_full_unit_bound=False),
        editable_domain_bound=False, real_unit_generated=False, terrain_attempts=0, layouts=0,
        elapsed_seconds=time.perf_counter()-start)
    (a.out/'REGISTRATION.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(dict(status=report['status'], masks=counts, anchor=report['anchor'],
        receiving=report['receiving'], fjord_features=feature_count,
        fjord_candidates=candidates, unknown_geometry=len(unknown), scaling=report['scaling'])))


if __name__ == '__main__':
    main()
