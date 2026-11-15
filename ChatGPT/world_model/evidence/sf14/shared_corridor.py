"""Experimental separable corridor preserving a known two-stage certificate."""
import numpy as np

def corridor(initial,final,lower,upper,cut_budget,initial_receiver,initial_drop,final_receiver,metric_target,fixed):
    """Allocate each edge's existing slack equally among its free endpoints.

    No slack is invented. With one fixed endpoint all slack goes to the other.
    Every corner of the returned box preserves both existing witnesses.
    Low-final-drop edges also get a representable strict-positive separation.
    This is a conservative inner box, not the entire jointly feasible region.
    """
    shape=initial.shape;z=initial.ravel();f=final.ravel();locked=fixed.ravel()
    assert z.dtype==f.dtype==np.float32 and z.size<=262144
    lo=np.maximum(np.asarray(lower,float).ravel(),f.astype(float));hi=np.minimum(np.asarray(upper,float).ravel(),f.astype(float)+np.broadcast_to(cut_budget,shape).ravel())
    assert np.all(z>=lo) and np.all(z<=hi)
    constraints=[]
    def impose(a,b,d):
        slack=z[a].astype(float)-z[b]-d;assert np.all(slack>=0)
        af,bf=~locked[a],~locked[b];denom=af.astype(int)+bf.astype(int)
        unit=np.divide(slack,denom,out=np.zeros(len(a)),where=denom>0)
        np.maximum.at(lo,a,z[a].astype(float)-unit*af)
        np.minimum.at(hi,b,z[b].astype(float)+unit*bf)
        constraints.append((a,b,d))
    ri=initial_receiver.ravel();di=initial_drop.ravel();rf=final_receiver.ravel();target=metric_target.ravel()
    ids=np.flatnonzero(ri>=0);impose(ids,ri[ids],di[ids])
    ids=np.flatnonzero(rf>=0);parents=rf[ids];fall=f[ids].astype(float)-f[parents];low=fall<target[ids]
    ids,parents,fall=ids[low],parents[low],fall[low]
    assert np.all(z[ids].astype(float)-z[parents]>0)
    impose(parents,ids,-2*fall)
    mid=.5*(z[ids].astype(float)+z[parents]);upper_parent=mid.astype(np.float32)
    upper_parent=np.where(upper_parent.astype(float)>mid,np.nextafter(upper_parent,np.float32(-np.inf)),upper_parent)
    lower_child=np.nextafter(upper_parent,np.float32(np.inf))
    np.maximum.at(lo,ids,lower_child);np.minimum.at(hi,parents,upper_parent)
    lo32=lo.astype(np.float32);hi32=hi.astype(np.float32)
    lo32=np.where(lo32.astype(float)<lo,np.nextafter(lo32,np.float32(np.inf)),lo32)
    hi32=np.where(hi32.astype(float)>hi,np.nextafter(hi32,np.float32(-np.inf)),hi32)
    lo32[locked]=hi32[locked]=z[locked]
    assert np.all(lo32<=z) and np.all(z<=hi32)
    for a,b,d in constraints:assert np.all(lo32[a].astype(float)-hi32[b]>=d)
    assert np.all(lo32[ids]>hi32[parents])
    return lo32.reshape(shape),hi32.reshape(shape),dict(low_final_drop_edges=len(ids),nonzero_width_cells=int(np.count_nonzero(lo32<hi32)),
        zero_width_cells=int(np.count_nonzero(lo32==hi32)),all_corners_preserve_both_witnesses=True,shared_slack_rule='equal free-endpoint allocation; no new physical limit')
