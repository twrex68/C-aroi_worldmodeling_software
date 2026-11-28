"""Use both validated valley evaluator shortcuts inside a native terrain worker."""

from contextlib import contextmanager

from world_model.evidence.lh37 import curve_bounds
from world_model.evidence.ph37 import efficient_field


@contextmanager
def exact_hill_evaluation():
    """Apply exact candidate bounds and pointwise evaluation for this process.

    The caller can set NUMBA_NUM_THREADS to its owned CPU allowance before importing Numba.
    """
    original=curve_bounds._evaluate
    curve_bounds._evaluate=efficient_field.contribution
    try:
        with curve_bounds.conservative_curve_bounds():
            yield
    finally:
        curve_bounds._evaluate=original
