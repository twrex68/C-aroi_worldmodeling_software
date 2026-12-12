"""CPU timing extension of critical_review_20261212/kernel_bench.py.
One complete interval per setting. Implicit homogeneous rock, no cover.
Store only fractions: grid offsets identify receivers without another 4.6 GB.
"""
import argparse
import hashlib
import json
import sys
import traceback
from pathlib import Path
from time import perf_counter

parser = argparse.ArgumentParser()
for key in ('root','work','out'):
    parser.add_argument('--'+key, type=Path, required=True)
args = parser.parse_args()
args.out.mkdir()
def failure(kind, value, trace):
    (args.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(kind,value,trace)))
sys.excepthook = failure

import numpy as np
import numba as nb
import cearoi_erosion_v4 as erosion
from world_model import terrain_history as history

DX = 50.
MOVES = history.MOVES
DIST = DX*np.hypot(MOVES[:,0], MOVES[:,1])
DIAG = np.hypot(erosion.D8_DY, erosion.D8_DX)


@nb.njit(parallel=True)
def distribute(surface, n):
    weights = np.zeros((surface.size,8))
    for y in nb.prange(1,n-1):
        for x in range(1,n-1):
            i = y*n+x
            total = 0.
            for d in range(8):
                j = i+MOVES[d,0]*n+MOVES[d,1]
                slope = (surface[i]-surface[j])/DIST[d]
                if slope > 0:
                    weights[i,d] = slope**1.1
                    total += weights[i,d]
            if total > 0:
                for d in range(8):
                    weights[i,d] /= total
    return weights


@nb.njit
def accumulate(surface, weights, n):
    order = np.argsort(surface)
    area = np.full(surface.size, DX*DX)
    flow = np.full(surface.size, DX*DX*0.5)
    for k in range(order.size-1,-1,-1):
        i = order[k]
        for d in range(8):
            f = weights[i,d]
            if f > 0:
                j = i+MOVES[d,0]*n+MOVES[d,1]
                area[j] += area[i]*f
                flow[j] += flow[i]*f
    return order, area, flow


@nb.njit
def incise(z, weights, order, flow, n):
    result = z.ravel().copy()
    for i in order:
        weighted = gradient = 0.
        for d in range(8):
            if weights[i,d] > 0:
                j = i+MOVES[d,0]*n+MOVES[d,1]
                weight = weights[i,d]/DIST[d]
                weighted += weight*result[j]
                gradient += weight
        if gradient > 0:
            eq = weighted/gradient
            if result[i] > eq:
                result[i] = eq+(result[i]-eq)/(1.+2.e-6*np.sqrt(flow[i])*gradient*1.e4)
    return result


def bench(n):
    rng = np.random.default_rng(1212)
    z = np.empty((n,n))
    # 0.06 to 0.20 m/km down the grid. Centimetre terraces plus seeded noise.
    for y in range(n):
        z[y] = np.round(DX*y*(.06+.07*y/(n-1))/1000+rng.normal(0,.08,n),2)
    seeds = np.zeros(z.shape, bool)
    seeds[[0,-1],:] = True
    seeds[:,[0,-1]] = True
    seconds = {}
    def timed(name, fn, *a):
        t = perf_counter()
        result = fn(*a)
        seconds[name] = perf_counter()-t
        if n > 64:
            with (args.out/'progress.txt').open('a') as f:
                print(name, seconds[name], file=f)
        return result
    surface = timed('fill',erosion.fill_epsilon,z,seeds,1.e-4,DIAG,False)
    weights = timed('fractions',distribute,surface,n)
    order, area, flow = timed('sort_accumulate',accumulate,surface,weights,n)
    result = timed('implicit',incise,z,weights,order,flow,n)
    mask = seeds.ravel()
    assert np.isclose(flow[mask].sum(),n*n*1250.,rtol=1.e-10)
    assert np.isclose(area[mask].sum(),n*n*2500.,rtol=1.e-10)
    assert np.all(np.isfinite(result)) and np.all(result <= z.ravel())
    if n == 64:
        routing = history._route(surface.reshape(z.shape),seeds,DX,np.full_like(z,.5))
        zeros, ones = np.zeros_like(z), np.ones_like(z)
        ref = history._incise(z,z,zeros,zeros,zeros,ones,ones*np.inf,0.,0.,1.,1.,
            seeds,seeds,*routing,ones*2.e-6,1.e4,0.)
        for actual, expected in zip((weights,order,area,flow,result),
                (routing[1],routing[3],routing[4],routing[5],ref.ravel())):
            np.testing.assert_allclose(actual,expected,atol=1.e-12,rtol=1.e-12)
        return
    raised = int(np.count_nonzero(surface>z.ravel()))
    flat = int(np.count_nonzero(z[:,1:] == z[:,:-1]))
    assert raised and flat
    report = dict(n=n,threads=nb.get_num_threads(),seconds=seconds,
        total=sum(seconds.values()),cells_s=n*n/sum(seconds.values()),
        raised=raised,flat_horizontal_edges=flat,outlet_flow=float(flow[mask].sum()),
        hashes={k:hashlib.sha256(a).hexdigest() for k,a in
            [('input',z),('surface',surface),('flow',flow),('result',result)]})
    (args.out/'RESULT.json').write_text(json.dumps(report,indent=2))

bench(64)
bench(12000)
