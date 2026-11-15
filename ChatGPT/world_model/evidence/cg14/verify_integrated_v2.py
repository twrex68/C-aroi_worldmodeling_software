"""Read both frozen fixture outputs; independently verify constraints and routes.

The pinned morphology referee is deliberately reused in full. Physical slopes,
fixed-control distances, edge drops, raw routing and diagnostic counts are
reconstructed separately. A failed morphology range is evidence, not a verifier
failure. No producer or diagnostic routing/selection function is called.
"""
import argparse
import hashlib
import json
import math
import time
import traceback
from pathlib import Path

p = argparse.ArgumentParser()
for key in ('root', 'work', 'out'):
    p.add_argument('--' + key, type=Path, required=True)
a = p.parse_args()
a.work.mkdir()
a.out.mkdir()
D = Path(__file__).resolve().parent
started = time.perf_counter()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n', encoding='utf-8')


try:
    import numpy as np
    from cearoi_metric_v1 import RADIUS_KM
    from world_model.district_descriptors_v5 import generated_metric_summary
    from world_model.district_carver import condition_targets

    B = D.parent / 'bf14'
    old_source = B / 'baseline_r1/out'
    new_source = D / 'probe_r3/out'
    current_code = read(new_source/'REPORT.json')['code']
    config_path = old_source / 'CONFIG.json'
    config = read(config_path)
    config_hash = sha(config_path)
    assert sha(old_source / 'INPUTS.npz') == config['inputs_sha256']
    assert sha(B / 'FIXTURE_DESIGN.md') == config['design_sha256']
    assert sha(B / 'inspect_r1/out/SUMMARY.json') == config['inspection_sha256']
    for rel, digest in current_code.items():
        assert sha(a.root / rel) == digest, rel
    profile_path = a.root / 'ChatGPT/world_model/evidence/il14/preflight_r1/out/PROFILE.json'
    assert sha(profile_path) == config['source_profile_sha256']
    profile = read(profile_path)
    descriptor_path = a.root / profile['inputs']['measurements']['path']
    assert sha(descriptor_path) == profile['inputs']['measurements']['sha256']
    descriptors = read(descriptor_path)
    metrics = ('slope_p50_deg', 'slope_p90_deg', 'relief_1km_mw_m', 'structure_hurst')
    ranges = {
        key: [min(v['conditioning_ranges'][key]['observed_range'][0]
                  for v in descriptors['sources'].values() if v['core_role']),
              max(v['conditioning_ranges'][key]['observed_range'][1]
                  for v in descriptors['sources'].values() if v['core_role'])]
        for key in metrics
    }
    assert config['ranges'] == ranges
    targets, mixture = condition_targets(descriptors, profile['seed'])
    assert targets == config['targets'] and mixture['comparison_ranges'] == ranges
    assert config['seed'] == profile['seed']
    assert config['taper_m'] == profile['context_taper_m']
    assert config['construction'] == {k: v for k, v in profile['connectivity'].items() if k != 'method'}
    frame = config['frame']
    assert frame == dict(profile['metric_frame'], H=511, W=347)
    h, w = shape = (frame['H'], frame['W'])
    yy, xx = np.indices(shape)
    radius_m = float(RADIUS_KM) * 1000.
    metre_per_degree = 2 * math.pi * radius_m / 360.
    lat = np.radians(frame['lat_n'] - (yy + .5) * frame['dlat_deg'])
    lon = np.radians(frame['lon_w'] + (xx + .5) * frame['dlon_deg'])
    north_m = metre_per_degree * frame['dlat_deg']
    east_m = metre_per_degree * frame['dlon_deg'] * np.cos(lat)
    assert 0 < north_m <= 50.000001 and 0 < east_m.min() <= east_m.max() <= 50.000001
    # Reproduce only the stored metric representation for exact raw-receiver
    # comparisons. Float64 spherical distances below remain independent.
    north32_m = np.float32(north_m / 1000.).astype(float) * 1000.
    east32_m = (east_m / 1000.).astype(np.float32).astype(float) * 1000.
    directions = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]

    with np.load(old_source / 'INPUTS.npz', allow_pickle=False) as archive:
        assert set(archive.files) == {'height_m', 'authored_fixed', 'context_fixed', 'outlets'}
        inputs = {key: archive[key] for key in archive.files}
    base, authored, context, ports = [inputs[k] for k in ('height_m', 'authored_fixed', 'context_fixed', 'outlets')]
    assert base.shape == shape and base.dtype == np.float32 and np.isfinite(base).all()
    assert all(v.shape == shape and v.dtype == bool for v in (authored, context, ports))
    collar = config['collar_cells']
    assert collar == 21
    assert np.array_equal(context, (yy < collar) | (yy >= h-collar) | (xx < collar) | (xx >= w-collar))
    expected_anchor = np.zeros(shape, bool)
    expected_anchor[tuple(config['anchor_yx'])] = True
    assert np.array_equal(authored, expected_anchor)
    assert np.array_equal(ports, (yy == h-1) | (xx == w-1))
    fixed = authored | context
    inspection = read(B / 'inspect_r1/out/SUMMARY.json')
    point = inspection['interior_authored'][0]
    ay, ax = config['anchor_yx']
    assert [ay, ax] == [round(point['fraction_y']*(h-1)), round(point['fraction_x']*(w-1))]
    gy = inspection['gradient_quantiles']['south_gradient']['0.5']
    gx = inspection['gradient_quantiles']['east_gradient']['0.5']
    expected_base = (point['height_m'] + gy*(yy-ay)*north_m + gx*(xx-ax)*east_m[ay, ax]).astype(np.float32)
    assert np.array_equal(base, expected_base) and base[ay, ax] == point['height_m']

    # An interior query's nearest collar centre lies on its inner perimeter.
    # Enumerate all those centres (including corners), plus the pilot anchor;
    # use direct haversine distances, without the producer's nearest algorithm.
    perimeter = (((yy == collar-1) | (yy == h-collar)) & (xx >= collar-1) & (xx <= w-collar))
    perimeter |= (((xx == collar-1) | (xx == w-collar)) & (yy >= collar-1) & (yy <= h-collar))
    candidates = perimeter | authored
    assert np.all(fixed[candidates])
    fixed_lat, fixed_lon = lat[candidates], lon[candidates]
    distance = np.zeros(shape, float)
    free_ids = np.flatnonzero(~fixed.ravel())
    for start in range(0, len(free_ids), 256):
        ids = free_ids[start:start+256]
        la, lo = lat.ravel()[ids, None], lon.ravel()[ids, None]
        hav = np.sin((la-fixed_lat)/2)**2 + np.cos(la)*np.cos(fixed_lat)*np.sin((lo-fixed_lon)/2)**2
        distance.ravel()[ids] = 2*radius_m*np.arcsin(np.sqrt(np.clip(hav, 0, 1))).min(axis=1)
    support = distance >= config['taper_m']
    taper = np.clip(distance/config['taper_m'], 0, 1)
    taper = taper*taper*(3-2*taper)
    initial_budget = config['construction']['max_initial_adjustment_m']*taper
    cut_budget = min(.55*targets['relief_1km_mw_m'], config['construction']['max_cut_m'])*taper

    def reaches_all(height, receiver):
        reached = ports.ravel().copy()
        flat, rec = height.ravel(), receiver.ravel()
        for node in np.argsort(flat):
            if rec[node] >= 0:
                assert flat[node] > flat[rec[node]]
                reached[node] = reached[rec[node]]
        assert reached.all()
        return int(reached.sum())

    def raw_routes(height, require_drained):
        z = height.astype(float)
        receiver = np.full(shape, -1, np.int32)
        best = np.zeros(shape, float)
        for dy, dx in directions:
            ys, xs = slice(max(0, -dy), min(h, h-dy)), slice(max(0, -dx), min(w, w-dx))
            dest = (slice(max(0, dy), min(h, h+dy)), slice(max(0, dx), min(w, w+dx)))
            # Same float32 metric inputs and direction tie order; independent
            # vectorized descent search, rather than the compiled producer.
            length = np.sqrt((dy*north32_m)**2 + (dx*east32_m[ys, xs])**2)
            slope = (z[ys, xs]-z[dest])/length
            take = (slope > best[ys, xs]) & ~ports[ys, xs]
            receiver[ys, xs][take] = ((yy[ys, xs]+dy)*w+xx[ys, xs]+dx)[take]
            best[ys, xs][take] = slope[take]
        if require_drained:
            assert np.array_equal(receiver < 0, ports)
            reaches_all(height, receiver)
        return receiver

    def interior_edges(receiver):
        r = receiver.ravel()
        ids = np.flatnonzero(support.ravel() & (r >= 0))
        return ids[support.ravel()[r[ids]]]

    def route_diagnostics(height, receiver, expected):
        r = receiver.ravel()
        ids = interior_edges(receiver)
        parent = r[ids]
        dy, dx = parent//w-ids//w, parent%w-ids%w
        counts = {str(d): int(np.count_nonzero((dy == d[0]) & (dx == d[1]))) for d in directions}
        assert counts == expected['direction_counts'] and len(ids) == expected['interior_edges']
        assert int(np.count_nonzero(support & (receiver < 0))) == expected['no_descent_cells']
        assert expected['southeast_fraction'] == (counts['(1, 1)']/len(ids) if len(ids) else None)
        # A single height-ordered recurrence is independent of diagnostics.py's
        # eight directional scans. Every chain is checked, including requests
        # with sinks; strictly descending receivers make this order sufficient.
        lengths = np.zeros(height.size, float)
        mask = support.ravel()
        for node in np.argsort(height.ravel()):
            target = int(r[node])
            if not mask[node] or target < 0 or not mask[target]:
                continue
            dy, dx = target//w-node//w, target%w-node%w
            length = math.hypot(dy*north32_m, dx*east32_m.ravel()[node])
            further = int(r[target])
            if (further >= 0 and mask[further] and further//w-target//w == dy
                    and further%w-target%w == dx):
                length += lengths[target]
            lengths[node] = length
        useful = lengths[lengths > 0]
        quantiles = {str(q): float(np.quantile(useful, q)) for q in (.5, .9, .99, 1.)} if len(useful) else {}
        assert set(quantiles) == set(expected['run_length_m'])
        for key, value in quantiles.items():
            np.testing.assert_allclose(value, expected['run_length_m'][key], rtol=2e-12, atol=1e-8)
        # Direct walk checks at predetermined evenly spaced start indices make
        # the recurrence itself reviewable without another direction scan.
        sample = ids[np.linspace(0, len(ids)-1, min(33, len(ids))).round().astype(int)] if len(ids) else []
        for node in sample:
            node = int(node)
            target = int(r[node])
            dy, dx = target//w-node//w, target%w-node%w
            current, total, steps = node, 0., 0
            while True:
                target = int(r[current])
                if (target < 0 or not mask[target] or target//w-current//w != dy
                        or target%w-current%w != dx):
                    break
                total += math.hypot(dy*north32_m, dx*east32_m.ravel()[current])
                current, steps = target, steps+1
                assert steps <= height.size
            np.testing.assert_allclose(total, lengths[node], rtol=2e-12, atol=1e-8)
        return dict(interior_edges=len(ids), direction_counts=counts,
                    run_length_m=quantiles, direct_chain_samples=len(sample))

    def witness(origin, height, receiver, drops, expected):
        r, d, z = receiver.ravel(), drops.ravel(), height.ravel()
        assert receiver.dtype.kind == 'i' and np.all((r >= -1) & (r < z.size))
        assert np.array_equal(r < 0, ports.ravel()) and np.all(d[r < 0] == 0)
        ids = np.flatnonzero(r >= 0)
        parent = r[ids]
        dy, dx = parent//w-ids//w, parent%w-ids%w
        assert np.all(np.maximum(abs(dy), abs(dx)) == 1)
        length = np.hypot(dy*north_m, dx*east_m.ravel()[ids])
        fall = origin.ravel()[ids].astype(float)-origin.ravel()[parent]
        target = config['construction']['minimum_grade']*length
        required = np.where(fall > 0, np.minimum(target, .5*fall), target)
        np.testing.assert_allclose(d[ids], required, rtol=2*np.finfo(np.float32).eps, atol=1e-11)
        assert np.all(d[ids] > 0) and np.all(z[ids].astype(float)-z[parent] >= d[ids])
        reached = reaches_all(height, receiver)
        stats = route_diagnostics(height, receiver, expected)
        inner = interior_edges(receiver)
        parent = r[inner]
        slack = z[inner].astype(float)-z[parent]-d[inner]
        ulp = abs(np.spacing(z[inner])).astype(float)+abs(np.spacing(z[parent])).astype(float)
        near = (slack >= 0) & (slack <= ulp)
        fall = origin.ravel()[inner].astype(float)-origin.ravel()[parent]
        half = (fall > 0) & (d[inner] == .5*fall)
        recount = dict(near_binding_edges=int(near.sum()), near_binding_fraction=float(near.mean()),
                       half_baseline_edges=int(half.sum()), half_baseline_fraction=float(half.mean()),
                       near_binding_half_baseline_edges=int((near & half).sum()),
                       near_binding_half_share=float((near & half).sum()/near.sum()) if near.any() else None)
        assert all(expected[k] == v for k, v in recount.items())
        return dict(edges=len(ids), reached_cells=reached, minimum_grade=float(np.min(d[ids]/length)),
                    **stats, **recount)

    inner = np.ones((h-2, w-2), bool)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            inner &= support[1+dy:h-1+dy, 1+dx:w-1+dx]
    complete_stencil = np.zeros(shape, bool)
    complete_stencil[1:-1, 1:-1] = inner
    field_names = set(('baseline_m height_m measurement_mask authored_fixed context_fixed outlets '
                       'initial_m carved_m conditioning_delta_m receiver feasibility_floor_m '
                       'requested_initial_delta_m initial_bound_adjustment_m requested_carved_m '
                       'cut_bound_adjustment_m witness_receiver witness_drop_m initial_lower_m '
                       'initial_upper_m initial_witness_receiver initial_witness_drop_m cut_upper_m').split())
    assert len(field_names) == 22
    results, retained = {}, {}
    for label, source, producer in [('old', old_source, 'v145'), ('new', new_source, 'v147')]:
        report = read(source / 'REPORT.json')
        assert report['passed'] and report['producer'] == producer
        assert report['config_sha256'] == config_hash
        assert report['fields_sha256'] == sha(source / 'FIELDS.npz')
        assert report['sections_sha256'] == sha(source / 'SECTIONS.json')
        assert report['scientific_acceptance'] is False and report['real_terrain_attempt'] is False
        assert report['visual_identity_claimed'] is False
        with np.load(source / 'FIELDS.npz', allow_pickle=False) as archive:
            assert len(archive.files) == 22 and set(archive.files) == field_names
            fields = {key: archive[key] for key in archive.files}
        assert all(v.shape == shape and np.isfinite(v).all() for v in fields.values())
        for key, expected in [('baseline_m', base), ('authored_fixed', authored), ('context_fixed', context),
                              ('outlets', ports), ('measurement_mask', support)]:
            assert fields[key].dtype == expected.dtype and np.array_equal(fields[key], expected), key
        final, initial = fields['height_m'], fields['initial_m']
        assert all(fields[k].dtype == np.float32 for k in ('baseline_m', 'height_m', 'initial_m', 'carved_m', 'requested_carved_m'))
        assert np.array_equal(final, fields['carved_m'])
        assert not fields['conditioning_delta_m'].any()
        assert np.array_equal(initial[fixed], base[fixed]) and np.array_equal(final[fixed], base[fixed])
        assert np.all(abs(initial.astype(float)-base) <= initial_budget+1e-8)
        assert np.all(final <= initial) and np.all(initial.astype(float)-final <= cut_budget+1e-8)
        assert np.all(initial >= fields['initial_lower_m']) and np.all(initial <= fields['initial_upper_m'])
        assert np.all(final >= fields['feasibility_floor_m']) and np.all(final <= fields['cut_upper_m'])
        assert np.all(fields['initial_lower_m'].astype(float) >= base.astype(float)-initial_budget-1e-8)
        assert np.all(fields['initial_upper_m'].astype(float) <= base.astype(float)+initial_budget+1e-8)
        assert np.all(fields['feasibility_floor_m'].astype(float) >= initial.astype(float)-cut_budget-1e-8)
        assert np.all(fields['cut_upper_m'] <= initial)
        assert np.array_equal(fields['initial_bound_adjustment_m'], initial.astype(float)-base-fields['requested_initial_delta_m'])
        assert np.array_equal(fields['cut_bound_adjustment_m'], final.astype(float)-fields['requested_carved_m'])
        generation = report['generation']
        assert generation['seed'] == config['seed'] and generation['targets'] == targets
        assert generation['metric_frame'] == frame and generation['construction'] == config['construction']
        assert generation['context_taper_m'] == config['taper_m']
        assert generation['conditioning_applied'] is False and generation['conditioning_cells'] == 0
        assert generation['final_conditioning_raises'] == 0 and generation['raw_interior_terminals'] == 0
        assert generation['component_drainage_pass'] and generation['raw_edges_downhill']
        assert generation['scientific_acceptance'] is False and generation['production_authorized'] is False
        assert report['cells'] == base.size and report['fixed_cells'] == int(fixed.sum())
        request = (base.astype(float)+fields['requested_initial_delta_m']).astype(np.float32)
        request[fixed] = base[fixed]
        phases = dict(baseline=base, request=request, initial=initial, final=final)
        checked_phases, receivers = {}, {}
        for phase, height in phases.items():
            expected = report['diagnostics']['phases'][phase]
            measured = generated_metric_summary(height, support, frame)
            assert measured == expected['measurements']
            assert measured['complete_contributor_support'] and measured['slope_cells'] == int(complete_stencil.sum())
            gy, gx = np.gradient(np.where(support, height, np.nan).astype(float))
            slopes = np.degrees(np.arctan(np.hypot(gy/north_m, gx/east_m)))[complete_stencil]
            np.testing.assert_allclose(np.quantile(slopes, [.5, .9]),
                [measured['metrics']['slope_p50_deg'], measured['metrics']['slope_p90_deg']],
                rtol=2*np.finfo(np.float32).eps, atol=1e-10)
            inside = []
            for key in metrics:
                row, value = expected['morphology']['comparisons'][key], measured['metrics'][key]
                assert row['bounds'] == ranges[key] and row['value'] == value
                within = value is not None and ranges[key][0] <= value <= ranges[key][1]
                assert row['inside'] == within
                inside.append(within)
            gate = expected['morphology']
            assert gate['complete_support'] and gate['passed'] == all(inside)
            assert gate['scientific_acceptance'] is False and gate['novelty_qualified'] is False
            if not all(inside):
                assert gate['status'] == 'HELD_MORPHOLOGY'
            receiver = raw_routes(height, phase != 'request')
            receivers[phase] = receiver
            route = route_diagnostics(height, receiver, expected['raw_routes'])
            checked_phases[phase] = dict(metrics={k: measured['metrics'][k] for k in metrics},
                morphology_ranges_met=all(inside), independent_slope_cells=len(slopes), **route)
        assert np.array_equal(receivers['final'], fields['receiver'])
        for phase in ('initial', 'final'):
            agreement = float(np.mean(receivers[phase][support] == receivers['baseline'][support]))
            assert agreement == report['diagnostics']['phases'][phase]['baseline_receiver_agreement']
        forests = {}
        for phase, origin, height, rec_name, drop_name, wish in [
                ('initial', base, initial, 'initial_witness_receiver', 'initial_witness_drop_m', request),
                ('final', initial, final, 'witness_receiver', 'witness_drop_m', fields['requested_carved_m'])]:
            forests[phase] = witness(origin, height, fields[rec_name], fields[drop_name], report['diagnostics'][phase+'_witness'])
            r = fields[rec_name].ravel()
            ids = interior_edges(fields[rec_name])
            violated = int(np.count_nonzero(wish.ravel()[ids].astype(float)-wish.ravel()[r[ids]] < fields[drop_name].ravel()[ids]))
            assert violated == report['diagnostics']['requested_witness_violations'][phase]
        sections = read(source / 'SECTIONS.json')
        definitions = [('along_diagonal', np.linspace(0, h-1, w).round().astype(int), np.arange(w))]
        for fraction in (.25, .5, .75):
            cy, cx = round(fraction*(h-1)), round(fraction*(w-1))
            t = np.arange(max(-cx, cy-h+1), min(w-cx, cy+1))
            definitions.append(('transverse_'+str(fraction), cy-t, cx+t))
        assert len(sections) == len(definitions)
        for saved, (name, y, x) in zip(sections, definitions):
            assert saved['name'] == name and saved['y'] == y.tolist() and saved['x'] == x.tolist()
            length = np.hypot(np.diff(y)*north_m, np.diff(x)*east_m[y[:-1], x[:-1]])
            represented_length = np.hypot(np.diff(y)*north32_m, np.diff(x)*east32_m[y[:-1], x[:-1]])
            np.testing.assert_allclose(saved['distance_m'], np.r_[0., np.cumsum(represented_length)], rtol=1e-12, atol=1e-8)
            # Sections were saved using float32 metric vectors. Separately
            # check their representation error against float64 spherical
            # lengths, as for witness drops. No terrain budget changes.
            np.testing.assert_allclose(saved['distance_m'], np.r_[0., np.cumsum(length)],
                rtol=2*np.finfo(np.float32).eps, atol=1e-8)
            assert set(saved['heights']) == set(phases)
            for phase, height in phases.items():
                assert saved['heights'][phase] == height[y, x].astype(float).tolist()
        results[label] = dict(producer=producer, cells=base.size, fields=22, fixed_cells=int(fixed.sum()),
            report_sha256=sha(source/'REPORT.json'), fields_sha256=report['fields_sha256'], phases=checked_phases,
            forests=forests, verified_sections=4, maximum_initial_displacement_m=float(abs(initial.astype(float)-base).max()),
            maximum_total_cut_m=float((initial.astype(float)-final).max()),
            initial_request_sse=float(np.sum((initial.astype(float)-request)**2)),
            initial_request_maximum_error_m=float(abs(initial.astype(float)-request).max()))
        retained[label] = (fields, report)

    old, old_report = retained['old']
    new, new_report = retained['new']
    for key in ('baseline_m', 'authored_fixed', 'context_fixed', 'outlets', 'measurement_mask', 'requested_initial_delta_m'):
        assert old[key].dtype == new[key].dtype and np.array_equal(old[key], new[key]), key
    old_sse, new_sse = results['old']['initial_request_sse'], results['new']['initial_request_sse']
    comparison = dict(old_initial_sse=old_sse, new_initial_sse=new_sse,
        initial_sse_fraction_reduction=1-new_sse/old_sse,
        changed_initial_cells=int(np.count_nonzero(old['initial_m'] != new['initial_m'])),
        changed_final_cells=int(np.count_nonzero(old['height_m'] != new['height_m'])),
        requested_initial_field_identical=True, controls_targets_seed_bounds_ranges_unchanged=True)
    assert new_sse <= old_sse
    assert results['new']['initial_request_maximum_error_m'] <= results['old']['initial_request_maximum_error_m']
    old_below = all(results['old']['phases'][phase]['metrics'][key] < ranges[key][0]
                    for phase in ('initial', 'final') for key in ('slope_p50_deg', 'structure_hurst'))
    assert old_report['old_below_range_slope_and_hurst'] == old_below
    assert new_report['morphology_ranges_met'] == results['new']['phases']['final']['morphology_ranges_met']
    # Recheck frozen sources at close; no report can silently substitute inputs.
    assert sha(config_path) == config_hash and sha(old_source/'INPUTS.npz') == config['inputs_sha256']
    for rel, digest in current_code.items():
        assert sha(a.root/rel) == digest, rel
    def transfer_witness(origin,height,ports,receiver,drops,geometry,grade):
        flat=height.ravel();r=receiver.ravel();d=drops.ravel();n=flat.size;w=height.shape[1]
        assert r.dtype.kind=='i' and np.all((r>=-1)&(r<n))
        assert np.array_equal(r<0,ports.ravel()) and np.all(d[r<0]==0)
        ids=np.flatnonzero(r>=0);parent=r[ids];dy=parent//w-ids//w;dx=parent%w-ids%w
        assert np.all(np.maximum(abs(dy),abs(dx))==1)
        gyy,gxy,gyx,gxx=[np.broadcast_to(geometry[k],height.shape).ravel()[ids] for k in ('gyy','gxy','gyx','gxx')]
        length=np.hypot(dy*gyy+dx*gyx,dy*gxy+dx*gxx)*1000.
        fall=origin.ravel()[ids].astype(float)-origin.ravel()[parent]
        expected=np.where(fall>0,np.minimum(grade*length,.5*fall),grade*length)
        # Production stores metric vectors as float32. The independent
        # spherical reconstruction stays float64; bound that representation
        # difference by two float32 relative ulps, not a changed height budget.
        np.testing.assert_allclose(d[ids],expected,rtol=2*np.finfo(np.float32).eps,atol=1e-11)
        assert np.all(d[ids]>0) and np.all(flat[ids].astype(float)-flat[parent]>=d[ids])
        reached=ports.ravel().copy()
        for node in np.argsort(flat):
            if r[node]>=0:reached[node]=reached[r[node]]
        assert reached.all()
        return dict(edges=len(ids),reached_cells=int(reached.sum()),
                    adaptive_edges=int(np.count_nonzero(d[ids]<grade*length)),minimum_grade=float(np.min(d[ids]/length)))
    def transfer_raw_routes(height,ports,geometry):
        h,w=height.shape;z=height.astype(float);receiver=np.full(height.shape,-1,np.int32);best=np.zeros(height.shape)
        for dy,dx in directions:
            ys=slice(max(0,-dy),min(h,h-dy));xs=slice(max(0,-dx),min(w,w-dx))
            ps=(slice(max(0,dy),min(h,h+dy)),slice(max(0,dx),min(w,w+dx)))
            g=[np.broadcast_to(geometry[k],height.shape)[ys,xs] for k in ('gyy','gxy','gyx','gxx')]
            length=np.hypot(dy*g[0]+dx*g[2],dy*g[1]+dx*g[3])*1000.
            slope=(z[ys,xs]-z[ps])/length;take=(slope>best[ys,xs])&~ports[ys,xs]
            yy,xx=np.mgrid[max(0,-dy):min(h,h-dy),max(0,-dx):min(w,w-dx)]
            receiver[ys,xs][take]=((yy+dy)*w+xx+dx)[take];best[ys,xs][take]=slope[take]
        assert np.array_equal(receiver<0,ports)
        reached=ports.ravel().copy();r=receiver.ravel()
        for node in np.argsort(z.ravel()):
            if r[node]>=0:reached[node]=reached[r[node]]
        assert reached.all();return receiver

    transfer_results=[]
    assert sha(new_source/'TRANSFER.npz')==new_report['transfer_arrays_sha256']
    with np.load(new_source/'TRANSFER.npz',allow_pickle=False) as data:
        assert len(new_report['transfer_cases'])==21
        for case in new_report['transfer_cases']:
            for label in ('prior','guided'):
                get=lambda name:data[case['id']+'_'+label+'_'+name]
                z,height,fixed,ports=[get(k) for k in ('origin','height','fixed','ports')]
                g={k:get(k) for k in ('gyy','gxy','gyx','gxx')}
                assert np.array_equal(height[fixed],z[fixed])
                assert np.all(height>=get('raw_lower')) and np.all(height<=get('raw_upper'))
                assert np.all(height>=get('lower')) and np.all(height<=get('upper'))
                checked=transfer_witness(z,height,ports,get('receiver'),get('drop'),g,.005)
                transfer_raw_routes(height,ports,g)
                wish=np.where(fixed,z,get('request')).astype(np.float32)
                sse=float(np.sum((height.astype(float)-wish)**2))
                maximum=float(np.max(abs(height.astype(float)-wish)))
                prefix='prior' if label=='prior' else 'new'
                assert sse==case[prefix+'_sse'] and maximum==case[prefix+'_maximum_error_m']
                transfer_results.append(dict(id=case['id'],label=label,sse=sse,**checked))
            assert case['new_sse']<=case['prior_sse']
            assert case['new_maximum_error_m']<=case['prior_maximum_error_m']
    with np.load(D/'probe_r2/out/FIELDS.npz',allow_pickle=False) as proto:
        prototype_matches={k:bool(np.array_equal(proto[k],new[k])) for k in new}
    assert prototype_matches==new_report['retained_fields_match_prototype']
    save(a.out/'VERIFY.json', dict(passed=True, config_sha256=config_hash, inputs_sha256=config['inputs_sha256'],
        results=results, comparison=comparison, transfer_results=transfer_results, retained_fields_match_prototype=prototype_matches, old_below_range_slope_and_hurst=old_below,
        same_original_morphology_ranges=ranges, independent_haversine_budgets=True,
        fixed_distance_candidates=int(candidates.sum()), full_distance_query_cells=len(free_ids),
        shared_referee='district_descriptors_v5.generated_metric_summary; complete original measurements reused intentionally',
        referee_sha256=sha(a.root/'ChatGPT/world_model/district_descriptors_v5.py'),
        descriptor_sha256=sha(descriptor_path), verifier_sha256=sha(Path(__file__)),
        scientific_acceptance=False, real_terrain_attempt=False, visual_identity_claimed=False,
        elapsed_process_seconds=time.perf_counter()-started,
        limitations=['Analytical morphology evidence does not qualify or repair the saved real-frame terrain.',
                     'Route-direction and run-length diagnostics are not new scientific acceptance thresholds.',
                     'No visual review layout is generated or verified.']))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
    raise
