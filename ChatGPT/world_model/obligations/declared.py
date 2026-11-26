"""For workers: prove that the window being worked lies inside a region the round declared to the gate.

The gate cannot see what a job does after it starts. A worker that reads or writes real cells of a sheet calls

    from declared import require_inside
    require_inside('lp', [y0, x0, y1, x1])

before it loads world data. It raises when the job was not started through the gate, when the gate refused,
or when the box is not wholly inside one declared region on that sheet. A region declared by instance covers the
block footprint of that instance, which needs the project root to resolve.
"""
import os
import sys
from numbers import Real

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from obligations_gate import normalise_region  # noqa: E402
from registry_lib import Registry, read_json  # noqa: E402


def record():
    path = os.environ.get('CEAROI_OBLIGATIONS_RECORD')
    if not path or not os.path.isfile(path):
        raise RuntimeError('this job was not started through the obligations gate (no CEAROI_OBLIGATIONS_RECORD)')
    rec = read_json(path)
    if not isinstance(rec, dict) or rec.get('allowed') is not True:
        raise RuntimeError('the obligations gate did not allow this job')
    return rec


def require_inside(sheet, bbox, root=None):
    rec = record()
    # A worker can obtain its bounds from a NumPy index array.
    bounds = [float(v) if isinstance(v, Real) and not isinstance(v, bool) else v for v in bbox]
    window, problem = normalise_region(dict(sheet=sheet, bbox=bounds))
    if problem:
        raise ValueError(problem)
    sheet = window['sheet']
    y0, x0, y1, x1 = window['bbox']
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
