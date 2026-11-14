"""Analytical bounded tree pooling prototype; no production adoption."""
import numpy as np
from numba import njit


@njit(cache=True)
def _meld_selection_heap(a, b, left, right, rank, value, stack):
    depth = 0
    while a >= 0 and b >= 0:
        if value[a] > value[b] or (value[a] == value[b] and a > b):
            a, b = b, a
        if depth == len(stack):
            raise ValueError('Selection heap spine exceeds bounded workspace')
        stack[depth] = a
        depth += 1
        a = right[a]
    root = a if a >= 0 else b
    while depth:
        depth -= 1
        node = stack[depth]
        right[node] = root
        lrank = rank[left[node]] if left[node] >= 0 else 0
        rrank = rank[right[node]] if right[node] >= 0 else 0
        if lrank < rrank:
            left[node], right[node] = right[node], left[node]
        rank[node] = (rank[right[node]] if right[node] >= 0 else 0) + 1
        root = node
    return root


@njit(cache=True)
def _least_squares_forest(desired, lower, upper, receiver, order, drops):
    """Continuous bounded L2 selection on one rooted forest, before rounding.

    Original target sums are retained even when a bound clips the block mean.
    Pool only the least-valued adjacent child block. Arbitrary pooling order
    is invalid on a branching tree. All keys are immutable while in a heap.
    """
    n = len(desired)
    offset = np.zeros(n, np.float64)
    for k in range(n-1, -1, -1):
        node = order[k]
        parent = receiver[node]
        if parent >= 0:
            offset[node] = offset[parent] + drops[node]
    sums = desired.astype(np.float64) - offset
    lo = lower.astype(np.float64) - offset
    hi = upper.astype(np.float64) - offset
    value = np.minimum(np.maximum(sums, lo), hi)
    count = np.ones(n, np.int32)
    representative = np.arange(n, dtype=np.int32)
    frontier = np.full(n, -1, np.int32)
    left = np.full(n, -1, np.int32)
    right = np.full(n, -1, np.int32)
    rank = np.ones(n, np.int32)
    stack = np.empty(64, np.int32)
    merges = 0
    for node in order:
        heap = frontier[node]
        while heap >= 0 and value[node] > value[heap]:
            child = heap
            heap = _meld_selection_heap(left[child], right[child], left, right, rank, value, stack)
            heap = _meld_selection_heap(heap, frontier[child], left, right, rank, value, stack)
            representative[child] = node
            sums[node] += sums[child]
            count[node] += count[child]
            lo[node] = max(lo[node], lo[child])
            hi[node] = min(hi[node], hi[child])
            if lo[node] > hi[node]:
                raise ValueError('Selection block has incompatible closed bounds')
            value[node] = min(max(sums[node]/count[node], lo[node]), hi[node])
            merges += 1
        frontier[node] = heap
        parent = receiver[node]
        if parent >= 0:
            frontier[parent] = _meld_selection_heap(frontier[parent], node, left, right, rank, value, stack)
    for k in range(n-1, -1, -1):
        node = order[k]
        if representative[node] != node:
            value[node] = value[representative[node]]
    return value + offset, merges
