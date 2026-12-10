"""Finite water storage and supplied sediment on an unchanged native bed.

The priority flood computes a hydraulic *potential*, never a replacement DEM.
Actual water stages require supplied water volume. This reduced basin solver
uses raw-bed catchments, their lowest saddles and hypsometric storage. It is
for manufactured open-border domains; authored lake stages/outlets need their
own carried controls before world dispatch.
"""
from dataclasses import dataclass
import heapq

import numpy as np
from numba import njit
from scipy import ndimage


MOVES = np.array(((-1, 0), (1, 0), (0, -1), (0, 1),
                  (-1, -1), (-1, 1), (1, -1), (1, 1)), dtype=np.int64)


@njit(cache=True)
def _raw_basins(z, outlets):
    h, w = z.shape
    receiver = np.arange(z.size, dtype=np.int32)
    labels = np.full(z.size, -1, np.int32)
    count = 0
    for y in range(h):
        for x in range(w):
            n = y*w+x
            if outlets[y, x]:
                labels[n] = 0
                continue
            best = 0.
            for dy, dx in MOVES:
                yy, xx = y+dy, x+dx
                if 0 <= yy < h and 0 <= xx < w:
                    fall = (z[y, x]-z[yy, xx])/np.hypot(dy, dx)
                    if fall > best:
                        best = fall
                        receiver[n] = yy*w+xx
            if receiver[n] == n:
                count += 1
                labels[n] = count
    for n in np.argsort(z.ravel()):
        if labels[n] < 0:
            labels[n] = labels[receiver[n]]
    return receiver, labels, count


@njit(cache=True)
def _potential(z, outlets):
    h, w = z.shape
    potential = np.full(z.shape, np.inf)
    parent = np.full(z.size, -1, np.int32)
    order = np.empty(z.size, np.int32)
    queue = [(0., np.int64(0))]
    queue.pop()
    for y in range(h):
        for x in range(w):
            if outlets[y, x]:
                potential[y, x] = z[y, x]
                parent[y*w+x] = y*w+x
                heapq.heappush(queue, (z[y, x], np.int64(y*w+x)))
    cursor = 0
    while queue:
        level, n = heapq.heappop(queue)
        order[cursor] = n
        cursor += 1
        y, x = n//w, n%w
        for dy, dx in MOVES:
            yy, xx = y+dy, x+dx
            if 0 <= yy < h and 0 <= xx < w and not np.isfinite(potential[yy, xx]):
                potential[yy, xx] = max(level, z[yy, xx])
                parent[yy*w+xx] = n
                heapq.heappush(queue, (potential[yy, xx], np.int64(yy*w+xx)))
    return potential, parent, order


def spill_potential(elevation_m, outlets):
    """Return minimum hydraulic potential, outlet forest and downstream order.

    The forest may climb dry bed. It is a water-routing possibility only, not
    evidence that water has filled the corresponding depression.
    """
    z, out = np.asarray(elevation_m, float), np.asarray(outlets, bool)
    if z.ndim != 2 or out.shape != z.shape or not out.any() or not np.isfinite(z).all():
        raise ValueError('Finite native bed and represented external water ports required')
    return _potential(z, out)


@dataclass
class BasinWater:
    stage_m: np.ndarray
    storage_m3: np.ndarray
    basin_labels: np.ndarray
    potential_m: np.ndarray
    spill_receiver: np.ndarray
    receiver: np.ndarray
    downstream_order: np.ndarray
    group_stage_m: dict
    exported_m3: float
    supplied_m3: float
    residual_m3: float
    spacing_m: float
    spills: list
    exchange: dict | None = None


