"""Measure both original-objective endpoints on the one selected joint forest."""
import argparse,hashlib,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    from world_model import drainage_contracts as dc
    from world_model.district_descriptors_v5 import generated_metric_summary
    from world_model.district_carver import assess_generated_morphology
    report=read(D/'probe_r1/out/REPORT.json');assert report['selected_pair']
    assert sha(D/'probe_r1/out/PAIRED.npz')==report['arrays_sha256']
    with np.load(D/'probe_r1/out/PAIRED.npz',allow_pickle=False) as f:z={k:f[k] for k in f.files}
    cfg=read(D.parent/'bf14/baseline_r1/out/CONFIG.json');r=z['selected_receiver'].ravel();d=z['selected_drop'].ravel()
    order=np.argsort(-z['selected_final'].ravel(),kind='stable');lo=z['selected_lower'].ravel();hi=z['selected_upper'].ravel();arrays={};rows={}
    for name,wish in [('initial',z['initial_reference'].astype(float)-z['cut']),('final',z['final_reference'].astype(float))]:
        continuous,pooled=dc._least_squares_forest(wish.ravel(),lo,hi,r,order,d)
        final=dc._select_witness(np.clip(continuous,lo,hi).astype(np.float32),lo,hi,r,order,d).reshape(z['base'].shape)
        exact=final.astype(float)+z['cut'];initial=exact.astype(np.float32)
        def errors(v,ref):return dict(maximum_m=float(np.max(abs(v.astype(float)-ref))),sse=float(np.sum((v.astype(float)-ref)**2)))
        ie,fe=errors(initial,z['initial_reference']),errors(final,z['final_reference'])
        measured=generated_metric_summary(final,z['mask'],cfg['frame']);gate=assess_generated_morphology(measured['metrics'],cfg['ranges'],complete_support=measured['complete_contributor_support'])
        rows[name]=dict(initial_error=ie,final_error=fe,initial_sse_nonregression=ie['sse']<=report['old_initial_error']['sse'],final_sse_nonregression=fe['sse']<=report['old_final_error']['sse'],
            initial_cap_pass=ie['maximum_m']<=report['initial_cap_m'],final_cap_pass=fe['maximum_m']<=report['final_cap_m'],
            initial_exact=bool(np.array_equal(initial.astype(float),exact)),measurements=measured,morphology=gate,
            continuous_objective=float(np.sum((continuous-wish.ravel())**2)),pooled_blocks=int(pooled),selected_terrain_for_production=False)
        arrays.update({name+'_'+k:v for k,v in dict(initial=initial,final=final,continuous=continuous.reshape(final.shape)).items()})
    np.savez_compressed(a.out/'ENDPOINTS.npz',**arrays)
    save(a.out/'REPORT.json',dict(passed=True,source_report_sha256=sha(D/'probe_r1/out/REPORT.json'),source_arrays_sha256=sha(D/'probe_r1/out/PAIRED.npz'),
        endpoints=rows,arrays_sha256=sha(a.out/'ENDPOINTS.npz'),no_parameter_search=True,scientific_acceptance=False,production_adoption=False,
        scope='Two original-objective endpoints on the same joint forest, no topology or scalar cap change.'))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
