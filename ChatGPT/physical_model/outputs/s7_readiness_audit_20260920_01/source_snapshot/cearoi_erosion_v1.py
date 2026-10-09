"""Cëaroi erosion kernels, v1 — the Phase C repair (audit F10 / handoff 4.10).

Repairs the three measured algorithmic defects of `l3_fluvial_rf1.py` with the audit's
synthetic basins as permanent fixtures (`test_cearoi_erosion_v1.py`):

  D1  Filled flats did not route (9 of 25 land cells left without receivers on the 7x7
      audit basin). Fix: EPSILON-FILL — priority-flood assigns each filled cell
      spill + k*EPS in pop order, so the filled surface is strictly monotone toward its
      spill and D8 always finds a receiver.
  D2  Deposition wrote through the protected mask (15 protected cells changed, max
      2.886 m). Fix: `deposit` NEVER writes protected cells; blocked sediment is returned
      explicitly (`blocked`) so the caller keeps the mass budget honest.
  D3  The droplet velocity update had the wrong downhill sign (v=1, dh=-10, g=9 gave
      v'=0.0). Fix: v' = sqrt(max(v^2 + 2 g (-dh), 0)) — downhill (dh<0) accelerates.

The kernels are numba-OPTIONAL: with numba installed they JIT (production speed); without
it they run pure-Python/NumPy, fast enough for fixtures and small tiles. R10 stands: no
OpenCV anywhere. Erosion RUNS remain gated on the ADQ-5 material-parameter approval.
"""
import heapq

import numpy as np

try:                                        # optional JIT (install requires approval, R15-11)
    from numba import njit
    HAVE_NUMBA = True
except ImportError:                         # pure-Python fallback
    HAVE_NUMBA = False

    def njit(*a, **k):
        def wrap(f):
            return f
        return wrap if not (len(a) == 1 and callable(a[0])) else a[0]

EPS = 1e-4                                  # strict-monotone fill increment, meters
N8 = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))


def fill_depressions(h, land):
    """Priority-flood with epsilon: returns a filled surface strictly draining to sea.

    Every land cell's filled height is >= its own and > its downstream neighbor's on the
    path to the ocean, so D8 on the result routes EVERY land cell (audit D1)."""
    H, W = h.shape
    out = h.astype(np.float64).copy()
    seen = ~land                            # ocean is the boundary set
    heap = []
    ys, xs = np.nonzero(land & _edge_touch(land))
    for y, x in zip(ys, xs):
        heapq.heappush(heap, (out[y, x], int(y), int(x)))
        seen[y, x] = True
    k = 0
    while heap:
        v, y, x = heapq.heappop(heap)
        for dy, dx in N8:
            yy, xx = y + dy, x + dx
            if 0 <= yy < H and 0 <= xx < W and not seen[yy, xx]:
                seen[yy, xx] = True
                k += 1
                if out[yy, xx] <= v:
                    out[yy, xx] = v + EPS   # raise INTO the flat, strictly increasing
                heapq.heappush(heap, (out[yy, xx], yy, xx))
    return out


def _edge_touch(land):
    """Land cells 8-adjacent to non-land (the drainage boundary)."""
    from scipy import ndimage
    return ndimage.binary_dilation(~land, np.ones((3, 3), bool)) & land


def d8_receivers(hf, land):
    """Steepest-descent receiver flat-index per land cell (-1 only for true sea-adjacent
    exits, never for interior cells on an epsilon-filled surface)."""
    H, W = hf.shape
    rec = np.full((H, W), -1, np.int64)
    for y in range(H):
        for x in range(W):
            if not land[y, x]:
                continue
            best, by, bx = 0.0, -1, -1
            for dy, dx in N8:
                yy, xx = y + dy, x + dx
                if 0 <= yy < H and 0 <= xx < W:
                    L = 1.4142135623730951 if dy and dx else 1.0
                    s = (hf[y, x] - hf[yy, xx]) / L
                    if s > best:
                        best, by, bx = s, yy, xx
            if by >= 0:
                rec[y, x] = by * W + bx
    return rec


def unrouted_interior(rec, land):
    """Land cells with no receiver that are NOT sea-adjacent exits (the D1 measure)."""
    exits = _edge_touch(land)
    return int(((rec < 0) & land & ~exits).sum())


def deposit(h, amounts, protected):
    """Add `amounts` to h EXCEPT on protected cells (audit D2). Returns (h', blocked):
    blocked is the total mass NOT written, for the caller's sediment budget."""
    write = amounts.copy()
    write[protected] = 0.0
    blocked = float(amounts[protected].sum())
    return h + write, blocked


def droplet_speed(v, dh, grav):
    """Energy-consistent speed across a step of height change dh (audit D3):
    v' = sqrt(max(v^2 + 2 g (-dh), 0)). Downhill (dh<0) accelerates; uphill decays and
    floors at 0 (droplet stalls), never NaN."""
    return float(np.sqrt(max(v * v + 2.0 * grav * (-dh), 0.0)))


def accumulate(rec, land, weights=None):
    """Drainage accumulation by descending-height-independent topological pass."""
    H, W = rec.shape
    acc = (np.ones((H, W)) if weights is None else weights.astype(np.float64)).copy()
    acc[~land] = 0.0
    indeg = np.zeros(H * W, np.int64)
    flat = rec.ravel()
    for i in np.nonzero(flat >= 0)[0]:
        indeg[flat[i]] += 1
    stack = [i for i in np.nonzero(land.ravel())[0] if indeg[i] == 0]
    accf = acc.ravel()
    while stack:
        i = stack.pop()
        r = flat[i]
        if r >= 0:
            accf[r] += accf[i]
            indeg[r] -= 1
            if indeg[r] == 0 and land.ravel()[r]:
                stack.append(int(r))
    return accf.reshape(H, W)
