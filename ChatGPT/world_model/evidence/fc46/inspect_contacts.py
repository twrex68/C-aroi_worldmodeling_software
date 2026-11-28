"""Inspect four residual contacts using published controls and in-memory replay."""
import os
from pathlib import Path
import sys

import numpy as np
import rasterio
from rasterio.transform import from_origin
from rasterio.windows import Window
from scipy import ndimage as nd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'fa33'))

from build import APPROVED, HALO, MASTER, NO, SIZE, STORE, previous, tile
from faces import DIRECTIONS, fit_faces, towards_face
from fine import FineGeography, constrain
from regional_support import CHARTS, shelf
from sites import dispatch, save, signed_profiles, verify_production_inputs
from chart import inverse, project
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


def signed(path, release):
    ident = file_identity(STORE / path)
    assert ident == load_json(STORE / release)['files'][path], path
    return ident


def inspect_call(function, names, *args, **kwargs):
    record = {}

    def capture(frame, event, value):
        if event == 'return':
            local = frame.f_locals
            record.update((name, local[name]) for name in names if name in local)
        return capture

    def match(frame, event, value):
        if event == 'call' and frame.f_code is function.__code__:
            frame.f_trace_lines = False
            return capture
        return None

    old = sys.gettrace()
    try:
        sys.settrace(match)
        answer = function(*args, **kwargs)
    finally:
        sys.settrace(old)
    return answer, record


def signed_feature(p, site):
    i = int(site['slot'])
    j = int(p['parent_index'][i])
    a, b = p['feature_offsets'][i:i + 2]
    assert str(p['feature_id'][i]) == site['branch'] and str(p['feature_id'][j]) == site['parent']
    wet = p['floor_m'][a:b] < -.01
    return dict(branch=site['branch'], parent=site['parent'], plate=int(p['plate'][i]),
                role=int(p['source_role'][i]), parent_role=int(p['source_role'][j]),
                stage_m=float(p['stage_m'][i]), parent_stage_m=float(p['stage_m'][j]),
                parent_station_m=float(p['parent_station_m'][i]),
                native_yx=p['native_yx'][a].tolist(), end_native_yx=p['native_yx'][b-1].tolist(),
                junction_bed_m=float(p['floor_m'][a]), endpoint_floor_m=float(p['floor_m'][b-1]),
                station_count=int(b-a), wet_stations=int(wet.sum()),
                width_m=[float(p['width_m'][a]), float(p['width_m'][b-1])])


def shore_preview(raw, published_gap, detailed):
    data = raw['data']
    c = raw['center']
    wet = raw['wet']
    labels, _ = nd.label(wet)
    offshore = wet & raw['native_sea'] & (raw['sea'] > 0.)
    # Use the exterior class, independent of candidate numerical coverage.
    exterior = np.unique(labels[offshore])
    roots = np.isin(labels[c], exterior[exterior > 0])
    gaps = detailed & (data[0] == NO)
    reinstated = published_gap & ~gaps
    wet_additions = reinstated & (data[1] != NO)
    gap_points = np.argwhere(gaps)
    old_labels = np.unique(labels[raw['oldwet']])
    baseline_roots = np.isin(labels[c], old_labels[old_labels > 0])
    return dict(held_candidate_gap_cells=int(gaps.sum()),
                held_gap_row_col_extent=[gap_points.min(axis=0).tolist(),
                    gap_points.max(axis=0).tolist()] if gap_points.size else [],
                held_gap_source_component_count=int(len(np.unique(labels[c][gaps & wet[c]]))),
                held_gap_raw_wet=int((gaps & wet[c]).sum()),
                held_gap_raw_dry=int((gaps & ~wet[c]).sum()),
                held_gap_already_exterior_connected=int((gaps & roots).sum()),
                held_gap_masked_by_missing_numerical_exit=int((gaps & raw['unsupported']).sum()),
                held_gap_excluded_by_export_mask=int((gaps & ~raw['use'][c]).sum()),
                held_gap_unclassified_at_native_sea=int((gaps & raw['native_sea'][c]).sum()),
                accumulated_dry_wall_cells=int(raw['fresh_land'].sum()),
                installed_gap_held_candidate_wet=int(wet_additions.sum()),
                installed_gap_held_candidate_wet_bed_m=extent(data[0, wet_additions]),
                installed_gap_held_candidate_water_stage_m=extent(data[1, wet_additions]),
                installed_gap_held_candidate_dry=int((reinstated & (data[1] == NO)).sum()),
                raw_gap_bed_m=extent(raw['refined'][c][gaps]),
                published_gap_raw_wet=int((published_gap & wet[c]).sum()),
                published_gap_raw_dry=int((published_gap & ~wet[c]).sum()),
                installed_gap_held_candidate_wet_unrooted=int(
                    (wet_additions & ~roots).sum()),
                installed_gap_held_candidate_wet_without_old_or_exterior_root=int(
                    (wet_additions & ~roots & ~baseline_roots).sum()),
                exact_inherited_cells=int((raw['protected'][c] | raw['immutable'][c]).sum()),
                locked_profile_pin_cells=int(raw['anchor'][c].sum()))


