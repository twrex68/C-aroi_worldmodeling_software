"""Bounded second-district adapter. No changes to the P14 terrain laws."""
import numpy as np
from scipy.ndimage import distance_transform_edt, binary_erosion
from numba import njit
from survey import drainage, paths
from world_model.production_research import alluvial_corridor, bank_continuity, floodplain_relief, river_sections
from world_model.production_research.valley_landscape import drain
from world_model.production_research.floodplain import ease
from world_model.evidence.p612.valley import geometry


@njit
def contributing(rec,order,end):
    inside=np.zeros(len(rec),np.bool_)
    inside[end]=True
    for i in order:
        if inside[rec[i]]:inside[i]=True
    return inside


def shoreline(wet,axis,st):
    from collections import deque
    ok=np.zeros_like(wet)
    ok[tuple(axis.T)]=True
    q=deque(map(tuple,axis))
    while q:
        y,x=q.popleft()
        for v in (-1,0,1):
            for u in (-1,0,1):
                a,b=y+v,x+u
                if wet[a,b] and not ok[a,b] and st[a,b]<=st[y,x]:
                    ok[a,b]=True
                    q.append((a,b))
    return ok


@njit
def release(z,raw,rec,order,inside,locked,wet,projected):
    # Reinstate the inherited downhill path only where a fixed donor backs up.
    trace=locked & inside & (projected>z)
    for i in order[::-1]:
        if trace[i] and not wet[i]:
            raw[i]=min(raw[i],z[i])
            trace[rec[i]]=True


