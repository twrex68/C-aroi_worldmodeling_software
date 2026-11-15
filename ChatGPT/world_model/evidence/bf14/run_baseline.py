"""Freeze one measured analytical failure fixture and run v145 first."""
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
    import cearoi_metric_v1 as metric
    import l3_plains_stage_v145 as producer
    from world_model.district_carver import condition_targets,GUIDED_CODE_PATHS
    from diagnostics import summarize,sections
    measured=read(D/'inspect_r1/out/SUMMARY.json');assert measured['passed'] and len(measured['interior_authored'])==1
    prior_profile_path=a.root/'ChatGPT/world_model/evidence/il14/preflight_r1/out/PROFILE.json'
    prior=read(prior_profile_path);descriptor_path=a.root/prior['inputs']['measurements']['path']
    assert sha(descriptor_path)==prior['inputs']['measurements']['sha256']
    targets,mixture=condition_targets(read(descriptor_path),prior['seed'])
    h,w=511,347;frame=dict(prior['metric_frame'],H=h,W=w)
    point=measured['interior_authored'][0];ay=int(round(point['fraction_y']*(h-1)));ax=int(round(point['fraction_x']*(w-1)))
    north=frame['dlat_deg']*metric.KM_PER_DEG*1000.
    east=frame['dlon_deg']*metric.KM_PER_DEG*1000.*np.cos(np.radians(frame['lat_n']-(ay+.5)*frame['dlat_deg']))
    gy=measured['gradient_quantiles']['south_gradient']['0.5'];gx=measured['gradient_quantiles']['east_gradient']['0.5']
    y,x=np.mgrid[:h,:w]
    base=(point['height_m']+gy*(y-ay)*north+gx*(x-ax)*east).astype(np.float32)
    context=(y<21)|(y>=h-21)|(x<21)|(x>=w-21)
    authored=np.zeros((h,w),bool);authored[ay,ax]=True;ports=(y==h-1)|(x==w-1)
    assert base[ay,ax]==point['height_m']
    np.savez_compressed(a.out/'INPUTS.npz',height_m=base,authored_fixed=authored,context_fixed=context,outlets=ports)
    config=dict(frame=frame,seed=prior['seed'],targets=targets,ranges=mixture['comparison_ranges'],taper_m=prior['context_taper_m'],
        construction={k:v for k,v in prior['connectivity'].items() if k!='method'},anchor_yx=[ay,ax],collar_cells=21,
        source_profile_sha256=sha(prior_profile_path),inspection_sha256=sha(D/'inspect_r1/out/SUMMARY.json'),
        inputs_sha256=sha(a.out/'INPUTS.npz'),design_sha256=sha(D/'FIXTURE_DESIGN.md'),
        code={rel:sha(a.root/rel) for rel in GUIDED_CODE_PATHS})
    save(a.out/'CONFIG.json',config)
    final,stages,generation=producer.carve_reference_district_feasible(base,authored,context,ports,targets,
        seed=config['seed'],enabled=True,metric_frame=frame,taper_m=config['taper_m'],construction=config['construction'])
    _,geometry=producer.district_latlon_geometry(frame,base.shape)
    mask=producer.district_control_distance(authored,context,frame)>=config['taper_m']
    request=(base.astype(float)+stages['requested_initial_delta_m']).astype(np.float32);request[authored|context]=base[authored|context]
    fields=dict(baseline_m=base,height_m=final,measurement_mask=mask,authored_fixed=authored,context_fixed=context,outlets=ports,**stages)
    np.savez_compressed(a.out/'FIELDS.npz',**fields)
    diagnostics=summarize(base,request,stages['initial_m'],final,stages,ports,mask,geometry,frame,config['ranges'])
    save(a.out/'SECTIONS.json',sections(dict(baseline=base,request=request,initial=stages['initial_m'],final=final),geometry))
    phases=diagnostics['phases'];iw=diagnostics['initial_witness']
    old_scalar_failure=all(not phases[phase]['morphology']['comparisons'][key]['inside'] and
        phases[phase]['measurements']['metrics'][key]<config['ranges'][key][0]
        for phase in ('initial','final') for key in ('slope_p50_deg','structure_hurst'))
    report=dict(passed=True,producer='v145',cells=base.size,fixed_cells=int((authored|context).sum()),
        config_sha256=sha(a.out/'CONFIG.json'),fields_sha256=sha(a.out/'FIELDS.npz'),sections_sha256=sha(a.out/'SECTIONS.json'),
        generation=generation,diagnostics=diagnostics,old_below_range_slope_and_hurst=old_scalar_failure,
        scientific_acceptance=False,real_terrain_attempt=False,visual_identity_claimed=False,
        limitation='Analytical shallow plane with measured datum/gradients/anchor fractions; domain, curvature and receiving pattern differ from the real frame.')
    for rel,digest in config['code'].items():assert sha(a.root/rel)==digest
    save(a.out/'REPORT.json',report)
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
