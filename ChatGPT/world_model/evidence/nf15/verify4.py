"""Independent readback of the nf15 raise-room run (probe_r13; probe_r12 is the same run with a mis-stated gate). Does not import network_first,
drainage_contracts or raw_oracle.

Per case, from the saved heights only: all 34,273 original controls exact, complete strict D8 descent to
ports, lowest height reported (channels grade to their root, a few cm under the sloping coarse plane), largest raise within the case's limit, and the unchanged referee
reproducing the reported metrics and verdict. Factor 1 cases must equal the probe_r5 heights.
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
    cfg=read(E/'bf14/baseline_r1/out/CONFIG.json')
    with np.load(E/'bf14/baseline_r1/out/INPUTS.npz') as f:base,ports,fixed=f['height_m'],f['outlets'],f['authored_fixed']|f['context_fixed']
    with np.load(D/'probe_r4/out/FIELDS.npz') as f:mask=f['measurement_mask']
    with np.load(D/'probe_r5/out/HEIGHTS.npz') as f:r5={k:f[k] for k in f.files}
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
    rep=read(D/'probe_r13/out/REPORT.json');cases={}
    with np.load(D/'probe_r13/out/HEIGHTS.npz') as f:saved={k:f[k] for k in f.files}
    assert set(saved)==set(rep['results']) and int(fixed.sum())==34273
    for name,z in saved.items():
        r=rep['results'][name];dz=z.astype(float)-base
        m=generated_metric_summary(z,mask,cfg['frame']);g=assess_generated_morphology(m['metrics'],cfg['ranges'],complete_support=m['complete_contributor_support'])
        metrics={k:v for k,v in m['metrics'].items() if not isinstance(v,dict)}
        check=dict(fixed_exact=bool(np.array_equal(z[fixed],base[fixed])),complete_drainage=drains(z),lowest_vs_coarse_m=float(dz.min()),largest_raise_m=float(dz.max()),
            raise_within_limit=bool(dz.max()<=r['raise_limit_m']),lowest_within_one_metre_of_coarse=bool(dz.min()>=-1.),morphology_passed=bool(g['passed']),
            metrics_match_report=metrics==r['metrics'],verdict_matches_report=bool(g['passed'])==r['gates']['morphology'])
        if r['room_factor']==1.:check['equals_probe_r5']=bool(np.array_equal(z,r5['seed_%d_identity'%r['seed']]))
        assert all(v for k,v in check.items() if isinstance(v,bool) and k!='morphology_passed'),(name,check)
        cases[name]=dict(check,metrics=metrics)
    (a.out/'VERIFY.json').write_text(json.dumps(dict(passed=True,cases=cases,morphology_passing=sum(v['morphology_passed'] for v in cases.values()),ranges=cfg['ranges'],
        scientific_acceptance=False,production_adoption=False),indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
