"""Measure exact native-index overlap of retained raw context with fit support.

Read-only numerical survey. It does not assemble or substitute terrain heights.
"""
import numpy as np

from carrand_bounded_job_v1 import load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def indices(reference, key='native_index'):
    with np.load(bound(reference), allow_pickle=False) as archive:
        result = archive[key].astype(np.int64, copy=False)
    assert result.ndim == 1 and (len(result) == 0 or np.all(np.diff(result) > 0))
    return result


def present(sorted_source, query):
    where = np.searchsorted(sorted_source, query)
    return (where < len(sorted_source)) & (sorted_source[np.minimum(where, len(sorted_source)-1)] == query)


def checked(cfg, name, proof_name):
    candidate_ref = cfg['inputs'][name]
    proof_ref = cfg['inputs'][proof_name]
    candidate = load_json(bound(candidate_ref))
    proof = load_json(bound(proof_ref))
    assert candidate['passed'] and proof['passed']
    assert all(candidate['checks'].values()) and all(proof['checks'].values())
    assert proof['inputs']['candidate'] == candidate_ref
    return candidate


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    heights = checked(cfg, 'unowned_heights', 'unowned_heights_verified')
    domain = checked(cfg, 'unowned_domain', 'unowned_domain_verified')
    source = checked(cfg, 'source_columns', 'source_columns_verified')
    contexts = checked(cfg, 'context_returns', 'context_returns_verified')
    native195 = checked(cfg, 'native195', 'native195_verified')
    postfit = checked(cfg, 'postfit_context', 'postfit_context_verified')
    assert len(contexts['regions']) == 51 and contexts['native_owned_cells'] == 330219
    assert native195['native_owned_cells'] == 1047515
    assert len(postfit['regions']) == 126 and postfit['owned_cells'] == 7098556

    with np.load(bound(heights['payload']), allow_pickle=False) as archive:
        required = archive['native_index'].astype(np.int64, copy=False)
        hcat = archive['context_category']
    with np.load(bound(domain['payload']), allow_pickle=False) as archive:
        assert np.array_equal(archive['native_index'], required)
        dcat = archive['domain_category']
    assert len(required) == 5280702 and np.all(np.diff(required) > 0)
    assert np.array_equal(np.bincount(hcat, minlength=5)[:3], [923611, 2991478, 1365613])
    assert np.array_equal(np.bincount(dcat, minlength=5)[:3], [923611, 4271834, 85257])
    source_ids = indices(source['payload'])
    assert len(source_ids) == 923611 and np.array_equal(source_ids, required[hcat == 0])

    parts = []
    for row in contexts['regions']:
        control = load_json(bound(row['control']))
        assert control['passed'] and control['payload'] == row['payload']
        part = indices(row['payload'], 'native_owned_index')
        assert len(part) == row['native_owned_cells']
        parts.append(part)
    main = indices(native195['payload'], 'native_owned_index')
    assert len(main) == native195['native_owned_cells']
    parts.append(main)
    retained = np.concatenate(parts)
    retained.sort()
    assert len(retained) == 1377734 and np.all(np.diff(retained) > 0)
    required_has_return = present(retained, required)
    retained_in_required = present(required, retained)
    assert int(required_has_return.sum()) == int(retained_in_required.sum())

    with np.load(bound(postfit['payload']), allow_pickle=False) as archive:
        owners = archive['owners']
        packed_support = archive['packed_texture_support']
    assert owners.shape == tuple(postfit['native_shape'])
    width = owners.shape[1]
    retained_owners = owners.ravel()[retained]
    required_owners = owners.ravel()[required]
    assert not np.any(required_owners)
    support = np.unpackbits(packed_support, axis=1, count=width,
                            bitorder='little').astype(bool, copy=False)
    assert support.shape == owners.shape
    support_retained = support.ravel()[retained]
    support_required = support.ravel()[required]

    combinations = []
    for h in (0, 1, 2):
        for d in (0, 1, 2):
            selection = (hcat == h) & (dcat == d)
            if not selection.any():
                continue
            combinations.append(dict(height_category=h, domain_category=d,
                required_cells=int(selection.sum()),
                retained_raw_cells=int((selection & required_has_return).sum()),
                without_retained_raw=int((selection & ~required_has_return).sum()),
                texture_support_cells=int((selection & support_required).sum()),
                texture_support_with_retained_raw=int((selection & support_required & required_has_return).sum())))
    checks = dict(all52_context_returns_distinct=True,
        exact_unowned_index_alignment=True,
        exact_source_only_index_alignment=True,
        no_required_unowned_cell_owned_by_target=True,
        forward_reverse_intersection_equal=True,
        retained_native_index_globally_unique=True,
        complete_support_bitfield_shape=True)
    dest = report.parent / 'CARRAND_RAW_CONTEXT_OVERLAP_v1.json'
    write_new_json(dest, dict(passed=all(checks.values()), checks=checks,
        inputs=cfg['inputs'], combinations=combinations,
        retained_raw_cells=len(retained),
        retained_raw_in_required_unowned=int(retained_in_required.sum()),
        retained_raw_outside_required_unowned=int((~retained_in_required).sum()),
        retained_raw_in_original126_owners=int(np.count_nonzero(retained_owners)),
        retained_raw_in_texture_support=int(support_retained.sum()),
        required_unowned_cells=len(required),
        required_unowned_in_texture_support=int(support_required.sum()),
        required_unowned_with_retained_raw=int(required_has_return.sum()),
        required_unowned_without_retained_raw=int((~required_has_return).sum()),
        whole_raw_context_complete=False, whole_fits_complete=False,
        scope='Index overlap and source category survey only. Saved returns are not substituted for missing prepared or fitted values; no terrain is assembled or changed.'))
    from carrand_bounded_job_v1 import ROOT, file_identity
    write_new_json(report, dict(passed=all(checks.values()),
        control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