def _saddle_edges(z, labels):
    """Lowest represented D8 pass for each pair of adjacent raw catchments."""
    pairs, levels, crossings = [], [], []
    h, w = z.shape
    cells = np.arange(z.size).reshape(z.shape)
    for dy, dx in ((1, 0), (0, 1), (1, 1), (1, -1)):
        a = np.s_[max(0, -dy):min(h, h-dy), max(0, -dx):min(w, w-dx)]
        b = np.s_[max(0, dy):min(h, h+dy), max(0, dx):min(w, w+dx)]
        first, second = labels[a], labels[b]
        use = first != second
        pairs.append(np.sort(np.column_stack((first[use], second[use])), axis=1))
        levels.append(np.maximum(z[a][use], z[b][use]))
        edge = np.column_stack((cells[a][use], cells[b][use]))
        edge[first[use] > second[use]] = edge[first[use] > second[use], ::-1]
        crossings.append(edge)
    pairs, levels, crossings = np.concatenate(pairs), np.concatenate(levels), np.concatenate(crossings)
    if not len(levels):
        return np.empty((0, 2), np.int32), levels, np.empty((0, 2), np.int32)
    order = np.lexsort((levels, pairs[:, 1], pairs[:, 0]))
    pairs, levels, crossings = pairs[order], levels[order], crossings[order]
    first = np.r_[True, np.any(pairs[1:] != pairs[:-1], axis=1)]
    pairs, levels, crossings = pairs[first], levels[first], crossings[first]
    order = np.argsort(levels, kind='stable')
    return pairs[order], levels[order], crossings[order]


@njit(cache=True)
def _lake_route(z, labels, group, stage, inside, outside, receiver):
    """An acyclic water-surface route from a full lake to its actual pass."""
    h, w = z.shape
    todo = np.empty(z.size, np.int32)
    seen = np.zeros(z.size, np.bool_)
    todo[0] = inside
    seen[inside] = True
    receiver[inside] = outside
    start, end = 0, 1
    while start < end:
        n = todo[start]
        start += 1
        y, x = n//w, n%w
        for dy, dx in MOVES:
            yy, xx = y+dy, x+dx
            if 0 <= yy < h and 0 <= xx < w:
                nn = yy*w+xx
                if (not seen[nn] and labels[yy, xx] == group
                        and z[yy, xx] <= stage+1.e-9):
                    seen[nn] = True
                    receiver[nn] = n
                    todo[end] = nn
                    end += 1
    return receiver


@njit(cache=True)
def _downstream_order(receiver):
    donors = np.zeros(len(receiver), np.int32)
    for n in range(len(receiver)):
        r = receiver[n]
        if r != n:
            donors[r] += 1
    queue = np.empty(len(receiver), np.int32)
    end = 0
    for n in range(len(receiver)):
        if donors[n] == 0:
            queue[end] = n
            end += 1
    start = 0
    while start < end:
        n = queue[start]
        start += 1
        r = receiver[n]
        if r != n:
            donors[r] -= 1
            if donors[r] == 0:
                queue[end] = r
                end += 1
    if end != len(receiver):
        raise ValueError('Finite-water routes contain a cycle')
    return queue[::-1].copy()


