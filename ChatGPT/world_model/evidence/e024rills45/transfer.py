"""Same-place LP-E024 test. Inherit the river from the verified C-044 archive."""
import numpy as np
from world_model.production_research.short_swales import refine
from world_model.production_research.channel_network import forest
from survey import drainage


SHA='45c580b64b5194e70bec016594ed339a4d477e6bb63cf4c4feb655aab5330903'
BUILD='build_r3'


def source(D,digest):
    path=D.parent/'e024grade44/build_r3/out/SURFACE.npz'
    assert digest(path)==SHA
    return np.load(path)


def construct(z,free,d):
    y,x=d['origin']
    region=np.s_[y:y+641,x:x+641]
    basin=d['watershed']
    wet=np.zeros_like(basin)
    wet[region]=d['wet']
    old=z.copy()
    old[region]=np.where(d['wet'],d['stage'][d['station']],d['ground'])
    receivers=drainage(old).reshape(z.shape)
    mobile=np.zeros_like(wet)
    from scipy.ndimage import minimum_filter,maximum_filter,distance_transform_edt
    from check import ends
    labels=ends(receivers).reshape(z.shape)
    labels[basin]=-1
    zones=labels[region]
    ygrid,xgrid=np.indices(zones.shape)
    interior=np.minimum.reduce((ygrid,xgrid,zones.shape[0]-1-ygrid,zones.shape[1]-1-xgrid))>1
    sinks=receivers==np.arange(z.size).reshape(z.shape)
    mobile[region]=(free[region]&interior&~sinks[region]&(distance_transform_edt(~d['wet'])*50>150.)
                    &(minimum_filter(zones,5)==maximum_filter(zones,5)))
    assert not (d['mobile']&~mobile[region]).any()
    result,n,blocked=refine(old,wet,receivers,region,mobile,50.,15012)
    bed=np.where(d['wet'],d['ground'],result[region])
    links,acc,_=forest(result,basin,wet)
    donors=np.flatnonzero((acc>=400)&basin.ravel()&~wet.ravel())
    return dict(d,ground=bed,prior=d['ground'],prior_wet=d['wet'],initial=d['ground'],
                editable=d['editable']|mobile[region],mobile=mobile[region],
                donors=donors,receivers=links[donors],counts=acc[donors],incised=n,
                backed_up=blocked,repaired_reference=0)


def run(z,free,distance,job,D,out,save,read,digest):
    if job=='verify':
        from check import verify
        verify(z,free,distance,D,out,save,read,digest)
        if read(out/'VERIFY.json')['passed']:
            from bends import assess
            from view_paths import export
            assess(D,digest,save)
            export(D,save,read,digest)
            from corridors import compare
            compare(D,save,digest)
        return
    if job in ('trial','repeat'):
        from world_model.production_research.test_short_swales import test_swales
        test_swales()
        save('TEST.json',dict(passed=True))
        if job=='trial':return
    data={}
    with source(D,digest) as f:
        for name in (('rolling','level') if job=='build' else ('level','rolling')):
            original={k[len(name)+1:]:f[k] for k in f if k.startswith(name+'_')}
            result=construct(z,free,original)
            data.update({name+'_'+key:v for key,v in result.items()})
    if job=='build':
        np.savez_compressed(out/'SURFACE.npz',**data)
        run(z,free,distance,'verify',D,out,save,read,digest)
    elif job=='repeat':
        with np.load(D/BUILD/'out/SURFACE.npz') as f:
            assert set(data)==set(f)
            for k,v in data.items():assert f[k].tobytes()==np.asarray(v).tobytes(),k
        save('REPEAT.json',dict(bit_exact=True,fields=len(data)))
        from diagnostics import readout
        from bends import measure
        with source(D,digest) as f:
            for name in ('rolling','level'):
                def subset(g):
                    return {k[len(name)+1:]:g[k] for k in g if k.startswith(name+'_')}
                p,q=subset(f),subset(data)
                markers=[]
                y,x=p['origin']
                readout(q,p['wet'],np.s_[y:y+641,x:x+641],None,p,markers)
                save(name+'_short.json',dict(prior=markers[0],final=markers[1],
                    added=np.flatnonzero(q['mobile']&~p['mobile']).tolist(),
                    original_angles=[measure(g,p['mobile']) for g in (p,q)]))
    else:raise ValueError(job)
