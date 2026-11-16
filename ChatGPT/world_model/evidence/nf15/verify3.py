"""Independent readback of the nf15 centred-relief runs (probe_r10, probe_r11). Does not import
network_first, drainage_contracts or raw_oracle.

Per case, from the saved heights and the reported receiving depth only: the outer ring sits exactly at
float32(coarse - depth); the authored anchor is exact unless the job released it; every cell descends
strictly to a port; every height is within the symmetric registered limit of the coarse height; the
measured mean is centred; the unchanged referee reproduces the reported metrics and verdict.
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
    cfg=read(E/'bf14/baseline_r1/out/CONFIG.json');R=float(cfg['construction']['max_initial_adjustment_m'])
    with np.load(E/'bf14/baseline_r1/out/INPUTS.npz') as f:base,ports,authored=f['height_m'],f['outlets'],f['authored_fixed']
    with np.load(D/'probe_r4/out/FIELDS.npz') as f:mask=f['measurement_mask']
    h,w=base.shape;n=base.size;index=np.arange(n).reshape(h,w);ring=np.zeros((h,w),bool);ring[0]=ring[-1]=True;ring[:,0]=ring[:,-1]=True
    def drains(z):
        pad=np.pad(z.astype(float),1,constant_values=np.inf);best=np.full((h,w),np.inf);rec=index.copy()
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                if dy==0 and dx==0:continue
                nb=pad[1+dy:1+dy+h,1+dx:1+dx+w];take=(nb<z)&(nb<best);best[take]=nb[take];yy,xx=np.nonzero(take);rec[yy,xx]=(yy+dy)*w+(xx+dx)
        rec[ports]=index[ports];r=rec.ravel();sinks=int(np.sum((r==np.arange(n))&~ports.ravel()))
        for _ in range(20):r=r[r]
        return sinks==0 and bool(ports.ravel()[r].all())
    jobs={}
    for job in ('probe_r10','probe_r11'):
        rep=read(D/job/'out/REPORT.json');released=bool(rep.get('options',{}).get('no_anchor',False));cases={}
        with np.load(D/job/'out/HEIGHTS.npz') as f:saved={k:f[k] for k in f.files}
        assert set(saved)==set(rep['results'])
        for name,z in saved.items():
            r=rep['results'][name];dz=z.astype(float)-base;used=r['iterations'][-1][0];ringlevel=(base.astype(float)-used).astype(np.float32)   # depth of the last construct, not the reported field (probe_r10 erratum)
            m=generated_metric_summary(z,mask,cfg['frame']);g=assess_generated_morphology(m['metrics'],cfg['ranges'],complete_support=m['complete_contributor_support'])
            metrics={k:v for k,v in m['metrics'].items() if not isinstance(v,dict)}
            check=dict(ring_exact=bool(np.array_equal(z[ring],ringlevel[ring])),anchor_exact=bool(np.array_equal(z[authored],base[authored])),anchor_released=released,
                complete_drainage=drains(z),largest_departure_from_coarse_m=float(abs(dz).max()),within_symmetric_limit=bool(abs(dz).max()<=R+1e-4),
                measured_mean_m=float(dz[mask].mean()),morphology_passed=bool(g['passed']),metrics_match_report=metrics==r['metrics'],verdict_matches_report=bool(g['passed'])==r['gates']['morphology'])
            assert check['ring_exact'] and check['complete_drainage'] and check['within_symmetric_limit'] and check['metrics_match_report'] and check['verdict_matches_report'],(job,name,check)
            assert released or check['anchor_exact'],(job,name)
            assert (abs(check['measured_mean_m'])<.05)==r['gates']['mean_centred'],(job,name)
            cases[name]=dict(check,receiving_depth_used_m=used,receiving_depth_reported_m=r['receiving_depth_m'],metrics=metrics)
        jobs[job]=dict(options=rep.get('options'),cases=cases,morphology_passing=sum(v['morphology_passed'] for v in cases.values()))
    (a.out/'VERIFY.json').write_text(json.dumps(dict(passed=True,jobs=jobs,ranges=cfg['ranges'],symmetric_limit_m=R,scientific_acceptance=False,production_adoption=False),indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