def fill_spill(elevation_m, outlets, supplied_water_m3, *, spacing_m=50., storage_m3=None,
               flow_partition='single', spill_ports=None):
    """Store supplied water and spill only the excess above actual saddle capacity.

    Previous storage is an input volume, retained across changing terrain.
    Water cannot raise the bed. All incoming water is retained or exported.

    Opt-in ``flow_partition='mfd'`` supplies basin volumes and routes spill
    packets with terrain_history's dry MFD fractions, frozen for this interval.
    ``exchange`` then carries that interval flux; the historical single-node
    ``receiver`` is only a connectivity witness, not its discharge graph.
    Optional spill_ports are (inside_node, outside_node, share) triples at
    actual lowest saddles. This does not impose authored LP lake controls.
    """
    z, out = np.asarray(elevation_m, float), np.asarray(outlets, bool)
    if (z.ndim != 2 or min(z.shape) < 3 or out.shape != z.shape or not out.any()
            or not np.isfinite(z).all() or not np.isfinite(spacing_m) or spacing_m <= 0):
        raise ValueError('Finite native bed, metric and external ports required')
    added = np.broadcast_to(np.asarray(supplied_water_m3, float), z.shape).copy()
    retained = np.zeros(z.shape) if storage_m3 is None else np.asarray(storage_m3, float)
    if (retained.shape != z.shape or not np.isfinite(added).all() or not np.isfinite(retained).all()
            or np.any(added < 0.) or np.any(retained < 0.)):
        raise ValueError('Finite nonnegative supplied and retained water volumes required')
    volume = added+retained
    area = spacing_m**2
    raw, labels_flat, count = _raw_basins(z, out)
    labels = labels_flat.reshape(z.shape)
    if flow_partition not in ('single', 'mfd') or (spill_ports is not None and flow_partition != 'mfd'):
        raise ValueError('Use single or mfd partition; explicit spill ports require mfd')
    partition = None
    if flow_partition == 'mfd':
        from .terrain_water_partition import WaterPartition
        partition = WaterPartition(z, out, added, retained, spacing_m, labels, count, spill_ports)
    potential, forest, downstream = spill_potential(z, out)
    if not np.any(volume) and partition is None:
        return BasinWater(np.full(z.shape, np.nan), np.zeros(z.shape), labels,
            potential, forest, raw.copy(), _downstream_order(raw), {},
            0., 0., 0., float(spacing_m), [])
    totals = (np.bincount(labels_flat, weights=volume.ravel(), minlength=count+1)
              if partition is None else partition.input_by_basin.copy())
    needed = np.bincount(labels_flat,
        weights=np.maximum(0., potential-z).ravel()*area, minlength=count+1)
    # This is a sufficient finite-volume certificate, not infinite flooding:
    # every raw basin independently has enough actual water for its complete
    # minimax-potential storage. Uniform long-episode runoff often satisfies
    # this cheap test, avoiding an unnecessary basin-hierarchy event loop.
    if partition is None and np.all(totals[1:] >= needed[1:]):
        wet = potential > z
        stored = np.maximum(0., potential-z)*area
        components, _ = ndimage.label(wet, structure=np.ones((3, 3), bool))
        terminal = np.flatnonzero((raw == np.arange(z.size)) & (labels_flat > 0))
        lookup = np.zeros(count+1, np.int32)
        lookup[labels_flat[terminal]] = components.ravel()[terminal]
        actual_labels = lookup[labels_flat].reshape(z.shape)
        group_stages = {int(label): float(potential.ravel()[node])
            for node, label in zip(terminal, components.ravel()[terminal]) if label > 0}
        supplied = float(volume.sum())
        exported = supplied-float(stored.sum())
        residual = float(stored.sum()+exported-supplied)
        stage = np.where(wet, potential, np.nan)
        receiver = forest if supplied > 0. else raw
        return BasinWater(stage, stored, actual_labels, potential, forest,
            receiver.copy(), _downstream_order(receiver), group_stages,
            exported, supplied, residual, float(spacing_m),
            [dict(finite_volume_full_potential_certificate=True,
                  exported_m3=exported, raw_basins=count)])
    exported = float(totals[0])
    totals[0] = 0.
    parent = np.arange(count+1)
    sorted_cells = np.argsort(labels_flat, kind='stable')
    breaks = np.flatnonzero(np.r_[True, labels_flat[sorted_cells][1:] != labels_flat[sorted_cells][:-1], True])
    groups = {int(labels_flat[part[0]]): part for part in np.split(sorted_cells, breaks[1:-1]) if len(part)}
    groups.pop(0, None)
    edges, saddles, crossings = _saddle_edges(z, labels)
    incident = [[] for _ in range(count+1)]
    for edge, (left, right) in enumerate(edges):
        incident[int(left)].append(edge)
        incident[int(right)].append(edge)
    for heap in incident:
        heapq.heapify(heap)
    flat = z.ravel()

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return int(i)

    capacity_cache = {}
    def capacity(i, stage):
        key=(i,stage)
        if key not in capacity_cache:
            capacity_cache[key]=float(np.maximum(0., stage-flat[groups[i]]).sum()*area)
        return capacity_cache[key]

    def next_spill(i):
        # Edge indices already follow the stable global saddle order. Each
        # basin examines only incident edges; internal edges are retired once.
        heap = incident[i]
        while heap:
            index = heap[0]
            a, b = edges[index]
            stage = saddles[index]
            first, second = crossings[index]
            a, b = root(a), root(b)
            if a == b:
                heapq.heappop(heap)
                continue
            if a == i:
                return b, float(stage), int(first), int(second)
            if b == i:
                return a, float(stage), int(second), int(first)
        return None, np.inf, -1, -1

    queue = [(next_spill(i)[1], i) for i in range(1, count+1) if totals[i] > 0.]
    heapq.heapify(queue)
    queued = {i for _, i in queue}
    from spill_cache import Events
    events, spills = 0, Events()
    previous_export=exported
    while queue:
        saved, i = heapq.heappop(queue)
        queued.discard(i)
        if root(i) != i:
            continue
        j, stage, inside, outside = next_spill(i)
        if j is None:
            continue
        if stage < saved-1.e-12:
            heapq.heappush(queue, (stage, i))
            queued.add(i)
            continue
        cap = capacity(i, stage)
        excess = totals[i]-cap
        tolerance = max(1.e-8, totals[i]*1.e-13)
        if excess <= tolerance:
            continue
        if partition is not None and (j == 0 or totals[j] < capacity(j, stage)-1.e-8):
            totals[i] = cap
            for target, amount in partition.spill(i, stage, inside, outside, excess, root):
                spills.append(dict(from_basin=i, to_basin=target,
                                   volume_m3=amount, sill_m=stage))
                if target == i:
                    # Gross algebraic return is in the flux ledger; the
                    # source's net excess was already removed exactly once.
                    continue
                if target == 0:
                    exported += amount
                else:
                    totals[target] += amount
                    if target not in queued:
                        heapq.heappush(queue, (next_spill(target)[1], target))
                        queued.add(target)
        elif j == 0:
            totals[i] = cap
            exported += excess
            spills.append(dict(from_basin=i, to_basin=0, volume_m3=float(excess), sill_m=stage))
        elif totals[j] >= capacity(j, stage)-1.e-8:
            _, lower, _, _ = next_spill(j)
            if lower < stage-1.e-12 and totals[j] > capacity(j, lower)+1.e-8:
                heapq.heappush(queue, (stage, i))
                queued.add(i)
                if j not in queued:
                    heapq.heappush(queue, (lower, j))
                    queued.add(j)
                continue
            parent[j] = i
            capacity_cache.clear()
            if partition is not None: partition.invalidate()
            incident[i].extend(incident[j])
            heapq.heapify(incident[i])
            incident[j] = []
            groups[i] = np.concatenate((groups[i], groups.pop(j)))
            totals[i] += totals[j]
            totals[j] = 0.
            if i not in queued:
                heapq.heappush(queue, (next_spill(i)[1], i))
                queued.add(i)
        else:
            totals[i] = cap
            totals[j] += excess
            spills.append(dict(from_basin=i, to_basin=j, volume_m3=float(excess), sill_m=stage))
            if j not in queued:
                heapq.heappush(queue, (next_spill(j)[1], j))
                queued.add(j)
        events += 1
        if events % (max(10000,(count+1)**2*4)+1)==0:
            boundary=max(10000,(count+1)**2*4)+1
            if events==3944197 and count==992:
                assert i==779 and j==772 and excess==0.0021891539502121304
            if events>=5*boundary or exported<=previous_export:
                raise RuntimeError('Water hierarchy stalled or exhausted diagnostic extension')
            previous_export=exported

    stages = np.full(z.size, np.nan)
    stored = np.zeros(z.size)
    actual_labels = np.zeros(z.size, np.int32)
    group_stages = {}
    for i, nodes in groups.items():
        actual_labels[nodes] = i
        if totals[i] <= 0.:
            continue
        heights = np.sort(flat[nodes])
        origin = float(heights[0])
        relative = heights-origin
        cumulative = np.cumsum(relative)
        level = (totals[i]/area+cumulative)/np.arange(1, len(nodes)+1)
        index = np.flatnonzero(np.r_[level[:-1] <= relative[1:], True])[0]
        relative_stage = float(level[index])
        node_levels = flat[nodes]-origin
        # Use local depths, not a cumulative sum of kilometre-high absolute
        # elevations. Close the monotone storage equation in its current wet
        # interval without weakening the water-balance requirement.
        for _ in range(2):
            used = node_levels < relative_stage
            measured = float(np.sum(relative_stage-node_levels[used])*area)
            if not used.any():
                break
            relative_stage += (totals[i]-measured)/(area*int(used.sum()))
        stage = origin+relative_stage
        group_stages[i] = stage
        wet = nodes[node_levels < relative_stage]
        stages[wet] = stage
        stored[wet] = area*(relative_stage-(flat[wet]-origin))
    receiver = raw.copy()
    # Local overflow can enter a partially filled lower basin before a route
    # to the exterior is full. Use each actual spilling group's own pass,
    # rather than activating the whole global minimax-potential forest.
    overflowing = {root(item['from_basin']) for item in spills
                   if root(item['from_basin']) != root(item['to_basin'])}
    for i in sorted(overflowing):
        _, sill, inside, outside = next_spill(i)
        if i in group_stages and group_stages[i] >= sill-1.e-9:
            receiver = _lake_route(z, actual_labels.reshape(z.shape), i,
                                   group_stages[i], inside, outside, receiver)
    downstream = _downstream_order(receiver)
    supplied = float(volume.sum())
    residual = float(stored.sum()+exported-supplied)
    if abs(residual) > max(1.e-5, supplied*2.e-11):
        raise AssertionError(('Finite water balance', residual, supplied))
    exchange = None if partition is None else partition.finish(
        stored, actual_labels, [root(i) for i in range(count+1)], spills, exported)
    return BasinWater(stages.reshape(z.shape), stored.reshape(z.shape),
        actual_labels.reshape(z.shape), potential, forest, receiver, downstream,
        group_stages, exported, supplied, residual, float(spacing_m), spills, exchange)


