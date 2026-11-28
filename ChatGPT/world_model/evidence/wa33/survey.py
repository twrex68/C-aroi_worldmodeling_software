"""Trace the existing estuary boundary, the signed lake faces and the full river network."""
import os
from pathlib import Path

import numpy as np
from world_model.obligations import declared
from world_model.safe_io import load_json
from common import BASE, LAKE, NET, OLD, POLICY, dispatch, prior, write


def main(args):
    declared.require_inside('lp', [0, 0, 7572, 8192], root=Path(os.environ['CEAROI_ROOT']))
    store = Path(load_json(POLICY)['destination'])
    sources = {}
    for name, batch in ((NET, '24-74-absolute-water-001'), (OLD, 'northeastern-river-24-74-estuary-v1'),
                        (LAKE, 'northeastern-lake-complete-water-grade-controls-v1')):
        with np.load(prior(store, batch, name)) as f:
            sources[name] = {k:list(f[k].shape) for k in f}
    with np.load(store / NET) as f:
        yx, target = f['native_yx'], f['receiver_yx']
        diff, counts = np.unique(target-yx, axis=0, return_counts=True)
        loc = [yx.min(axis=0).tolist(),yx.max(axis=0).tolist()]
        delta = {str(k.tolist()):int(v) for k,v in zip(diff,counts)}
    with np.load(store / BASE) as f:
        area = f['native_bbox_yx'].tolist()
        finite = np.isfinite(f['regional_ground_m']).sum()
    with np.load(store / OLD) as f:
        old_nodes = f['source_yx']
    with np.load(store / LAKE) as f:
        lakes = f['lake_yx'].tolist()
    write(args.out/'GEOGRAPHY.json', dict(sources=sources,native_bounds=loc, directions=delta,
          ground_bbox=area, ground_finite=int(finite), prior_water_native=len(old_nodes),
          remaining_river_native=len(yx)-len(old_nodes), lake_faces=lakes))


if __name__ == '__main__':
    dispatch(main)
