"""Repair the existing integrity line with opt-in inherited-profile breaches.

REUSE CHECK: integrity10 supplies the installed drainage stage, source_support23
the actual-bed metric D8 graph, erosion7 the Dinf graph. Derivation22 already
distinguishes required connections from incidental pits. Existing hybrid_flood
uses epsilon-grade breaches; retain it exactly for the disabled/default path.
This extension uses the accepted pre-process profile only when a required
connection is newly blocked. No new erosion, water model, runner or source bank.
"""
from pathlib import Path
import ast

root = Path(__file__).resolve().parents[1]
source = root / 'l3_drainage_integrity_v10.py'
target = root / 'l3_drainage_integrity_v11.py'
old = source.read_text(encoding='utf-8')
addition = r'''

@njit(cache=False)
def _inherited_profile_support(order, receiver, required):
    support = required.copy()
    for c in order[::-1]:
        if support[c] and receiver[c] >= 0:
            support[receiver[c]] = True
    return support


@njit(cache=False)
def _required_profile_terminals(order, r1, r2, w1, w2, d8, required, expected):
    """Follow ALL current positive branches, carrying required destination IDs."""
    label = np.full(len(order), -1, np.int32)
    label[required] = expected[required]
    conflict = -1
    for c in order[::-1]:
        if label[c] < 0:
            continue
        for r, active in ((r1[c], w1[c] > 0), (r2[c], w2[c] > 0), (d8[c], True)):
            if r < 0 or not active:
                continue
            if label[r] >= 0 and label[r] != label[c]:
                conflict = r
            label[r] = label[c]
    bad = (label >= 0) & (r1 < 0) & (r2 < 0) & (d8 < 0)
    for c in range(len(order)):
        if bad[c] and c == label[c]:
            bad[c] = False
    return label, bad, conflict


@njit(cache=False)
def _breach_inherited_profiles(z, reference, receiver, roots, locked, floor):
    """Cut an inherited descending course, never a numerical-epsilon trench.

    Seek a receiver whose process increment is no higher than the pit's.
    Affine scaling of the inherited vertical profile connects the two actual
    endpoints. At a held endpoint, choose the earlier endpoint with greatest
    positive normalized drop, so the complete intervention remains cut-only.
    A blocked held point or floor is reported without a partial branch cut.
    """
    path = np.empty(len(z), np.int32)
    records = np.zeros((len(roots), 5), np.float64)
    failure = np.full(len(roots), -1, np.int32)
    for ri in range(len(roots)):
        start = roots[ri]
        current = receiver[start]
        count = 0
        end_index = -1
        best_ratio = 0.0
        while current >= 0:
            path[count] = current
            denominator = reference[start] - reference[current]
            ratio = (z[start] - z[current]) / denominator
            if ratio > best_ratio:
                best_ratio = ratio
                end_index = count
            count += 1
            if ratio >= 1.0 or locked[current] or receiver[current] < 0:
                break
            current = receiver[current]
        if end_index < 0:
            failure[ri] = current if current >= 0 else start
            continue
        end = path[end_index]
        blocked = -1
        for j in range(end_index):
            c = path[j]
            value = z[start] - best_ratio * (reference[start] - reference[c])
            if value < floor[c] or (locked[c] and value != z[c]):
                blocked = c
                break
            if value >= z[start] or value <= z[end] or value > z[c]:
                blocked = c
                break
        if blocked >= 0:
            failure[ri] = blocked
            continue
        maximum_cut = 0.0
        for j in range(end_index):
            c = path[j]
            value = z[start] - best_ratio * (reference[start] - reference[c])
            maximum_cut = max(maximum_cut, z[c] - value)
            z[c] = value
        records[ri, 0] = start
        records[ri, 1] = end
        records[ri, 2] = end_index
        records[ri, 3] = best_ratio
        records[ri, 4] = maximum_cut
    return records, failure


def repair_required_profiles(reference_m, surface_m, required, expected_terminals,
                             protected, floor_m, metric, reference_ids, *, max_rounds=8):
    """Optional saved-bed reconciliation, NOT a replacement physical process.

    ALL terrain families require 6-12 varied qualified GIS/image comparisons
    before and after shaping. This API does not turn IDs into qualified data:
    the calling production contract must bind accepted evidence and readback.
    Caller supplies actual obligations and terminal IDs, including permitted
    sinks. Incidental pits outside their complete receiving paths are untouched.
    Reference paths are numerical repair guides, not newly authored geography.
    Returns pending-review terrain even when all mechanical checks pass.
    """
    import cearoi_erosion_v7 as engine
    import l3_source_support_v23 as support
    b = np.asarray(reference_m, dtype=np.float64)
    z = np.asarray(surface_m, dtype=np.float64).copy()
    required = np.asarray(required)
    held = np.asarray(protected)
    floor = np.asarray(floor_m, dtype=np.float64)
    targets = np.asarray(expected_terminals)
    if b.ndim != 2 or any(a.shape != b.shape for a in (z, required, held, floor, targets)):
        raise ValueError('Complete registered frame and explicit destination field required')
    if required.dtype.kind != 'b' or held.dtype.kind != 'b' or targets.dtype.kind not in 'iu':
        raise ValueError('Boolean masks and integer destination IDs required')
    if not np.isfinite(b).all() or not np.isfinite(z).all() or np.isnan(floor).any() or np.isposinf(floor).any():
        raise ValueError('Finite terrain and valid lower bounds required; -inf means no floor')
    if not 6 <= len(set(reference_ids)) <= 12 or type(max_rounds) is not int or max_rounds < 1:
        raise ValueError('Reference coverage and finite iteration guard required')
    if not required.any() or np.any(targets[required] < 0) or np.any(targets[required] >= b.size):
        raise ValueError('Explicit in-frame required destinations required')
    if (z < floor).any():
        raise ValueError('Input already violates its floor; do not hide it in drainage repair')
    valid = np.ones(b.shape, bool)
    prior = support.raw_drainage_transfer(b, valid, metric)
    if not np.array_equal(prior['terminals'][required], targets[required]):
        raise ValueError('Accepted reference does not prove the required connections')
    h, w = b.shape
    args = [np.ascontiguousarray(metric[k], np.float32).ravel()
            for k in ('gyy', 'gxy', 'gyx', 'gxx')]
    routes = njit(cache=False)(engine.dinf_receivers.py_func)
    # Only true expected terminal cells are seeds; a numerical frame is not a sea.
    seed = np.zeros(b.size, bool)
    seed[np.unique(targets[required])] = True
    if not held.ravel()[seed].all():
        raise ValueError('Required destination heights must be preserved')
    history = []
    reached = False
    active = required.ravel().copy()
    destinations = targets.ravel()
    for iteration in range(max_rounds + 1):
        raw = support.raw_drainage_transfer(z, valid, metric)
        r = routes(z.ravel(), seed, *args, h, w, False,
                   engine._F_CDY, engine._F_CDX, engine._F_DDY, engine._F_DDX)
        labels, bad, conflict = _required_profile_terminals(
            np.argsort(z.ravel()).astype(np.int32), *r[:4], raw['receivers'].ravel(),
            active, destinations)
        roots = np.flatnonzero(bad)
        if conflict >= 0:
            history.append(dict(conflicting_destination_cell=int(conflict)))
            break
        if not len(roots):
            reached = True
            break
        if iteration == max_rounds:
            break
        if iteration == 0:
            # The proposed guide may expose a downstream pit that was not on
            # today's blocked flow graph. Include its COMPLETE reference
            # receiving dependency before correction, not one new pit/round.
            active = _inherited_profile_support(np.argsort(b.ravel()).astype(np.int32),
                prior['receivers'].ravel(), required.ravel())
            destinations = prior['terminals'].ravel()
            labels, bad, conflict = _required_profile_terminals(
                np.argsort(z.ravel()).astype(np.int32), *r[:4], raw['receivers'].ravel(), active, destinations)
            roots = np.flatnonzero(bad)
            if conflict >= 0:
                history.append(dict(conflicting_destination_cell=int(conflict)))
                break
        if np.any(prior['terminals'].ravel()[roots] != labels[roots]):
            history.append(dict(unqualified_capture_roots=roots[
                prior['terminals'].ravel()[roots] != labels[roots]].tolist()))
            break
        records, blocked = _breach_inherited_profiles(
            z.ravel(), b.ravel(), prior['receivers'].ravel(),
            roots[np.argsort(z.ravel()[roots])], held.ravel(), floor.ravel())
        history.append(dict(round=iteration + 1, roots=len(roots),
                            profiles=records.tolist(), blocked_cells=blocked[blocked >= 0].tolist()))
        if (blocked >= 0).any() or not (records[:, 4] > 0).any():
            break
    delta = z - np.asarray(surface_m)
    area = np.asarray(metric['area_km2'])
    assert np.array_equal(z[held], np.asarray(surface_m)[held])
    assert (delta <= 0).all() and (z >= floor).all()
    return z, dict(status='PROFILE_RECONCILIATION_PENDING_INDEPENDENT_REVIEW',
        required_connections_pass=reached, required_cells=int(required.sum()),
        receiving_support_cells=int(active.sum()), remaining_blocked_terminals=int(len(roots)),
        changed_cells=int(np.count_nonzero(delta)), maximum_cut_m=float(-delta.min()),
        geometric_removed_m_km2=float(-np.sum(delta * area)),
        physical_sediment_export_claimed=False, protected_exact=True, history=history,
        limitations=['Geometric reconciliation is separate from timed erosion and its sediment budget.',
                     'Complete independent routes, source fidelity and profile/bank review remain required.',
                     'No new lakes, prescribed features, source sampling or terrain acceptance.'])
'''
pos = old.index('\nif __name__ == "__main__":')
new = old[:pos] + addition + old[pos:]
if target.exists():
    assert target.read_text(encoding='utf-8') == new, 'Existing version differs'
else:
    target.write_text(new, encoding='utf-8')
functions = lambda s: {n.name: ast.dump(n) for n in ast.parse(s).body if isinstance(n, ast.FunctionDef)}
a, b = functions(old), functions(new)
assert all(b[k] == v for k, v in a.items())
print(target)
