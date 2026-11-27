"""Read the native terrain and independently recover each tributary from surface slopes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from cearoi_metric_v1 import gc_km
from cearoi_native_geom_v1 import NativeTransform
from world_model.obligations import declared

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / 'mr27'
sys.path.insert(0, str(PRIOR))
from current_inputs import verify_inputs

TERRAIN_INVENTORY = 'a100449926be18c7cc5a4d7246ddcf96b5359c9725a4ebe9888e2834b405bcdf'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def downhill(z, box, transform):
    """Evaluate eight aligned height rasters using physical distance on the native sheet."""
    height, width = z.shape
    indices = np.arange(z.size, dtype=np.int32).reshape(z.shape)
    y, x = np.indices(z.shape)
    latitude, longitude = transform.latlon(y + box[0], x + box[1])
    gradient = np.zeros_like(z, dtype=float)
    receiver = indices.copy()
    for dy, dx in ((0,1),(1,0),(1,1),(1,-1),(0,-1),(-1,0),(-1,-1),(-1,1)):
        ys = slice(max(0, -dy), min(height, height - dy))
        xs = slice(max(0, -dx), min(width, width - dx))
        yn = slice(ys.start + dy, ys.stop + dy)
        xn = slice(xs.start + dx, xs.stop + dx)
        center, neighbour = (ys, xs), (yn, xn)
        run = 1000 * gc_km(latitude[center], longitude[center], latitude[neighbour], longitude[neighbour])
        fall = (z[center] - z[neighbour]) / run
        better = fall > gradient[center]
        if dy and dx:
            better &= np.isfinite(z[yn, xs]) | np.isfinite(z[ys, xn])
        np.copyto(gradient[center], fall, where=better)
        np.copyto(receiver[center], indices[neighbour], where=better)
    # A two-point Gaussian quadrature per axis integrates the spherical area
    # across the footprint independently of the constructor's analytic formula.
    area = np.zeros_like(latitude)
    offset = 0.5 / np.sqrt(3.)
    for dy in (-offset, offset):
        for dx in (-offset, offset):
            sample_lat, _ = transform.latlon(y + box[0] + dy, x + box[1] + dx)
            area += 0.25 * transform.cell_area_km2(sample_lat)
    return receiver.ravel(), area.ravel()


def terminals(receiver):
    """Pointer doubling recovers the final destination of each cell in a downhill forest."""
    result = receiver.copy()
    for _ in range(receiver.size.bit_length()):
        result = result[result]
    return result


def incoming_area(receiver, dry, cell_area):
    """Propagate one front at a time from all headwaters, stopping at the first trunk cell."""
    donors = np.flatnonzero(dry)
    indegree = np.bincount(receiver[donors], minlength=dry.size)
    front = donors[indegree[donors] == 0]
    area = np.where(dry, cell_area, 0.)
    processed = 0
    while front.size:
        processed += front.size
        targets = receiver[front]
        np.add.at(area, targets, area[front])
        np.subtract.at(indegree, targets, 1)
        unique = np.unique(targets)
        front = unique[(indegree[unique] == 0) & dry[unique]]
    assert processed == donors.size, 'Loop or disconnected source in the saved dry terrain'
    return area


def verify_case(root, data, label, archive, reported, inventory):
    journal = PRIOR / 'divlow_r1/out' / label / 'journal'
    record = journal / 'commit-000001.json'
    assert digest(record) == inventory[record.relative_to(root).as_posix()]
    signed = json.loads(record.read_bytes())
    state = signed['state']
    raw = journal / signed['blob']['path']
    assert digest(raw) == signed['blob']['sha256'] == inventory[raw.relative_to(root).as_posix()]
    projection = data / state['transform']['path']
    assert digest(projection) == state['transform']['sha256']
    transform = NativeTransform.from_json(projection)
    box = state['native_bbox']
    with np.load(raw, allow_pickle=False) as fields:
        z = fields['surface_m']
        channel = fields['channel_id'].ravel()
        dry = (fields['eligible_land'] & np.isfinite(z)).ravel() & (channel == 0)
        catchment = fields['catchment'].ravel()
        mouth_yx = np.array([contact['sea_shore_yx'] for contact in state['native_shore_contacts']])
    def index(yx):
        y, x = np.asarray(yx).T - np.asarray(box[:2])[:, None]
        return np.ravel_multi_index((y, x), z.shape)
    mouth = index(mouth_yx)
    receiver, cell_area = downhill(z, box, transform)
    finite = np.flatnonzero(np.isfinite(z.ravel()))
    np.testing.assert_array_equal(terminals(receiver)[finite], mouth[catchment[finite]-1])
    absorbing = receiver.copy()
    trunks = np.flatnonzero(channel)
    absorbing[trunks] = trunks
    first = terminals(absorbing)
    np.testing.assert_array_equal(channel[first[dry]], catchment[dry])
    total = incoming_area(receiver, dry, cell_area)
    direct = np.bincount(first[dry], weights=cell_area[dry], minlength=z.size)
    np.testing.assert_allclose(total[trunks], direct[trunks], rtol=2e-12, atol=1e-8)
    with np.load(archive, allow_pickle=False) as paths:
        return check_network(paths, reported, index, dry, channel, receiver, first, total, catchment, mouth)


def check_network(paths, reported, index, dry, channel, receiver, first, total, catchment, mouth):
    nodes = index(paths['node_yx'])
    downstream = index(paths['receiver_yx'])
    contact = index(paths['first_contact_yx'])
    np.testing.assert_array_equal(receiver[nodes], downstream)
    np.testing.assert_array_equal(first[nodes], contact)
    np.testing.assert_array_equal(catchment[nodes], paths['outlet_code'])
    np.testing.assert_allclose(total[nodes], paths['contributing_km2'], rtol=2e-12)
    delivery = index(paths['delivery_from_yx'])
    np.testing.assert_array_equal(np.sort(delivery), np.flatnonzero(dry & (channel[receiver] != 0)))
    np.testing.assert_array_equal(receiver[delivery], index(paths['delivery_to_yx']))
    np.testing.assert_array_equal(catchment[delivery], paths['delivery_outlet_code'])
    np.testing.assert_allclose(total[delivery], paths['delivery_km2'], rtol=2e-12)
    np.testing.assert_allclose(total[delivery].sum(), reported['dry_area_km2'], rtol=2e-12)
    assert reported['contributing_dry_cells'] == np.count_nonzero(dry)
    levels = [s['threshold_km2'] for s in reported['scales']]
    assert levels == [250., 1000., 5000.]
    np.testing.assert_array_equal(np.sort(nodes), np.flatnonzero(dry & (total >= levels[0])))
    results = []
    for i, scale in enumerate(reported['scales']):
        mask = dry & (total >= scale['threshold_km2'])
        offsets = paths[f't{i}_path_offsets']
        entries = paths[f't{i}_path_node']
        assert np.all((0 <= entries) & (entries < len(nodes)))
        sequence = nodes[entries]
        np.testing.assert_array_equal(np.sort(sequence), np.flatnonzero(mask))
        assert len(sequence) == scale['stream_cells']
        assert offsets[0] == 0 and offsets[-1] == len(sequence) and np.all(np.diff(offsets) > 0)
        indegree = np.bincount(receiver[sequence], minlength=total.size)
        cuts = np.zeros(len(sequence), bool)
        cuts[offsets[:-1]] = True
        np.testing.assert_array_equal(cuts, indegree[sequence] != 1)
        np.testing.assert_array_equal(receiver[sequence[:-1]][~cuts[1:]], sequence[1:][~cuts[1:]])
        assert scale['reaches'] == len(offsets)-1
        mouths = []
        for code, endpoint in enumerate(mouth, 1):
            out = scale['outlets'][code-1]
            assert code == out['outlet_code'] and index([out['mouth_yx']])[0] == endpoint
            end_cells = delivery[catchment[delivery] == code]
            joins = end_cells[mask[end_cells]]
            at_mouth = int(np.count_nonzero(receiver[joins] == endpoint))
            assert (len(joins), at_mouth, len(joins)-at_mouth) == (
                out['feeder_count'], out['directly_at_mouth'], out['channel_above_mouth'])
            branch_cells = sequence[catchment[sequence] == code]
            assert len(branch_cells) == out['stream_cells']
            assert int((indegree[branch_cells] == 0).sum()) == out['headwaters']
            assert int((indegree[branch_cells] > 1).sum()) == out['confluences']
            np.testing.assert_allclose(total[end_cells].sum(), out['dry_area_km2'], rtol=2e-12)
            np.testing.assert_allclose(total[joins].sum(), out['selected_area_km2'], rtol=2e-12)
            largest = out['largest_feeder']
            if joins.size:
                biggest = index([largest['last_dry_yx']])[0]
                assert biggest in joins and index([largest['first_contact_yx']])[0] == receiver[biggest]
                np.testing.assert_allclose([total[biggest], largest['area_km2']], total[joins].max(), rtol=2e-12)
            else:
                assert largest is None
            mouths.append(dict(code=code, feeders=len(joins), joins_above_mouth=len(joins)-at_mouth,
                               directly_at_mouth=at_mouth, confluences=out['confluences'],
                               largest_feeder_km2=largest['area_km2'] if largest else None))
        results.append(dict(threshold_km2=levels[i], reaches=scale['reaches'], mouths=mouths))
    return dict(contributing_dry_cells=int(dry.sum()), dry_area_km2=float(total[delivery].sum()),
                delivery_edges=len(delivery), independently_recovered_scales=results)


def run(args):
    data = Path(os.environ['CEAROI_ROOT'])
    for sheet, height in [('lp', 7572), ('arisca_ulthwain', 4722)]:
        declared.require_inside(sheet, [0, 0, height, 8192], root=data)
    bindings = verify_inputs()
    retained = PRIOR / 'checkpoint/RETENTION.json'
    assert digest(retained) == TERRAIN_INVENTORY
    inventory = {r['path']: r['sha256'] for r in json.loads(retained.read_bytes())['files']}
    previous = HERE / 'feeders_r1/out'
    report_file = previous / 'FEEDERS.json'
    report = json.loads(report_file.read_bytes())
    assert report['source_registry_sha256'] == bindings['registry_sha256']
    assert report['source_retention_sha256'] == TERRAIN_INVENTORY
    expected = [('d000', 'lp', 35.), ('d001', 'lp', 105.),
                ('d100', 'arisca_ulthwain', 35.), ('d101', 'arisca_ulthwain', 105.)]
    assert [(c['case'], c['sheet'], c['lake_stage_trial_m']) for c in report['cases']] == expected
    results = []
    for case in report['cases']:
        label = case['case']
        declared.require_inside(case['sheet'], case['native_bbox'], root=data)
        archive = previous / (label+'.npz')
        assert case['archive'] == dict(path=archive.name, sha256=digest(archive))
        measured = verify_case(args.root, data, label, archive, case, inventory)
        results.append(dict(case=label, sheet=case['sheet'], lake_stage_trial_m=case['lake_stage_trial_m'],
                            network_sha256=digest(archive), **measured))
    output = dict(status='PASS', source_report_sha256=digest(report_file), cases=results,
                  method='Independent eight-neighbour slope raster, first-contact pointer doubling, '
                         'two-point Gaussian cell-area quadrature, leaf-to-trunk area accounting, and '
                         'full native path partition checked against each retained network.')
    (args.out / 'READBACK.json').write_text(json.dumps(output, indent=2, allow_nan=False)+'\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('root', 'work', 'out'):
        parser.add_argument('--'+arg, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out / 'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
