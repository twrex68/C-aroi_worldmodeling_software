"""Read back the opt-in adapter result against the frozen small prototype."""
import argparse,hashlib,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for key in ('root','work','out'):p.add_argument('--'+key,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
try:
    import numpy as np
    from world_model.district_carver import execute,GUIDED_CODE_PATHS
    source_dir=Path(__file__).resolve().parent/'probe_r3/out'
    probe=read(source_dir/'REPORT.json');assert sha(source_dir/'ARRAYS.npz')==probe['arrays_sha256']
    old_profile=read(a.root/'ChatGPT/world_model/evidence/il14/preflight_r1/out/PROFILE.json')
    guided=next(row for row in probe['component'] if row['id']=='guided')
    with np.load(source_dir/'ARRAYS.npz',allow_pickle=False) as fields:
        np.savez(a.out/'CONTROLS.npz',height_m=fields['guided_baseline'],authored_fixed=fields['guided_authored'],
                 context_fixed=fields['guided_context'],outlets=fields['guided_ports'])
    identity=lambda p:dict(path=p.relative_to(a.root).as_posix(),sha256=sha(p))
    profile=dict(schema='district-carver-component-v3',generation_id='temporary-guided-fixture-20261114',world_id='cearoi',
        inputs=dict(old_profile['inputs'],terrain=identity(a.out/'CONTROLS.npz')),
        code={rel:sha(a.root/rel) for rel in GUIDED_CODE_PATHS},spacing_m=50.,height_datum='manufactured fixture',
        metric_frame=guided['frame'],control_role='manufactured_component_fixture',seed=guided['seed'],
        context_taper_m=guided['taper_m'],required_connections=[],
        connectivity=dict(method='request_guided_witness',**guided['construction']))
    (a.out/'PROFILE.json').write_text(json.dumps(profile,indent=2)+'\n',encoding='utf-8')
    result=execute(a.out/'PROFILE.json',a.root,a.out/'component')
    resumed=execute(a.out/'PROFILE.json',a.root,a.out/'component',resume=True);assert result==resumed
    commit=read(a.out/'component/journal/commit-000001.json')
    blob=a.out/'component/journal'/commit['blob']['path'];assert sha(blob)==commit['blob']['sha256']
    mapping=dict(height_m='height',baseline_m='baseline',authored_fixed='authored',context_fixed='context',
                 outlets='ports',measurement_mask='support')
    with np.load(blob,allow_pickle=False) as current,np.load(source_dir/'ARRAYS.npz',allow_pickle=False) as prior:
        assert len(current.files)==22
        for name in current.files:np.testing.assert_array_equal(current[name],prior['guided_'+mapping.get(name,name)])
        fields_match=list(current.files)
    assert result['generation']['component_drainage_pass'] and result['all_reference_ranges_met']
    assert not result['scientific_acceptance'] and not result['novelty_qualified']
    assert result['mixture']['comparison_ranges']=={key:value['bounds'] for key,value in guided['morphology_gate']['comparisons'].items()}
    report=dict(passed=True,retained_fields_match_prototype=fields_match,cells=guided['cells'],
        checkpoint_sha256=sha(blob),profile_sha256=sha(a.out/'PROFILE.json'),resume_identical=True,
        morphology_gate=result['morphology_gate'],initial_guidance=result['generation']['initial_witness'],
        final_guidance=result['generation']['witness'],real_terrain_attempt=False,scientific_acceptance=False,
        limitation='Both old and new recipes pass the scalar ranges on this manufactured frame. This does not reproduce or resolve the held real morphology.')
    (a.out/'VERIFY.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
