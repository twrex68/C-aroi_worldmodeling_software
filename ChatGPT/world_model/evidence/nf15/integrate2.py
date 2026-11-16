"""nf15 integration check (author D-23: "Yes, integrate it"). Consuming step: README shortest path step 2.

Producer v149's named plains form on the frozen bf14 fixture, four seeds, raise factor 2 (D-9). Each
height must equal a direct call of network_first.construct with the probe_r49 settings, bit for bit,
and must pass the same gates and registered ranges. Fixture only.
"""
import argparse,hashlib,json,sys,time,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent;E=D.parent
read=lambda q:json.loads(q.read_text(encoding='utf-8-sig'));sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
try:
    import numpy as np
    import l3_plains_stage_v149 as producer
    from world_model import network_first as nf
    from world_model.tests.test_witness_construction import raw_oracle
    from world_model.district_descriptors_v5 import generated_metric_summary
    from world_model.district_carver import assess_generated_morphology,NETWORK_FIELD_DTYPES
    S=E/'bf14/baseline_r1/out';cfg=read(S/'CONFIG.json');assert sha(S/'INPUTS.npz')==cfg['inputs_sha256']
    with np.load(S/'INPUTS.npz',allow_pickle=False) as f:base,authored,context,ports=(f[k] for k in ('height_m','authored_fixed','context_fixed','outlets'))
    t=cfg['targets'];c=cfg['construction'];frame=cfg['frame'];fixed=authored|context;R=float(c['max_initial_adjustment_m'])
    lower_limit=R+min(.55*t['relief_1km_mw_m'],c['max_cut_m']);_,geometry=producer.district_latlon_geometry(frame,base.shape)
    distance=producer.district_control_distance(authored,context,frame);mask=distance>=cfg['taper_m'];results={}
    for name,settings in producer.NETWORK_FIRST_PLAINS_FORMS.items():
        rows={}
        for seed in range(cfg['seed'],cfg['seed']+4):
            start=time.perf_counter()
            z,stages,generation=producer.carve_reference_district_network_first_form(base,authored,context,ports,t,spacing_m=50.,seed=seed,
                taper_m=cfg['taper_m'],enabled=True,metric_frame=frame,construction=dict(raise_relief_factor=2.,max_lower_m=lower_limit,form=name))
            seconds=time.perf_counter()-start
            noise,_=producer.district_metric_noise(frame,seed,t['structure_hurst']);extra=dict(settings)
            direct,_,_=nf.construct(base,authored,context,ports,geometry,noise,distance,targets=t,max_raise_m=2.*t['relief_1km_mw_m'],max_lower_m=lower_limit,
                taper_m=cfg['taper_m'],design_relief_m=extra.pop('design_over_relief_target')*t['relief_1km_mw_m'],**extra)
            m=generated_metric_summary(z,mask,frame);g=assess_generated_morphology(m['metrics'],cfg['ranges'],complete_support=m['complete_contributor_support'])
            fields=dict(height_m=z,baseline_m=base,authored_fixed=authored,context_fixed=context,outlets=ports,measurement_mask=mask,**stages)
            rows[str(seed)]=dict(equals_direct_constructor=bool(np.array_equal(z,direct)),fixed_exact=bool(np.array_equal(z[fixed],base[fixed])),drains=raw_oracle(z,ports)==base.size,
                component_drainage_pass=generation['component_drainage_pass'],morphology_passed=bool(g['passed']),
                metrics={k:v for k,v in m['metrics'].items() if not isinstance(v,dict)},raise_limit_m=generation['raise_limit_m'],maximum_rise_m=generation['maximum_rise_m'],
                mean_rise_editable_m=generation['mean_rise_editable_m'],retained_field_schema_matches={k:str(v.dtype) for k,v in fields.items()}==NETWORK_FIELD_DTYPES,
                height_sha256=hashlib.sha256(np.ascontiguousarray(z).tobytes()).hexdigest(),seconds=seconds)
        results[name]=rows
    ok=all(r['equals_direct_constructor'] and r['fixed_exact'] and r['drains'] and r['component_drainage_pass'] and r['morphology_passed'] and r['retained_field_schema_matches'] for v in results.values() for r in v.values())
    (a.out/'REPORT.json').write_text(json.dumps(dict(passed=ok,results=results,forms=producer.NETWORK_FIRST_PLAINS_FORMS,
        producer_sha256=sha(a.root/'v3_new_world/modeling/scripts/l3_plains_stage_v149.py'),module_sha256=sha(a.root/'ChatGPT/world_model/network_first.py'),
        adapter_sha256=sha(a.root/'ChatGPT/world_model/district_carver.py'),decision='Author 2026-11-15 D-23: "Yes, integrate it".',
        production_adoption=False,scientific_acceptance=False,real_terrain_attempt=False),indent=2,allow_nan=False)+'\n',encoding='utf-8')
    if not ok:sys.exit(1)
except SystemExit:raise
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
