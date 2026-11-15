"""Measured banding indicators; no new terrain acceptance thresholds."""
import numpy as np
from numba import njit
from world_model.district_descriptors_v5 import generated_metric_summary
from world_model.district_carver import assess_generated_morphology
import cearoi_erosion_v6 as erosion

DIRECTIONS=[(dy,dx) for dy in (-1,0,1) for dx in (-1,0,1) if dy or dx]

@njit(cache=True)
def run_lengths(receiver,mask,gyy,gxx,h,w):
    n=receiver.size;lengths=np.zeros(n,np.float64)
    for dy in range(-1,2):
        for dx in range(-1,2):
            if dy==0 and dx==0:continue
            offset=dy*w+dx
            for k in range(n):
                node=n-1-k if offset>0 else k
                parent=receiver[node]
                if not mask[node] or parent<0 or not mask[parent]:continue
                if parent//w-node//w!=dy or parent%w-node%w!=dx:continue
                step=np.hypot(dy*gyy[node],dx*gxx[node])*1000.
                further=receiver[parent]
                continuation=(further>=0 and mask[further] and
                    further//w-parent//w==dy and further%w-parent%w==dx)
                lengths[node]=step+(lengths[parent] if continuation else 0.)
    return lengths

def route_stats(height,ports,mask,geometry,receiver=None):
    vectors=[np.asarray(geometry[key],dtype=np.float32).ravel() for key in ('gyy','gxy','gyx','gxx')]
    if receiver is None:
        receiver,_=erosion.steepest_receivers(height.astype(float).ravel(),ports.ravel(),*vectors,*height.shape,False)
    receiver=np.asarray(receiver).ravel();ids=np.flatnonzero(mask.ravel()&(receiver>=0))
    ids=ids[mask.ravel()[receiver[ids]]];parents=receiver[ids];w=height.shape[1]
    dy=parents//w-ids//w;dx=parents%w-ids%w
    counts={str(d):int(np.sum((dy==d[0])&(dx==d[1]))) for d in DIRECTIONS}
    lengths=run_lengths(receiver,mask.ravel(),vectors[0],vectors[3],*height.shape)
    useful=lengths[lengths>0];quantiles={str(q):float(np.quantile(useful,q)) for q in (.5,.9,.99,1.)} if len(useful) else {}
    return dict(interior_edges=len(ids),direction_counts=counts,
        southeast_fraction=counts['(1, 1)']/len(ids) if len(ids) else None,
        no_descent_cells=int(np.sum(mask.ravel()&(receiver<0))),run_length_m=quantiles),receiver.reshape(height.shape)

def witness_stats(origin,height,receiver,drops,mask,geometry):
    stats,_=route_stats(height,np.zeros_like(mask),mask,geometry,receiver)
    r=receiver.ravel();ids=np.flatnonzero(mask.ravel()&(r>=0));ids=ids[mask.ravel()[r[ids]]]
    parents=r[ids];z=height.ravel();drop=drops.ravel()[ids]
    slack=z[ids].astype(float)-z[parents]-drop
    ulp=np.abs(np.spacing(z[ids])).astype(float)+np.abs(np.spacing(z[parents])).astype(float)
    near=(slack>=0)&(slack<=ulp);fall=origin.ravel()[ids].astype(float)-origin.ravel()[parents]
    half=(fall>0)&(drop==.5*fall)
    stats.update(near_binding_edges=int(near.sum()),near_binding_fraction=float(near.mean()),
        half_baseline_edges=int(half.sum()),half_baseline_fraction=float(half.mean()),
        near_binding_half_baseline_edges=int((near&half).sum()),
        near_binding_half_share=float((near&half).sum()/near.sum()) if near.any() else None)
    return stats

def summarize(base,request,initial,final,stages,ports,mask,geometry,frame,ranges):
    phases={};raws={}
    for name,field in [('baseline',base),('request',request),('initial',initial),('final',final)]:
        measured=generated_metric_summary(field,mask,frame)
        route,raws[name]=route_stats(field,ports,mask,geometry)
        phases[name]=dict(measurements=measured,
            morphology=assess_generated_morphology(measured['metrics'],ranges,complete_support=measured['complete_contributor_support']),raw_routes=route)
    initial_witness=witness_stats(base,initial,stages['initial_witness_receiver'],stages['initial_witness_drop_m'],mask,geometry)
    final_witness=witness_stats(initial,final,stages['witness_receiver'],stages['witness_drop_m'],mask,geometry)
    requested_violations={}
    for label,origin,height,receiver,drops,wish in [('initial',base,initial,stages['initial_witness_receiver'],stages['initial_witness_drop_m'],request),
        ('final',initial,final,stages['witness_receiver'],stages['witness_drop_m'],stages['requested_carved_m'])]:
        r=receiver.ravel();ids=np.flatnonzero(mask.ravel()&(r>=0));ids=ids[mask.ravel()[r[ids]]]
        requested_violations[label]=int(np.sum(wish.ravel()[ids].astype(float)-wish.ravel()[r[ids]]<drops.ravel()[ids]))
    for name in ('initial','final'):
        phases[name]['baseline_receiver_agreement']=float(np.mean(raws[name][mask]==raws['baseline'][mask]))
    return dict(phases=phases,initial_witness=initial_witness,final_witness=final_witness,requested_witness_violations=requested_violations)

def sections(fields,geometry):
    h,w=fields['baseline'].shape;lines=[]
    definitions=[('along_diagonal',np.linspace(0,h-1,w).round().astype(int),np.arange(w))]
    for fraction in (.25,.5,.75):
        cy,cx=int(round(fraction*(h-1))),int(round(fraction*(w-1)))
        t=np.arange(max(-cx,cy-h+1),min(w-cx,cy+1))
        definitions.append(('transverse_'+str(fraction),cy-t,cx+t))
    for name,y,x in definitions:
        step=np.hypot(np.diff(y)*geometry['gyy'][y[:-1],x[:-1]],np.diff(x)*geometry['gxx'][y[:-1],x[:-1]])*1000.
        lines.append(dict(name=name,y=y.tolist(),x=x.tolist(),distance_m=np.r_[0.,np.cumsum(step)].tolist(),
            heights={key:value[y,x].astype(float).tolist() for key,value in fields.items()}))
    return lines
