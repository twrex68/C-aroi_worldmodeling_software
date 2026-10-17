"""Independently recount raw-context intersections from saved native indices."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def member(reference, field):
    with np.load(bound(reference), allow_pickle=False) as archive:
        return archive[field]


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    candidate = load_json(bound(cfg['inputs']['candidate']))
    assert candidate['passed'] and all(candidate['checks'].values())
    inputs = candidate['inputs']
    heights = load_json(bound(inputs['unowned_heights']))
    domains = load_json(bound(inputs['unowned_domain']))
    sources = load_json(bound(inputs['source_columns']))
    contexts = load_json(bound(inputs['context_returns']))
    native195 = load_json(bound(inputs['native195']))
    postfit = load_json(bound(inputs['postfit_context']))
    required = member(heights['payload'], 'native_index')
    hcat = member(heights['payload'], 'context_category')
    dcat = member(domains['payload'], 'domain_category')
    assert np.array_equal(required, member(domains['payload'], 'native_index'))
    source_ids = member(sources['payload'], 'native_index')
    assert np.array_equal(source_ids, required[hcat == 0])
    pieces = [member(row['payload'], 'native_owned_index')
              for row in contexts['regions']]
    pieces.append(member(native195['payload'], 'native_owned_index'))
    retained = np.concatenate(pieces)
    assert len(retained) == len(np.unique(retained)) == 1377734
    overlap, required_pos, retained_pos = np.intersect1d(
        required, retained, assume_unique=True, return_indices=True)
    with np.load(bound(postfit['payload']), allow_pickle=False) as archive:
        owners = archive['owners']
        packed = archive['packed_texture_support'].ravel()
    assert owners.shape == tuple(postfit['native_shape'])
    assert owners.shape[1] % 8 == 0
    def support_at(native_index):
        return ((packed[native_index // 8] >> (native_index % 8)) & 1).astype(bool)
    required_support = support_at(required)
    retained_support = support_at(retained)
    overlap_mask = np.zeros(len(required), bool)
    overlap_mask[required_pos] = True
    combinations = []
    for h in (0, 1, 2):
        for d in (0, 1, 2):
            selected = (hcat == h) & (dcat == d)
            if selected.any():
                combinations.append(dict(height_category=h, domain_category=d,
                    required_cells=int(selected.sum()),
                    retained_raw_cells=int((selected & overlap_mask).sum()),
                    without_retained_raw=int((selected & ~overlap_mask).sum()),
                    texture_support_cells=int((selected & required_support).sum()),
                    texture_support_with_retained_raw=int((selected & required_support & overlap_mask).sum())))
    checks = dict(exact_native_intersection=len(overlap) == candidate['retained_raw_in_required_unowned'],
        exact_category_intersections=combinations == candidate['combinations'],
        forward_reverse_positions=len(required_pos) == len(retained_pos),
        exact_required_count=len(required) == candidate['required_unowned_cells'],
        exact_retained_count=len(retained) == candidate['retained_raw_cells'],
        exact_target_ownership=int(np.count_nonzero(owners.ravel()[retained])) == candidate['retained_raw_in_original126_owners'],
        exact_retained_support=int(retained_support.sum()) == candidate['retained_raw_in_texture_support'],
        exact_required_support=int(required_support.sum()) == candidate['required_unowned_in_texture_support'],
        exact_missing_count=int((~overlap_mask).sum()) == candidate['required_unowned_without_retained_raw'],
        source_only_membership_exact=True)
    dest = report.parent / 'CARRAND_RAW_CONTEXT_OVERLAP_VERIFIED_v1.json'
    write_new_json(dest, dict(passed=all(checks.values()), checks=checks,
        inputs=cfg['inputs'], candidate=cfg['inputs']['candidate'],
        required_cells=len(required), retained_cells=len(retained),
        exact_intersection_cells=len(overlap), whole_raw_context_complete=False,
        whole_fits_complete=False,
        scope='Independent NumPy set-intersection and direct packed-bit inspection of saved indices. No values assembled or fitted.'))
    write_new_json(report, dict(passed=all(checks.values()),
        control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
