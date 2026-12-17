"""Reject incomplete bank support until adjacent terrain is available."""
import numpy as np
from approach import propose as _propose

def propose(line,valid,terrain,strata,area_km2):
    y,x=np.divmod(line,terrain.shape[1])
    # C-069 probes at most seven cells either side of the interpolated path.
    if min(y.min(),x.min(),terrain.shape[0]-1-y.max(),terrain.shape[1]-1-x.max())<7:
        return None
    return _propose(line,valid,terrain,strata,area_km2)
