"""README step 3: consume hypsometry on the unchanged selected level form.

Reuse frozen bf14 controls/targets, ri16 four fixed seeds and v5 referee.
One actual adapter/journal run proves consumer/report integration; four direct
producer runs add shape observations and retain fields. No parameter search.
Expected 30-120 s, cap 600 s, 4 GiB, 50 MB output. No real terrain or layout.
"""
import argparse
import hashlib
import json
from pathlib import Path
import traceback
import numpy as np

p = argparse.ArgumentParser()
for k in ('root', 'work', 'out'):
    p.add_argument('--'+k, type=Path, required=True)
a=p.parse_args(); a.work.mkdir(); a.out.mkdir(); d=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
item=lambda p:dict(path=p.relative_to(a.root).as_posix(),sha256=sha(p))
def save(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,indent=2,allow_nan=False);f.write('\n')
try:
    import l3_plains_stage_v151 as producer
    from world_model.district_carver import execute,condition_targets,NETWORK_FORM_CODE_PATHS,NETWORK_FIELD_DTYPES,assess_generated_morphology
    from world_model.district_descriptors import hypsometric_comparison
    from world_model.district_descriptors_v5 import generated_metric_summary
    from world_model.tests.test_witness_construction import raw_oracle
    frozen=d.parent/'bf14/baseline_r1/out';cfg=read(frozen/'CONFIG.json')
    assert sha(frozen/'INPUTS.npz')==cfg['inputs_sha256']
    measurements=d/'refresh_r1/out/DESCRIPTORS.json';verification=d/'refresh_r1/out/verification/REPORT.json'
    assert read(d/'refresh_r1/out/REPORT.json')['historical_fields_identical_except_code']
    targets,mixture=condition_targets(read(measurements),cfg['seed'])
    assert targets==cfg['targets'] and mixture['comparison_ranges']==cfg['ranges']
    form='plains_feathered_graded_follow_level_v1'
    construction=dict(form=form,raise_relief_factor=2.,max_lower_m=1.55*targets['relief_1km_mw_m'])
    profile=dict(schema='district-carver-component-v3',generation_id='level-form-shape-integration-20261117',world_id='fixture',
        inputs=dict(terrain=item(frozen/'INPUTS.npz'),measurements=item(measurements),verification=item(verification)),
        code={rel:sha(a.root/rel) for rel in NETWORK_FORM_CODE_PATHS},spacing_m=50.,height_datum='frozen manufactured fixture metres',
        metric_frame=cfg['frame'],control_role='manufactured_component_fixture',seed=cfg['seed'],context_taper_m=cfg['taper_m'],
        required_connections=[],connectivity=dict(method='network_first_form',**construction))
    profile_path=a.out/'PROFILE.json';save(profile_path,profile)
    state=execute(profile_path,a.root,a.out/'adapter')
    assert execute(profile_path,a.root,a.out/'adapter',resume=True)==state
    commit=read(a.out/'adapter/journal/commit-000001.json')
    blob=a.out/'adapter/journal'/commit['blob']['path']
    assert sha(blob)==commit['blob']['sha256'] and commit['state']==state
    with np.load(blob,allow_pickle=False) as f:retained=f['height_m']; saved_mask=f['measurement_mask']
    with np.load(frozen/'INPUTS.npz',allow_pickle=False) as f:
        base,authored,context,ports=(f[k] for k in ('height_m','authored_fixed','context_fixed','outlets'))
    frame=cfg['frame'];_,metric=producer.district_latlon_geometry(frame,base.shape)
    dy=float(np.hypot(metric['gyy'][0,0],metric['gxy'][0,0]))*1000.
    dx=np.hypot(metric['gyx'][:,0],metric['gxx'][:,0])*1000.
    distance=producer.district_control_distance(authored,context,frame);mask=distance>=cfg['taper_m']
    assert np.array_equal(mask,saved_mask)
    previous=read(d.parent/'ri16/probe_r10/out/REPORT.json')
    rows=[]
    for seed in range(cfg['seed'],cfg['seed']+4):
        z,stages,generation=producer.carve_reference_district_network_first_form(base,authored,context,ports,targets,
            seed=seed,taper_m=cfg['taper_m'],metric_frame=frame,enabled=True,construction=construction)
        summary=generated_metric_summary(z,mask,frame)
        gate=assess_generated_morphology(summary['metrics'],cfg['ranges'],complete_support=summary['complete_contributor_support'])
        old=next(v for v in previous['rows'] if v['seed']==seed and v['level_channel_quantile']==.9)
        assert all(summary['metrics'][key]==value for key,value in old['referee'].items()), 'Historical referee changed'
        assert gate['passed'] and np.array_equal(z[authored|context],base[authored|context])
        assert raw_oracle(z,ports)==z.size
        assert np.all(z>=stages['lower_m']) and np.all(z<=stages['upper_m'])
        shape=hypsometric_comparison(z,mask,(dy,dx),role='generated_measurement_support')
        if seed==cfg['seed']:
            assert np.array_equal(z,retained), 'Report integration changed heights'
            assert shape==state['shape_comparison']
            artifact=item(blob)
        else:
            path=a.out/f'seed_{seed}.npz'
            fields=dict(height_m=z,baseline_m=base,authored_fixed=authored,context_fixed=context,outlets=ports,
                        measurement_mask=mask,**stages)
            assert {k:str(v.dtype) for k,v in fields.items()}==NETWORK_FIELD_DTYPES
            np.savez_compressed(path,**fields);artifact=item(path)
            with np.load(path,allow_pickle=False) as f:
                assert np.array_equal(f['height_m'],z) and np.array_equal(f['measurement_mask'],mask)
        rows.append(dict(seed=seed,targets_frozen=True,referee=summary['metrics'],all_registered_ranges_met=gate['passed'],
            fixed_exact=True,raw_drainage_complete=True,limits_pass=True,historical_referee_identical=True,
            shape_comparison=shape,retained_fields=artifact))
        print(json.dumps(dict(seed=seed,raw_hi=shape['summaries']['raw']['all']['hi_p10_p50_p90'],
            detrended_hi=shape['summaries']['plane_removed']['all']['hi_p10_p50_p90'])),flush=True)
    for row in profile['code'].items():assert sha(a.root/row[0])==row[1]
    save(a.out/'REPORT.json',dict(passed=True,form=form,rows=rows,adapter_status=state['status'],
        adapter_checkpoint_resume_equal=True,adapter_heights_equal_direct_producer=True,
        targets=targets,ranges=cfg['ranges'],terrain_form_changed=False,registered_ranges_changed=False,
        real_terrain_attempt=False,review_layouts=0,scientific_acceptance=False,
        note='Same frozen four seeds and targets as ri16; new observable shape diagnostics, not retuning.'))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
