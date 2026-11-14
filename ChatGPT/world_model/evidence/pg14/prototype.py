"""One explicit topology proposal, using unchanged production flood and fit."""
import numpy as np
from world_model import drainage_contracts as dc
ORIGINAL=dc.project_requested


def guided(origin, desired, fixed, ports, geometry, *, down_m, up_m, minimum_grade,
           cell_limit=262144, selection='bounded_tree_l2'):
    old=ORIGINAL(origin,desired,fixed,ports,geometry,down_m=down_m,up_m=up_m,
                 minimum_grade=minimum_grade,cell_limit=cell_limit,selection=selection)
    shape=origin.shape;z=np.asarray(origin).ravel();locked=np.asarray(fixed).ravel();outlets=np.asarray(ports).ravel()
    wish=np.asarray(desired,dtype=np.float32).copy().ravel();wish[locked]=z[locked]
    lower,upper=dc._rounded_interval(z.astype(float)-np.broadcast_to(down_m,shape).ravel(),
                                    z.astype(float)+np.broadcast_to(up_m,shape).ravel())
    lower[locked]=upper[locked]=z[locked]
    vectors=tuple(np.asarray(geometry[key],dtype=float).ravel() for key in ('gyy','gxy','gyx','gxx'))
    clip=np.clip(wish,lower,upper)
    exact=dc._interval_flood(z,clip,clip,outlets,vectors,*shape,minimum_grade)
    prior_sse=float(np.sum((old[0].ravel().astype(float)-wish)**2))
    note=dict(path_guidance='rejected',prior_sse=prior_sse,proposal='request_floor_topology')
    if len(exact[2])==z.size:
        result=clip;_,receiver,order,drops=exact
        lo,hi=dc._close_witness_intervals(lower,upper,receiver,order,drops)
        note.update(path_guidance='exact_clipped_request',accepted=True)
    else:
        # These raised levels are a topology suggestion, never a terrain output.
        proposal=dc._interval_flood(z,clip,np.full(z.size,np.finfo(np.float32).max,np.float32),
                                   outlets,vectors,*shape,minimum_grade)
        if len(proposal[2])!=z.size:
            note.update(accepted=False,reason='incomplete_provisional_forest')
            return (*old[:5],dict(old[5],**note))
        _,receiver,order,drops=proposal
        error=old[5]['error_bracket_m'][1]
        open_lo,open_hi=dc._rounded_interval(np.maximum(lower.astype(float),wish.astype(float)-error),
                                             np.minimum(upper.astype(float),wish.astype(float)+error))
        lo,hi=dc._close_witness_intervals(open_lo,open_hi,receiver,order,drops)
        if not np.all(lo<=hi):
            note.update(accepted=False,reason='infeasible_topology_intervals',conflicting_cells=int(np.sum(lo>hi)))
            return (*old[:5],dict(old[5],**note))
        continuous,merges=dc._least_squares_forest(wish,lo,hi,receiver,order,drops)
        result=dc._select_witness(np.clip(continuous,lo,hi).astype(np.float32),lo,hi,receiver,order,drops)
        sse=float(np.sum((result.astype(float)-wish)**2))
        if sse>=prior_sse:
            note.update(accepted=False,reason='no_strict_error_improvement',proposed_sse=sse)
            return (*old[:5],dict(old[5],**note))
        note.update(path_guidance='request_floor_topology',accepted=True,pooled_blocks=int(merges))
    edge=receiver>=0
    assert np.array_equal(result[locked],z[locked]) and np.all(result>=lower) and np.all(result<=upper)
    assert np.all(result[edge].astype(float)-result[receiver[edge]]>=drops[edge])
    assert float(np.max(abs(result.astype(float)-wish)))<=old[5]['maximum_request_error_m']
    note.update(sse=float(np.sum((result.astype(float)-wish)**2)),
                maximum_request_error_m=float(np.max(abs(result.astype(float)-wish))))
    return result.reshape(shape),lo.reshape(shape),hi.reshape(shape),receiver,drops,dict(old[5],**note)
