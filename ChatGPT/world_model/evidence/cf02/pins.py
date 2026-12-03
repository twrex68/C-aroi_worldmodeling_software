"""Exact protected surface decomposition for the ce02 refinement repair.

The target surface is immutable. Reconstruct the bed/cover pair together;
reject cases needing more than a last-bit cover adjustment. This is numerical
initialization, not weathering, deposition, erosion or a relaxed height check.
"""
import math
import numpy as np


def exact_fixed_pair(bed, cover, fixed, targets, pitch, solid_fraction=.7):
    wanted = np.asarray(targets[fixed], dtype=float)
    old_cover = cover[fixed].copy()
    if not np.isfinite(wanted).all() or not np.isfinite(old_cover).all() or np.any(old_cover < 0.):
        raise ValueError('Invalid protected target or cover')
    new_bed = wanted-old_cover
    new_cover = wanted-new_bed
    scale = np.maximum(np.abs(wanted), np.abs(new_bed))
    allowance = np.spacing(scale)
    change = new_cover-old_cover
    if (not np.isfinite(new_bed).all() or not np.isfinite(new_cover).all()
            or np.any(new_cover < 0.) or np.any(np.abs(change) > allowance)
            or not np.array_equal(new_bed+new_cover, wanted)):
        raise ValueError('Exact protected surface needs more than a last-bit cover reconstruction')
    naive_error = new_bed+old_cover-wanted
    # No field is modified until every protected sample passes.
    bed[fixed] = new_bed
    cover[fixed] = new_cover
    np.testing.assert_array_equal((bed+cover)[fixed], wanted)
    return dict(protected_samples=int(fixed.sum()), exact_target_recovery=True,
        naive_mismatched_samples=int(np.count_nonzero(naive_error)),
        naive_maximum_error_m=float(np.max(np.abs(naive_error), initial=0.)),
        adjusted_cover_samples=int(np.count_nonzero(change)),
        maximum_cover_adjustment_m=float(np.max(np.abs(change), initial=0.)),
        solid_roundoff_adjustment_m3=math.fsum((solid_fraction*change*pitch**2).tolist()))


def regression_checks():
    targets = np.r_[np.linspace(100., 1500., 2001), -170., 0., 159.1427790445122].reshape(1, -1)
    cover = np.r_[np.linspace(.01, 4.91, 2001), .45, 0., 1.472193741].reshape(targets.shape)
    bed = np.zeros_like(cover)
    fixed = np.ones(targets.shape, bool)
    outcome = exact_fixed_pair(bed, cover, fixed, targets, 100.)
    assert outcome['naive_mismatched_samples'] > 0, 'Regression cases must expose old subtraction/addition defect'
    np.testing.assert_array_equal(bed+cover, targets)
    b = np.array([[4., 7.]])
    h = np.array([[.33, .91]])
    exact_fixed_pair(b, h, np.array([[True, False]]), np.array([[5.1, 999.]]), 50.)
    assert b[0, 1] == 7. and h[0, 1] == .91
    rejected = 0
    for target, soil in ((.1, 10.), (100., -1.), (np.nan, 1.)):
        b = np.array([[3.]])
        h = np.array([[soil]])
        try:
            exact_fixed_pair(b, h, np.ones((1, 1), bool), np.array([[target]]), 50.)
        except ValueError:
            assert b[0, 0] == 3. and h[0, 0] == soil
            rejected += 1
        else:
            raise AssertionError('Invalid/unrepresentable case must stop, not relax target')
    return dict(valid_grid=outcome, untouched_unfixed_pair=True, rejected_cases=rejected)
