"""Independent readback of exchange_r1 saved arrays. Pure numpy and Python loops; no numba, no dc import.

REUSE CHECK: follows the er14/verify.py conventions (adjacency closure, vectorised edge law, fsum).
Checks both exchanged trees and both fitted pairs against the unchanged original obligations.
"""
import argparse,hashlib,json,math,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent;E=D.parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    def load(p):
        with np.load(p,allow_pickle=False) as f:return {k:f[k] for k in f.files}
    rep=read(D/'exchange_r1/out/REPORT.json');assert rep['passed'] and sha(D/'exchange_r1/out/EXCHANGE.npz')==rep['arrays_sha256']
    z=load(D/'exchange_r1/out/EXCHANGE.npz');prior=load(E/'jt14/probe_r1/out/PAIRED.npz');old=load(E/'cg14/probe_r3/out/FIELDS.npz');saved=load(E/'hg14/focused_r1/out/REFUSAL_INPUTS.npz')
    cfg=read(E/'bf14/baseline_r1/out/CONFIG.json');grade=cfg['construction']['minimum_grade']
    base,cut,ports,fixed=(prior[k] for k in ('base','cut','ports','fixed'));shape=base.shape;h,w=shape;n=base.size
    ir,fr=prior['initial_reference'].astype(float),prior['final_reference'].astype(float)
    g=[np.asarray(saved['geometry_'+k],float).ravel() for k in ('gyy','gxy','gyx','gxx')]
    sse=lambda v,ref:math.fsum(((np.asarray(v,float)-ref)**2).ravel());budget={'initial':sse(old['initial_m'],ir),'final':sse(old['height_m'],fr)};caps={'initial':66.17204284667969,'final':16.56005859375}
    assert np.array_equal(cut,old['initial_m'].astype(float)-old['height_m'])
    results={}
    for name in ('jt14_joint','er14_prior_pair_guided'):
        r=z[name+'_receiver'].ravel().astype(np.int64);d=z[name+'_drop'].ravel();row=rep['trees'][name]
        children=[[] for _ in range(n)];order=[]
        for i,q in enumerate(r):
            if q<0:order.append(i)
            else:children[q].append(i)
        for q in order:order.extend(children[q])
        assert len(order)==n and len(set(order))==n and np.array_equal(r<0,ports.ravel())      # acyclic; every cell reaches a port
        ids=np.flatnonzero(r>=0);pa=r[ids];dy,dx=pa//w-ids//w,pa%w-ids%w;assert np.all(np.maximum(abs(dy),abs(dx))==1)
        length=np.hypot(dy*g[0][ids]+dx*g[2][ids],dy*g[1][ids]+dx*g[3][ids])*1000;target=grade*length;bf=base.ravel()[ids].astype(float)-base.ravel()[pa]
        di=np.where(bf>0,np.minimum(target,.5*bf),target);delta=cut.ravel()[ids]-cut.ravel()[pa];joint=np.maximum(di-delta,np.minimum(target,delta))
        assert np.array_equal(d[ids],joint) and np.all(joint>0)
        lo=prior['lower'].ravel().copy();hi=prior['upper'].ravel().copy()
        for c in reversed(order):
            q=r[c]
            if q<0:continue
            v=np.float32(float(hi[c])-d[c])
            while float(hi[c])-float(v)<d[c]:v=np.nextafter(v,np.float32(-np.inf))
            hi[q]=min(hi[q],v)
        for q in order:
            for c in children[q]:
                v=np.float32(float(lo[q])+d[c])
                while float(v)-float(lo[q])<d[c]:v=np.nextafter(v,np.float32(np.inf))
                lo[c]=max(lo[c],v)
        assert np.array_equal(lo,z[name+'_closed_lower'].ravel()) and np.array_equal(hi,z[name+'_closed_upper'].ravel()) and np.all(lo<=hi)
        lb={'final':sse(np.clip(fr.ravel(),lo,hi),fr.ravel()),'initial':sse(np.clip(ir.ravel(),lo.astype(float)+cut.ravel(),hi.astype(float)+cut.ravel()),ir.ravel())}
        for k in lb:assert abs(lb[k]-row['end_bounds'][k])<1e-6 and lb[k]<=budget[k]
        I,F=z[name+'_initial'],z[name+'_final'];e={'initial':dict(sse=sse(I,ir),maximum_m=float(abs(I.astype(float)-ir).max())),'final':dict(sse=sse(F,fr),maximum_m=float(abs(F.astype(float)-fr).max()))}
        for k in e:assert abs(e[k]['sse']-row['fit']['errors'][k]['sse'])<1e-6
        If,Ff=I.ravel(),F.ravel();ifall=If[ids].astype(float)-If[pa];ffall=Ff[ids].astype(float)-Ff[pa];df=np.where(ifall>0,np.minimum(target,.5*ifall),target)
        checks=dict(fixed_exact=bool(np.array_equal(I[fixed],base[fixed]) and np.array_equal(F[fixed],base[fixed])),cut_exact=bool(np.array_equal(I.astype(float)-F,cut)),
            within_closed_intervals=bool(np.all(Ff>=lo)&np.all(Ff<=hi)),initial_box=bool(np.all(I>=prior['initial_lower'])&np.all(I<=prior['initial_upper'])),
            initial_edges=bool(np.all(ifall>=di)),final_edges=bool(np.all(ffall>=df)),
            initial_sse_gate=e['initial']['sse']<=budget['initial'],initial_max_gate=e['initial']['maximum_m']<=caps['initial'],
            final_sse_gate=e['final']['sse']<=budget['final'],final_max_gate=e['final']['maximum_m']<=caps['final'])
        assert not checks['final_sse_gate'] and all(v for k,v in checks.items() if k!='final_sse_gate')
        results[name]=dict(pointwise_bounds=lb,fitted_errors=e,checks=checks,final_sse_over_budget=e['final']['sse']-budget['final'],changed_receivers=int(np.count_nonzero(r!=(prior['selected_receiver'] if name=='jt14_joint' else load(E/'er14/probe_r1/out/PROPOSALS.npz')['prior_pair_guided_receiver']).ravel())))
    save(a.out/'VERIFY.json',dict(passed=True,cells=n,budgets=budget,trees=results,report_sha256=sha(D/'exchange_r1/out/REPORT.json'),arrays_sha256=rep['arrays_sha256'],
        conclusion='Both exchanged trees pass both pointwise lower bounds; both single original-objective fits satisfy every physical, control and maximum-error obligation and the initial SSE gate, and fail the final SSE gate.',
        production_adoption=False,scientific_acceptance=False))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
