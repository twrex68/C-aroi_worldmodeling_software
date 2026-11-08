"""Independent index, mask, source-bit and driver-order check of held raw context."""
import ast
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    candidate = load_json(bound(cfg['inputs']['candidate']))
    source = load_json(bound(cfg['inputs']['source_columns']))
    saddle = load_json(bound(cfg['inputs']['post_saddle']))
    context = load_json(bound(cfg['inputs']['postfit_context']))
    assert candidate['passed'] and not candidate['independent_verification_passed']
    assert candidate['inputs']['source_columns'] == cfg['inputs']['source_columns']
    assert candidate['inputs']['post_saddle'] == cfg['inputs']['post_saddle']
    assert candidate['inputs']['postfit_context'] == cfg['inputs']['postfit_context']
    with np.load(bound(context['payload']), allow_pickle=False) as archive:
        width = context['native_shape'][1]
        texture = np.unpackbits(archive['packed_texture_support'], axis=1,
                                count=width, bitorder='little').astype(bool)
        covered = np.unpackbits(archive['packed_source_covered'], axis=1,
                                count=width, bitorder='little').astype(bool)
        expected = np.flatnonzero(texture & ~covered)
    with np.load(bound(candidate['candidate_raw_height']), allow_pickle=False) as archive:
        index = archive['native_index']
        heights = archive['raw_height_m']
        fixed = archive['source_fixed']
    with np.load(bound(source['payload']), allow_pickle=False) as archive:
        source_index = archive['native_index']
        intersect, at_source, at_needed = np.intersect1d(source_index, expected,
            assume_unique=True, return_indices=True)
        source_heights = archive['z_start'][at_source]
        source_fixed = archive['saral_design_fixed'][at_source]
    with np.load(bound(saddle['payload']), allow_pickle=False) as archive:
        saddle_index = archive['native_index']
        intersect_saddle, at_saddle, _ = np.intersect1d(saddle_index, expected,
            assume_unique=True, return_indices=True)
        post_heights = archive['z_start'][at_saddle]
        clear = ~archive['post_saddle_domain'][at_saddle].astype(bool)
        for name in ('ps_rel', 'ps_crest', 'ps_spur', 'ps_uzone',
                     'inside_held_pass_padded_context'):
            clear &= ~archive[name][at_saddle].astype(bool)
    driver_text = bound(cfg['inputs']['driver']).read_text(encoding='utf-8')
    ast.parse(driver_text)
    ordered = [driver_text.index(token) for token in (
        'zs = F["z_start"][sw].astype(np.float32)',
        'zs = SARAL.restore(zs, saral_controls)',
        'z = zs.copy()',
        'z_raw = z.copy()',
        'z[~dom] = zs[~dom]',
        'ftp_mask = (dom & np.isin(upl,',
        'z = SARAL.restore(z, saral_controls)')]
    checks = dict(original_texture_gap_rederived=bool(np.array_equal(index, expected)),
        complete_source_and_post_saddle_sets=bool(np.array_equal(intersect, expected)
            and np.array_equal(intersect_saddle, expected)
            and np.array_equal(at_needed, np.arange(len(expected)))),
        exact_driver_cast_source_bits=bool(heights.dtype == np.float32
            and heights.tobytes() == source_heights.astype(np.float32).tobytes()),
        exact_post_saddle_bits=bool(heights.dtype == post_heights.dtype
            and heights.tobytes() == post_heights.tobytes()),
        all_outside_post_saddle_and_pass=bool(clear.all()),
        authored_fixed_bits=bool(np.array_equal(fixed, source_fixed)),
        finite_float32=bool(heights.dtype == np.float32 and np.isfinite(heights).all()),
        original_driver_operation_order=ordered == sorted(ordered),
        original_driver_held_fit_masks=('z[~dom] = zs[~dom]' in driver_text
            and 'ftp_mask = (dom & np.isin(upl,' in driver_text))
    dest = report.parent / 'CARRAND_TEXTURE_HELD_RAW_VERIFIED_v1.json'
    write_new_json(dest, dict(passed=all(checks.values()), checks=checks,
        inputs=cfg['inputs'], cells=len(expected), original_driver_operation_offsets=ordered,
        raw_subset_qualified=all(checks.values()), complete_raw_context=False,
        whole_fits_complete=False,
        scope='Independent exact sparse held-cell raw subset proof. Global raw-context coverage, ordered whole fits and downstream terrain remain pending.'))
    write_new_json(report, dict(passed=all(checks.values()),
        control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
