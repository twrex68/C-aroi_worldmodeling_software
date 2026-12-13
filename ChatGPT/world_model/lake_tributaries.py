"""Extract terrain-fed channels from a saved, complete divergent-lake valley system."""
from __future__ import annotations

import numpy as np
from cearoi_metric_v1 import gc_km

from .lake_divergence import require, steepest_receivers


# Sensitivity settings for stream initiation, in square kilometres of dry catchment.
# These scales describe candidate feeder networks; the authored trunks have no cutoff.
DEFAULT_THRESHOLDS_KM2 = (250., 1000., 5000.)


def native_dry_areas(transform, native_yx):
    """Integrate the spherical area of each affine native pixel over its footprint."""
    latitude = transform.latlon(*native_yx.T)[0]
    _, dy, dx = transform.lat_affine()
    # Latitude is affine in both native axes. Integrating cos(latitude) over
    # [-0.5, 0.5]^2 adds one sinc factor for each latitude increment (degrees).
    return transform.cell_area_km2(latitude) * np.sinc(dy / 360.) * np.sinc(dx / 360.)


def _paths(nodes, receivers, position, n_cells):
    """Partition selected off-trunk nodes into disjoint maximal reaches in flow order."""
    indegree = np.bincount(receivers[nodes], minlength=n_cells)
    is_stream = np.zeros(n_cells, dtype=bool)
    is_stream[nodes] = True
    offsets, members = [0], []
    for start in nodes[indegree[nodes] != 1]:
        cell = start
        while True:
            members.append(position[cell])
            cell = receivers[cell]
            if not is_stream[cell] or indegree[cell] != 1:
                break
        offsets.append(len(members))
    require(len(members) == len(nodes), 'Incomplete tributary reach partition')
    return np.asarray(offsets, dtype=np.int32), np.asarray(members, dtype=np.int32), indegree


