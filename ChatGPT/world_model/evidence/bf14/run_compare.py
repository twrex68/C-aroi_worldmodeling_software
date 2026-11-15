"""Test actual v146 on the checksum-frozen v145 failure fixture."""
import argparse,hashlib,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for key in ('root','work','out'):p.add_argument('--'+key,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    import l3_plains_stage_v146 as producer
    from diagnostics import summarize,sections
    source=D/'baseline_r1/out';config=read(source/'CONFIG.json');prior=read(source/'REPORT.json')
    assert prior['passed'] and prior['old_below_range_slope_and_hurst']
    assert sha(source/'CONFIG.json')==prior['config_sha256']
    assert sha(source/'INPUTS.npz')==config['inputs_sha256']
    assert sha(source/'FIELDS.npz')==prior['fields_sha256']
    assert sha(D/'FIXTURE_DESIGN.md')==config['design_sha256']
    for rel,digest in config['code'].items():assert sha(a.root/rel)==digest
    # Freeze the demonstrated old failure before executing the new version.
    save(a.out/'COMPARISON_INPUTS.json',dict(config_sha256=sha(source/'CONFIG.json'),
        inputs_sha256=sha(source/'INPUTS.npz'),old_fields_sha256=sha(source/'FIELDS.npz'),
        old_report_sha256=sha(source/'REPORT.json'),diagnostics_sha256=sha(D/'diagnostics.py'),
        reproduction='Same below-range median slope/Hurst, predominantly southeast initial witnesses, near-binding half-baseline drops and kilometre-long straight raw drainage.',
        limitation='Stronger analytical failure, not exact numerical or visual identity with the saved real frame.',
        controls_targets_seed_bounds_ranges_unchanged=True))
    with np.load(source/'INPUTS.npz',allow_pickle=False) as data:
        base,authored,context,ports=[data[k] for k in ('height_m','authored_fixed','context_fixed','outlets')]
    final,stages,generation=producer.carve_reference_district_feasible(base,authored,context,ports,config['targets'],
        seed=config['seed'],enabled=True,metric_frame=config['frame'],taper_m=config['taper_m'],construction=config['construction'])
    _,geometry=producer.district_latlon_geometry(config['frame'],base.shape)
    mask=producer.district_control_distance(authored,context,config['frame'])>=config['taper_m']
    request=(base.astype(float)+stages['requested_initial_delta_m']).astype(np.float32);request[authored|context]=base[authored|context]
    with np.load(source/'FIELDS.npz',allow_pickle=False) as old:
        assert np.array_equal(old['requested_initial_delta_m'],stages['requested_initial_delta_m'])
        assert np.array_equal(old['measurement_mask'],mask)
        wish=request.astype(float)
        old_initial_sse=float(np.sum((old['initial_m'].astype(float)-wish)**2))
        new_initial_sse=float(np.sum((stages['initial_m'].astype(float)-wish)**2))
        changed_initial=int(np.count_nonzero(old['initial_m']!=stages['initial_m']))
        changed_final=int(np.count_nonzero(old['height_m']!=final))
    np.savez_compressed(a.out/'FIELDS.npz',baseline_m=base,height_m=final,measurement_mask=mask,
        authored_fixed=authored,context_fixed=context,outlets=ports,**stages)
    diagnostics=summarize(base,request,stages['initial_m'],final,stages,ports,mask,geometry,config['frame'],config['ranges'])
    save(a.out/'SECTIONS.json',sections(dict(baseline=base,request=request,initial=stages['initial_m'],final=final),geometry))
    comparison=dict(old_initial_sse=old_initial_sse,new_initial_sse=new_initial_sse,
        initial_sse_fraction_reduction=1-new_initial_sse/old_initial_sse,
        changed_initial_cells=changed_initial,changed_final_cells=changed_final,
        requested_initial_field_identical=True,controls_targets_seed_bounds_ranges_unchanged=True)
    report=dict(passed=True,producer='v146',cells=base.size,fixed_cells=int((authored|context).sum()),
        config_sha256=sha(source/'CONFIG.json'),comparison_inputs_sha256=sha(a.out/'COMPARISON_INPUTS.json'),
        fields_sha256=sha(a.out/'FIELDS.npz'),sections_sha256=sha(a.out/'SECTIONS.json'),
        generation=generation,diagnostics=diagnostics,comparison=comparison,
        morphology_ranges_met=diagnostics['phases']['final']['morphology']['passed'],
        scientific_acceptance=False,real_terrain_attempt=False,visual_identity_claimed=False,
        limitation=prior['limitation'])
    for rel,digest in config['code'].items():assert sha(a.root/rel)==digest
    save(a.out/'REPORT.json',report)
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
