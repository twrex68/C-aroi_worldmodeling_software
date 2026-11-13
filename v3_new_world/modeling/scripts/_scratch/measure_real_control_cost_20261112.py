"""Measure existing full-frame geometry and raw routing without terrain edits.

REUSE CHECK: geometry v3, erosion v4 steepest receivers, route v3 Kahn order.
This is a cost witness for control/check operations, not a generator benchmark.
No new outlets, receiving course, edited height, raster or layout is produced.
"""
from pathlib import Path
import argparse
import hashlib
import json
import time
import numpy as np
from numba import njit
import cearoi_s12_sheet_geom_v3 as G
import cearoi_erosion_v4 as E
import cearoi_route_v3 as Q

R = Path(__file__).resolve().parents[4]
B = R / 'ChatGPT/world_model/evidence/LP_R04_20261025'


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', type=Path, required=True)
    a = ap.parse_args(); a.out.mkdir(exist_ok=False); start = time.perf_counter()
    rp = B/'rur12/register_r1/out/REGISTRATION.json'
    r = json.loads(rp.read_text()); p = R/r['inputs']['support']['path']
    assert sha(p) == r['inputs']['support']['sha256']
    with np.load(p, allow_pickle=False) as d:
        z = d['baseline_m'].astype(np.float64); valid = d['valid']
    assert valid.all(); initial_digest = hashlib.sha256(z.tobytes()).hexdigest()
    h, w = z.shape; t = time.perf_counter()
    geom = G.sheet_geom('lp', frame=r['frame']).geom_grid(np.arange(h), np.arange(w))
    metric_seconds = time.perf_counter()-t
    seeds = np.zeros(z.size, bool)
    t = time.perf_counter()
    receivers, slopes = njit(cache=False)(E.steepest_receivers.py_func)(z.ravel(), seeds,
        *[geom[k].ravel() for k in ('gyy', 'gxy', 'gyx', 'gxx')], h, w, False)
    receiver_seconds = time.perf_counter()-t
    t = time.perf_counter()
    order, acyclic = njit(cache=False)(Q.kahn_order.py_func)(receivers, valid.ravel())
    order_seconds = time.perf_counter()-t
    assert acyclic and len(order) == z.size
    edges = np.flatnonzero(receivers >= 0)
    # All retained edges must strictly descend. This is an arithmetic check,
    # independent of the kernel's status and ordering result.
    for off in range(0, len(edges), 200000):
        ids = edges[off:off+200000]
        assert np.all(z.ravel()[ids] > z.ravel()[receivers[ids]])
    assert hashlib.sha256(z.tobytes()).hexdigest() == initial_digest
    assert sha(p) == r['inputs']['support']['sha256']
    metric_bytes = sum(v.nbytes for v in geom.values() if isinstance(v, np.ndarray))
    report = dict(status='CONTROL_ROUTING_COST_ONLY_NO_TERRAIN', registration_sha256=sha(rp),
        input_sha256=sha(p), cells=z.size, metric_seconds=metric_seconds,
        metric_array_bytes=metric_bytes, receiver_seconds_including_jit=receiver_seconds,
        order_seconds_including_jit=order_seconds, worker_seconds=time.perf_counter()-start,
        raw_graph_acyclic=bool(acyclic), all_edges_strictly_descend=True,
        raw_terminal_cells=int((receivers < 0).sum()), input_heights_unchanged=True,
        receiver_sha256=hashlib.sha256(receivers.tobytes()).hexdigest(),
        code={Path(m.__file__).relative_to(R).as_posix():sha(Path(m.__file__)) for m in (G,E,Q)},
        terrain_attempts=0, layouts=0, scientific_acceptance=False,
        limits=['This raw graph is a diagnostic, not an authored course or accepted fine hydrology.',
            'No complete carver timing or working-set bound follows from these measurements.',
            'The constant-metric component cap is unchanged.'])
    (a.out/'COST.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(report))


if __name__ == '__main__':
    main()