def construct(z,free,margin,buffer,legacy=None):
    rec=drainage(z)
    area,length=paths(z,rec,margin>buffer)
    i=int(np.argmax(length*(area>=60/.0025)))
    route=[i]
    while length[route[-1]]>1:route.append(int(rec[route[-1]]))
    order=np.argsort(z.ravel())
    basin=contributing(rec,order,route[-1]).reshape(z.shape)
    editable=binary_erosion(basin,np.ones((3,3)),iterations=2)&free
    axis=np.column_stack(np.unravel_index(route,z.shape))
    # End the section at a sampled natural downstream connection.
    y0,x0=np.clip((axis.min(0)+axis.max(0))//2-320,0,np.array(z.shape)-641)
    clip=np.s_[y0:y0+641,x0:x0+641]
    axis-=np.array([y0,x0])
    assert (axis>=0).all() and (axis<641).all()
    from world_model.production_research.channel_network import centreline, tributaries, forest
    guide=axis.copy()
    chain=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(axis,axis=0),axis=1))*50]
    axis,along=(centreline(guide,chain,editable[clip],z[clip],50.,15012) if legacy is None
                else legacy(guide,chain,editable[clip]))
    a=tuple(axis.T)
    ground=z[clip]
    levels=np.interp(along,chain,ground[tuple(guide.T)])
    assert (np.diff(levels)<0).all()
    hit=np.full(ground.shape,-1)
    hit[a]=np.arange(len(axis))
    d,idx=distance_transform_edt(hit<0,return_indices=True)
    st=hit[tuple(idx)]
    d*=50.
    water=levels[st]
    cells=np.interp(along,chain,area[route])
    donor=np.diff(np.r_[0.,cells])
    # Accumulate the original runoff and sediment proxy over the saved panel.
    slope=np.maximum(0.,z.ravel()-z.ravel()[rec])/np.where(abs(rec-np.arange(rec.size))==1,50.,
            np.where(abs(rec-np.arange(rec.size))==z.shape[1],50.,50*np.sqrt(2)))
    sediment=accumulate(rec,order,np.minimum(5.,slope/.005))
    radius,depth=geometry(donor,np.diff(np.r_[0.,np.interp(along,chain,sediment[route])]))
    r=radius[st]
    yy,xx=np.indices(st.shape)
    edge=np.minimum.reduce([yy,xx,640-yy,640-xx])
    active=(1-ease((d-r-2350)/1050))*(1-ease((ground-water-45)/30))
    active*=ease(edge*50/1200.)*editable[clip]
    arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(axis,axis=0),axis=1))*50]
    taper=ease(np.minimum(arc,arc[-1]-arc)[st]/900.)
    active*=taper
    mask=(active>0)
    mask[a]=True
    wet=shoreline(((d<r)&mask&(taper>0))|(hit>=0),axis,st)
    before=np.where(wet,water-depth[st]*(1-.78*np.minimum(1.,d/r)**2),ground)
    lock=np.ones_like(basin)
    lock[clip]=~mask

    notes={}
    def enforce(proposal,w,fall=None,previous=None):
        stage=z.copy()
        stage[clip]=np.where(w,water,np.where(mask,proposal,ground))
        seeds=np.zeros_like(basin)
        seeds[clip]=w
        grade=np.full_like(z,1.e-9)
        if fall is not None:grade[clip]=np.where(mask,fall,1.e-9)
        def route_grade():
            return drain(np.pad(stage,1),np.pad(basin,1),np.pad(seeds,1),np.pad(grade,1))[1:-1,1:-1]
        result=route_grade()
        if previous is not None:
            blocked=(~wet)&(~w)&(result[clip]>previous)&(d>480)&mask
            prior_grid=z.copy()
            prior_grid[clip]=np.where(w,water,previous)
            exposed=wet&~w
            prior_grid[clip][exposed]=water[exposed]+.08*distance_transform_edt(~w)[exposed]
            starts=np.zeros_like(basin)
            starts[clip]=blocked
            result,details=tributaries(stage,prior_grid,basin,seeds,~lock,starts,50.)
            notes.update(details)
        if np.any(lock & (result>z)):
            release(z.ravel(),stage.ravel(),rec,order,basin.ravel(),lock.ravel(),seeds.ravel(),result.ravel())
            grade[stage<=z]=1.e-9
            result=route_grade()
        assert np.all(result[lock]==z[lock])
        return np.where(w,proposal,result[clip])

    # Omit seam grading on this single-owner panel. All other coefficients
    # including seed, bend frame, heights and filtering lengths stay fixed.
    first=alluvial_corridor.rebuild(before,wet,axis,st,levels,radius,depth,None,50.,15012)
    first=enforce(np.where(wet,before,ground+active*(first-ground)),wet)
    second=bank_continuity.rebuild(first,wet,axis,st,levels,radius,depth,None,50.,15012)
    second=enforce(np.where(wet,before,first+active*(second-first)),wet)
    third,fall=floodplain_relief.refine(second,wet,water,50.,active)
    prior=enforce(third,wet,fall)
    share=ease(edge*50/1150.)*(1-ease((prior-water-38)/20.))*taper*mask
    bed,new,width=river_sections.sections(axis,st.ravel(),np.column_stack((yy.ravel(),xx.ravel())),
           prior.ravel(),wet.ravel(),levels,radius,depth,50.,share.ravel())
    new=shoreline(new.reshape(st.shape),axis,st)
    bed=bed.reshape(st.shape)
    bed=np.where(~new&(bed<water)&mask,np.maximum(prior,water+.05),bed)
    final=enforce(bed,new,previous=prior)
    # Save the actual receiver network after grading, not the proposal.
    model=z.copy()
    model[clip]=np.where(new,water,final)
    seeds=np.zeros_like(basin)
    seeds[clip]=new
    links,acc,_=forest(model,basin,seeds)
    donors=np.flatnonzero((acc>=400)&basin.ravel()&~seeds.ravel())
    return dict(donors=donors,receivers=links[donors],counts=acc[donors],
                watershed=basin,**notes,origin=np.array([y0,x0]),guide=guide,control_m=along,axis=axis,stage=levels,along=arc,station=st,area=cells*.0025,
            radius=radius,depth=depth,initial=before,prior=prior,ground=final,prior_wet=wet,wet=new,
            editable=mask,section_radius=width.reshape(st.shape))


@njit
def accumulate(rec,order,value):
    for i in order[::-1]:
        if rec[i]!=i:value[rec[i]]+=value[i]
    return value


def run(z,free,distance,job,D,out,save,read,digest):
    if job=='trial':
        from world_model.production_research.test_channel_network import regression
        save('TEST.json',regression())
    elif job=='repeat':
        from repeat import trial
        trial(D,z,free,distance,save,digest)
    elif job=='build':
        data={}
        for name,k in [('rolling',65),('level',35)]:
            result=construct(z,free,distance,k)
            data.update({name+'_'+key:v for key,v in result.items()})
            np.savez_compressed(out/(name+'.npz'),**result)
        np.savez_compressed(out/'SURFACE.npz',**data)
    else:
        from check import verify
        verify(z,free,distance,D,out,save,read,digest)
