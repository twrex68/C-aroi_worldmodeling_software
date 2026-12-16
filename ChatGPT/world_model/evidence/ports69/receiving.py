"""Bind downstream stages before generating terrain on either bank."""
import numpy as np

def bind(source, receiver, heights, terminal):
    """Materialize an immutable edge table from one regional elevation field."""
    source=np.asarray(source)
    receiver=np.asarray(receiver)
    if source.ndim!=1 or receiver.shape!=source.shape or len(np.unique(source))!=source.size:
        raise ValueError("Ambiguous donor")
    if any(v.dtype.kind not in "iu" or np.any(v>=len(heights)) or np.any(v<0)
           for v in (source,receiver)):
        raise ValueError("Unknown endpoint")
    a,b=heights[source],heights[receiver]
    if not np.all(np.isfinite(a)&np.isfinite(b)&(a>b)):
        raise ValueError("Fixed outlet has no strict descent")
    if np.any(terminal[source]!=terminal[receiver]):
        raise ValueError("Cross-catchment diversion")
    return dict(source=source,receiver=receiver,source_m=a,receiver_m=b,outlet=terminal[source])

def plan_edge(proposed, downstream, fall, fixed):
    """Select a donor floor for new work. Infeasible fixed donors remain held."""
    a,b,d,locked=np.broadcast_arrays(proposed,downstream,fall,fixed)
    if not np.all(np.isfinite(a)&np.isfinite(b)&np.isfinite(d)&(d>0)):
        raise ValueError("Require finite levels and a positive grade")
    floor=np.maximum(b+d,np.nextafter(b,np.inf))
    if not np.isfinite(floor).all():
        raise ValueError("No finite donor elevation")
    return np.where(locked,a,np.maximum(a,floor)),locked&(a<=b)
