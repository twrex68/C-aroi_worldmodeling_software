"""Recompute geomorphic inputs on the current graph at every routing step."""
import numpy as np
from regional import regional, join

def drivers(native,inside,centers,links,entry,exits,ports,coarse,fine,edge,bed_mask,guard,rock,step_m):
    world=join(native,inside,centers,links,entry,exits,ports)
    mass,uncertain=regional(world,inside,coarse,fine,edge)
    area=mass[:links.size].reshape(entry.shape)
    unknown=uncertain[:links.size].reshape(entry.shape)
    if unknown.any():raise ValueError("upstream coverage incomplete")
    # Keep the legacy 1 km2 channel threshold and nominal 50 m stream-power scaling.
    # These are potential inputs only. The geometry screen does not lower banks.
    if not np.isfinite(step_m).all() or np.any(step_m<=0):raise ValueError('invalid reach distance')
    bank=bed_mask&~guard&(area>=1.)
    k=5.*np.sqrt(area)*50./step_m*np.exp(-.35*np.clip(rock,-2.,2.))
    k[exits>=0]=0
    return area,bank,k
