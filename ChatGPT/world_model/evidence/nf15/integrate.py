"""nf15 integration check: producer v148's network-first route on the frozen bf14 fixture, four seeds,
at the approved raise factor 2 (author D-9). Each height must equal the independently verified
probe_r13 field for the same seed, bit for bit; the producer's own raw-descent report must agree.

REUSE CHECK: same inputs and referee as probe.py; the route is called exactly as district_carver calls it.
"""
import argparse,hashlib,json,sys,time,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent;E=D.parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
try:
    import numpy as np
    import l3_plains_stage_v148 as producer
    from world_model.district_descriptors_v5 import generated_metric_summary
    from world_model.district_carver import assess_generated_morphology,NETWORK_FIELD_DTYPES
    def load(p):
        with np.load(p,allow_pickle=False) as f:return {k:f[k] for k in f.files}
    S=E/'bf14/baseline_r1/out';cfg=read(S/'CONFIG.json');assert sha(S/'INPUTS.npz')==cfg['inputs_sha256']
    inp=load(S/'INPUTS.npz');base,authored,context,ports=(inp[k] for k in ('height_m','authored_fixed','context_fixed','outlets'))
    t=cfg['targets'];c=cfg['construction'];frame=cfg['frame']
    construction=dict(raise_relief_factor=2.,max_lower_m=c['max_initial_adjustment_m']+min(.55*t['relief_1km_mw_m'],c['max_cut_m']))
    mask=producer.district_control_distance(authored,context,frame)>=cfg['taper_m'];reference=load(D/'probe_r13/out/HEIGHTS.npz');results={}
    for seed in range(cfg['seed'],cfg['seed']+4):
        start=time.perf_counter()
        z,stages,generation=producer.carve_reference_district_network_first(base,authored,context,ports,t,spacing_m=50.,seed=seed,
            taper_m=cfg['taper_m'],enabled=True,metric_frame=frame,construction=construction)
        seconds=time.perf_counter()-start
        m=generated_metric_summary(z,mask,frame);g=assess_generated_morphology(m['metrics'],cfg['ranges'],complete_support=m['complete_contributor_support'])
        fields=dict(height_m=z,baseline_m=base,authored_fixed=authored,context_fixed=context,outlets=ports,measurement_mask=mask,**stages)
        results[str(seed)]=dict(equals_probe_r13=bool(np.array_equal(z,reference['seed_%d_room_200'%seed])),component_drainage_pass=generation['component_drainage_pass'],
            raw_interior_terminals=generation['raw_interior_terminals'],raw_edges_downhill=generation['raw_edges_downhill'],morphology_passed=bool(g['passed']),
            metrics={k:v for k,v in m['metrics'].items() if not isinstance(v,dict)},raise_limit_m=generation['raise_limit_m'],maximum_rise_m=generation['maximum_rise_m'],
            mean_rise_editable_m=generation['mean_rise_editable_m'],retained_field_schema_matches={k:str(v.dtype) for k,v in fields.items()}==NETWORK_FIELD_DTYPES,
            retained_raw_bytes=int(sum(v.nbytes for v in fields.values())),seconds=seconds)
    ok=all(r['equals_probe_r13'] and r['component_drainage_pass'] and r['morphology_passed'] and r['retained_field_schema_matches'] for r in results.values())
    (a.out/'REPORT.json').write_text(json.dumps(dict(passed=ok,construction=construction,results=results,
        producer_sha256=sha(a.root/'v3_new_world/modeling/scripts/l3_plains_stage_v148.py'),module_sha256=sha(a.root/'ChatGPT/world_model/network_first.py'),
        adapter_sha256=sha(a.root/'ChatGPT/world_model/district_carver.py'),decision='Author 2026-11-15 D-9: "60 m (2x)".',
        production_adoption=False,scientific_acceptance=False,real_terrain_attempt=False),indent=2,allow_nan=False)+'\n',encoding='utf-8')
    if not ok:sys.exit(1)
except SystemExit:raise
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
