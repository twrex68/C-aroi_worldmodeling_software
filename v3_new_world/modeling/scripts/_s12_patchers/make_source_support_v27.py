"""Inventory complete lateral context along an existing reviewed source course.
REUSE CHECK: S26 complete-source trees, existing D8 routing and saved approved
valley courses. Treat mainstem entry/exit as open sections, not missing lateral
banks or invented terminals. No shaping, filling or new source footprint.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];new=(p/'l3_source_support_v26.py').read_text(encoding='utf-8')
new+='''

_REACH_CONTEXT_KERNELS = None

def complete_source_reach_context(receivers, valid, eligible, course_yx, spacing_m):
    """Longest reviewed-course segment with complete lateral contributing land.

    ALL terrain families require 6-12 varied fine GIS/imagery examples before
    shaping and after final readback. This graph inventory identifies a new
    review field, not natural-bank acceptance or a target coverage mask.
    Mainstem inflow/outflow remain explicit open section dependencies. The
    one-cell read collar is numerical support, never a chosen valley width.
    """
    global _REACH_CONTEXT_KERNELS
    from scipy import ndimage
    from numba import njit
    import cearoi_route_v3 as route
    r=np.asarray(receivers);v=np.asarray(valid);e=np.asarray(eligible);path=np.asarray(course_yx)
    if v.ndim!=2 or e.shape!=v.shape or r.shape!=v.shape or v.dtype.kind!='b' or e.dtype.kind!='b' or r.dtype.kind not in 'iu':
        raise ValueError('Registered source graph/eligibility required')
    if np.any(e&~v) or np.any((r < -1)|(r>=v.size)):raise ValueError('Source graph bounds')
    if path.ndim!=2 or path.shape[1]!=2 or len(path)<2 or path.dtype.kind not in 'iu':raise ValueError('Ordered source course required')
    h,w=v.shape
    send=np.flatnonzero(r.ravel()>=0);recv=r.ravel()[send]
    if np.any(~v.ravel()[send]) or np.any(~v.ravel()[recv]) or np.any(np.maximum(abs(send//w-recv//w),abs(send%w-recv%w))!=1):
        raise ValueError('Source graph must use valid D8 neighbours')
    if np.any(path<0) or np.any(path[:,0]>=h) or np.any(path[:,1]>=w):raise ValueError('Source course bounds')
    ids=np.ravel_multi_index(path.T,v.shape)
    if len(np.unique(ids))!=len(ids) or not v.ravel()[ids].all() or not np.array_equal(r.ravel()[ids[:-1]],ids[1:]):
        raise ValueError('Saved course does not follow supplied source graph')
    if not np.isfinite(spacing_m) or spacing_m<=0:raise ValueError('Physical source spacing')
    if _REACH_CONTEXT_KERNELS is None:
        @njit(cache=False)
        def lateral(order,recv,own,course_index):
            good=own.copy()
            for p in order:
                q=recv[p]
                if q>=0 and course_index[p]<0:good[q]=good[q] and good[p]
            labels=course_index.copy()
            for k in range(len(order)-1,-1,-1):
                p=order[k];q=recv[p]
                if labels[p]<0 and q>=0:labels[p]=labels[q]
            return good,labels
        _REACH_CONTEXT_KERNELS=(njit(cache=False)(route.kahn_order.py_func),lateral)
    order,ok=_REACH_CONTEXT_KERNELS[0](r.ravel(),v.ravel())
    if not ok:raise ValueError('Cyclic source graph')
    index=np.full(v.size,-1,np.int32);index[ids]=np.arange(len(ids),dtype=np.int32)
    own=ndimage.binary_erosion(e,structure=np.ones((3,3),bool),border_value=0)&v
    good,labels=_REACH_CONTEXT_KERNELS[1](order,r.ravel(),own.ravel(),index)
    flags=good[ids]
    distance=np.r_[0.,np.cumsum(np.hypot(np.diff(path[:,0]),np.diff(path[:,1]))*spacing_m)]
    boundaries=np.diff(np.r_[False,flags,False].astype(np.int8));starts=np.flatnonzero(boundaries==1);ends=np.flatnonzero(boundaries==-1)
    candidates=[(float(distance[b-1]-distance[a]),int(a),int(b)) for a,b in zip(starts,ends) if b-a>=2]
    if not candidates:raise ValueError('No supported continuous source-course reach')
    length,a,b=min(candidates,key=lambda t:(-t[0],t[1]))
    mask=((labels>=a)&(labels<b)).reshape(v.shape)
    if not np.all(own[mask]):raise ValueError('Lateral contributing context incomplete')
    rr=r.ravel();inside=mask.ravel();nodes=np.flatnonzero(v.ravel());has=rr[nodes]>=0
    p=nodes[has];q=rr[p]
    incoming=np.column_stack((p[~inside[p]&inside[q]],q[~inside[p]&inside[q]]))
    outgoing=np.column_stack((p[inside[p]&~inside[q]],q[inside[p]&~inside[q]]))
    expected_in=np.array([[ids[a-1],ids[a]]],dtype=np.int64) if a else np.empty((0,2),np.int64)
    expected_out=np.array([[ids[b-1],rr[ids[b-1]]]],dtype=np.int64) if rr[ids[b-1]]>=0 else np.empty((0,2),np.int64)
    if not np.array_equal(incoming,expected_in) or not np.array_equal(outgoing,expected_out):
        raise ValueError('Unexpected lateral or receiving dependency')
    if np.any(inside&(rr<0)):raise ValueError('Reach context contains a terminal')
    yy,xx=np.nonzero(mask);read=ndimage.binary_dilation(mask,structure=np.ones((3,3),bool))
    if not np.all(e[read]):raise ValueError('Reach context read support leaves approval')
    report=dict(status='SOURCE_REACH_CONTEXT_REQUIRES_GEOMORPHIC_AND_VISUAL_REVIEW',
        course_start_index=a,course_stop_index=b,course_nodes=b-a,length_m=length,
        context_cells=int(mask.sum()),context_area_km2=float(mask.sum()*spacing_m**2/1e6),
        context_bbox_yxyx=[int(yy.min()),int(yy.max()+1),int(xx.min()),int(xx.max()+1)],
        incoming_flat_edges=incoming.tolist(),outgoing_flat_edges=outgoing.tolist(),
        all_lateral_ancestors_eligible=True,one_cell_read_support_eligible=True,frame_inflow_ancestors=0,
        selection='Longest contiguous supported reach of the existing course; earliest upstream start breaks equal-length ties.',
        limitations=['Complete contributing context in the supplied sampled D8 graph; not surveyed bank/divide geometry or all-positive-Dinf proof.',
        'Conditioned source routing must be disclosed separately; original source elevations remain unchanged.',
        'Open mainstem entry and exit are obligations, not missing headwaters or certified terminal waters.',
        'Unselected reaches are not declared unsuitable; additional tributary ports can be qualified separately without generating all external headwaters.',
        'Visual/imagery review, actual target banks, longitudinal fit and source novelty remain required.'])
    return dict(context=mask,read_support=read,course_supported=flags,course=path[a:b].copy()),report
'''
ast.parse(new);target=p/'l3_source_support_v27.py';assert not target.exists();target.write_text(new,encoding='utf-8');print(target)
