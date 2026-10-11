"""Drainage-guided source design: graded hillsides around fixed canyon banks.

This is a terrain-shape recipe, not rainfall, erosion-time or discharge physics.
The routing forest finds low spill paths to fixed banks or context edges. A
second outward pass permits a cut only when its parent remains strictly lower.
"""
import heapq
import numpy as np
from scipy import ndimage as ndi

NEIGHBOURS=[(-1,-1,2**.5),(-1,0,1.),(-1,1,2**.5),(0,-1,1.),(0,1,1.),(1,-1,2**.5),(1,0,1.),(1,1,2**.5)]

def forest(z,seeds,step):
    h,w=z.shape;n=h*w;v=z.ravel();visited=np.zeros(n,bool);parent=np.full(n,-1,np.int32);root=np.zeros(n,np.int32);path=np.zeros(n);spill=np.empty(n);order=np.empty(n,np.int32);queue=[]
    edge=np.zeros(z.shape,bool);edge[[0,-1],:]=True;edge[:,[0,-1]]=True
    for q in np.flatnonzero(seeds|edge):
        root[q]=q+1 if seeds.ravel()[q] else -(q+1);visited[q]=True;spill[q]=v[q];heapq.heappush(queue,(float(v[q]),int(q)))
    count=0
    while queue:
        level,q=heapq.heappop(queue);order[count]=q;count+=1;y,x=divmod(q,w)
        for dy,dx,length in NEIGHBOURS:
            yy,xx=y+dy,x+dx
            if yy<0 or yy>=h or xx<0 or xx>=w:continue
            nxt=yy*w+xx
            if visited[nxt]:continue
            visited[nxt]=True;parent[nxt]=q;root[nxt]=root[q];path[nxt]=path[q]+length*step;spill[nxt]=max(v[nxt],level);heapq.heappush(queue,(float(spill[nxt]),nxt))
    area=np.full(n,step*step)
    for q in order[::-1]:
        par=parent[q]
        if par>=0:area[par]+=area[q]
    return dict(parent=parent.reshape(z.shape),root=root.reshape(z.shape),path_km=path.reshape(z.shape),spill_m=spill.reshape(z.shape),order=order,contributing_plan_area_km2=area.reshape(z.shape))

def grade(a,parameters):
    step=parameters['step_km'];source=a['source_m'];cut=a['cut_m'];influence=a['influence'];fixed=a['wet']|a['bank_core'];seeds=fixed.copy()
    f=forest(cut,seeds,step);inside=f['root']>0;roots=np.maximum(f['root']-1,0);rootdrop=np.maximum(source-cut,0).ravel()[roots]
    u=np.clip(f['path_km']/parameters['reach_km'],0,1);falloff=1-u*u*(3-2*u)
    # Accumulation shapes dry ravines; it is approximate plan area, not flow.
    strength=parameters['hillside_fraction']+parameters['ravine_fraction']*(1-np.exp(-f['contributing_plan_area_km2']/parameters['ravine_area_km2']))
    requested=rootdrop*falloff*strength*inside
    shoulder=ndi.gaussian_filter(requested,parameters['shoulder_sigma_km']/step,mode='constant')
    ravine=ndi.gaussian_filter(requested,parameters['ravine_sigma_km']/step,mode='constant')
    divide_distance=ndi.distance_transform_edt(inside,sampling=step);v=np.clip(divide_distance/parameters['divide_taper_km'],0,1);divide_taper=v*v*(3-2*v)
    domain_distance=np.minimum.reduce(np.broadcast_arrays(np.arange(cut.shape[0])[:,None]*step,(cut.shape[0]-1-np.arange(cut.shape[0]))[:,None]*step,np.arange(cut.shape[1])[None,:]*step,(cut.shape[1]-1-np.arange(cut.shape[1]))[None,:]*step));b=np.clip(domain_distance/parameters['edge_taper_km'],0,1);edge_taper=b*b*(3-2*b)
    request=(parameters['shoulder_mix']*shoulder+(1-parameters['shoulder_mix'])*ravine)*falloff*divide_taper*edge_taper
    held=a['protected']|a['mean_held']
    protection_distance=ndi.distance_transform_edt(~held,sampling=step) if held.any() else np.full(cut.shape,np.inf)
    p=np.clip(protection_distance/parameters['protection_taper_km'],0,1);protection_taper=p*p*(3-2*p)
    permission=a['feature_weight']*inside*protection_taper*(~held)*(~fixed)
    requested_lowering=request*permission*(1-influence)
    z=cut.ravel().copy();parent=f['parent'].ravel();valid=seeds.ravel().copy();actual=np.zeros(len(z));blocked=0;limited=0
    for q in f['order']:
        par=parent[q]
        if par<0:continue
        dy=(q//cut.shape[1])-(par//cut.shape[1]);dx=(q%cut.shape[1])-(par%cut.shape[1]);minimum=z[par]+parameters['minimum_grade_m_per_km']*np.hypot(dy,dx)*step
        possible=valid[par] and minimum<=z[q]
        lowering=requested_lowering.ravel()[q]
        if possible:
            proposed=max(z[q]-lowering,minimum);actual[q]=z[q]-proposed;z[q]=proposed;valid[q]=True
            if actual[q]+1e-8<lowering:limited+=1
        elif lowering>1e-8:blocked+=1
    out=z.reshape(cut.shape);actual=actual.reshape(cut.shape);active=actual>1e-8
    # A continuous source correction is gated again by analytic bank influence.
    amplitude=np.divide(actual,1-influence,out=np.zeros(cut.shape),where=(1-influence)>1e-10)
    checks=dict(wet_exact=np.array_equal(out[a['wet']],cut[a['wet']]),inner_banks_exact=np.array_equal(out[a['bank_core']],cut[a['bank_core']]),protected_exact=np.array_equal(out[a['protected']],cut[a['protected']]),held_means_exact=np.array_equal(out[a['mean_held']],cut[a['mean_held']]),nonfeature_exact=np.array_equal(out[a['feature_weight']==0],cut[a['feature_weight']==0]),finite=np.isfinite(out).all(),only_lowering=np.all(out<=cut),every_graded_point_reaches_fixed_bank=np.all(valid.reshape(cut.shape)[active]),outer_boundary_exact=bool(np.array_equal(out[[0,-1],:],cut[[0,-1],:]) and np.array_equal(out[:,[0,-1]],cut[:,[0,-1]])))
    return dict(graded_m=out,lowering_m=actual,amplitude_m=amplitude,parent=f['parent'],root=f['root'],path_km=f['path_km'],contributing_plan_area_km2=f['contributing_plan_area_km2'],valid_path=valid.reshape(cut.shape),spill_m=f['spill_m']),{k:bool(v) for k,v in checks.items()},dict(graded_points=int(active.sum()),maximum_additional_lowering_m=float(actual.max()),mean_additional_lowering_m=float(actual[active].mean()) if active.any() else 0.,blocked_requested_points=blocked,monotonic_limited_points=limited,maximum_graded_path_km=float(f['path_km'][active].max()) if active.any() else 0.,original_spill_fill_max_m=float(np.max(f['spill_m']-cut)),routing_cells=int(cut.size))
