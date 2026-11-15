"""Evidence-only datum check after exchange_r1. Diagnostic counterfactual, NOT a repair and NOT a new reference.

Question: is the morphology failure of every error-ideal shared-tree field explained by the requested
carved surface lying below the level that can drain over the fixed collar sill? Two predeclared lifts
only, taken from the measured deficits in exchange_r1 (mean and maximum of floor minus reference),
applied to editable cells with a linear taper over 20 cells from the nearest fixed cell. No routing,
no fit, no error gate is evaluated against a lifted reference, nothing is adopted.
"""
import argparse,hashlib,json,math,sys,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent;E=D.parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    from scipy import ndimage
    from world_model.district_descriptors_v5 import generated_metric_summary
    from world_model.district_carver import assess_generated_morphology
    def load(p):
        with np.load(p,allow_pickle=False) as f:return {k:f[k] for k in f.files}
    ex=read(D/'exchange_r1/out/REPORT.json');assert ex['passed'];prior=load(E/'jt14/probe_r1/out/PAIRED.npz');cfg=read(E/'bf14/baseline_r1/out/CONFIG.json')
    assert sha(E/'jt14/probe_r1/out/PAIRED.npz')==read(D/'trace_r1/out/REPORT.json')['sources']['ChatGPT/world_model/evidence/jt14/probe_r1/out/PAIRED.npz']
    base,cut,fixed,mask=(prior[k] for k in ('base','cut','fixed','mask'));fr=prior['final_reference'].astype(float);ir=prior['initial_reference'].astype(float);floor=prior['floor'].astype(float)
    def morph(field):
        m=generated_metric_summary(np.asarray(field,np.float32),mask,cfg['frame'])
        g=assess_generated_morphology(m['metrics'],cfg['ranges'],complete_support=m['complete_contributor_support'])
        return dict(metrics={k:v for k,v in m['metrics'].items() if not isinstance(v,dict)},passed=g['passed'],failed=[k for k,v in g['comparisons'].items() if not v['inside']])
    taper=np.minimum(1.,ndimage.distance_transform_cdt(~fixed,metric='chessboard')/20.)
    facts=ex['floor_facts'];lifts=dict(mean_deficit=facts['mean_floor_minus_reference_m'],maximum_deficit=facts['max_floor_minus_reference_m'])
    rows=dict(baseline=morph(base),initial_reference=morph(ir),initial_reference_minus_retained_cut=morph(ir-cut),final_reference=morph(fr),
        retained_cut=dict(maximum_m=float(cut.max()),mean_editable_m=float(cut[~fixed].mean())),
        initial_reference_minus_baseline=dict(mean_editable_m=float((ir-base)[~fixed].mean()),minimum_m=float((ir-base).min()),maximum_m=float((ir-base).max())),
        final_reference_minus_baseline=dict(mean_editable_m=float((fr-base)[~fixed].mean()),minimum_m=float((fr-base).min()),maximum_m=float((fr-base).max())),
        sill=dict(y=490,x=326,height_m=float(base[490,326]),fixed=bool(fixed[490,326]),baseline_minimum_inner_collar_edge_m=float(base[20:491,20:327][fixed[20:491,20:327]].min())))
    for name,lift in lifts.items():
        ref=fr+lift*taper;ideal=np.maximum(ref,floor);below=ref<floor;m=mask
        over=(ideal+cut)>prior['initial_physical_upper'].astype(float)
        rows['lift_'+name]=dict(lift_m=lift,measurement_share_reference_below_floor=float((below&m).sum()/m.sum()),cells_below_floor=int(below.sum()),
            residual_floor_sse_m2=float(np.sum((ideal-ref)**2)),lifted_reference=morph(ref),error_ideal_of_lifted_reference=morph(ideal),
            cells_error_ideal_above_initial_physical_upper=int(over.sum()),maximum_excess_over_initial_physical_upper_m=float(np.max((ideal+cut)-prior['initial_physical_upper'])))
    save(a.out/'REPORT.json',dict(passed=True,rows=rows,ranges=cfg['ranges'],prototype_sha256=sha(D/'focused.py'),
        scope='Diagnostic counterfactual on the request datum. No reference, control, limit or range is changed for any gate; nothing fitted or adopted.',
        production_adoption=False,scientific_acceptance=False,real_terrain_attempt=False))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
