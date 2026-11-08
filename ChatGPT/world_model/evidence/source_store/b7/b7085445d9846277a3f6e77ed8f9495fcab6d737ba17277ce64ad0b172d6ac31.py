"""Bounded candidate for original held-cell raw heights on texture support.

The source-level masking argument is documented in audit SI-334. This worker
checks the saved post-saddle state at every needed coordinate and publishes
only those sparse values. Independent verification is required for admission.
"""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    context = load_json(bound(cfg['inputs']['postfit_context']))
    source = load_json(bound(cfg['inputs']['source_columns']))
    saddle = load_json(bound(cfg['inputs']['post_saddle']))
    gap = load_json(bound(cfg['inputs']['source_gap']))
    gap_proof = load_json(bound(cfg['inputs']['source_gap_verified']))
    assert all(x['passed'] for x in (context, source, saddle, gap, gap_proof))
    assert gap_proof['candidate'] == cfg['inputs']['source_gap']
    with np.load(bound(context['payload']), allow_pickle=False) as archive:
        needed = archive['texture_uncovered_index'].astype(np.int64, copy=False)
    assert len(needed) == gap['cells'] == 63236 and np.all(np.diff(needed) > 0)
    with np.load(bound(source['payload']), allow_pickle=False) as archive:
        source_index = archive['native_index']
        pos_source = np.searchsorted(source_index, needed)
        assert np.array_equal(source_index[pos_source], needed)
        source_start = archive['z_start'][pos_source]
        driver_start = source_start.astype(np.float32)
        source_fixed = archive['saral_design_fixed'][pos_source].astype(bool)
    with np.load(bound(saddle['payload']), allow_pickle=False) as archive:
        saddle_index = archive['native_index']
        pos_saddle = np.searchsorted(saddle_index, needed)
        assert np.array_equal(saddle_index[pos_saddle], needed)
        outside = ~archive['post_saddle_domain'][pos_saddle].astype(bool)
        no_pass = ~np.logical_or.reduce(tuple(archive[k][pos_saddle].astype(bool)
                                         for k in ('ps_rel', 'ps_crest', 'ps_spur', 'ps_uzone')))
        no_pass &= ~archive['inside_held_pass_padded_context'][pos_saddle].astype(bool)
        post_start = archive['z_start'][pos_saddle]
        protected = archive['driver_protect'][pos_saddle].astype(bool)
    driver_source = bound(cfg['inputs']['driver']).read_text(encoding='utf-8')
    exact_order = all(token in driver_source for token in (
        'zs = F["z_start"][sw].astype(np.float32)',
        'zs = SARAL.restore(zs, saral_controls)',
        'z = zs.copy()',
        'z[sl][own] = d_[\'z\'][own]',
        'z_raw = z.copy()',
        'z[~dom] = zs[~dom]',
        'ftp_mask = (dom & np.isin(upl,'))
    checks = dict(all_source_indices_exact=bool(np.array_equal(source_index[pos_source], needed)),
                  all_post_saddle_indices_exact=bool(np.array_equal(saddle_index[pos_saddle], needed)),
                  outside_post_saddle_domain=bool(outside.all()),
                  no_held_pass_effect=bool(no_pass.all()),
                  source_cast_post_saddle_start_bits_equal=bool(driver_start.dtype == post_start.dtype
                      and driver_start.tobytes() == post_start.tobytes()),
                  finite_float32_start=bool(driver_start.dtype == np.float32 and np.isfinite(driver_start).all()),
                  original_held_cell_order_present=exact_order,
                  driver_protected_count_consistent=int(protected.sum()) == gap['driver_protected_cells'],
                  authored_fixed_count_consistent=int(source_fixed.sum()) == gap['saral_design_fixed_cells'])
    assert all(checks.values()), checks
    payload = report.parent / 'CARRAND_TEXTURE_HELD_RAW_CANDIDATE_v1.npz'
    with payload.open('xb') as output:
        np.savez_compressed(output, native_index=needed, raw_height_m=driver_start,
                            source_fixed=source_fixed)
    dest = report.parent / 'CARRAND_TEXTURE_HELD_RAW_CANDIDATE_v1.json'
    write_new_json(dest, dict(passed=True, checks=checks, inputs=cfg['inputs'], cells=len(needed),
        driver_protected_cells=int(protected.sum()), authored_fixed_cells=int(source_fixed.sum()),
        candidate_raw_height=dict(path=payload.relative_to(ROOT).as_posix(), **file_identity(payload)),
        independent_verification_passed=False, complete_raw_context=False, whole_fits_complete=False,
        scope='Sparse original held-cell raw candidate only. Original driver source and saved post-saddle/domain masks bound; independent verification still required.'))
    write_new_json(report, dict(passed=True,
        control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
