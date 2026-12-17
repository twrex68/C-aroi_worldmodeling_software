"""Count abrupt course changes using four steps on each side of a sample."""
import numpy as np
from transfer import source


def measure(d,selection,markers=None):
    width=d['watershed'].shape[1]
    y,x=d['origin']
    links=dict(zip(d['donors'].tolist(),d['receivers'].tolist()))
    upstream={}
    for i,j in links.items():
        upstream[j]=i if j not in upstream else None
    angles=[]
    for i in links:
        r,c=divmod(i,width)
        if not (0<=r-y<641 and 0<=c-x<641 and selection[r-y,c-x]):continue
        a=b=i
        for _ in range(4):
            a=upstream.get(a)
            b=links.get(b)
        if a is None or b is None:continue
        u,v=np.diff(np.array([divmod(k,width) for k in [a,i,b]]),axis=0)
        angles.append(np.degrees(np.arctan2(abs(u[0]*v[1]-u[1]*v[0]),u@v)))
        if markers is not None and angles[-1]>60:
            markers.append([int(r-y),int(c-x)])
    angles=np.asarray(angles)
    return dict(samples=len(angles),over60=int((angles>60).sum()),share_over60=float((angles>60).mean()),
                straight_share=float((angles<5).mean()),middle_share=float(((angles>=5)&(angles<=60)).mean()))


def assess(D,digest,save):
    result={}
    with source(D,digest) as old,np.load(D/'build_r3/out/SURFACE.npz') as new:
        for key in ('rolling','level'):
            p,q=[{k[len(key)+1:]:f[k] for k in f if k.startswith(key+'_')} for f in (old,new)]
            mask=q['mobile']
            edge=np.diff(np.pad((~mask).astype('i1'),((0,0),(1,1))),axis=1)
            bands=[[int(y),int(x),int(b)] for (y,x),(_,b) in zip(np.argwhere(edge==1),np.argwhere(edge==-1))]
            turns=dict(prior=[],final=[],bands=bands)
            measure(p,mask,turns['prior'])
            measure(q,mask,turns['final'])
            save(key+'_marks.json',turns)
            delta=abs(p['ground']-q['ground'])
            assert np.array_equal(p['wet'],q['wet']) and not delta[~mask].any()
            result[key]=dict(prior=measure(p,mask),final=measure(q,mask),editable=int(mask.sum()),
                  changed=int((delta>0).sum()),change_m=np.percentile(delta[mask],[50,95,100]).tolist())
    save('BENDS.json',result)
