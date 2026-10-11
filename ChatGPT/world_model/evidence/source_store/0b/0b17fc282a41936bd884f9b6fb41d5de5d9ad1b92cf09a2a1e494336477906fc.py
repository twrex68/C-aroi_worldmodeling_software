"""Limit additional shoulder relief without changing the accepted canyon cut."""
import numpy as np
from saral_valley_grading_v1 import grade as initial_grade,NEIGHBOURS

def edge_clip(delta,step,limit):
    out=delta.copy();h,w=out.shape
    # In-place neighbour relaxations compute a lower envelope. These constraints
    # limit the added lowering field, not the pre-existing mountain slope.
    for iteration in range(32):
        maximum=0.
        for dy,dx,length in NEIGHBOURS:
            target=(slice(max(0,dy),min(h,h+dy)),slice(max(0,dx),min(w,w+dx)))
            source=(slice(max(0,-dy),min(h,h-dy)),slice(max(0,-dx),min(w,w-dx)))
            values=np.minimum(out[target],out[source]+limit*step*length)
            maximum=max(maximum,float(np.max(out[target]-values,initial=0)));out[target]=values
        if maximum<1e-9:break
    return out

def downhill(cut,requested,seeds,parent,order,step,minimum_grade):
    shape=cut.shape;z=cut.ravel().copy();delta=requested.ravel();pa=parent.ravel();valid=seeds.ravel().copy();blocked=0
    for q in order:
        par=pa[q]
        if par<0:continue
        distance=np.hypot((q//shape[1])-(par//shape[1]),(q%shape[1])-(par%shape[1]))*step
        minimum=z[par]+minimum_grade*distance
        if valid[par] and minimum<=z[q]:z[q]=max(z[q]-delta[q],minimum);valid[q]=True
        elif delta[q]>1e-8:blocked+=1
    return (cut-z.reshape(shape)),valid.reshape(shape),blocked

def maximum_difference_grade(delta,step):
    h,w=delta.shape;value=0.
    for dy,dx,length in NEIGHBOURS:
        target=(slice(max(0,dy),min(h,h+dy)),slice(max(0,dx),min(w,w+dx)))
        source=(slice(max(0,-dy),min(h,h-dy)),slice(max(0,-dx),min(w,w-dx)))
        value=max(value,float(np.max(abs(delta[target]-delta[source]),initial=0))/(length*step))
    return value

def grade(a,parameters):
    out,checks,stats=initial_grade(a,parameters);delta=np.minimum(out['lowering_m'],np.maximum((1-a['influence'])*(a['source_m']-a['regional_m']),0));step=parameters['step_km'];cut=a['cut_m'];seeds=a['wet']|a['bank_core']
    # A strict downhill parent is always earlier in ascending height order.
    # The original forest's order is obtained from its spill levels and parent
    # depth; stable height-only ordering would mishandle equal spill plateaus.
    parent=out['parent'].ravel();children=[[] for _ in range(len(parent))]
    for q,p in enumerate(parent):
        if p>=0:children[p].append(q)
    order=list(np.flatnonzero(parent<0));i=0
    while i<len(order):order.extend(children[order[i]]);i+=1
    order=np.asarray(order,np.int32);del children
    converged=False;largest=0.;blocked=0
    for iteration in range(parameters['maximum_limiter_passes']):
        candidate=edge_clip(delta,step,parameters['additional_grade_limit_m_per_km'])
        candidate,valid,blocked=downhill(cut,candidate,seeds,out['parent'],order,step,parameters['minimum_grade_m_per_km'])
        largest=float(np.max(delta-candidate,initial=0));delta=candidate
        if largest<parameters['limiter_tolerance_m']:
            converged=True;break
    out['lowering_m']=delta;out['graded_m']=cut-delta;out['valid_path']=valid;out['amplitude_m']=np.divide(delta,1-a['influence'],out=np.zeros(cut.shape),where=(1-a['influence'])>1e-10)
    actual_grade=maximum_difference_grade(delta,step);active=delta>1e-8
    checks.update(plain_bank_floor_retained=bool(np.all(delta<=np.maximum((1-a['influence'])*(a['source_m']-a['regional_m']),0)+1e-9)),limiter_converged=converged,additional_grade_bounded=actual_grade<=parameters['additional_grade_limit_m_per_km']+.01,every_graded_point_reaches_fixed_bank=bool(valid[active].all()),fixed_water_and_banks_exact=bool(np.array_equal(out['graded_m'][seeds],cut[seeds])))
    stats.update(initial_maximum_additional_lowering_m=stats['maximum_additional_lowering_m'],graded_points=int(active.sum()),maximum_additional_lowering_m=float(delta.max()),mean_additional_lowering_m=float(delta[active].mean()) if active.any() else 0.,limiter_passes=iteration+1,limiter_last_maximum_change_m=largest,maximum_additional_difference_grade_m_per_km=actual_grade,final_blocked_requested_points=blocked)
    return out,checks,stats
