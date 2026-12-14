import numpy as np
from scipy import ndimage as nd
from world_model.evidence.e024rake47.survey import drainage,paths
from world_model.production_research.channel_network import centreline,forest,connected_surface,tributaries,_tributaries
from world_model.production_research.rolling_divides import sculpt
from world_model.production_research.valley_landscape import landscape, fabric
from world_model.production_research.tributary_quality import StraightTributary
from cearoi_native_geom_v1 import NativeTransform
import hashlib


def build(z,valid,site,box,root,save,out):
    _,cy,cx,_,_=site
    y,x=cy-box[0],cx-box[1]
    assert valid[y-18:y+19,x-18:x+19].all()
    path=root/'v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d'
    tr=NativeTransform.from_json(path)
    a,b=tr.latlon(cy,cx)
    c,d=tr.latlon(cy+1,cx+1)
    step=np.array([a-c,(d-b)*np.cos(np.deg2rad(a))])*183470.2327001203
    rec=drainage(z)
    area,_=paths(z,rec,valid)
    center=y*z.shape[1]+x
    line=[center]
    def point(i):
        return np.array(divmod(int(i),z.shape[1]))
    def within(i):
        return (abs((point(i)-[y,x])*step)<19000.).all()
    while True:
        i=line[-1]
        j=rec[i]
        if i==j or not within(j):break
        line.append(j)
    while True:
        i=line[0]
        nb=i+np.array([-1,0,1])[:,None]*z.shape[1]+[-1,0,1]
        up=nb[(rec[nb]==i)&(nb!=i)]
        if not len(up):break
        j=up[np.argmax(area[up])]
        if not within(j):break
        line.insert(0,j)
    coords=np.array([point(i) for i in line])
    heights=z.ravel()[line]
    save('NATIVE.json',dict(center=[cy,cx],step=step.tolist(),route=(coords+box[:2]).tolist(),elevation=heights.tolist()))
    assert len(line)>=4 and (np.diff(heights)<0).all()
    guide=np.rint((coords-[y,x])*step/50).astype(int)+400
    chain=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(guide,axis=0),axis=1))*50]
    grid=np.indices((801,801))
    native=nd.map_coordinates(z[y-18:y+19,x-18:x+19],18+(grid-400)*50/step[:,None,None],order=3)
    inside=np.ones_like(native,bool)
    axis,along=centreline(guide,chain,inside,native,50.,15012)
    stage=np.interp(along,chain,heights)
    idx=np.zeros_like(native,int)
    idx[tuple(axis.T)]=np.arange(1,len(axis)+1)
    distance,nearest=nd.distance_transform_edt(idx==0,return_indices=True)
    st=idx[tuple(nearest)]-1
    rng=np.random.default_rng(15012)
    radius=50.+15*np.tanh(nd.gaussian_filter1d(rng.normal(size=len(axis)),13)*6)
    river=distance*50<=radius[st]
    level=stage[st]
    rock=native-nd.gaussian_filter(native,32)
    valley,_=landscape(axis,radius,stage,1.6+radius*.008,st,rock,50.,15012)
    weight=np.exp(-(distance/46.)**2)
    ground=weight*valley+(1.-weight)*native
    ground[river]=level[river]
    edge=np.zeros_like(river)
    edge[[0,-1]]=True
    edge[:,[0,-1]]=True
    seeds=edge|river
    z0=connected_surface(ground,inside,seeds,np.full_like(ground,.001))
    links,_,_=forest(z0,inside,seeds)
    h,mobile,_=sculpt(z0,river,links.reshape(z0.shape),np.zeros_like(idx),np.s_[:,:],~seeds,50.,15012)
    # Both paths start with identical rolling relief. Freeze the axis, stages and open boundary.
    edit=~seeds
    start=np.zeros_like(seeds)
    old,_=_tributaries(h,h,inside,seeds,edit,start,50.)
    try:
        new,info=tributaries(h,h,inside,seeds,edit,start,50.)
    except StraightTributary as err:
        save('HELD.json',err.runs)
        if hasattr(err,'diagnostic_surface'):
            np.savez_compressed(out/'REJECTED.npz',ground=err.diagnostic_surface,before=old,proposal=h,edge=edge,wet=river,stage=stage,station=st,axis=axis)
        from world_model.production_research.tributary_quality import check_forest
        for name,dem in [('input',h),('legacy',old)]:
            try:check_forest(forest(dem,inside,seeds),seeds,50.,edit)
            except StraightTributary as exc:save(name+'.json',exc.runs)
        np.savez_compressed(out/'BLOCKED_INPUT.npz',before=old,proposal=h,wet=river,edge=edge)
        raise
    links,counts,_=forest(new,inside,seeds)
    donors=np.flatnonzero((counts>=400)&~seeds.ravel())
    save('CHANNEL.json',info)
    return dict(native=native,proposal=h,before=old,ground=new,axis=axis,stage=stage,
                wet=river,edge=edge,watershed=inside,spacing_m=50.,station=st,
                donors=donors,receivers=links[donors],counts=counts[donors],center=[cy,cx])
