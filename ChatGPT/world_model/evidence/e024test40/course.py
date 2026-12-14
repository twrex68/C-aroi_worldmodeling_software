import numpy as np
from scipy.ndimage import gaussian_filter1d


def centreline(path,chain,valid):
    """P14 frame law from evidence/p612/valley.py, on a metric path."""
    u=np.arange(0,chain[-1],10.)
    u=np.r_[u,chain[-1]]

    line=np.column_stack([np.interp(u,chain,k) for k in path.T])
    line=gaussian_filter1d(line,93,axis=0,mode='nearest')
    taper=np.minimum(1,np.minimum(u,chain[-1]-u)/3200.)
    tangent=np.gradient(line,axis=0)
    normal=tangent[:,::-1]*[1,-1]/np.linalg.norm(tangent,axis=1)[:,None]
    wave=330*np.sin(u/1340+.55*np.sin(u/2800))+136*np.sin(u/638)+46*np.sin(u/310)
    line+=normal*(wave*taper/50)[:,None]
    for i in [0,-1]:
        delta=path[i]-line[i]
        line+=delta*np.maximum(0,1-abs(u-u[i])/2500)[:,None]
    # Bound normal displacement to the local clearance. Keep the final
    # connection and inherited path where the editable valley closes.
    from scipy.ndimage import distance_transform_edt
    raw=np.column_stack([np.interp(u,chain,k) for k in path.T])
    clearance=distance_transform_edt(valid)[tuple(path.T)]
    safe=np.maximum(0.,np.interp(u,chain,clearance)-2.)
    delta=line-raw
    line=raw+delta*np.minimum(1,safe/np.maximum(1.e-9,np.linalg.norm(delta,axis=1)))[:,None]
    valid=valid.copy()
    valid[tuple(path.T)]=True
    axis=np.rint(line).astype(int)
    keep=np.r_[True,np.any(np.diff(axis,axis=0),axis=1)]
    axis=axis[keep]
    along=u[keep]
    assert np.all(valid[tuple(axis.T)]),'River leaves proved mask'
    # Remove single-pixel hooks without creating unconnected shortcuts.
    idx=[]
    for j,pt in enumerate(axis):
        while len(idx)>=2 and np.max(np.abs(axis[idx[-2]]-pt))<=1:idx.pop()
        idx.append(j)
    axis=axis[idx]
    along=along[idx]
    return axis,along
