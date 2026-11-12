"""Exact GEDI observation identity at the calibration selection boundary."""
import numpy as np


def shot_membership(shot_numbers, selected):
    """Keep uint64 IDs in one integer domain, never float-promote mixed integers."""
    ids = np.asarray(shot_numbers)
    if ids.dtype != np.dtype('uint64') or ids.ndim != 1:
        raise ValueError('GEDI shot numbers must be a one-dimensional uint64 array')
    values = list(selected)
    if any(isinstance(v, (bool, np.bool_)) or not isinstance(v, (int, np.integer))
           or not 0 <= int(v) <= np.iinfo(np.uint64).max for v in values):
        raise ValueError('Selected shot IDs must be exact nonnegative uint64 integers')
    return np.isin(ids, np.asarray(values, dtype=np.uint64))
