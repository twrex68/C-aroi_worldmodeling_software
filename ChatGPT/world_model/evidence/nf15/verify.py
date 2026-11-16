"""Independent readback of nf15 probe_r4. Does not import network_first, drainage_contracts or raw_oracle.

Checks the saved heights only: exact controls, complete strict D8 descent to ports by pointer jumping,
scalar limits, and the same morphology referee as every earlier round.
"""
import argparse,hashlib,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent;E=D.parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
try:
    import numpy as np
    from world_model.district_descriptors_v5 import generated_metric_summary
    from world_model.district_carver import assess_generated_morphology
    J=D/'probe_r4/out';rep=read(J/'REPORT.json');assert rep['passed'] and sha(J/'FIELDS.npz')==rep['fields_sha256']
    cfg=read(E/'bf14/baseline_r1/out/CONFIG.json')
    with np.load(E/'bf14/baseline_r1/out/INPUTS.npz') as f:base,ports,fixed=f['height_m'],f['outlets'],f['authored_fixed']|f['context_fixed']
    with np.load(J/'FIELDS.npz') as f:z,mask=f['height_m'],f['measurement_mask']
    h,w=z.shape;n=z.size;pad=np.pad(z.astype(float),1,constant_values=np.inf);best=np.full((h,w),np.inf);rec=np.arange(n).reshape(h,w).copy()
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            if dy==0 and dx==0:continue
            nb=pad[1+dy:1+dy+h,1+dx:1+dx+w];take=(nb<z)&(nb<best);best[take]=nb[take];yy,xx=np.nonzero(take);rec[yy,xx]=(yy+dy)*w+(xx+dx)
    rec[ports]=np.arange(n).reshape(h,w)[ports];r=rec.ravel();sinks=int(np.sum((r==np.arange(n))&~ports.ravel()))
    for _ in range(20):r=r[r]
    c=cfg['construction'];d=z.astype(float)-base
    m=generated_metric_summary(z,mask,cfg['frame']);g=assess_generated_morphology(m['metrics'],cfg['ranges'],complete_support=m['complete_contributor_support'])
    metrics={k:v for k,v in m['metrics'].items() if not isinstance(v,dict)}
    checks=dict(fixed_exact=bool(np.array_equal(z[fixed],base[fixed])),interior_sinks=sinks,cells_reaching_ports=int(ports.ravel()[r].sum()),
        complete_drainage=bool(sinks==0 and ports.ravel()[r].all()),maximum_raise_m=float(d.max()),maximum_lowering_m=float(-d.min()),
        raise_within_limit=bool(d.max()<=c['max_initial_adjustment_m']),morphology_passed=bool(g['passed']),metrics_match_report=metrics==rep['final_morphology']['metrics'])
    assert checks['fixed_exact'] and checks['complete_drainage'] and checks['raise_within_limit'] and checks['morphology_passed'] and checks['metrics_match_report']
    (a.out/'VERIFY.json').write_text(json.dumps(dict(passed=True,cells=n,checks=checks,metrics=metrics,ranges=cfg['ranges'],
        margins={k:[metrics[k]-cfg['ranges'][k][0],cfg['ranges'][k][1]-metrics[k]] for k in cfg['ranges']},fields_sha256=rep['fields_sha256'],
        scientific_acceptance=False,production_adoption=False),indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
