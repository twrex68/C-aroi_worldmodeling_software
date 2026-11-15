"""Two predeclared original-error-aware proposals on the unchanged fixture."""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'jt14'))
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    from error_paths import propose
    from diagnostics import summarize
    def load(p):
        with np.load(p,allow_pickle=False) as f:return {k:f[k] for k in f.files}
    T=D.parent/'jt14';prior=load(T/'probe_r1/out/PAIRED.npz');old=load(D.parent/'cg14/probe_r3/out/FIELDS.npz');saved=load(D.parent/'hg14/focused_r1/out/REFUSAL_INPUTS.npz')
    cfg=read(D.parent/'bf14/baseline_r1/out/CONFIG.json');tested=read(D/'focused_r1/out/TESTS.json');assert tested['passed'] and tested['prototype_sha256']==sha(D/'error_paths.py')
    oldreport=read(T/'probe_r1/out/REPORT.json');assert sha(T/'probe_r1/out/PAIRED.npz')==oldreport['arrays_sha256']
    for rel,digest in oldreport['code'].items():assert sha(a.root/rel)==digest,rel
    g={k[9:]:v for k,v in saved.items() if k.startswith('geometry_')};base=prior['base'];fixed=prior['fixed'];ports=prior['ports'];h,w=base.shape
    rows={};arrays={}
    for mode in ('pointwise','prior_pair_guided'):
        z,r=propose(base,prior['cut'],prior['lower'],prior['upper'],ports,g,prior['initial_reference'],prior['final_reference'],
            old['initial_m'],old['height_m'],cfg['construction']['minimum_grade'],mode,prior['selected_upper'])
        r['blocked_cells']=base.size-r['complete_cells'];r['changed_paths']=int(np.count_nonzero(z['receiver']!=prior['selected_receiver']))
        if r['selected']:
            receiver=z['receiver'].ravel();ids=np.flatnonzero(receiver>=0);pa=receiver[ids];dy,dx=pa//w-ids//w,pa%w-ids%w
            v=[np.asarray(g[k],float).ravel()[ids] for k in ('gyy','gxy','gyx','gxx')];length=np.hypot(dy*v[0]+dx*v[2],dy*v[1]+dx*v[3])*1000;target=cfg['construction']['minimum_grade']*length
            bf=base.ravel()[ids].astype(float)-base.ravel()[pa];iff=z['initial'].ravel()[ids].astype(float)-z['initial'].ravel()[pa]
            di=np.zeros(base.size);df=di.copy();di[ids]=np.where(bf>0,np.minimum(target,.5*bf),target);df[ids]=np.where(iff>0,np.minimum(target,.5*iff),target)
            stages=dict(initial_witness_receiver=z['receiver'],witness_receiver=z['receiver'],initial_witness_drop_m=di.reshape(base.shape),witness_drop_m=df.reshape(base.shape),requested_carved_m=prior['final_reference'])
            r['diagnostics']=summarize(base,prior['initial_reference'],z['initial'],z['final'],stages,ports,prior['mask'],g,cfg['frame'],cfg['ranges'])
            r['morphology_repair']=bool(r['accepted_errors'] and r['diagnostics']['phases']['final']['morphology']['passed'])
        else:r['morphology_repair']=False
        rows[mode]=r;arrays.update({mode+'_'+k:v for k,v in z.items()})
    np.savez_compressed(a.out/'PROPOSALS.npz',**arrays)
    sources=[T/'probe_r1/out/PAIRED.npz',T/'probe_r1/out/REPORT.json',D.parent/'cg14/probe_r3/out/FIELDS.npz',D.parent/'hg14/focused_r1/out/REFUSAL_INPUTS.npz',D.parent/'bf14/baseline_r1/out/CONFIG.json',D/'focused_r1/out/TESTS.json']
    save(a.out/'REPORT.json',dict(passed=True,cells=base.size,fixed_cells=int(fixed.sum()),proposals=rows,prototype_sha256=sha(D/'error_paths.py'),
        arrays_sha256=sha(a.out/'PROPOSALS.npz'),sources={p.relative_to(a.root).as_posix():sha(p) for p in sources},
        original_references_controls_limits_unchanged=True,production_adoption=False,scientific_acceptance=False,real_terrain_attempt=False))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
