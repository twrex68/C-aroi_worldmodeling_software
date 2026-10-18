"""Fresh-process proof of every owner start and ceiling against source tiles."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    candidate = load_json(bound(cfg['inputs']['candidate']))
    inventory = load_json(bound(cfg['inputs']['payload_inventory']))
    context = load_json(bound(cfg['inputs']['postfit_context']))
    raw = load_json(bound(cfg['inputs']['owned_raw']))
    assert all(x['passed'] for x in (candidate, inventory, context, raw))
    assert candidate['owner_authoritative_values_assembled']
    assert candidate['inputs']['payload_inventory'] == cfg['inputs']['payload_inventory']
    assert candidate['inputs']['owned_raw'] == cfg['inputs']['owned_raw']
    with np.load(bound(candidate['payload']), allow_pickle=False) as archive:
        index = archive['native_index']
        region = archive['initial_growth_region']
        start = archive['prepared_start_m']
        ceiling = archive['prepared_ceiling_m']
    with np.load(bound(raw['payload']), allow_pickle=False) as archive:
        raw_index = archive['native_index']
        raw_region = archive['initial_growth_region']
    with np.load(bound(context['payload']), allow_pickle=False) as archive:
        owners = archive['owners']
    checks = dict(native_index_matches_raw=bool(np.array_equal(index, raw_index)),
        region_matches_raw=bool(np.array_equal(region, raw_region)),
        index_matches_original_owners=bool(np.array_equal(index, np.flatnonzero(owners))),
        region_matches_original_owners=bool(np.array_equal(region, owners.ravel()[index])),
        original_dtypes=bool(index.dtype == np.int64 and region.dtype == np.int16 and
                            start.dtype == np.float32 and ceiling.dtype == np.float64),
        all_starts_finite=bool(np.isfinite(start).all()))
    assert len(index) == 7098556 and all(checks.values()), checks
    width = owners.shape[1]
    rows = []
    for record in inventory['regions']:
        region_id = int(record['region'])
        selected = region == region_id
        native = index[selected]
        y, x = np.divmod(native, width)
        choices = [a for a in record['preparation_arrays']
                   if 'zs' in a['members'] and 'ceil' in a['members']]
        assert len(choices) == 1
        with np.load(bound(choices[0]['reference']), allow_pickle=False) as archive:
            bbox = tuple(int(v) for v in archive['native_bbox'])
            assert np.all((y >= bbox[0]) & (y < bbox[1]) &
                          (x >= bbox[2]) & (x < bbox[3]))
            local_start = archive['zs'][y-bbox[0], x-bbox[2]]
            local_ceiling = archive['ceil'][y-bbox[0], x-bbox[2]]
        start_exact = bool(np.array_equal(start[selected].view(np.uint32),
                                          local_start.view(np.uint32)))
        ceiling_exact = bool(np.array_equal(ceiling[selected].view(np.uint64),
                                            local_ceiling.view(np.uint64)))
        rows.append(dict(region=region_id, cells=len(native),
                         start_bits_exact=start_exact,
                         ceiling_bits_exact=ceiling_exact))
    checks['all_region_starts_bits_exact'] = all(x['start_bits_exact'] for x in rows)
    checks['all_region_ceilings_bits_exact'] = all(x['ceiling_bits_exact'] for x in rows)
    checks['all_owned_cells_checked'] = sum(x['cells'] for x in rows) == len(index)
    assert all(checks.values()), checks
    dest = report.parent / 'CARRAND_OWNED_PREFIT_ZS_CEIL_VERIFIED_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'],
        checks=checks, owned_cells=len(index), regions=rows,
        owner_prefit_zs_ceil_verified=True, complete_full_sheet_state=False,
        whole_fits_complete=False,
        scope='Independent byte-exact owner-only prepared start and ceiling proof; unowned/global fields and whole fitting remain open.'))
    write_new_json(report, dict(passed=True,
        control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
