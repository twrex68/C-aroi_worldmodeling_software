"""For workers: prove that the window being worked lies inside a region the round declared to the gate.

The gate cannot see what a job does after it starts. A worker that reads or writes real cells of a sheet calls

    from declared import require_inside
    require_inside('lp', [y0, x0, y1, x1])

before it loads world data. It raises when the job was not started through the gate, when the gate refused,
or when the box is not wholly inside one declared region on that sheet. A region declared by instance covers the
block footprint of that instance, which needs the project root to resolve.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from registry_lib import Registry, read_json  # noqa: E402


def record():
    path = os.environ.get('CEAROI_OBLIGATIONS_RECORD')
    if not path or not os.path.isfile(path):
        raise RuntimeError('this job was not started through the obligations gate (no CEAROI_OBLIGATIONS_RECORD)')
    rec = read_json(path)
    if not rec.get('allowed'):
        raise RuntimeError('the obligations gate did not allow this job')
    return rec


def require_inside(sheet, bbox, root=None):
    rec = record()
    sheet = str(sheet).strip().lower()
    y0, x0, y1, x1 = math.floor(bbox[0]), math.floor(bbox[1]), math.ceil(bbox[2]), math.ceil(bbox[3])
    if y0 >= y1 or x0 >= x1:
        raise ValueError('empty window')
    for r in rec.get('regions', []):
        if r['sheet'] != sheet:
            continue
        if 'bbox' in r:
            a0, b0, a1, b1 = r['bbox']
            if a0 <= y0 and b0 <= x0 and y1 <= a1 and x1 <= b1:
                return r
        elif root is not None and sheet == 'lp':
            if Registry(root).instance_mask([r['instance']])[y0:y1, x0:x1].all():
                return r
    raise RuntimeError('window %s on sheet %s is outside every region this round declared to the obligations gate'
                       % ([y0, x0, y1, x1], sheet))
