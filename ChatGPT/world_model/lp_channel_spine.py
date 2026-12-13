"""Place a continuous river stage and signed relative bed on a native guide."""
import numpy as np

from .contracts import ContractError
from .safe_io import file_identity, load_json


CONTROL_PATH = 'ChatGPT/world_model/evidence/wy27/portable_r1/out/CHANNEL_CONTROLS.json'
CONTROL_SHA256 = 'f27a296c5eaa76505a5779cb62e58a93d4cdbca8da0518ad3bed7ba104258990'


def fit_reach(chainage_km, lake_spans_km, start_stage_m, end_stage_m, depth_m):
    """Fit one descending stage, level across lakes, preserving unknown soundings."""
    s = np.asarray(chainage_km, dtype=float)
    depth = np.asarray(depth_m, dtype=float)
    if (s.ndim != 1 or len(s) < 2 or not np.isfinite(s).all()
            or s[0] != 0 or np.any(np.diff(s) <= 0) or depth.shape != s.shape):
        raise ValueError('Invalid longitudinal stations')
    if not np.isfinite([start_stage_m, end_stage_m]).all() or start_stage_m < end_stage_m:
        raise ValueError('Invalid downstream stage')
    if np.any(np.isinf(depth)) or np.any(depth < 0):
        raise ValueError('Invalid bed depth')
    flowing = s.copy()
    previous_end = 0.
    for start, end in lake_spans_km:
        if not previous_end <= start < end <= s[-1]:
            raise ValueError('Overlapping or out-of-reach pools')
        flowing -= np.clip(s - start, 0., end - start)
        previous_end = end
    if flowing[-1] <= 0:
        raise ValueError('No flowing length')
    stage = start_stage_m + (end_stage_m - start_stage_m) * (flowing / flowing[-1])
    stage[0], stage[-1] = start_stage_m, end_stage_m
    return stage, stage - depth


def native_window(root, box, named_lake_id):
    """Return sparse guide elevations. Unknown cells stay masked for the district fitter."""
    path = root / CONTROL_PATH
    if file_identity(path)['sha256'] != CONTROL_SHA256:
        raise ContractError('Northern guide control identity changed')
    table = np.asarray(load_json(path)['rows'], dtype=float)
    y0,x0,y1,x1 = box
    select = (table[:,0]>=y0) & (table[:,0]<y1) & (table[:,1]>=x0) & (table[:,1]<x1)
    y,x = table[select,:2].astype(int).T
    at = (y-y0,x-x0)
    if np.any(named_lake_id[at] != 0):
        raise ContractError('Northern guide intrudes on a signed named lake')
    fields = {}
    for col,key in ((2,'northern_guide_stage_m'),(3,'northern_guide_bed_m')):
        values = np.full((y1-y0,x1-x0),np.nan)
        values[at] = table[select,col]
        fields[key] = values
    return fields, dict(path=CONTROL_PATH,sha256=CONTROL_SHA256,cells=len(y),
                        datum='planet_mean_sea_level',confluence_stages='provisional')
