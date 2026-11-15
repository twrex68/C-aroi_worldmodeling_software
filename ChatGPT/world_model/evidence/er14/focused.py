"""Exhaust tiny represented fields against original stage laws and error gates.

REUSE CHECK: jt14/focused.py supplies the saved tiny cases; error_paths extends
its joint flood with two error-aware proposals. Exhaustion is an independent
oracle, not a reimplementation of the selector. No production code changes.
"""
import argparse,hashlib,itertools,json,sys,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'jt14'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    from error_paths import propose
    from world_model import drainage_contracts as dc
    tiny=D.parent/'jt14/focused_r1/out/TINY.npz';rows=[];out={};enumerated=0
    with np.load(tiny,allow_pickle=False) as data:
        names=sorted(k[:-5] for k in data.files if k.endswith('_base'))
        for name in names:
            get=lambda k:data[name+'_'+k]
            base,cut,lo,hi,ports=(get(k) for k in ('base','cut','lower','upper','ports'))
            oi,of,oldr,oldd=(get(k) for k in ('selected_initial','selected_final','receiver','drop'))
            rotation=int(name.split('_r')[1][0]);reflect=name.endswith('f1');mode=name.split('_r')[0]
            transform=lambda x:np.ascontiguousarray(np.fliplr(np.rot90(x,rotation)) if reflect else np.rot90(x,rotation))
            g=dict(gyy=np.full((2,2),.05),gxy=np.zeros((2,2)),gyx=np.zeros((2,2)),gxx=np.full((2,2),.05))
            if mode=='variable':g['gxx']=transform(np.array([[.04,.05],[.06,.045]]))
            grade=float(np.spacing(np.float32(100)))/50;ir=base.copy();fr=np.flip(of).copy();ir[ports]=fr[ports]=base[ports]
            order=np.argsort(-of.ravel().astype(float),kind='stable');_,upper=dc._close_witness_intervals(lo.ravel(),hi.ravel(),oldr.ravel(),order,oldd.ravel())
            olderr=[float(np.sum((z.astype(float)-ref)**2)) for z,ref in [(oi,ir),(of,fr)]]
            candidates=[];edges=[];costs=[];values=np.float32(100)+np.arange(5,dtype=np.float32)*np.spacing(np.float32(100));free=np.flatnonzero(~ports.ravel())
            for choices in itertools.product(values,repeat=3):
                enumerated+=1;f=lo.ravel().copy();f[free]=choices;i=f.astype(float)+cut.ravel();allowed=[]
                for ch in range(4):
                    for pa in range(4):
                        if ch==pa:continue
                        dy,dx=pa//2-ch//2,pa%2-ch%2;length=np.hypot(dy*g['gyy'].ravel()[ch],dx*g['gxx'].ravel()[ch])*1000
                        target=grade*length;bf=float(base.ravel()[ch])-float(base.ravel()[pa]);di=min(target,.5*bf) if bf>0 else target
                        iff=i[ch]-i[pa];ff=float(f[ch])-float(f[pa]);df=min(target,.5*iff) if iff>0 else target
                        if iff>=di and ff>0 and ff>=df:allowed.append((ch,pa))
                reached=set(np.flatnonzero(ports).tolist())
                for _ in range(4):reached|={ch for ch,pa in allowed if pa in reached}
                if len(reached)==4:
                    candidates.append(f.copy());edges.append(set(allowed));costs.append([float(np.sum((i-ir.ravel())**2)),float(np.sum((f.astype(float)-fr.ravel())**2))])
            for proposal in ('pointwise','prior_pair_guided'):
                z,r=propose(base,cut,lo,hi,ports,g,ir,fr,oi,of,grade,proposal,upper.reshape(2,2))
                feasible=[k for k,f in enumerate(candidates) if np.all(f>=z['guide'].ravel()) and np.all(f<=z['upper'].ravel())]
                assert (len(feasible)>0)==(r['complete_cells']==4)
                if feasible:assert np.array_equal(z['floor'].ravel(),np.min([candidates[k] for k in feasible],axis=0))
                if 'closed_lower' in z:
                    re=z['receiver'].ravel();witness={(ch,int(re[ch])) for ch in range(4) if re[ch]>=0}
                    accepted=[k for k,e in enumerate(edges) if witness<=e and np.all(candidates[k]>=z['lower'].ravel()) and np.all(candidates[k]<=z['upper'].ravel())]
                    assert accepted
                    for axis,stage in enumerate(('initial','final')):assert r['sse_lower_bounds'][stage]<=min(costs[k][axis] for k in accepted)
                    if r['excluded_stages']:assert not any(all(costs[k][j]<=olderr[j] for j in range(2)) for k in accepted)
                if r['selected']:
                    matching=[k for k,f in enumerate(candidates) if np.array_equal(f,z['final'].ravel())];assert len(matching)==1
                    k=matching[0];assert witness<=edges[k]
                    assert np.array_equal(z['initial'].astype(float)-z['final'],cut)
                    expected=all(costs[k][j]<=olderr[j] and np.max(abs(z[stage].astype(float)-ref))<=np.max(abs(old.astype(float)-ref)) for j,(stage,ref,old) in enumerate([('initial',ir,oi),('final',fr,of)]))
                    assert r['accepted_errors']==expected
                    if proposal=='pointwise':assert expected
                rows.append(dict(name=name,proposal=proposal,status=r['status'],feasible_fields=len(feasible),selected=r['selected'],accepted_errors=r['accepted_errors']))
                out.update({name+'_'+proposal+'_'+k:v for k,v in z.items()})
            # Feasible prior pair as its own two references is a zero-error null.
            null,nr=propose(base,cut,lo,hi,ports,g,oi,of,oi,of,grade,'pointwise',upper.reshape(2,2))
            assert nr['accepted_errors'] and np.array_equal(null['initial'],oi) and np.array_equal(null['final'],of)
    assert len(names)==24 and enumerated==3000
    np.savez_compressed(a.out/'TINY.npz',**out)
    save(a.out/'TESTS.json',dict(passed=True,cases=rows,enumerated_fields=enumerated,feasible_nulls=len(names),source_sha256=sha(tiny),
        prototype_sha256=sha(D/'error_paths.py'),joint_sha256=sha(D.parent/'jt14/joint.py'),arrays_sha256=sha(a.out/'TINY.npz')))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