def extent(values):
    return [float(values.min()), float(values.max())] if values.size else []


def corner_preview(geo, master, ref, item, active, candidate):
    key = tuple(item['tile'])
    data, aff, metrics, masks = candidate
    support = {}
    for side, dy, dx in DIRECTIONS:
        neighbour = active.get((key[0] + dy, key[1] + dx))
        if not neighbour:
            continue
        path = neighbour['terrain']
        ident = signed(path, neighbour['release'])
        assert ident == neighbour['identity']
        support[side] = dict(branch=neighbour['branch'], tile=neighbour['tile'],
                             terrain=path, identity=ident, release=neighbour['release'])
    (result, why), step = inspect_call(
        fit_faces, ('side', 'locked', 'hard', 'ghost', 'target', 'evidence'),
        geo, master, ref, key, active, data, aff, metrics, masks)
    assert result is None and why == 'Shared corner needs a multiway rock and water fit', why
    side = step['side']
    ghost, tied = step['ghost'][:, :, :8], step['target'][:, :, :8]
    locked = towards_face(step['locked'], side)[:, :8]
    co = step['hard'][:, :8] & ~locked
    different = co & (ghost[0] != tied[0])
    comparable = different & (ghost[0] != NO) & (tied[0] != NO)
    stage = comparable & (ghost[1] != tied[1])
    where = np.argwhere(different)
    return dict(guard=why, checked_neighbours=support, first_fitted=list(step['evidence']),
                incoming_face=side, corner_samples=int(co.sum()),
                differing_unlocked_bed_samples=int(different.sum()),
                known_on_both_continuations=int(comparable.sum()),
                known_data_footprint_differences=int((different & ~comparable).sum()),
                stage_class_disagreements=int(stage.sum()),
                unsigned_corner_bed_difference_m=extent(abs(ghost[0, comparable] - tied[0, comparable])),
                touched_along_and_inward_50m_indices=[where.min(axis=0).tolist(), where.max(axis=0).tolist()],
                fixed_existing_bed_cells=int(masks['fixed'].sum()),
                signed_pin_cells=int(masks['drawn_pins'].sum()))


