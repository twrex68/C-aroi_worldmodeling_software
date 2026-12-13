"""Fit free channel design stages by cutting barriers, preserving fixed outlets."""
from collections import deque
import numpy as np


def carve_channel_grades(parent, proposed, minimum_drop):
    """Keep the forest and its roots; never lift above their required lower bound.

    The previous root-to-leaf raise-only fit propagated a high interior barrier
    into upstream valleys. Free design stages may instead cut that barrier.
    Root stages are fixed inputs. These stages are not authored summit heights.
    """
    parent=np.asarray(parent)
    proposed=np.asarray(proposed,dtype=float)
    drop=np.asarray(minimum_drop,dtype=float)
    n=len(parent)
    if (parent.ndim!=1 or parent.dtype.kind not in 'iu' or proposed.shape!=(n,)
            or drop.shape!=(n,) or not np.isfinite(proposed).all()
            or not np.isfinite(drop).all() or np.any(parent < -1)
            or np.any(parent>=n) or np.any(drop[parent>=0]<=0)):
        raise ValueError('Finite stages and a valid downhill forest required')
    roots=parent<0
    if not roots.any():raise ValueError('Fixed outlet roots required')
    children=np.bincount(parent[~roots],minlength=n)
    queue=deque(np.flatnonzero(children==0).tolist());order=[]
    while queue:
        child=queue.popleft();order.append(child);p=int(parent[child])
        if p>=0:
            children[p]-=1
            if children[p]==0:queue.append(p)
    if len(order)!=n:raise ValueError('Channel forest contains a cycle')
    lower=proposed.copy()
    for child in reversed(order):
        p=int(parent[child])
        if p>=0:lower[child]=lower[p]+drop[child]
    stage=np.maximum(proposed,lower)
    for child in order:
        p=int(parent[child])
        if p>=0 and not roots[p]:
            stage[p]=max(lower[p],min(stage[p],stage[child]-drop[child]))
    if not np.array_equal(stage[roots],proposed[roots]):
        raise ValueError('Fixed outlet changed')
    return stage,lower
