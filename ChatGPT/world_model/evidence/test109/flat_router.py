"""Conservative routing of exact flats on an already directed regional raster."""
from heapq import heappush, heappop
import numpy as np


def route_flats(height, receiver, outlets, forbidden, distance):
    """Return a new receiver vector, certified terminal IDs and counts.

    Inputs use row-major native indices. Outlets are stable positive system
    IDs on approved absorbing contacts only. Mask untrusted contacts, the
    working perimeter and protected catchments as forbidden. Width and height
    must include a one-cell forbidden perimeter. distance(i,j) gives physical
    neighbor distance. No existing descent or elevation is modified.
    """
    if height.ndim != 2 or min(height.shape) < 3:
        raise ValueError("expected a two-dimensional raster with a guard ring")
    h = height.ravel()
    q = receiver.ravel().copy()
    labels = outlets.ravel()
    locked = forbidden.ravel()
    if any(a.size != h.size for a in (q, labels, locked)):
        raise ValueError("unaligned controls")
    if locked.dtype != bool or not np.issubdtype(q.dtype, np.integer):
        raise TypeError("boolean forbidden mask and integer receivers required")
    if q.min() < 0 or q.max() >= len(q) or not np.isfinite(h).all():
        raise ValueError("invalid height or receiver")
    width = height.shape[1]
    mask = locked.reshape(height.shape)
    if not (mask[[0,-1]].all() and mask[:,[0,-1]].all()):
        raise ValueError("exposed perimeter")
    ids = np.arange(q.size, dtype=q.dtype)
    stop = q == ids
    if np.any((labels > 0) & (~stop | locked)):
        raise ValueError("unverified outlet")
    # Test the full strict path, including entry into a forbidden pixel.
    root = q.copy()
    root[locked] = ids[locked]
    for a in range(0, len(q), 500000):
        sl = slice(a, a + 500000)
        i, j = ids[sl], root[sl]
        if np.any((i != j) & ((h[j] >= h[i]) |
                  (np.abs(j//width-i//width) > 1) | (np.abs(j%width-i%width) > 1))):
            raise ValueError("receiver must be adjacent and strictly downhill")
    for _ in range(len(q).bit_length()+1):
        nxt = root[root]
        if np.array_equal(nxt, root):
            break
        root = nxt
    else:
        raise ValueError("cycle in input")
    unresolved = stop & ~locked & (labels == 0)
    waiting = np.flatnonzero(unresolved)
    offsets = (-width-1,-width,-width+1,-1,1,width-1,width,width+1)
    solved = {}
    counts = dict(stops=len(waiting), connected=0, competing=0, isolated=0)
    for start in waiting[np.argsort(h[waiting],kind="stable")]:
        if not unresolved[start]:
            continue
        unresolved[start] = False
        cells = [int(start)]
        exits = {}
        for i in cells:
            for d in offsets:
                j = i+d
                if locked[j] or h[i] != h[j]:
                    continue
                if unresolved[j]:
                    unresolved[j] = False
                    cells.append(j)
                elif not stop[j] or labels[j] > 0:
                    terminal = solved.get(root[j], root[j])
                    if labels[terminal] > 0:
                        exits[j] = terminal
        if not exits:
            counts['isolated'] += len(cells)
            continue
        if len({labels[r] for r in exits.values()}) != 1:
            counts['competing'] += len(cells)
            continue
        # Rank from safe exits in physical distance. An exact tie breaks
        # by terminal and native cell ID within a single receiving system.
        pending = set(cells)
        heap = []
        def offer(j, cost, terminal):
            for d in offsets:
                i = j+d
                if i in pending:
                    step = float(distance(i,j))
                    if not np.isfinite(step) or step <= 0:
                        raise ValueError("nonpositive step")
                    heappush(heap, (cost+step, int(terminal), i, j))
        for j, terminal in exits.items():
            offer(j, 0., terminal)
        while heap:
            cost, terminal, i, j = heappop(heap)
            if i in pending:
                pending.remove(i)
                q[i] = j
                solved[i] = terminal
                offer(i, cost, terminal)
        if pending:
            raise RuntimeError("flat component disconnected")
        counts['connected'] += len(cells)
    for i,t in solved.items():
        root[i] = t
    return q, root[root], counts