def protected_preview(geo, master, mosaic, aff, detailed, gap):
    size = SIZE + 2 * HALO
    pair_shape = (size, size)
    # Translate grid indices, then offset by half a native raster sample.
    padded = from_origin(aff.c - HALO * 50., aff.f + HALO * 50., 50., 50.)
    rr, cc = np.indices(pair_shape, dtype='float64')
    x, y = padded.c + (cc + .5) * 50., padded.f - (rr + .5) * 50.
    lat, lon = inverse(-y/50., x/50.)
    ny = (lat - geo.origin[0]) / geo.step[0]
    nx = (lon - geo.origin[1]) / geo.step[1]
    iy = np.clip(np.floor(ny + .5).astype(int), 0, geo.cls.shape[0] - 1)
    ix = np.clip(np.floor(nx + .5).astype(int), 0, geo.cls.shape[1] - 1)
    sl = np.s_[HALO:HALO+SIZE, HALO:HALO+SIZE]
    counts = {}

    def measure(name, mask):
        center = mask[sl]
        counts[name] = dict(complete_halo=int(mask.sum()), core=int(center.sum()),
                            detailed_core=int((center & detailed).sum()),
                            current_gap=int((center & gap).sum()))

    measure('freshwater_lake_id', geo.lake[iy, ix] > 0)
    measure('freshwater_native_class_2_or_3', np.isin(geo.cls[iy, ix], [2, 3]))
    measure('cargo', np.isin(iy*8192 + ix, geo.cargo))
    for index, (low_y, low_x, high_y, high_x) in enumerate(geo.special, 1):
        measure(f'R13_{index}_circled_review_rectangle',
                (low_y <= ny) & (ny <= high_y) & (low_x <= nx) & (nx <= high_x))
    release = 'releases/r13-revised-shore-and-trough-2.json'
    products = load_json(STORE / release)['summary']['products']
    identities = {name: signed(path, release) for name, path in products.items()}
    meta = load_json(STORE / products['restart'])
    with np.load(STORE / products['native'], allow_pickle=False) as source:
        origin = source['origin_yx'].astype(int)
        wet = source['wet']
        changed = source['changed']
        classes = source['source_class']
        assert int((wet & changed).sum()) == meta['native_blocker_cells_cleared']
        assert int((~wet & changed).sum()) == meta['native_shore_cells_restored']
        yy, xx = iy - origin[0], ix - origin[1]
        inside = (0 <= yy) & (yy < wet.shape[0]) & (0 <= xx) & (xx < wet.shape[1])
        lookup = np.clip(yy, 0, wet.shape[0]-1), np.clip(xx, 0, wet.shape[1]-1)
        np.testing.assert_array_equal(classes[lookup][inside], geo.cls[iy, ix][inside])
        measure('R13_2_signed_native_wet', inside & wet[lookup])
        measure('R13_2_signed_native_dry', inside & ~wet[lookup])
        cleared = inside & changed[lookup] & wet[lookup]
        measure('R13_2_signed_native_blocker_cleared', cleared)
        measure('R13_2_signed_native_bank_restored', inside & changed[lookup] & ~wet[lookup])
    installed = previous(mosaic, padded, pair_shape)
    baseline = previous(master, padded, pair_shape)
    warped = shelf(STORE, padded, pair_shape, master.crs)
    measure('exact_250m_shelf_display_support', warped[0] != NO)
    measure('installed_numeric_land', (installed[0] != NO) & (installed[1] == NO))
    measure('installed_numeric_water', installed[1] != NO)
    measure('inherited_numeric_land', (baseline[0] != NO) & (baseline[1] == NO))
    measure('inherited_numeric_water', baseline[1] != NO)
    release_gis = 'releases/fjords-integrated-gis-c7337ef845d11d.json'
    terrain_gis = Path(MASTER).parent.as_posix()
    local_sources = {}
    for name in ('mouth', 'shelf'):
        source_path = terrain_gis + '/R13-2-' + name + '.tif'
        ident = signed(source_path, release_gis)
        with rasterio.open(STORE / source_path) as source:
            assert source.crs == mosaic.crs
            assert source.res == mosaic.res
            v = previous(source, padded, pair_shape)
        finite = v[0] != NO
        assert (v[1, finite] == 0.).all()
        measured_mask = f'R13_2_installed_{name}_nonmasked'
        measure(measured_mask, finite)
        agree = np.all(v == installed, axis=0)
        local_sources[name] = dict(asset=source_path, identity=ident,
                                   exact_pairs_in_halo=int((finite & agree).sum()),
                                   other_layer_pairs_in_halo=int((finite & ~agree).sum()),
                                   old_land_gap_that_is_exact_wet=int(
                                       (cleared[sl] & gap & finite[sl] & agree[sl]).sum()))
    yy, xx, _ = project(*geo.tf.latlon(*meta['face_native_yx']))
    row, col = mosaic.index(xx*50., -yy*50.)
    sill_context = Window(col-60, row-60, 121, 121)
    data = mosaic.read(window=sill_context)
    old = master.read(window=sill_context)
    np.testing.assert_array_equal(data, old)
    np.testing.assert_array_equal(data[:, 60, 60], [-170., 0.])
    shelf_release, shelf_source = CHARTS[1]
    return dict(protect=counts, native_revised_window=meta['native_revised_window_yxyx'],
                revisions=dict(cleared=meta['native_blocker_cells_cleared'],
                               restored=meta['native_shore_cells_restored']),
                revised_assets=products, revised_asset_identities=identities,
                installed_GIS_sources=local_sources,
                revised_shore_source_sha256=meta['shore_source_sha256'],
                mouth_source_50m_pairs=meta['mouth_50m_bed_samples'],
                inner_shelf_source_250m_pairs=meta['shelf_250m_bed_samples'],
                shelf_break_250m_asset=shelf_source, shelf_break_release=shelf_release,
                shelf_break_asset_identity=signed(shelf_source, shelf_release),
                sill_native_yx=meta['face_native_yx'], exact_sill_bed_and_stage_m=data[:, 60, 60].tolist(),
                exact_sill_context_pairs=int(sill_context.width*sill_context.height),
                inland_fall_m_per_km=meta['engineering']['inland_fall_m_per_km'],
                shelf_fall_m_per_km=meta['engineering']['inner_shelf_fall_m_per_km'])


