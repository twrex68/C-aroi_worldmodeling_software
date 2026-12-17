"""Repeat construction and exercise the original C-040 course with the new solver."""
import importlib.util
import numpy as np
from check import route, ends
from transfer import construct


def trial(D,z,free,distance,save,digest):
    report={}
    with np.load(D/'build_r1/out/SURFACE.npz') as f:
        for key,k in (('level',35),('rolling',65)):
            d=construct(z,free,distance,k)
            for name,v in d.items():
                assert np.asarray(v).tobytes()==f[key+'_'+name].tobytes(),name
            report[key]=precision(z,d)
    file=D.parent/'e024test40/course.py'
    spec=importlib.util.spec_from_file_location('previous_centreline',file)
    old=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(old)
    result=construct(z,free,distance,65,old.centreline)
    y,x=result['origin']
    part=np.s_[y:y+641,x:x+641]
    wet=result['wet']
    model=z.copy()
    model[part]=np.where(wet,result['stage'][result['station']],result['ground'])
    base=route(z)
    r=route(model)
    outlet=(y+result['axis'][-1,0])*z.shape[1]+x+result['axis'][-1,1]
    assert r.flat[outlet]==base.flat[outlet]
    r[part][wet]=outlet
    r.flat[outlet]=base.flat[outlet]
    assert np.array_equal(ends(r),ends(base))
    assert np.array_equal(z[~free],model[~free])
    report['old_course']=dict(sha256=digest(file),restored=int(result['repaired_reference']),
        backed_up=int(result['backed_up']),incised=int(result['incised']),terminals_exact=True)
    save('REPEAT.json',report)


def precision(z,d):
    y,x=d['origin']
    part=np.s_[y:y+641,x:x+641]
    wet=d['wet']
    model=z.copy()
    model[part]=np.where(wet,d['stage'][d['station']],d['ground'])
    src=d['donors']
    dst=d['receivers']
    edit=np.zeros_like(z,bool)
    edit[part]=d['editable']
    drop=model.flat[src]-model.flat[dst]
    return dict(bit_exact=True,small_drop=int((drop<1.e-5).sum()),
        edited_small=int(((drop<1.e-5)&edit.flat[src]).sum()),
        minimum=float(drop[edit.flat[src]].min()),
        collapsed_float32=int((model.flat[src].astype('f4')<=model.flat[dst].astype('f4')).sum()))
