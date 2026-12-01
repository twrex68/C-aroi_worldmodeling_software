"""Conservative MFD accumulation on a verified downhill elevation ordering.

Landlab computes the receiver fractions. On raw-bed routing every positive
branch descends, so sorting by bed elevation is a valid topological order.
This avoids rebuilding the generic donor stack at every process step.
"""
import numpy as np
from numba import njit

@njit(cache=True)
def accumulate(order,r,p,area,runoff):
    a=area.copy();q=area*runoff
    for k in range(len(order)-1,-1,-1):
        n=order[k]
        for j in range(r.shape[1]):
            target=r[n,j]
            if target>=0 and target!=n and p[n,j]>0:
                a[target]+=a[n]*p[n,j];q[target]+=q[n]*p[n,j]
    return a,q

def route_mfd(model):
    g=model.g
    model.fa.flow_director.run_one_step()
    r=g.at_node['flow__receiver_node'];p=g.at_node['flow__receiver_proportions']
    positive=(r>=0)&(r!=np.arange(len(r))[:,None])&(p>0)
    source=np.broadcast_to(np.arange(len(r))[:,None],r.shape)
    if np.any(model.z[r[positive]]>=model.z[source[positive]]):
        raise AssertionError('Elevation ordering requires strictly downhill branches')
    order=np.argsort(model.z,kind='stable')
    area,q=accumulate(order,r,p,model.area,g.at_node['water__unit_flux_in'])
    g.at_node['flow__upstream_node_order'][:]=order
    g.at_node['drainage_area'][:]=area
    g.at_node['surface_water__discharge'][:]=q
