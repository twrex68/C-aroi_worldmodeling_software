"""Independent readback for rd15 probe_r1. No drainage_contracts, no producer, no raw_oracle, no patch.

Checks the saved hg14 and rd15 heights directly: exact controls, complete strict D8 descent to ports by
pointer jumping, scalar limits, no final raises, comparator errors, and the same morphology referee.
The tapered per-cell limits are checked in the probe only; here the untapered scalar limits are checked.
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
    from world_model.district_descriptors_v5 import generated_metric_summary
    from world_model.district_carver import assess_generated_morphology
    def load(p):
        with np.load(p,allow_pickle=False) as f:return {k:f[k] for k in f.files}
    rep=read(D/'probe_r1/out/REPORT.json');assert rep['passed'] and sha(D/'probe_r1/out/FIELDS.npz')==rep['fields_sha256']
    cfg=read(E/'bf14/baseline_r1/out/CONFIG.json');inp=load(E/'bf14/baseline_r1/out/INPUTS.npz');old=load(E/'cg14/probe_r3/out/FIELDS.npz')
    base,ports=inp['height_m'],inp['outlets'];fixed=inp['authored_fixed']|inp['context_fixed'];h,w=base.shape;n=base.size
    iref=(base.astype(float)+old['requested_initial_delta_m']).astype(np.float32);iref[fixed]=base[fixed];fref=old['requested_carved_m']
    sse=lambda v,ref:math.fsum(((np.asarray(v,float)-np.asarray(ref,float))**2).ravel())
    c=cfg['construction'];cut_cap=min(.55*cfg['targets']['relief_1km_mw_m'],c['max_cut_m'])
    def drains(z):
        pad=np.pad(z.astype(float),1,constant_values=np.inf);best=np.full((h,w),np.inf);rec=np.arange(n).reshape(h,w).copy()
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                if dy==0 and dx==0:continue
                nb=pad[1+dy:1+dy+h,1+dx:1+dx+w];take=(nb<z)&(nb<best);best[take]=nb[take]
                yy,xx=np.nonzero(take);rec[yy,xx]=(yy+dy)*w+(xx+dx)
        rec[ports]=np.arange(n).reshape(h,w)[ports];r=rec.ravel()
        sinks=int(np.sum((r==np.arange(n))&~ports.ravel()))
        for _ in range(20):r=r[r]
        return dict(interior_sinks=sinks,cells_reaching_ports=int(ports.ravel()[r].sum()),complete=bool(sinks==0 and ports.ravel()[r].all()))
    out={}
    for name,f,key in [('hg14_probe_r1',load(E/'hg14/probe_r1/out/FIELDS.npz'),'hg14_probe_r1_rescored'),('rd15',load(D/'probe_r1/out/FIELDS.npz'),'rd15_physical_headroom')]:
        I,F=f['initial_m'],f['height_m'];mask=f['measurement_mask'];row=rep[key]
        m=generated_metric_summary(F,mask,cfg['frame']);g=assess_generated_morphology(m['metrics'],cfg['ranges'],complete_support=m['complete_contributor_support'])
        metrics={k:v for k,v in m['metrics'].items() if not isinstance(v,dict)};failed=[k for k,v in g['comparisons'].items() if not v['inside']]
        checks=dict(fixed_exact=bool(np.array_equal(I[fixed],base[fixed]) and np.array_equal(F[fixed],base[fixed])),initial_drainage=drains(I),final_drainage=drains(F),
            initial_scalar_limit=float(abs(I.astype(float)-base).max())<=c['max_initial_adjustment_m'],no_final_raises=bool(np.all(F<=I)),
            cut_scalar_limit=float((I.astype(float)-F).max())<=cut_cap+1e-4)
        comp=dict(initial_sse=sse(I,iref),initial_max_m=float(abs(I.astype(float)-iref).max()),final_sse=sse(F,fref),final_max_m=float(abs(F.astype(float)-fref).max()))
        assert checks['fixed_exact'] and checks['initial_drainage']['complete'] and checks['final_drainage']['complete'] and checks['initial_scalar_limit'] and checks['no_final_raises'] and checks['cut_scalar_limit']
        assert metrics==row['final_morphology']['metrics'] and failed==row['final_morphology']['failed']
        for k in comp:assert abs(comp[k]-row['comparators'][k])<=1e-6*max(1.,abs(comp[k]))
        out[name]=dict(checks=checks,final_metrics=metrics,failed_ranges=failed,comparators=comp,
            shortfalls={k:(metrics[k]-cfg['ranges'][k][0] if metrics[k]<cfg['ranges'][k][0] else metrics[k]-cfg['ranges'][k][1]) for k in failed})
    assert out['hg14_probe_r1']['failed_ranges']==['relief_1km_mw_m']
    save(a.out/'VERIFY.json',dict(passed=True,cells=n,ranges=cfg['ranges'],candidates=out,report_sha256=sha(D/'probe_r1/out/REPORT.json'),
        conclusion='Both saved candidates keep controls, drain completely and respect the scalar limits. hg14 probe_r1 fails only 1 km relief; the rd15 physical-box variant fails slope p50, slope p90 and Hurst.',
        production_adoption=False,scientific_acceptance=False))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
