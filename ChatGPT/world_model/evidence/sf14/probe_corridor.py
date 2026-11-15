"""Try one certificate-preserving local proposal through the existing producer."""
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
    from shared_corridor import corridor
    from shared_segment import pair_check
    from diagnostics import summarize,sections
    original=dc.project_requested
    def load(p):
        with np.load(p,allow_pickle=False) as f:return {k:f[k] for k in f.files}
    C=D.parent/'cg14/probe_r3/out';H=D.parent/'hg14';old=load(C/'FIELDS.npz');saved=load(H/'focused_r1/out/REFUSAL_INPUTS.npz')
    report=read(C/'REPORT.json');cfg=read(D.parent/'bf14/baseline_r1/out/CONFIG.json')
    for rel,digest in report['code'].items():assert sha(a.root/rel)==digest,rel
    fixed=saved['fixed'];ports=saved['ports'];base=old['baseline_m'];initial=old['initial_m'];final=old['height_m'];shape=base.shape
    reference=(base.astype(float)+old['requested_initial_delta_m']).astype(np.float32);reference[fixed]=base[fixed]
    initial_cap=report['generation']['initial_witness']['maximum_request_error_m'];final_cap=report['generation']['witness']['maximum_request_error_m']
    rawlo,rawhi=dc._rounded_interval(np.maximum(saved['initial_physical_lower'].astype(float),reference.astype(float)-initial_cap),np.minimum(saved['initial_physical_upper'].astype(float),reference.astype(float)+initial_cap))
    ri=old['initial_witness_receiver'];di=old['initial_witness_drop_m'];rf=old['witness_receiver'];ids=np.flatnonzero(rf.ravel()>=0);parents=rf.ravel()[ids];w=shape[1]
    dy=parents//w-ids//w;dx=parents%w-ids%w;g=[np.asarray(saved['geometry_'+k],float).ravel()[ids] for k in ('gyy','gxy','gyx','gxx')]
    target=np.zeros(base.size);target[ids]=.005*np.hypot(dy*g[0]+dx*g[2],dy*g[1]+dx*g[3])*1000;target=target.reshape(shape)
    lo,hi,meta=corridor(initial,final,rawlo,rawhi,saved['down_m'],ri,di,rf,target,fixed)
    candidate=np.clip(reference,lo,hi);pair=pair_check(candidate,final,rawlo,rawhi,saved['down_m'],ri,di,rf,target,reference,initial_cap,fixed,base);assert pair['passed']
    sse=lambda v,r:float(np.sum((v.astype(float)-r)**2))
    old_initial_sse=sse(initial,reference);new_initial_sse=sse(candidate,reference);assert new_initial_sse<=old_initial_sse
    called=[];final_trial={};final_reference=old['requested_carved_m'];old_final_sse=sse(final,final_reference)
    def guided(origin,wish,locked,outlets,geometry,**kw):
        if not called:
            called.append('initial');assert np.array_equal(origin,base)
            rounded=np.asarray(wish,np.float32).copy();rounded[fixed]=base[fixed];assert np.array_equal(rounded,reference)
            info=dict(report['generation']['initial_witness']);info.update(maximum_request_error_m=float(abs(candidate.astype(float)-reference).max()),guidance_final_sse=new_initial_sse,
                guidance_selected='experimental_shared_certificate_corridor',selection_objective='pointwise original-request fit inside shared feasibility corridor',production_adoption=False)
            return candidate,lo,hi,ri.ravel(),di.ravel(),info
        assert called==['initial'];called.append('final');assert np.array_equal(origin,candidate)
        trial=original(origin,final_reference,locked,outlets,geometry,**kw)
        trial_sse=sse(trial[0],final_reference);trial_error=float(abs(trial[0].astype(float)-final_reference).max())
        accepted=trial_sse<=old_final_sse and trial_error<=final_cap
        final_trial.update(trial_sse=trial_sse,old_final_sse=old_final_sse,trial_error=trial_error,old_final_cap=final_cap,accepted=accepted,
            new_dissection_request_matches_historical=bool(np.array_equal(wish,final_reference)),error_reference='unchanged frozen historical final request')
        if accepted:return trial
        # Preserve the already proved pair; do not adopt a worse final objective.
        lower,upper=dc._rounded_interval(np.maximum(origin.astype(float)-saved['down_m'],final_reference.astype(float)-final_cap),np.minimum(origin.astype(float),final_reference.astype(float)+final_cap))
        lower[fixed]=upper[fixed]=base[fixed]
        drops=np.zeros(base.size);drops[pair['final_edge_ids']]=pair['final_required_drop'];order=np.argsort(-final.ravel(),kind='stable')
        lower,upper=dc._close_witness_intervals(lower.ravel(),upper.ravel(),rf.ravel(),order,drops)
        assert np.all(final.ravel()>=lower) and np.all(final.ravel()<=upper)
        info=dict(trial[5]);info.update(maximum_request_error_m=final_cap,guidance_final_sse=old_final_sse,guidance_selected='retained_shared_final_certificate',production_adoption=False)
        return final,lower.reshape(shape),upper.reshape(shape),rf.ravel(),drops,info
    with patch.object(dc,'project_requested',side_effect=guided):
        result,stages,generation=producer.carve_reference_district_feasible(base,old['authored_fixed'],old['context_fixed'],ports,cfg['targets'],seed=cfg['seed'],enabled=True,metric_frame=cfg['frame'],taper_m=cfg['taper_m'],construction=cfg['construction'])
    _,geometry=producer.district_latlon_geometry(cfg['frame'],shape)
    diagnostics=summarize(base,reference,candidate,result,stages,ports,old['measurement_mask'],geometry,cfg['frame'],cfg['ranges'])
    assert np.array_equal(stages['requested_initial_delta_m'],old['requested_initial_delta_m'])
    np.savez_compressed(a.out/'FIELDS.npz',baseline_m=base,height_m=result,measurement_mask=old['measurement_mask'],authored_fixed=old['authored_fixed'],context_fixed=old['context_fixed'],outlets=ports,**stages)
    np.savez_compressed(a.out/'CERTIFICATE.npz',old_initial=initial,old_final=final,original_initial_reference=reference,original_final_reference=final_reference,
        original_lower=rawlo,original_upper=rawhi,corridor_lower=lo,corridor_upper=hi,initial_receiver=ri,initial_drop=di,final_receiver=rf,metric_target=target,cut=saved['down_m'])
    save(a.out/'SECTIONS.json',sections(dict(baseline=base,request=reference,initial=candidate,final=result),geometry))
    save(a.out/'REPORT.json',dict(passed=True,producer='v147 experimental shared-certificate corridor',code=report['code'],config_sha256=sha(D.parent/'bf14/baseline_r1/out/CONFIG.json'),
        fields_sha256=sha(a.out/'FIELDS.npz'),certificate_sha256=sha(a.out/'CERTIFICATE.npz'),sections_sha256=sha(a.out/'SECTIONS.json'),
        generation=generation,diagnostics=diagnostics,shared_corridor=meta,old_initial_sse=old_initial_sse,new_initial_sse=new_initial_sse,
        changed_initial_cells=int(np.count_nonzero(candidate!=initial)),changed_final_cells=int(np.count_nonzero(result!=final)),final_trial=final_trial,
        historical_initial_cap_m=initial_cap,historical_final_cap_m=final_cap,initial_original_max_error_m=float(abs(candidate.astype(float)-reference).max()),
        final_original_max_error_m=float(abs(result.astype(float)-final_reference).max()),final_original_sse=sse(result,final_reference),
        morphology_ranges_met=diagnostics['phases']['final']['morphology']['passed'],cells=base.size,fixed_cells=int(fixed.sum()),seed=cfg['seed'],ranges=cfg['ranges'],
        production_adoption=False,scientific_acceptance=False,real_terrain_attempt=False,visual_identity_claimed=False))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
