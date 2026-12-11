"""Lateral variation in the exposed width of cliff-forming beds on native walls."""
import numpy as np
from scipy.ndimage import binary_dilation, distance_transform_edt
from world_model.canyon_wall_rounding import first_trunk_labels


def shelf_adjustment(model, wall):
    q = model.material_coordinate_m
    spacing = model.layer_spacing_m
    half_cap = model.cap_thickness_m / 2
    # Within each package weaker lateral rock widens the adjacent erodible
    # interval. The vertical gradient through the cap increases so its outcrop
    # narrows on the slope. The native material coordinate follows fault throws.
    lo, hi = np.percentile(model.strength[wall], [10, 90])
    weakness = np.clip((hi - model.strength) / (hi - lo), 0, 1)
    phase = 2 * np.pi * (q - half_cap) / spacing
    # A sharper transition at the cap than in the intervening weak bed.
    shift = weakness * spacing * (0.16 * np.sin(phase) + 0.045 * np.sin(2 * phase))
    return shift * np.clip((model.cap_contact_m - q) / model.cap_thickness_m, 0, 1)


def exposed_pairs(model, wall):
    q = model.material_coordinate_m
    y, x = np.indices(wall.shape)
    nw = wall & ~np.isfinite(model.water_stage_m) & (y >= wall.shape[0]//2) & (x < wall.shape[1]//2)
    weak = model.strength <= np.median(model.strength[nw])
    exposed = nw & (q <= model.cap_contact_m)
    ids = np.arange(q.size).reshape(q.shape)
    pairs = []
    for dy, dx in [(0,4),(4,0),(4,4),(4,-4)]:
        a = ids[:ids.shape[0]-dy, max(0,-dx):ids.shape[1]-max(0,dx)]
        b = ids[dy:, max(0,dx):ids.shape[1]-max(0,-dx)]
        use = exposed.flat[a] & exposed.flat[b] & (weak.flat[a] | weak.flat[b])
        pairs.append((a[use], b[use]))
    return np.concatenate([a for a,b in pairs]), np.concatenate([b for a,b in pairs])


def exposure_pct(q, pairs, spacing, thickness):
    layer = np.floor(q / spacing)
    within = np.remainder(q, spacing)
    cap = (within > 0) & (within <= thickness)
    a, b = pairs
    if not a.size:
        raise ValueError("No qualified native northwest bed pairs")
    return 100 * np.mean(cap.flat[a] & cap.flat[b] & (layer.flat[a] == layer.flat[b]))


def project_adjustment(z, adjustment, wall, guard, rec, order, special, trunk, samples,
                       outlets, raw_basins, downstream_order):
    labels = first_trunk_labels(rec, order, trunk)
    iterations = []
    for iteration in range(5):
        editable = wall & ~guard
        w = np.clip(distance_transform_edt(editable)/4, 0, 1)
        if not w.any():
            raise ValueError("No eligible wall remains")
        shift = w * (adjustment - np.sum(w * adjustment) / w.sum())
        raw = raw_basins(z + shift, outlets)[0]
        raw[special] = rec[special]
        mismatch = samples & (first_trunk_labels(raw, downstream_order(raw), trunk) != labels)
        iterations.append({"mismatched_labels": int(mismatch.sum()), "editable_cells": int(editable.sum())})
        if not mismatch.any():
            return shift, guard, iterations, labels
        if iteration == 3:
            mismatch = samples.copy()
        for donor in order[::-1]:
            if mismatch[donor]:
                mismatch[rec[donor]] = True
        guard = guard | binary_dilation(mismatch.reshape(z.shape), structure=np.ones((3,3),bool))
    raise ValueError("Catchment projection did not converge")
