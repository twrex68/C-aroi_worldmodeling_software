from pathlib import Path
import hashlib
import numpy as np
from scipy import ndimage as nd
from world_model.production_research.channel_network import forest,connected_surface,tributaries
from world_model.production_research.rolling_divides import sculpt
from world_model.production_research.valley_landscape import landscape, fabric
from world_model.production_research.tributary_quality import StraightTributary,check_forest

D=Path(__file__).parent
margin=240
crop=np.s_[margin:-margin,margin:-margin]


def matched_field(seed):
    """Continue the original random layers across the frame, blending outside only."""
    outer=np.random.default_rng(seed)
    def field(shape,pitch,rng,scales):
        original=fabric((801,801),pitch,rng,scales)
        extension=fabric(shape,pitch,outer,scales)
        edge=np.ones(shape,bool)
        edge[crop]=False
        t=np.clip(nd.distance_transform_edt(edge)*pitch/2800.,0.,1.)
        w=t*t*(3.-2.*t)
        return np.pad(original,margin,mode='reflect')*(1.-w)+extension*w
    return field


def build(z,valid,site,box,root,save,out):
    _,cy,cx,_,_=site
    y,x=cy-box[0],cx-box[1]
    assert valid[y-18:y+19,x-18:x+19].all()
    import json
    prior=D.parent/'plain48/build_r3/out'
    control=json.loads((prior/'NATIVE.json').read_text())
    assert control['center']==[cy,cx]
    step=np.array(control['step'])
    source=prior/'REJECTED.npz'
    assert hashlib.sha256(source.read_bytes()).hexdigest()=='ccc13a1c20d102f07c2842e2e258d9bc5c16c1618517d097a719a96c2e78076d'
    with np.load(source) as f:
        axis=f['axis']+margin
        stage=f['stage']
        water=f['wet']
        station=f['station']
    grid=np.indices((1281,1281))
    query=18+(grid-640)*50/step[:,None,None]
    assert query.min()>0 and query.max()<36
    native=nd.map_coordinates(z[y-18:y+19,x-18:x+19],query,order=3)
    inside=np.ones_like(native,bool)
    idx=np.zeros_like(native,int)
    idx[tuple(axis.T)]=np.arange(1,len(axis)+1)
    distance,nearest=nd.distance_transform_edt(idx==0,return_indices=True)
    st=idx[tuple(nearest)]-1
    st[crop]=station
    rng=np.random.default_rng(15012)
    radius=50.+15*np.tanh(nd.gaussian_filter1d(rng.normal(size=len(axis)),13)*6)
    river=distance*50<=radius[st]
    assert np.array_equal(river[crop],water) and river.sum()==water.sum()
    level=stage[st]
    rock=native-nd.gaussian_filter(native,32)
    valley,_=landscape(axis,radius,stage,1.6+radius*.008,st,rock,50.,15012,
                       noise_field=matched_field(71001))
    weight=np.exp(-(distance/46.)**2)
    ground=weight*valley+(1.-weight)*native
    ground[river]=level[river]
    edge=np.zeros_like(river)
    edge[[0,-1]]=True
    edge[:,[0,-1]]=True
    seeds=edge|river
    z0=connected_surface(ground,inside,seeds,np.full_like(ground,.001))
    links,_,_=forest(z0,inside,seeds)
    h,mobile,_=sculpt(z0,river,links.reshape(z0.shape),np.zeros_like(idx),np.s_[:,:],
                      ~seeds,50.,15012,noise_field=matched_field(71002))
    edit=~seeds
    start=np.zeros_like(seeds)
    try:check_forest(forest(h,inside,seeds),seeds,50.,edit)
    except StraightTributary as exc:save('INPUT.json',exc.runs)
    aux=dict(proposal=h,edge=edge,wet=river,stage=stage,station=st,axis=axis,
             center=[cy,cx],spacing_m=50.,margin=margin)
    try:
        new,info=tributaries(h,h,inside,seeds,edit,start,50.)
    except StraightTributary as err:
        save('HELD.json',err.runs)
        np.savez_compressed(out/'REJECTED.npz',ground=err.diagnostic_surface,**aux)
        raise
    links,counts,_=forest(new,inside,seeds)
    donors=np.flatnonzero((counts>=400)&~seeds.ravel())
    save('CHANNEL.json',info)
    return dict(ground=new,watershed=inside,donors=donors,
                receivers=links[donors],counts=counts[donors],**aux)
