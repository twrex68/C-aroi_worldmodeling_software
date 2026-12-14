"""Same-place LP-E024 test. Inherit the river from the verified C-041 archive."""
import numpy as np
from world_model.production_research.rolling_divides import sculpt
from world_model.production_research.channel_network import forest
from survey import drainage
from check import ends

SHA='902794b9e7ee658f53a61459c45c3b1e284695bd38939c8b75c8656d6ac09c2b'
BUILD='build_r2'


def source(D,digest):
    path=D.parent/'e024flow41/build_r2/out/SURFACE.npz'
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
    # Outside the stream catchment hold membership of each pre-existing
    # sink or boundary exit. Within it allow lateral redistribution.
    labels=ends(receivers).reshape(z.shape)
    labels[basin]=-1
    result,mobile,stats=sculpt(old,wet,receivers,labels,region,free,50.,15012)
    bed=np.where(d['wet'],d['ground'],result[region])
    links,acc,_=forest(result,basin,wet)
    donors=np.flatnonzero((acc>=400)&basin.ravel()&~wet.ravel())
    return dict(d,ground=bed,prior=d['ground'],prior_wet=d['wet'],initial=d['ground'],
                editable=d['editable']|mobile[region],mobile=mobile[region],
                donors=donors,receivers=links[donors],counts=acc[donors],incised=stats['dissection'],
                backed_up=stats['protected_inflow'],repaired_reference=0)


def run(z,free,distance,job,D,out,save,read,digest):
    if job=='verify':
        from check import verify
        verify(z,free,distance,D,out,save,read,digest)
        return
    if job=='trial':
        from world_model.production_research.test_rolling_divides import test_divides
        test_divides()
        save('TEST.json',dict(passed=True))
        return
    data={}
    with source(D,digest) as f:
        for name in (('rolling','level') if job=='build' else ('level','rolling')):
            original={k[len(name)+1:]:f[k] for k in f if k.startswith(name+'_')}
            result=construct(z,free,original)
            data.update({name+'_'+key:v for key,v in result.items()})
    if job=='build':
        np.savez_compressed(out/'SURFACE.npz',**data)
    elif job=='repeat':
        with np.load(D/BUILD/'out/SURFACE.npz') as f:
            assert set(data)==set(f)
            for k,v in data.items():assert f[k].tobytes()==np.asarray(v).tobytes(),k
        save('REPEAT.json',dict(bit_exact=True,fields=len(data)))
    else:raise ValueError(job)
