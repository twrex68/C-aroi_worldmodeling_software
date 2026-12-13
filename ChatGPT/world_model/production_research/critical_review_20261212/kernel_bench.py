"""Synthetic kernel throughput check. Reads no project data. Single thread.
Measures commodity-kernel cells/s on this host for: priority-flood fill,
D8 receivers, topological stack + drainage area, implicit stream power (n=1)."""
import time, heapq, sys
import numpy as np
from numba import njit

N = int(sys.argv[1]) if len(sys.argv) > 1 else 4096
DX = 50.0

@njit(cache=False)
def priority_flood(z):
    ny, nx = z.shape
    out = z.copy()
    closed = np.zeros((ny, nx), np.uint8)
    heap = [(np.float64(0.0), 0)]
    heap.pop()
    for i in range(ny):
        for j in range(nx):
            if i == 0 or j == 0 or i == ny - 1 or j == nx - 1:
                heapq.heappush(heap, (np.float64(out[i, j]), i * nx + j))
                closed[i, j] = 1
    di = (-1, -1, -1, 0, 0, 1, 1, 1)
    dj = (-1, 0, 1, -1, 1, -1, 0, 1)
    while len(heap) > 0:
        e, k = heapq.heappop(heap)
        i = k // nx; j = k % nx
        for d in range(8):
            a = i + di[d]; b = j + dj[d]
            if a < 0 or b < 0 or a >= ny or b >= nx or closed[a, b]:
                continue
            closed[a, b] = 1
            if out[a, b] < e + 1e-4:
                out[a, b] = e + 1e-4
            heapq.heappush(heap, (np.float64(out[a, b]), a * nx + b))
    return out

@njit(cache=False)
def receivers(z, dx):
    ny, nx = z.shape
    rec = np.empty(ny * nx, np.int64)
    dist = np.ones(ny * nx, np.float64)
    di = (-1, -1, -1, 0, 0, 1, 1, 1)
    dj = (-1, 0, 1, -1, 1, -1, 0, 1)
    for i in range(ny):
        for j in range(nx):
            k = i * nx + j
            rec[k] = k
            if i == 0 or j == 0 or i == ny - 1 or j == nx - 1:
                continue
            best = 0.0
            for d in range(8):
                a = i + di[d]; b = j + dj[d]
                L = dx * (1.41421356 if (di[d] != 0 and dj[d] != 0) else 1.0)
                s = (z[i, j] - z[a, b]) / L
                if s > best:
                    best = s; rec[k] = a * nx + b; dist[k] = L
    return rec, dist

@njit(cache=False)
def stack_and_area(rec, cell_area):
    n = rec.size
    ndon = np.zeros(n, np.int64)
    for k in range(n):
        if rec[k] != k:
            ndon[rec[k]] += 1
    start = np.zeros(n + 1, np.int64)
    for k in range(n):
        start[k + 1] = start[k] + ndon[k]
    fill = start[:n].copy()
    don = np.empty(start[n], np.int64)
    for k in range(n):
        r = rec[k]
        if r != k:
            don[fill[r]] = k; fill[r] += 1
    stack = np.empty(n, np.int64)
    top = 0
    for k in range(n):
        if rec[k] == k:
            stack[top] = k; top += 1
    p = 0
    while p < top:
        k = stack[p]; p += 1
        for q in range(start[k], start[k + 1]):
            stack[top] = don[q]; top += 1
    area = np.full(n, cell_area, np.float64)
    for p in range(n - 1, -1, -1):
        k = stack[p]
        if rec[k] != k:
            area[rec[k]] += area[k]
    return stack, area

@njit(cache=False)
def implicit_spl(zf, rec, dist, stack, area, K, m, dt, uplift):
    for p in range(stack.size):
        k = stack[p]
        r = rec[k]
        if r == k:
            continue
        f = K * dt * area[k] ** m / dist[k]
        zf[k] = (zf[k] + uplift * dt + f * zf[r]) / (1.0 + f)

def fractal(n, seed=1):
    rng = np.random.default_rng(seed)
    kx = np.fft.fftfreq(n)[:, None]; ky = np.fft.rfftfreq(n)[None, :]
    k = np.sqrt(kx * kx + ky * ky); k[0, 0] = 1.0
    spec = (rng.normal(size=k.shape) + 1j * rng.normal(size=k.shape)) / k ** 2.0
    z = np.fft.irfft2(spec, s=(n, n))
    z = (z - z.min()) / (z.max() - z.min()) * 800.0
    yy = np.linspace(0, 400.0, n)[:, None]
    return (z + yy).astype(np.float64)

if __name__ == "__main__":
    # warm up the compiler on a tiny grid
    w = fractal(64)
    wf = priority_flood(w); r, d = receivers(wf, DX); s, a = stack_and_area(r, DX * DX)
    implicit_spl(wf.ravel().copy(), r, d, s, a, 2e-6, 0.45, 1e4, 1e-4)
    z = fractal(N); cells = N * N
    t = time.perf_counter(); zf = priority_flood(z); t_fill = time.perf_counter() - t
    t = time.perf_counter(); rec, dist = receivers(zf, DX); t_rec = time.perf_counter() - t
    t = time.perf_counter(); stack, area = stack_and_area(rec, DX * DX); t_acc = time.perf_counter() - t
    flat = zf.ravel().copy()
    t = time.perf_counter(); implicit_spl(flat, rec, dist, stack, area, 2e-6, 0.45, 1e4, 1e-4); t_spl = time.perf_counter() - t
    step = t_rec + t_acc + t_spl
    print(f"grid {N}x{N} = {cells/1e6:.1f} M cells, 1 thread")
    print(f"priority-flood fill   {t_fill:7.2f} s  {cells/t_fill/1e6:6.2f} M cells/s")
    print(f"D8 receivers          {t_rec:7.2f} s  {cells/t_rec/1e6:6.2f} M cells/s")
    print(f"stack + drainage area {t_acc:7.2f} s  {cells/t_acc/1e6:6.2f} M cells/s")
    print(f"implicit SPL update   {t_spl:7.2f} s  {cells/t_spl/1e6:6.2f} M cells/s")
    print(f"one full LEM step (route+accumulate+incise) {step:.2f} s  {cells/step/1e6:.2f} M cells/s")
    print(f"drained check: max area {area.max()/1e6:.0f} km2 of {cells*DX*DX/1e6:.0f}")