def build_tributaries(fields, box, transform, thresholds_km2=DEFAULT_THRESHOLDS_KM2,
                      *, independent_coast_yx=()):
    """Return (network arrays, measurements) for one complete native terrain system.

    Every selected cell stores its immediate raw D8 receiver and first contact
    with the existing main channel or a separately identified marine terminal.
    Area accrues upstream of that first contact only. Each scale's path table
    partitions its cells into ordered segments. An outgoing edge on the last
    node reaches the next segment's confluence, a trunk or a coastal receiver.
    Optional independent marine terminals must carry successive saved catchment
    codes after the authored outlets, in the supplied native coordinate order.
    """
    levels = np.asarray(thresholds_km2, dtype=float)
    require(levels.ndim == 1 and levels.size and np.isfinite(levels).all()
            and levels[0] > 0 and (np.diff(levels) > 0).all(),
            'Tributary thresholds must be positive and strictly increasing')
    box = np.asarray(box, dtype=np.int64)
    surface = np.asarray(fields['surface_m'])
    channels = np.asarray(fields['channel_id'])
    labels = np.asarray(fields['catchment'])
    eligible = np.asarray(fields['eligible_land'], dtype=bool)
    require(surface.ndim == 2 and box.shape == (4,) and tuple(box[2:] - box[:2]) == surface.shape
            and eligible.shape == channels.shape == labels.shape == surface.shape,
            'Tributaries require a matching complete terrain box and masks')
    shape = surface.shape

    def native_yx(flat):
        return (np.column_stack(np.unravel_index(flat, shape)) + box[:2]).astype(np.int32)

    def flat_index(yx):
        local = np.asarray(yx, dtype=np.int64) - box[:2]
        require(local.shape == (2,) and ((local >= 0) & (local < shape)).all(),
                'Coastal control outside the terrain box')
        return int(np.ravel_multi_index(local, shape))

    def distance(a, b):
        return 1000. * gc_km(*transform.latlon(*a.T), *transform.latlon(*b.T))

    elevation = surface.ravel()
    active = np.isfinite(elevation)
    trunk = channels.ravel() != 0
    require(active.any() and trunk.any() and active[trunk].all(), 'Missing marked channel terrain')
    n_outlets = int(channels.max())
    mouths = [flat_index(fields[f'outlet_{k}'][-1, :2]) for k in range(1, n_outlets + 1)]
    require(np.array_equal(channels.ravel()[mouths], np.arange(1, n_outlets + 1)),
            'Coastal controls must end on their marked channel')
    independent = [flat_index(yx) for yx in independent_coast_yx]
    require(all(active[cell] and not eligible.flat[cell] and not trunk[cell] for cell in independent),
            'Independent coastal terminals require identified wet cells outside the main channels')
    terminals = np.asarray(mouths + independent, dtype=np.int64)
    require(len(np.unique(terminals)) == len(terminals), 'Coastal controls must be distinct')

    receivers = steepest_receivers(surface, box, distance).ravel()
    cells = np.flatnonzero(active)
    actual_sinks = cells[receivers[cells] == cells]
    require(np.array_equal(actual_sinks, np.sort(terminals)), 'Unintended raw terrain sink or lost mouth')
    first_contact = np.full(surface.size, -1, dtype=np.int32)
    stop = trunk.copy()
    stop[independent] = True
    first_contact[stop] = np.flatnonzero(stop)
    destination = np.zeros(surface.size, dtype=np.int32)
    destination[terminals] = np.arange(1, len(terminals) + 1)

    order = cells[np.argsort(elevation[cells], kind='stable')]
    for cell in order:
        downstream = receivers[cell]
        if cell != downstream:
            destination[cell] = destination[downstream]
        if not stop[cell]:
            first_contact[cell] = first_contact[downstream]
    require((destination[cells] > 0).all() and np.array_equal(destination[cells], labels.ravel()[cells]),
            'Terrain flow left a saved outlet catchment')
    require((first_contact[cells] >= 0).all() and
            np.array_equal(destination[first_contact[cells]], destination[cells]),
            'A feeder failed to reach its own trunk or coast')
    require(np.array_equal(destination[trunk], channels.ravel()[trunk]),
            'A marked trunk drains towards a different mouth')
    dry = np.flatnonzero(active & eligible.ravel() & ~trunk)
    require(len(dry) and (eligible.ravel()[cells] | stop[cells]).all(),
            'Unidentified wet cells outside the marked receiving network')
    area = native_dry_areas(transform, native_yx(dry))
    require(np.isfinite(area).all() and (area > 0).all(), 'Invalid native dry pixel area')
    accumulating = np.zeros(surface.size)
    accumulating[dry] = area
    for cell in order[::-1]:
        if not stop[cell]:
            accumulating[receivers[cell]] += accumulating[cell]

    # Each dry component has one last cell before first contact. Distinct
    # components may deliver into the very same trunk station from different sides.
    ends = dry[stop[receivers[dry]]]
    ends_area = np.bincount(destination[ends], weights=accumulating[ends], minlength=len(terminals)+1)
    dry_area = np.bincount(destination[dry], weights=area, minlength=len(terminals)+1)
    require(np.allclose(ends_area, dry_area, rtol=1.e-11, atol=1.e-7),
            'Per-outlet dry area conservation failed')

    nodes = dry[accumulating[dry] >= levels[0]]
    position = np.full(surface.size, -1, dtype=np.int32)
    position[nodes] = np.arange(len(nodes))
    arrays = dict(node_yx=native_yx(nodes), receiver_yx=native_yx(receivers[nodes]),
                  first_contact_yx=native_yx(first_contact[nodes]), outlet_code=destination[nodes],
                  contributing_km2=accumulating[nodes], delivery_from_yx=native_yx(ends),
                  delivery_to_yx=native_yx(receivers[ends]), delivery_outlet_code=destination[ends],
                  delivery_km2=accumulating[ends])
    scales = []
    for i, threshold in enumerate(levels):
        selected = nodes[accumulating[nodes] >= threshold]
        offsets, members, indegree = _paths(selected, receivers, position, surface.size)
        arrays[f't{i}_path_offsets'] = offsets
        arrays[f't{i}_path_node'] = members
        rows = []
        for code, mouth in enumerate(terminals, 1):
            by_outlet = selected[destination[selected] == code]
            joins = by_outlet[stop[receivers[by_outlet]]]
            largest = None
            if len(joins):
                donor = joins[np.argmax(accumulating[joins])]
                largest = dict(area_km2=float(accumulating[donor]), last_dry_yx=native_yx([donor])[0].tolist(),
                               first_contact_yx=native_yx([receivers[donor]])[0].tolist())
            coastal = receivers[joins] == mouth
            rows.append(dict(outlet_code=code, mouth_yx=native_yx([mouth])[0].tolist(),
                             outlet_kind='authored_mouth' if code <= n_outlets else 'independent_coast',
                             dry_area_km2=float(dry_area[code]), accounted_area_km2=float(ends_area[code]),
                             selected_area_km2=float(accumulating[joins].sum()), feeder_count=len(joins),
                             directly_at_mouth=int(coastal.sum()), channel_above_mouth=int((~coastal).sum()),
                             stream_cells=len(by_outlet), headwaters=int((indegree[by_outlet] == 0).sum()),
                             confluences=int((indegree[by_outlet] >= 2).sum()), largest_feeder=largest))
        scales.append(dict(threshold_km2=float(threshold), stream_cells=len(selected),
                           reaches=len(offsets) - 1, outlets=rows))
    report = dict(terrain_cells=len(cells), contributing_dry_cells=len(dry),
                  native_dry_pixel_km2_min_max=[float(area.min()), float(area.max())],
                  dry_area_km2=float(area.sum()), dry_area_delivered_km2=float(ends_area.sum()),
                  independent_coastal_outlets=len(independent), grades_modified=0,
                  raw_unintended_sinks=0, raw_cross_divide_cells=0, scales=scales)
    return arrays, report
