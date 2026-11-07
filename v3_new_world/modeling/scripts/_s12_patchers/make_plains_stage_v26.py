"""Prepare the existing source-gradient fitter's held-compatible witness.
REUSE CHECK: Stage F v25/v24 accepts explicit descending constraints; source
support v19 owns exact terminal readback. Integrity v9 skips locked entries,
so it cannot supply this new static fit's boundary proof. Extend Stage F only.
No erosion simulation, new runner, prescribed river or terrain admission.
"""
from pathlib import Path
import ast,hashlib
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v25.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='4f24193e32267e59df14534649efa5364bc3a00dca49a9b9d11023873317744e'
addition=r'''

@njit(cache=False)
def _earth_witness_tree(parent, root, desired, upper, root_height, epsilon):
    """Bound a rooted tree by actual fixed inflows; no geometric noise."""
    n=parent.size;count=np.zeros(n,np.int64)
    for i in range(n):
        if i!=root:
            if parent[i]<0 or parent[i]>=n:raise ValueError('Incomplete source-guided tree')
            count[parent[i]]+=1
    offsets=np.zeros(n+1,np.int64)
    for i in range(n):offsets[i+1]=offsets[i]+count[i]
    cursor=offsets[:-1].copy();children=np.empty(n-1,np.int64)
    for i in range(n):
        if i!=root:children[cursor[parent[i]]]=i;cursor[parent[i]]+=1
    order=np.empty(n,np.int64);depth=np.zeros(n,np.int64);order[0]=root;head=0;tail=1
    while head<tail:
        node=order[head];head+=1
        for j in range(offsets[node],offsets[node+1]):
            child=children[j]
            if tail>=n:raise ValueError('Cyclic source-guided tree')
            order[tail]=child;tail+=1;depth[child]=depth[node]+1
    if tail!=n:raise ValueError('Disconnected or cyclic source-guided tree')
    if epsilon==0.:return desired.copy(),upper.copy(),int(depth.max())
    cap=upper.copy()
    for j in range(n-1,0,-1):
        node=order[j];p=parent[node];cap[p]=min(cap[p],cap[node]-epsilon)
    result=np.empty(n,np.float64)
    for j in range(n):
        node=order[j];low=root_height+epsilon if node==root else result[parent[node]]+epsilon
        if cap[node]<low:raise ValueError('Incompatible fixed-boundary height bounds')
        result[node]=max(low,min(desired[node],cap[node]))
    return result,cap,int(depth.max())


def source_guided_drainage_witness(base_m, proposal_m, valid, allowed, baseline_graph,
                                    retained_terminal, metric):
    """Static source-guided connectivity with immutable receiving geography.

    ALL terrain families require 6-12 fine GIS/scientific-image references,
    real source consumption and final matched comparison. This helper creates
    neither a qualified source bank nor a final terrain. Proposal-derived
    excavation cost guides a tree; it is not landscape-evolution physics.
    """
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    base=np.asarray(base_m,dtype=float);proposal=np.asarray(proposal_m,dtype=float)
    valid=np.asarray(valid);free=np.asarray(allowed);shape=base.shape
    if base.ndim!=2 or proposal.shape!=shape or valid.shape!=shape or free.shape!=shape:
        raise ValueError('Source-guided witness registration')
    if valid.dtype.kind!='b' or free.dtype.kind!='b' or not free.any() or np.any(free&~valid):
        raise ValueError('Source-guided witness domain')
    if not np.isfinite(base[valid]).all() or not np.isfinite(proposal[valid]).all():
        raise ValueError('Nonfinite source-guided witness input')
    recv=np.asarray(baseline_graph['receivers']);terminal=np.asarray(baseline_graph['terminals'])
    if recv.shape!=shape or terminal.shape!=shape or recv.dtype.kind not in 'iu' or terminal.dtype.kind not in 'iu':
        raise ValueError('Baseline graph registration')
    h,w=shape;n=base.size;rf=recv.ravel();ff=free.ravel();bf=base.ravel()
    if not 0<=retained_terminal<n or not valid.ravel()[retained_terminal] or rf[retained_terminal]>=0:
        raise ValueError('Retained terminal identity')
    if not np.all(terminal[free]==retained_terminal):raise ValueError('Mixed editable terminal ownership')
    if np.any((rf < -1)|(rf>=n)):raise ValueError('Baseline receiver range')
    linked=np.flatnonzero(valid.ravel()&(rf>=0))
    if not valid.ravel()[rf[linked]].all() or np.any(bf[linked]<=bf[rf[linked]]):
        raise ValueError('Baseline graph lacks strict valid downhill links')
    # First free re-entry or terminal along each immutable continuation. Do NOT
    # treat an arbitrary fixed neighbour as an outlet. Pointer jumping is exact.
    ends=np.arange(n,dtype=np.int64);move=linked[~ff[linked]];ends[move]=rf[move]
    for iteration in range(n.bit_length()+1):
        next_ends=ends[ends]
        if np.array_equal(next_ends,ends):break
        ends=next_ends
    else:raise ValueError('Unresolved immutable continuation')
    ids=np.flatnonzero(ff);lookup=np.full(n,-1,np.int32);lookup[ids]=np.arange(len(ids),dtype=np.int32)
    yy,xx=np.divmod(ids,w);pairs=[];ports=[];reentry=0
    for dy,dx in ((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)):
        ok=(yy+dy>=0)&(yy+dy<h)&(xx+dx>=0)&(xx+dx<w)
        p=ids[ok];q=p+dy*w+dx;ok=valid.ravel()[q];p=p[ok];q=q[ok]
        edgefree=ff[q]
        if (dy>0 or dy==0 and dx>0) and edgefree.any():pairs.append((p[edgefree],q[edgefree],dy,dx))
        fixed=~edgefree;true=fixed&(ends[q]==retained_terminal)
        if true.any():ports.append(np.column_stack((p[true],q[true])))
        reentry+=int(np.sum(fixed&ff[ends[q]]))
    if not ports:raise ValueError('No immutable receiving continuation')
    ports=np.concatenate(ports);ranking=np.lexsort((ports[:,0],ports[:,1],bf[ports[:,1]]));root_node,root_fixed=map(int,ports[ranking[0]])
    root=int(lookup[root_node]);root_height=float(bf[root_fixed])
    incoming=linked[~ff[linked]&ff[rf[linked]]]
    headroom=float(np.min(bf[incoming]-root_height)) if len(incoming) else float('inf')
    if headroom<=0:raise ValueError('Fixed inflow below selected receiving datum')
    # Physical rectangular strip volume: mean positive cut depth * link length
    # * mean cell width (sqrt area). No Earth absolute datum is used; proposal
    # is already in target metres. Explicit sparse zero-cost valley links stay.
    vectors={k:np.asarray(metric[k],dtype=float).ravel()*1000 for k in ('gyy','gxy','gyx','gxx')}
    if any(v.size!=n or not np.isfinite(v[valid.ravel()]).all() for v in vectors.values()):raise ValueError('Witness metric')
    area=np.abs(vectors['gxx']*vectors['gyy']-vectors['gxy']*vectors['gyx'])
    if np.any(area[valid.ravel()]<=0):raise ValueError('Witness physical cell area')
    cut=np.maximum(proposal.ravel()-root_height,0.);rows=[];cols=[];costs=[]
    for p,q,dy,dx in pairs:
        east=dy*(vectors['gyx'][p]+vectors['gyx'][q])*.5+dx*(vectors['gxx'][p]+vectors['gxx'][q])*.5
        north=dy*(vectors['gyy'][p]+vectors['gyy'][q])*.5+dx*(vectors['gxy'][p]+vectors['gxy'][q])*.5
        length=np.hypot(east,north);width=(np.sqrt(area[p])+np.sqrt(area[q]))*.5
        cost=(cut[p]+cut[q])*.5*length*width
        rows.extend((lookup[p],lookup[q]));cols.extend((lookup[q],lookup[p]));costs.extend((cost,cost))
    graph=coo_matrix((np.concatenate(costs),(np.concatenate(rows),np.concatenate(cols))),shape=(len(ids),len(ids))).tocsr()
    distance,parent=dijkstra(graph,directed=True,indices=root,return_predecessors=True)
    if not np.isfinite(distance).all():raise ValueError('Disconnected source-guided editable domain')
    parent=np.asarray(parent,np.int64);parent[root]=-1
    upper=np.full(len(ids),np.inf);np.minimum.at(upper,lookup[rf[incoming]],bf[incoming])
    desired=proposal.ravel()[ids];_,_,depth=_earth_witness_tree(parent,root,desired,upper,root_height,0.)
    epsilon=min(1e-4,headroom/(4*(depth+2)))
    rounding=64*np.finfo(float).eps*max(1.,float(np.max(abs(base[valid]))))
    if epsilon<=rounding:raise ValueError('Fixed headroom too small for reliable descending witness')
    upper-=epsilon
    values,cap,depth=_earth_witness_tree(parent,root,desired,upper,root_height,epsilon)
    witness=base.copy();witness.ravel()[ids]=values
    parents=np.empty(len(ids),np.int64);parents[root]=root_fixed;other=np.arange(len(ids))!=root;parents[other]=ids[parent[other]]
    edges=np.concatenate((np.column_stack((ids,parents)),np.column_stack((incoming,rf[incoming]))))
    actual=witness.ravel()[edges[:,0]]-witness.ravel()[edges[:,1]]
    if np.any(actual<=0) or not np.array_equal(witness[~free],base[~free]):raise ValueError('Witness reconstruction failed')
    drops=np.minimum(actual*.5,epsilon*.5)
    report=dict(status='SOURCE_GUIDED_FEASIBLE_WITNESS_NOT_TERRAIN',free_cells=len(ids),edges=len(edges),
        fixed_incoming_edges=len(incoming),immutable_receiving_pairs=len(ports),excluded_reentry_pairs=reentry,
        chosen_receiving_pair=[root_node,root_fixed],receiving_height_m=root_height,
        fixed_inflow_min_headroom_m=headroom if np.isfinite(headroom) else None,max_tree_depth=depth,
        numerical_epsilon_m=epsilon,minimum_actual_drop_m=float(actual.min()),minimum_constraint_drop_m=float(drops.min()),
        suggested_constraint_tolerance_m=min(1e-7,float(drops.min())/4),
        changed_free_receivers=int(np.sum(parents!=rf[ids])),cost_units='m3 static full-depth excavation proxy',
        limitations=['A proposal-dependent least-cost tree is not a surveyed or physically simulated channel network.',
                     'Witness heights are numerical feasibility evidence, not final terrain.',
                     'Final fitted raw terminal transfer, geography, novelty and all reference comparisons remain required.'])
    return witness,edges,drops,report
'''
body=raw.decode('utf-8')+addition
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items())
data=('# REUSE CHECK v26: source-guided witness for existing constrained fit; see patcher.\n'+body).encode()
p=here/'l3_plains_stage_v26.py'
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
