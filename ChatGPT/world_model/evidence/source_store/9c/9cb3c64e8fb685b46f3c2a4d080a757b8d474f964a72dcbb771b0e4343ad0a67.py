"""Independently recount and compare every cell of the unowned raw context."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    candidate = load_json(bound(cfg['inputs']['candidate']))
    height = load_json(bound(cfg['inputs']['unowned_heights']))
    domain = load_json(bound(cfg['inputs']['unowned_domain']))
    source = load_json(bound(cfg['inputs']['source_post_saddle']))
    context = load_json(bound(cfg['inputs']['context_returns']))
    native = load_json(bound(cfg['inputs']['native195']))
    assert candidate['passed'] and candidate['unowned_raw_complete']
    assert not candidate['independently_verified'] and not candidate['whole_fits_complete']
    with np.load(bound(candidate['payload']), allow_pickle=False) as archive:
        ids = archive['native_index']
        raw = archive['raw_height_m']
        kind = archive['source_category']
    with np.load(bound(height['payload']), allow_pickle=False) as archive:
        original_ids = archive['native_index']
        prepared = archive['observed_start_m']
        category = archive['context_category']
    with np.load(bound(domain['payload']), allow_pickle=False) as archive:
        domain_ids = archive['native_index']
        dcat = archive['domain_category']
    aligned = np.array_equal(ids, original_ids) and np.array_equal(ids, domain_ids)
    assert aligned and len(ids) == 5280702 and np.all(np.diff(ids) > 0)
    expected_category = np.zeros(len(ids), np.uint8)
    expected_category[dcat == 1] = 1
    retained = 0
    for row in [*context['regions'], dict(payload=native['payload'])]:
        with np.load(bound(row['payload']), allow_pickle=False) as archive:
            owned = archive['native_owned_index'].astype(np.int64, copy=False)
            box = archive['native_bbox']
            surface = archive['assembled_native_m']
            y = owned // 8192 - int(box[0])
            x = owned % 8192 - int(box[2])
            at = np.searchsorted(ids, owned)
            inside = at < len(ids)
            inside[inside] &= ids[at[inside]] == owned[inside]
            targets = at[inside]
            assert np.all(expected_category[targets] == 0)
            assert np.array_equal(raw[targets], surface[y[inside], x[inside]])
            expected_category[targets] = 2
            retained += len(targets)
    source_cells = np.flatnonzero(expected_category == 0)
    with np.load(bound(source['payload']), allow_pickle=False) as archive:
        source_ids = archive['native_index']
        where = np.searchsorted(source_ids, ids[source_cells])
        assert np.all(where < len(source_ids))
        assert np.array_equal(source_ids[where], ids[source_cells])
        assert not archive['post_saddle_domain'][where].any()
        source_equal = np.array_equal(raw[source_cells], archive['z_start'][where])
    expected_category[source_cells] = 3
    checks = dict(exact_required_index=aligned,
        exact_category_count=bool(np.array_equal(np.bincount(kind, minlength=4),
                                                 [0, 4271834, 504803, 504065])),
        independent_partition=bool(np.array_equal(expected_category, kind)),
        prepared_held_bits=bool(np.array_equal(raw[kind == 1], prepared[kind == 1])),
        prepared_domain_clear=bool(np.all(dcat[kind == 1] == 1)),
        source_only_category=bool(np.all(category[kind == 3] == 0)),
        source_only_post_saddle_bits=bool(source_equal),
        all_52_returns_exact=retained == 504803 and len(context['regions']) == 51,
        finite_float32=bool(raw.dtype == np.float32 and np.isfinite(raw).all()))
    dest = report.parent / 'CARRAND_UNOWNED_RAW_CONTEXT_VERIFIED_v1.json'
    write_new_json(dest, dict(passed=all(checks.values()), checks=checks,
        inputs=cfg['inputs'], cells=len(ids), prepared_held_cells=4271834,
        retained_raw_cells=retained, source_only_held_cells=len(source_cells),
        unowned_raw_complete=all(checks.values()), full_raw_surface_complete=False,
        whole_fits_complete=False,
        scope='Independent exact index, category and value proof for every required unowned raw pre-fit cell. Owned raw assembly and fits remain pending.'))
    write_new_json(report, dict(passed=all(checks.values()),
        control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
