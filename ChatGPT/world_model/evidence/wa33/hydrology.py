"""Priority-flood on a sparse set of contiguous, native-aligned blocks."""
import heapq
import numpy as np
from numba import njit


@njit
def neighbors(cell, row, col, dy, dx, contacts, height, width):
    i, j = row + dy, col + dx
    gy = -1 if i < 0 else (1 if i >= height else 0)
    gx = -1 if j < 0 else (1 if j >= width else 0)
    return contacts[cell, gy+1, gx+1], i % height, j % width


@njit
def fill(raw, fixed, sea, contacts):
    """Least raise to a descending wet path. Fixed stages and dry banks are barriers to raising."""
    n, h, w = raw.shape
    result = np.full(raw.shape, np.inf)
    queue = [(0., 0)]
    queue.pop()
    for k in range(n):
        if sea[k]:
            for i in range(h):
                for j in range(w):
                    result[k,i,j] = 0.
                    heapq.heappush(queue, (0., (k*h+i)*w+j))
    while queue:
        v, idx = heapq.heappop(queue)
        k, i, j = idx//(h*w), (idx//w)%h, idx%w
        if v != result[k,i,j]:
            continue
        for dy,dx in ((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)):
            block,y,x = neighbors(k,i,j,dy,dx,contacts,h,w)
            if block < 0 or not np.isfinite(raw[block,y,x]):
                continue
            if dy and dx:
                a,b,c = neighbors(k,i,j,dy,0,contacts,h,w)
                e,f,g = neighbors(k,i,j,0,dx,contacts,h,w)
                if a<0 or e<0 or not np.isfinite(raw[a,b,c]) or not np.isfinite(raw[e,f,g]):
                    continue
            candidate = max(raw[block,y,x], v + 1.e-8)
            if candidate >= result[block,y,x] or (fixed[block,y,x] and candidate>raw[block,y,x]):
                continue
            result[block,y,x] = candidate
            heapq.heappush(queue, (candidate, (block*h+y)*w+x))
    return result