def run(a):
    root = Path(os.environ['CEAROI_ROOT'])
    lookups = load_json(HERE / 'LOOKUPS.json')
    for location in lookups:
        declared.require_inside('lp', location['bounds'], root=root)
    registry = declared.record()['registry_sha256']
    fa34 = HERE.parent / 'fa34'
    pin = load_json(fa34 / 'check_r38/out/CHECK.json')
    owner = load_json(fa34 / 'check_r38_owner.result.json')
    assert owner['exit_code'] == owner['accounting']['active_processes'] == 0
    assert pin['plots'] == 831 and pin['registry'] == registry
    assert pin['status'] == 'PASS' and pin['all_tiles_verified'] and pin['reference_verified']
    for path in (pin['queue'], pin['vrt'], pin['ordinary_screen']):
        signed(path, pin['release'])
    queue = load_json(STORE / pin['queue'])
    active = {tuple(rec['tile']): rec for rec in queue['completed']}
    deferred = {tuple(rec['tile']): rec for rec in queue['deferred']}
    installed = load_json(HERE.parent / 'fm44/assemble_r3/out/ASSEMBLY.json')
    map_file = installed['polar_vrt']
    signed(map_file, installed['release'])
    site_plan = load_json(HERE.parent / 'fa33/sites_r2/out/SITES.json')
    verify_production_inputs(site_plan)
    sites = {row['branch'].removeprefix('LP_branch_'): row for row in site_plan['queue']}
    profiles = signed_profiles()
    geo = FineGeography(root, profiles)
    ref_path = Path(load_json(APPROVED)['terrain'])
    results = {}
    with rasterio.open(STORE / MASTER) as master, rasterio.open(ref_path) as ref, \
            rasterio.open(STORE / map_file) as displayed, rasterio.open(STORE / pin['vrt']) as latest:
        for location in lookups:
            branch, key = location['branch'], tuple(location['tile'])
            print(branch, flush=True)
            aff = from_origin(key[1]*SIZE*50., -key[0]*SIZE*50., 50., 50.)
            shape = SIZE, SIZE
            data = previous(displayed, aff, shape)
            last = previous(latest, aff, shape)
            land, district = geo.d110.window(aff, shape)
            detailed = land & district
            gap = detailed & (data[0] == NO)
            changes = np.any(data != last, axis=0)
            (candidate, why), raw = inspect_call(tile, (
                'data', 'fresh_land', 'protected', 'immutable', 'wet', 'native_sea',
                'sea', 'center', 'unsupported', 'use', 'refined', 'paths', 'excluded', 'reserved',
                'oldwet', 'anchor'),
                geo, master, ref, key, regional=True)
            record = dict(branch=branch, tile=list(key), controls=location['context_controls'],
                          signed_feature=signed_feature(profiles, sites[branch]),
                          detailed_cells=int(detailed.sum()), installed_missing=int(gap.sum()),
                          latest_ordinary_missing=int((detailed & (last[0] == NO)).sum()),
                          changed_against_displayed=int(changes.sum()), latest_queue=deferred.get(key),
                          replay_reason=why, replay_guide_count=len(raw.get('paths', {})))
            if branch in ('o491', 'o2198'):
                if candidate is not None:
                    fitted, reason = fit_faces(geo, master, ref, key, active, *candidate)
                    assert fitted is not None, reason
                    vals, _, metrics, masks = candidate
                    prior, inherited = previous(master, aff, shape), shelf(STORE, aff, shape, master.crs)
                    has = inherited[0] != NO
                    prior[:, has] = inherited[:, has]
                    constrain(vals, prior, previous(ref, aff, shape), land & ~district, metrics, masks)
                    assert raw['data'] is vals
                record['shore_replay'] = shore_preview(raw, gap, detailed)
            elif branch == 'o28':
                assert candidate is not None, why
                record['corner_replay'] = corner_preview(geo, master, ref, location, active, candidate)
            else:
                assert candidate is None, why
                record['protection_replay'] = protected_preview(geo, master, displayed, aff, detailed, gap)
            results[branch] = record
    save(a.out / 'CONTACTS.json', dict(status='PASS', access='read-only; no production or releases',
         registry=registry, ordinary_release=pin['release'], ordinary_squares=pin['plots'],
         checked_display_release=installed['release'], cases=results))


if __name__ == '__main__':
    dispatch(run)
