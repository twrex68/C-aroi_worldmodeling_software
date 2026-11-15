"""Exhaust all represented tiny fields using the two original edge laws."""
import argparse,hashlib,itertools,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
try:
    import numpy as np
    from joint import flood,propose
    from fractions import Fraction as Q
    equivalences=0
    for target in (Q(1,4),Q(1,2),Q(1)):
        for di in (target/4,target/2,target):
            for c in (Q(-2),Q(-1,2),Q(0),Q(1,8),Q(1,2),Q(2)):
                for f in (Q(k,8) for k in range(-24,25)):
                    initial=f+c;original=initial>=di and f>0 and f>=min(target,initial/2)
                    derived=f>=max(di-c,min(target,c))
                    assert original==derived;equivalences+=1
    base0=np.float32(100);ulp=float(np.spacing(base0));values=base0+np.arange(5,dtype=np.float32)*np.float32(ulp)
    results=[];arrays={}
    for mode in ('zero','editable_constant','variable'):
        for rotation in range(4):
            for reflect in (False,True):
                transform=lambda x:np.ascontiguousarray(np.fliplr(np.rot90(x,rotation)) if reflect else np.rot90(x,rotation))
                base=transform(base0+np.array([[0,2],[3,4]],np.float32)*ulp);ports=transform(np.array([[True,False],[False,False]]))
                pattern={'zero':[[0,0],[0,0]],'editable_constant':[[0,1],[1,1]],'variable':[[0,1],[0,2]]}[mode]
                cut=transform(np.array(pattern,float)*ulp)
                lower=np.full((2,2),values[0],np.float32);upper=np.full((2,2),values[-1],np.float32);upper[ports]=lower[ports]=base[ports]
                geometry=dict(gyy=np.full((2,2),.05),gxy=np.zeros((2,2)),gyx=np.zeros((2,2)),gxx=np.full((2,2),.05 if mode!='variable' else .04))
                if mode=='variable':geometry['gxx']=transform(np.array([[.04,.05],[.06,.045]]))
                grade=ulp/50;vectors=tuple(geometry[k].ravel() for k in ('gyy','gxy','gyx','gxx'))
                floors,r,order,drop=flood(base.ravel(),cut.ravel(),lower.ravel(),upper.ravel(),ports.ravel(),vectors,2,2,grade)
                candidates=[];admissible=[];edges=[]
                for child in range(4):
                    for parent in range(4):
                        if child==parent:continue
                        y,x=divmod(child,2);py,px=divmod(parent,2);dy,dx=py-y,px-x
                        length=np.hypot(dy*vectors[0][child]+dx*vectors[2][child],dy*vectors[1][child]+dx*vectors[3][child])*1000
                        target=grade*length;fall=float(base.ravel()[child])-float(base.ravel()[parent]);di=min(target,.5*fall) if fall>0 else target
                        edges.append((child,parent,target,di))
                free=np.flatnonzero(~ports.ravel())
                for choices in itertools.product(values,repeat=3):
                    final=lower.ravel().copy();final[free]=choices;exact=final.astype(float)+cut.ravel();initial=exact.astype(np.float32)
                    assert np.array_equal(initial.astype(float),exact)
                    available=[]
                    for child,parent,target,di in edges:
                        fi=float(initial[child])-float(initial[parent]);ff=float(final[child])-float(final[parent]);cf=cut.ravel()[child]-cut.ravel()[parent]
                        original=fi>=di and ff>0 and ff>=(min(target,.5*fi) if fi>0 else target)
                        reduced=ff>=max(di-cf,min(target,cf));assert original==reduced
                        if original:available.append((child,parent))
                    reached=set(np.flatnonzero(ports.ravel()).tolist())
                    for _ in range(4):reached|={child for child,parent in available if parent in reached}
                    if len(reached)==4:candidates.append(final);admissible.append(available)
                assert bool(candidates)==(len(order)==4)
                name=f'{mode}_r{rotation}_f{int(reflect)}'
                row=dict(name=name,enumerated_fields=125,feasible_fields=len(candidates),complete_flood_cells=len(order))
                if candidates:
                    least=np.min(candidates,axis=0);assert np.array_equal(floors,least)
                    finalref=transform(base0+np.array([[0,4],[1,3]],np.float32)*ulp);initialref=(finalref.astype(float)+cut).astype(np.float32)
                    selected,cert,meta=propose(base,cut,lower,upper,ports,geometry,initialref,finalref,grade)
                    assert selected is not None and meta['initial_exactly_representable']
                    targetfield=selected['final'].ravel();matching=[i for i,z in enumerate(candidates) if np.array_equal(z,targetfield)];assert len(matching)==1
                    selected_edges={(i,int(selected['receiver'].ravel()[i])) for i in range(4) if selected['receiver'].ravel()[i]>=0}
                    assert selected_edges<=set(admissible[matching[0]])
                    costs=[float(np.sum((z.astype(float)+cut.ravel()-initialref.ravel())**2)+np.sum((z.astype(float)-finalref.ravel())**2)) for z in candidates]
                    forest_best=min(costs[i] for i,e in enumerate(admissible) if selected_edges<=set(e))
                    row.update(least_field_exact=True,selected_original_laws_pass=True,selected_joint_sse=costs[matching[0]],global_discrete_best_sse=min(costs),selected_forest_best_sse=forest_best)
                    assert costs[matching[0]]>=forest_best
                    null,_,_=propose(base,cut,lower,upper,ports,geometry,(floors.astype(float)+cut.ravel()).astype(np.float32).reshape(2,2),floors.reshape(2,2),grade)
                    assert np.array_equal(null['final'],floors.reshape(2,2));row['feasible_null_exact']=True
                    arrays.update({name+'_'+k:v for k,v in dict(base=base,cut=cut,lower=lower,upper=upper,ports=ports,selected_final=selected['final'],selected_initial=selected['initial'],receiver=selected['receiver'],drop=selected['drop']).items()})
                results.append(row)
    np.savez_compressed(a.out/'TINY.npz',**arrays)
    save(a.out/'TESTS.json',dict(passed=True,exact_rational_equivalences=equivalences,cases=results,enumerated_fields=sum(v['enumerated_fields'] for v in results),
        prototype_sha256=sha(D/'joint.py'),arrays_sha256=sha(a.out/'TINY.npz'),production_adoption=False,scientific_acceptance=False))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
