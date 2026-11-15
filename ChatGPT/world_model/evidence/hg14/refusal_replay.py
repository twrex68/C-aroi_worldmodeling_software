"""Enforce the frozen complete-stage obligations before guidance, no retuning."""
import argparse,hashlib,json,traceback
from pathlib import Path
from unittest.mock import patch
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    import l3_plains_stage_v147 as producer
    from world_model import drainage_contracts as dc
    from strict_prototype import project
    from diagnostics import summarize,sections
    B=D.parent/'bf14/baseline_r1/out';C=D.parent/'cg14/probe_r3/out';config=read(B/'CONFIG.json');prior=read(C/'REPORT.json')
    assert sha(C/'FIELDS.npz')==prior['fields_sha256']
    for rel,digest in prior['code'].items():assert sha(a.root/rel)==digest,rel
    with np.load(C/'FIELDS.npz',allow_pickle=False) as f:old={k:f[k] for k in f.files}
    base,authored,context,ports,mask=[old[k] for k in ('baseline_m','authored_fixed','context_fixed','outlets','measurement_mask')];fixed=authored|context
    taper=producer.smoothstep(np.clip(producer.district_control_distance(authored,context,config['frame'])/config['taper_m'],0,1))
    init_budget=config['construction']['max_initial_adjustment_m']*taper
    cut_budget=min(.55*config['targets']['relief_1km_mw_m'],config['construction']['max_cut_m'])*taper
    init_ref=(base.astype(float)+old['requested_initial_delta_m']).astype(np.float32);init_ref[fixed]=base[fixed]
    cut_ref=old['requested_carved_m'];init_cap=prior['generation']['initial_witness']['maximum_request_error_m'];cut_cap=prior['generation']['witness']['maximum_request_error_m']
    final_lo=np.maximum(old['initial_m'].astype(float)-cut_budget,cut_ref.astype(float)-cut_cap)
    final_hi=np.minimum(old['initial_m'].astype(float),cut_ref.astype(float)+cut_cap)
    final_lo[fixed]=final_hi[fixed]=base[fixed]
    # Necessary look-ahead: a later cut-only stage must land in [final_lo,final_hi]
    # without spending more than cut_budget. No bound is relaxed or tuned.
    initial_lo=np.maximum(base.astype(float)-init_budget,final_lo)
    initial_hi=np.minimum(base.astype(float)+init_budget,final_hi+cut_budget)
    initial_lo[fixed]=initial_hi[fixed]=base[fixed]
    observations=[]
    def bounded(origin,desired,fixed,ports,geometry,**kw):
        index=len(observations);reference=init_ref if index==0 else cut_ref
        lo,hi=(initial_lo,initial_hi) if index==0 else (final_lo,final_hi)
        try:
            result,observation=project(origin,desired,fixed,ports,geometry,reference=reference,error_cap_m=init_cap if index==0 else cut_cap,
                obligation_lower=lo,obligation_upper=hi,**kw)
        except ValueError:
            assert index==1
            # Preserve the exact failed call and already selected initialization.
            payload=dict(origin=origin,desired=desired,fixed=fixed,ports=ports,reference=reference,
                obligation_lower=lo,obligation_upper=hi,down_m=np.broadcast_to(kw['down_m'],origin.shape),
                up_m=np.broadcast_to(kw['up_m'],origin.shape),immutable_final_lower=final_lo,immutable_final_upper=final_hi,
                lookahead_initial_lower=initial_lo,lookahead_initial_upper=initial_hi)
            payload.update({'geometry_'+k:v for k,v in geometry.items()})
            payload.update({'initial_'+k:v for k,v in observations[0][0].items()})
            np.savez_compressed(a.out/'REFUSAL_INPUTS.npz',**payload)
            save(a.out/'INITIAL_METADATA.json',observations[0][1])
            raise
        observations.append((observation,result[5]));return result
    try:
        with patch.object(dc,'project_requested',side_effect=bounded):
            final,stages,generation=producer.carve_reference_district_feasible(base,authored,context,ports,config['targets'],seed=config['seed'],enabled=True,
                metric_frame=config['frame'],taper_m=config['taper_m'],construction=config['construction'])
    except ValueError as exc:
        save(a.out/'REFUSAL.json',dict(status='HELD_ORIGINAL_OBLIGATIONS_INFEASIBLE',reason=str(exc),completed_projections=len(observations),original_controls_limits_ranges_unchanged=True))
        expected=read(D/'probe_r2/out/REFUSAL.json')
        assert read(a.out/'REFUSAL.json')==expected
        save(a.out/'REPLAY.json',dict(passed=True,refusal_exact=True,source_refusal_sha256=sha(D/'probe_r2/out/REFUSAL.json'),
            failed_inputs_sha256=sha(a.out/'REFUSAL_INPUTS.npz'),initial_metadata_sha256=sha(a.out/'INITIAL_METADATA.json'),method_unchanged=True))
        raise SystemExit(0)
    assert len(observations)==2 and np.array_equal(stages['requested_initial_delta_m'],old['requested_initial_delta_m'])
    assert np.all(final>=final_lo) and np.all(final<=final_hi) and np.array_equal(final[fixed],base[fixed])
    _,geometry=producer.district_latlon_geometry(config['frame'],base.shape)
    diagnostics=summarize(base,init_ref,stages['initial_m'],final,stages,ports,mask,geometry,config['frame'],config['ranges'])
    np.savez_compressed(a.out/'FIELDS.npz',baseline_m=base,height_m=final,measurement_mask=mask,authored_fixed=authored,context_fixed=context,outlets=ports,**stages)
    payload={};rows=[]
    for label,(observation,meta) in zip(('initial','final'),observations):
        payload.update({label+'_'+k:v for k,v in observation.items()});rows.append(dict(stage=label,metadata=meta))
    payload.update(immutable_final_lower=final_lo,immutable_final_upper=final_hi,lookahead_initial_lower=initial_lo,lookahead_initial_upper=initial_hi)
    np.savez_compressed(a.out/'PROJECTIONS.npz',**payload)
    save(a.out/'SECTIONS.json',sections(dict(baseline=base,request=init_ref,initial=stages['initial_m'],final=final),geometry))
    report=dict(passed=True,producer='v147 experimental strict headroom guidance',code=prior['code'],prototype_sha256=sha(D/'strict_prototype.py'),
        config_sha256=sha(B/'CONFIG.json'),fields_sha256=sha(a.out/'FIELDS.npz'),projections_sha256=sha(a.out/'PROJECTIONS.npz'),sections_sha256=sha(a.out/'SECTIONS.json'),
        generation=generation,diagnostics=diagnostics,projection_rows=rows,cells=base.size,fixed_cells=int(fixed.sum()),seed=config['seed'],ranges=config['ranges'],
        frozen_reference_checks=dict(initial_request_bit_exact=True,initial_cap_m=init_cap,initial_cap_pass=generation['initial_witness']['frozen_reference_maximum_error_m']<=init_cap,
            historical_cut_error_m=float(np.max(abs(final.astype(float)-cut_ref))),historical_cut_cap_m=cut_cap,historical_cut_cap_pass=True,
            frozen_final_physical_box_pass=True,generated_cut_request_matches_history=bool(np.array_equal(stages['requested_carved_m'],cut_ref))),
        scientific_acceptance=False,real_terrain_attempt=False,production_code_changed=False,visual_identity_claimed=False,production_adoption=False,
        morphology_ranges_met=diagnostics['phases']['final']['morphology']['passed'])
    for rel,digest in prior['code'].items():assert sha(a.root/rel)==digest,rel
    save(a.out/'REPORT.json',report)
except SystemExit as exc:
    if exc.code:raise
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
