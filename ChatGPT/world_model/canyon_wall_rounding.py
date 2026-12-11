"""Constrain same-age canyon-wall rounding by original drainage identities."""
import numpy as np
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter


def first_trunk_labels(receiver, receivers_first, trunk):
    labels = trunk.copy()
    for donor in receivers_first:
        if not labels[donor]:
            labels[donor] = labels[receiver[donor]]
    return labels


def round_walls(surface, wall, guard, receiver, receivers_first, special, trunk,
                samples, outlets, raw_basins, downstream_order):
    """Protect original sampled catchments while rounding intermediately sized steps."""
    labels = first_trunk_labels(receiver, receivers_first, trunk)
    band = gaussian_filter(surface, 6.0) - gaussian_filter(surface, 1.7)
    record = []
    # A mismatch fixes the entire original path and its competing neighbors.
    # The last projection protects all sampled paths and must converge.
    for iteration in range(5):
        editable = wall & ~guard
        weights = np.clip(distance_transform_edt(editable) / 4.0, 0, 1)
        if weights.sum() == 0:
            raise ValueError("No editable wall area remains")
        shift = weights * (band - np.sum(band * weights) / weights.sum())
        raw = raw_basins(surface + shift, outlets)[0]
        raw[special] = receiver[special]
        candidate_labels = first_trunk_labels(raw, downstream_order(raw), trunk)
        mismatch = samples & (candidate_labels != labels)
        record.append({"mismatched_labels": int(mismatch.sum()), "editable_cells": int(editable.sum())})
        if not mismatch.any():
            return shift, guard, record, labels
        if iteration == 3:
            mismatch = samples.copy()
        for donor in receivers_first[::-1]:
            if mismatch[donor]:
                mismatch[receiver[donor]] = True
        guard = guard | binary_dilation(mismatch.reshape(surface.shape), structure=np.ones((3, 3), bool))
    raise ValueError("Catchment projection did not converge")
