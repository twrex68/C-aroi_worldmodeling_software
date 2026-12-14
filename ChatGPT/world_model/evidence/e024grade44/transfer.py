"""Same-place LP-E024 test. Inherit the river from the verified C-043 archive."""
import numpy as np
from world_model.production_research.shallow_reaches import refine
from world_model.production_research.channel_network import forest
from survey import drainage


SHA='ff72ec53ffd7f7578df98f923a563916f3396ae390531123ae436aa4b6339f3c'
BUILD='build_r3'


def source(D,digest):
    path=D.parent/'e024bends43/build_r3/out/SURFACE.npz'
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
    mobile[region]=d['mobile']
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
        from world_model.production_research.test_shallow_reaches import test_reaches
        test_reaches()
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
    else:raise ValueError(job)
