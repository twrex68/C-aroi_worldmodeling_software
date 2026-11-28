"""Refine a registered ordinary shoreline while retaining its native dry and ocean centres."""

import numpy as np
from scipy import ndimage as nd

from world_model.evidence.ht35.landform import gradnoise
from world_model.lp_district_window import INPUTS, grid_window
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared


def longest_run(rows):
    maximum = 0
    for line in rows:
        changed = np.diff(np.r_[False, line, False].astype(np.int8))
        start = np.flatnonzero(changed == 1)
        end = np.flatnonzero(changed == -1)
        if len(start):
            maximum = max(maximum, int(np.max(end - start)))
    return maximum


def face_measures(coverage, fine_wet, ny, nx):
    y_faces = coverage[:-1] & coverage[1:] & (fine_wet[:-1] != fine_wet[1:])
    x_faces = coverage[:, :-1] & coverage[:, 1:] & (fine_wet[:, :-1] != fine_wet[:, 1:])
    y_boundary = y_faces[ny - 1::ny]
    x_boundary = x_faces[:, nx - 1::nx]
    return dict(dry_wet_faces=int(y_faces.sum() + x_faces.sum()),
                native_boundary_faces=int(y_boundary.sum() + x_boundary.sum()),
                longest_native_boundary_run_fine_cells=max(longest_run(y_boundary), longest_run(x_boundary.T)))


def refine(root, z, coords, native_marine, step, seed):
    """Build a smooth coast and its bank grade in place. Return fixed wet samples and geometry metrics."""
    ny, nx = z.shape[-2:]
    check = np.argwhere(native_marine).ravel()
    witness = coords[check]
    lo = witness.min(axis=0) - 6
    hi = witness.max(axis=0) + 7
    box = [*lo.tolist(), *hi.tolist()]
    declared.require_inside("lp", box, root=root)
    source = root / INPUTS["partition"][0]
    checked_sha(source, INPUTS["partition"][1])
    source_classes = grid_window(source, "cls", box)
    source_lakes = grid_window(source, "lake_id", box)
    ocean_label, _ = nd.label((source_classes <= 1) & (source_lakes == 0))
    existing = np.unique(ocean_label[tuple((witness - lo).T)])
    assert np.all(existing > 0), "Original shoreline centre no longer lies in source marine water"
    ocean = np.isin(ocean_label, existing)
    original = (nd.distance_transform_edt(~ocean, sampling=step) -
                nd.distance_transform_edt(ocean, sampling=step))
    smoothed = nd.gaussian_filter(original, .53)
    floor = .24 * min(step)
    control = np.where(ocean, np.minimum(smoothed, -floor), np.maximum(smoothed, floor))
    coefficients = nd.spline_filter(control, order=3)
    select = np.flatnonzero(np.all((coords >= lo + 2) & (coords < hi - 2), axis=1))
    site = coords[select]
    site_low = site.min(axis=0)
    tile_size = np.array([ny, nx])
    extent = (site.max(axis=0) - site_low + 1) * tile_size
    land_and_ocean = np.zeros(extent, bool)
    provisional = np.zeros(extent, bool)
    baseline = np.zeros(extent, bool)
    yr, xr = np.indices((ny, nx), dtype=float)
    yr = (yr + .5) / ny - .5
    xr = (xr + .5) / nx - .5
    distances = {}
    for k, q in zip(select, site):
        y, x = (q - site_low) * tile_size
        slab = np.s_[y:y+ny, x:x+nx]
        sy, sx = q - lo
        distance = nd.map_coordinates(coefficients, [sy + yr, sx + xr], order=3, prefilter=False)
        yp, xp = (q[0] + yr) * step[0], (q[1] + xr) * step[1]
        bend = .17 + .16 * np.sin(yp * .369 + xp * .713 + .37)
        offset = (bend + .29 * gradnoise(yp, xp, 2.1, .53, seed) +
                  .14 * gradnoise(yp, xp, .88, -.67, seed + 31) +
                  .045 * gradnoise(yp, xp, .37, .91, seed + 115))
        distance += np.exp(-.5 * (distance / .93)**2) * offset
        assert (distance[ny // 2, nx // 2] < 0) == native_marine[k], q.tolist()
        provisional[slab] = distance <= 0.
        land_and_ocean[slab] = True
        baseline[slab] = native_marine[k]
        distances[k] = distance
    # Only fine water with a four-neighbour path to original marine water receives ocean stage.
    label, _ = nd.label(provisional)
    centres = (witness - site_low) * tile_size + tile_size // 2
    true_ids = np.unique(label[tuple(centres.T)])
    assert np.all(true_ids > 0)
    fixed = np.isin(label, true_ids)
    wet = np.broadcast_to(native_marine[:, None, None], z.shape).copy()
    for k, q in zip(select, site):
        y, x = (q - site_low) * tile_size
        actual = fixed[y:y+ny, x:x+nx]
        wet[k] = actual
        distance = np.maximum(.001, distances[k])
        bank = .018 + .84 * distance + .31 * distance**1.32
        weight = np.clip(distance / 3.3, 0., 1.)
        weight = weight * weight * (3. - 2. * weight)
        z[k] = z[k] * weight + bank * (1. - weight)
        z[k, actual] = 0.
    assert np.all(wet[:, ny // 2, nx // 2] == native_marine)
    assert np.all(z[~wet] > 0.) and np.all(z[wet] == 0.)
    initial = face_measures(land_and_ocean, baseline, ny, nx)
    curved = face_measures(land_and_ocean, fixed, ny, nx)
    assert curved["dry_wet_faces"] > 0
    if (curved["native_boundary_faces"] >= initial["native_boundary_faces"] or
            curved["longest_native_boundary_run_fine_cells"] >= min(ny, nx)):
        raise ValueError(f"Refined shore leaves a full native boundary step. Original {initial}. Refined {curved}.")
    return wet, dict(source_window=box, original_marine_centres=witness.tolist(), all_native_centres_exact=True,
                     all_wet_connected_to_a_mapped_marine_centre=True, exact_stage_m=0.,
                     changed_fine_positions=int(np.sum(fixed != baseline)),
                     baseline_square_edges=initial, refined_coast_edges=curved)