def settle_sediment(water, elevation_m, solid_supply_m3, *, porosity=.3, settling_fraction=1.):
    """Distribute finite sediment across actual wet floor, retaining excess.

    This reduced lake deposit is uniform per wet cell until local wet
    accommodation is exhausted. It preserves slopes below that bound. It is
    not a delta or density-current model. The result contains solid volumes,
    not a modified bed or automatic water-stage adjustment.
    """
    z = np.asarray(elevation_m, float)
    supply = np.asarray(solid_supply_m3, float)
    if (z.shape != water.stage_m.shape or supply.shape != z.shape
            or not np.isfinite(z).all() or not np.isfinite(supply).all()
            or np.any(supply < 0.) or not 0. <= porosity < 1.
            or not np.isfinite(settling_fraction) or not 0. <= settling_fraction <= 1.):
        raise ValueError('Finite supplied sediment and actual water state required')
    deposit = np.zeros(z.shape)
    pending = supply.copy()
    solid_area = (1.-porosity)*water.spacing_m**2
    labels = water.basin_labels.ravel()
    totals = np.bincount(labels, weights=supply.ravel())
    fractions = np.zeros(len(totals))
    wet = np.flatnonzero(np.isfinite(water.stage_m.ravel()) &
                        (z.ravel() < water.stage_m.ravel()))
    wet = wet[np.argsort(labels[wet], kind='stable')]
    split = np.flatnonzero(np.r_[True, labels[wet][1:] != labels[wet][:-1], True])
    # Group once. Scanning the complete terrain separately for every small
    # lake made a native history step scale as cells times basin count.
    for indices in np.split(wet, split[1:-1]):
        if not len(indices):
            continue
        label = int(labels[indices[0]])
        amount = float(totals[label])*settling_fraction
        if amount <= 0.:
            continue
        stage = water.group_stage_m[label]
        capacity = (stage-z.ravel()[indices])*solid_area
        amount = min(amount, float(capacity.sum()))
        low, high = 0., float(capacity.max())
        for _ in range(56):
            middle = .5*(low+high)
            if np.minimum(capacity, middle).sum() < amount:
                low = middle
            else:
                high = middle
        placed = np.minimum(capacity, .5*(low+high))
        actual = float(placed.sum())
        deposit.ravel()[indices] = placed
        fractions[label] = actual/totals[label]
    pending *= np.maximum(0., 1.-fractions[labels].reshape(z.shape))
    residual = float(deposit.sum()+pending.sum()-supply.sum())
    if abs(residual) > max(1.e-6, float(supply.sum())*2.e-11):
        raise AssertionError(('Lake sediment balance', residual))
    return deposit, pending
