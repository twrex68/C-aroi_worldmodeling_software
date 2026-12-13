"""Evaluate Inria's public canyon fixture, with no project terrain inputs."""
from pathlib import Path
import hashlib
import json
import platform
import sys
from time import perf_counter

import numba
import numpy as np
from analytical import analytical_multigrid


def digest(a):
    return hashlib.sha256(a.tobytes()).hexdigest()


def main():
    root = Path(__file__).resolve().parent
    folder = root / 'case'
    data = json.loads((folder/'params.txt').read_text())
    for f in sorted(folder.glob('*.npy')):
        data[f.stem] = np.load(f, allow_pickle=False)
    mode = sys.argv[1]
    if mode == 'no_smoothing':
        data['smoothing_iters'] = 0
    elif mode == 'single_scale':
        data['multigrid_levels'] = 1
    elif mode in ('constant_area','uniform'):
        original=analytical_multigrid.drain.compute_drain
        records=[]
        def observe(topo,dx,precip):
            a=precip.copy()
            assert (a==20000).sum()==1
            a[a==20000]=1 if mode=='uniform' else 50e6/(dx*dx)
            records.append([float(dx),float(a.max()*dx*dx)])
            return original(topo,dx,a)
        analytical_multigrid.drain.compute_drain=observe
    elif mode not in ('published','repeat'):
        raise ValueError(mode)
    start = perf_counter()
    analytical_multigrid.run(data)
    seconds = perf_counter()-start
    if mode in ('constant_area','uniform'):
        (root/(mode+'-source.json')).write_text(json.dumps(records))
    z = data['height']
    assert np.isfinite(z).all()
    r = data['receivers'].ravel()
    indices = np.arange(z.size)
    valid = (r >= 0) & (r < z.size) & (r != indices)
    climbs = z.ravel()[r[valid]] - z.ravel()[valid]
    output = {key:data[key] for key in ('height','drain','receivers')}
    np.savez_compressed(root/(mode+'.npz'),**output)
    results = dict(mode=mode,python=platform.python_version(),numpy=np.__version__,
                   numba=numba.__version__,solver_seconds=seconds,shape=z.shape,
                   min_m=float(z.min()),max_m=float(z.max()),edges=int(valid.sum()),
                   uphill_over_cm=int(np.sum(climbs>.01)),max_climb_m=float(climbs.max()),
                   hashes={key:digest(a) for key,a in output.items()})
    (root/(mode+'.json')).write_text(json.dumps(results,indent=2))
    print(results)


if __name__ == '__main__':
    main()


