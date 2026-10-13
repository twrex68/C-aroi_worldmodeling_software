"""Read retained complete source fields on the exact prepared native tile."""
import numpy as np
from carrand_bounded_job_v1 import load_json
from launch_carrand_scoped_worker_v4 import bound


def source_fields(cfg, prep, keys):
    source = load_json(bound(cfg['inputs']['regional_source']))
    assert source['passed'] and source['initial_region'] == prep['initial_region']
    box = prep['native_bbox']; b = source['native_bbox']
    assert b[0] <= box[0] < box[1] <= b[1] and b[2] <= box[2] < box[3] <= b[3]
    sl = (slice(box[0]-b[0], box[1]-b[0]), slice(box[2]-b[2], box[3]-b[2]))
    with np.load(bound(source['payload']), allow_pickle=False) as f:
        assert list(f['native_bbox']) == b
        return {k: f[k][sl].copy() for k in keys}
