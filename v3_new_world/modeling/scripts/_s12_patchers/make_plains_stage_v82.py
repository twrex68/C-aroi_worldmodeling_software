"""Connected receiving-bed preparation through the existing gradient fitter.
REUSE CHECK: F81's source-guided witness excavation-volume formula, source23
raw D8, route3 ordering, SS1, F80/F81 gradient solver. The spill-tree trace
failed the measured cut/context screen; use the already installed cost option.
No new erosion engine, routing library or independent shaping framework.
"""
import ast
from pathlib import Path
p=Path(__file__).resolve().parents[1]
s=(p/'l3_plains_stage_v81.py').read_text(encoding='utf-8')
addition='''


@_earth_njit(cache=False)
def _earth_receiver_path_union(parent, roots, anchor):
    selected=np.zeros(len(parent),np.bool_);selected[anchor]=True
    for start in roots:
        node=start;steps=0
        while not selected[node]:
            selected[node]=True;node=parent[node];steps+=1
            if node<0 or steps>len(parent):raise ValueError('Unresolved receiving path')
    return selected


@_earth_njit(cache=False)
def _earth_receiver_profile(order,parent,selected,z,gyy,gxy,gyx,gxx,w,epsilon_m_per_m):
    distance=np.zeros(len(parent));step=np.zeros(len(parent))
    for i in range(len(order)-1,-1,-1):
        p=order[i];q=parent[p]
        if q>=0 and selected[p]:
            dy=q//w-p//w;dx=q%w-p%w
            step[p]=1000*np.hypot(dy*gyy[p]+dx*gyx[p],dy*gxy[p]+dx*gxx[p])
            distance[p]=distance[q]+step[p]
    return distance,step


@_earth_njit(cache=False)
def _earth_receiver_cut_envelope(order,parent,selected,z,step,epsilon_m_per_m):
    cap=z.copy()
    for p in order:
        q=parent[p]
        if q>=0 and selected[p]:
            cap[q]=min(cap[q],cap[p]-step[p]*epsilon_m_per_m)
    return cap


def prepare_earth_connected_bed(seed_m,analysis,authored_fixed,anchor_yx,metric,
                               reference_ids,*,checkpoint=None,maxiter=4000):
    """Source-gradient continuation around cut-profile constraints.

    ALL terrain families/subclasses require 6-12 qualified varied fine GIS and
    scientific images before and after shaping, no exact copying, and actual
    morphology/topology review. This is a numerical initial-bed proposal, not
    physical erosion or drainage acceptance. The receiving datum stays exact.
    Numerical edges are not immutable geography; later context proof is required.
    """
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    from numba import njit
    import l3_source_support_v23 as support
    import cearoi_route_v3 as route
    import l3_drainage_integrity_v9 as integrity
    z=np.asarray(seed_m,float);a=np.asarray(analysis);fixed=np.asarray(authored_fixed)
    if z.ndim!=2 or a.shape!=z.shape or fixed.shape!=z.shape or a.dtype.kind!='b' or fixed.dtype.kind!='b':raise ValueError('Registered masks required')
    if fixed.any() or not np.isfinite(z).all() or not a.any():raise ValueError('Unresolved authored overlap or invalid bed')
    if not 6<=len(set(reference_ids))<=12:raise ValueError('Reference coverage')
    h,w=z.shape;n=z.size;anchor=int(np.ravel_multi_index(tuple(anchor_yx),z.shape));height=float(z.ravel()[anchor])
    valid=np.ones(z.shape,bool);raw=support.raw_drainage_transfer(z,valid,metric)
    roots=np.unique(raw['terminals'][a]);minimum=min(float(z.ravel()[roots].min()),height)
    # Do not make the coarse perimeter a cheap artificial channel. Only the
    # verified receiving endpoint is an edge port. Physical width is checked
    # on the resulting harmonically adapted bed, never equated to one cell.
    allowed=z>=minimum;allowed[[0,-1]]=False;allowed[:,[0,-1]]=False;allowed.ravel()[anchor]=True
    labels,count=ndimage.label(allowed,np.ones((3,3),bool));allowed=labels==labels.ravel()[anchor]
    if not allowed.ravel()[roots].all():raise ValueError('Actual source basin needs additional receiving context')
    ids=np.flatnonzero(allowed).astype(np.int32);lookup=np.full(n,-1,np.int32);lookup[ids]=np.arange(len(ids),dtype=np.int32)
    vectors={k:np.asarray(metric[k],float).ravel()*1000 for k in ('gyy','gxy','gyx','gxx')}
    area=abs(vectors['gxx']*vectors['gyy']-vectors['gxy']*vectors['gyx'])
    grid=np.arange(n,dtype=np.int32).reshape(z.shape);cut=np.maximum(z.ravel()-height,0.);rows=[];cols=[];costs=[]
    # Same physical volume proxy as source_guided_drainage_witness.
    for dy,dx in ((0,1),(1,-1),(1,0),(1,1)):
        p=grid[:h-dy,max(0,-dx):min(w,w-dx)].ravel();q=p+dy*w+dx;keep=allowed.ravel()[p]&allowed.ravel()[q];p=p[keep];q=q[keep]
        east=dy*(vectors['gyx'][p]+vectors['gyx'][q])*.5+dx*(vectors['gxx'][p]+vectors['gxx'][q])*.5
        north=dy*(vectors['gyy'][p]+vectors['gyy'][q])*.5+dx*(vectors['gxy'][p]+vectors['gxy'][q])*.5
        length=np.hypot(east,north);width=(np.sqrt(area[p])+np.sqrt(area[q]))*.5
        cost=(cut[p]+cut[q])*.5*length*width
        rows.extend((lookup[p],lookup[q]));cols.extend((lookup[q],lookup[p]));costs.extend((cost,cost))
    graph=coo_matrix((np.concatenate(costs),(np.concatenate(rows),np.concatenate(cols))),shape=(len(ids),len(ids))).tocsr()
    del rows,cols,costs
    cost_distance,local=dijkstra(graph,directed=True,indices=int(lookup[anchor]),return_predecessors=True)
    if not np.isfinite(cost_distance).all():raise ValueError('Disconnected receiving cost graph')
    del graph,cost_distance
    parent=np.full(n,-1,np.int64);moving=local>=0;parent[ids[moving]]=ids[local[moving]]
    selected=_earth_receiver_path_union(parent,roots,anchor)
    order,acyclic=njit(cache=False)(route.kahn_order.py_func)(parent,allowed.ravel())
    if not acyclic:raise ValueError('Receiving tree cycle')
    args=[np.ascontiguousarray(metric[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
    epsilon=float(integrity.EPS_PER_KM)/1000.
    distance,steps=_earth_receiver_profile(order,parent,selected,z.ravel(),*args,w,epsilon)
    # Tiny existing numerical-grade allowance plus complete path support.
    # One broad plane raises any low receiving roots; no local flat fill.
    yy,xx=np.nonzero(a);ay,ax=map(int,anchor_yx)
    dx=float(np.mean(metric['gxx'])*1000);dy=float(np.mean(metric['gyy'])*1000)
    vx=(xx.mean()-ax)*dx;vy=(yy.mean()-ay)*dy;length=float(np.hypot(vx,vy));ux,uy=vx/length,vy/length
    projection=((np.arange(w)[None,:]-ax)*dx*ux+(np.arange(h)[:,None]-ay)*dy*uy).ravel()
    needed=selected.copy();needed[anchor]=False
    if np.any(projection[needed]<=0):raise ValueError('Receiving path straddles placement plane')
    required=height+epsilon*distance-z.ravel()
    slope=max(0.,float(np.max(required[needed]/projection[needed])))
    # One representable increment protects the derived inequality at the root.
    slope=float(np.nextafter(slope,np.inf));placed=z+slope*projection.reshape(z.shape)
    cap=_earth_receiver_cut_envelope(order,parent,selected,placed.ravel(),steps,epsilon)
    if cap[anchor]<height-1e-9:raise ValueError('Cut profile violates fixed receiver')
    cap[anchor]=height;held=selected.reshape(z.shape);base=placed.copy();base[held]=cap[selected]
    connected=np.flatnonzero(selected&(parent>=0));drops=base.ravel()[connected]-base.ravel()[parent[connected]]
    if np.any(drops<=0):raise ValueError('Proposed profile is not strictly descending')
    report=dict(status='CONNECTED_BED_PROPOSAL_NOT_PROCESS_ADMISSION',source_pit_roots=len(roots),profile_cells=int(selected.sum()),
        root_height_m=height,anchor_yx=list(anchor_yx),numerical_grade_m_per_km=epsilon*1000,
        extra_regional_grade_m_per_m=slope,profile_max_cut_m=float(np.max((placed-base)[held])),
        root_path_km_percentiles=(np.percentile(distance[roots],[0,50,95,100])/1000).tolist(),
        minimum_profile_drop_m=float(drops.min()),all_reference_ids=list(reference_ids),
        boundary_role='Only receiver fixed; numerical perimeter may adapt, and requires renewed context proof',
        limitations=['Cost graph and positive profile are not actual-bed drainage acceptance.','No geological age or erosion law is inferred from this preparation.','All six source morphology, lateral valley shape, changed boundaries and novelty remain gates.'])
    if checkpoint is not None:checkpoint(dict(base_m=base,desired_m=placed,held=held,parent=parent.astype(np.int32)),report)
    del raw,vectors,area,grid,cut,labels,ids,lookup,local,moving,cost,east,north,width,p,q,keep,args,distance,steps,projection,cap,selected,needed,required,connected,drops,parent,order,roots
    # Same gradient energy as the accepted join line. Lateral ground adapts
    # through the solved field; no one-cell cut is delivered as final terrain.
    result,fit=join_earth_gradients(base,valid,held,np.diff(placed,axis=1),np.diff(placed,axis=0),
        np.ones((h,w-1)),np.ones((h-1,w)),maxiter=maxiter)
    report['fit']=fit
    return result,report
'''
t=s+addition
funcs=lambda code:{n.name:ast.dump(n) for n in ast.parse(code).body if isinstance(n,ast.FunctionDef)}
before,after=funcs(s),funcs(t)
assert all(after[k]==v for k,v in before.items())
(p/'l3_plains_stage_v82.py').write_text(t,encoding='utf-8',newline='\n')
print('F82 opt-in connected-bed proposal; inherited functions unchanged')
