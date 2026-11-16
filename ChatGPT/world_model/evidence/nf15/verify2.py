"""Independent readback of the nf15 transfer runs (probe_r5 default, probe_r8 travel, probe_r9 default
after the module gained the opt-in argument). Does not import network_first, drainage_contracts or raw_oracle.

Per case, from the saved heights only: exact controls, complete strict D8 descent to ports by pointer
jumping, the scalar raise limit, the unchanged morphology referee, and agreement with the job's report.
Null regression: every probe_r9 height equals its probe_r5 height, and the identity case equals probe_r4.
"""
import argparse,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent;E=D.parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
try:
    import numpy as np
    from world_model.district_descriptors_v5 import generated_metric_summary
    from world_model.district_carver import assess_generated_morphology
    cfg=read(E/'bf14/baseline_r1/out/CONFIG.json');c=cfg['construction']
    with np.load(E/'bf14/baseline_r1/out/INPUTS.npz') as f:base,ports,fixed=f['height_m'],f['outlets'],f['authored_fixed']|f['context_fixed']
    with np.load(D/'probe_r4/out/FIELDS.npz') as f:r4,mask=f['height_m'],f['measurement_mask']
    h,w=base.shape;n=base.size;index=np.arange(n).reshape(h,w)
    def drains(z):
        pad=np.pad(z.astype(float),1,constant_values=np.inf);best=np.full((h,w),np.inf);rec=index.copy()
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                if dy==0 and dx==0:continue
                nb=pad[1+dy:1+dy+h,1+dx:1+dx+w];take=(nb<z)&(nb<best);best[take]=nb[take];yy,xx=np.nonzero(take);rec[yy,xx]=(yy+dy)*w+(xx+dx)
        rec[ports]=index[ports];r=rec.ravel();sinks=int(np.sum((r==np.arange(n))&~ports.ravel()))
        for _ in range(20):r=r[r]
        return sinks==0 and bool(ports.ravel()[r].all())
    jobs={};saved={}
    for job in ('probe_r5','probe_r8','probe_r9'):
        rep=read(D/job/'out/REPORT.json')
        with np.load(D/job/'out/HEIGHTS.npz') as f:saved[job]={k:f[k] for k in f.files}
        cases={}
        for name,z in saved[job].items():
            m=generated_metric_summary(z,mask,cfg['frame']);g=assess_generated_morphology(m['metrics'],cfg['ranges'],complete_support=m['complete_contributor_support'])
            metrics={k:v for k,v in m['metrics'].items() if not isinstance(v,dict)};r=rep['results'][name]
            check=dict(fixed_exact=bool(np.array_equal(z[fixed],base[fixed])),complete_drainage=drains(z),raise_within_limit=bool((z.astype(float)-base).max()<=c['max_initial_adjustment_m']),
                morphology_passed=bool(g['passed']),metrics_match_report=metrics==r['metrics'],verdict_matches_report=bool(g['passed'])==r['gates']['morphology'])
            assert check['fixed_exact'] and check['complete_drainage'] and check['raise_within_limit'] and check['metrics_match_report'] and check['verdict_matches_report'],(job,name,check)
            cases[name]=dict(check,metrics=metrics)
        jobs[job]=dict(constructor_options=rep.get('constructor_options'),cases=cases,morphology_passing=sum(v['morphology_passed'] for v in cases.values()))
    null=dict(r9_equals_r5={k:bool(np.array_equal(saved['probe_r9'][k],saved['probe_r5'][k])) for k in saved['probe_r5']},
        r9_identity_equals_r4=bool(np.array_equal(saved['probe_r9']['seed_%d_identity'%cfg['seed']],r4)))
    assert all(null['r9_equals_r5'].values()) and null['r9_identity_equals_r4'] and set(saved['probe_r9'])==set(saved['probe_r5'])
    (a.out/'VERIFY.json').write_text(json.dumps(dict(passed=True,jobs=jobs,null_regression=null,ranges=cfg['ranges'],scientific_acceptance=False,production_adoption=False),indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
