"""rd15 probe: re-score hg14 under the comparator decision, then one physical-box headroom run of v147.

REUSE CHECK: bf14 frozen inputs/config and diagnostics.summarize; hg14 probe structure; cg14 historical
requests as comparators. Gates and rule are fixed in RUNBOOK.md before this run.
"""
import argparse,hashlib,json,math,sys,traceback
from pathlib import Path
from unittest.mock import patch
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent;E=D.parent
sys.path.insert(0,str(E/'bf14'));sys.path.insert(0,str(D))
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    import l3_plains_stage_v147 as producer
    from world_model import drainage_contracts as dc
    from world_model.tests.test_witness_construction import raw_oracle
    from world_model.district_descriptors_v5 import generated_metric_summary
    from world_model.district_carver import assess_generated_morphology
    from diagnostics import summarize,route_stats
    from prototype import guided,OBSERVATIONS
    def load(p):
        with np.load(p,allow_pickle=False) as f:return {k:f[k] for k in f.files}
    S=E/'bf14/baseline_r1/out';cfg=read(S/'CONFIG.json');assert sha(S/'INPUTS.npz')==cfg['inputs_sha256']
    code={rel:sha(a.root/rel) for rel in cfg['code']};rel147='v3_new_world/modeling/scripts/l3_plains_stage_v147.py';code[rel147]=sha(a.root/rel147)
    inp=load(S/'INPUTS.npz');base,authored,context,ports=(inp[k] for k in ('height_m','authored_fixed','context_fixed','outlets'));fixed=authored|context
    old=load(E/'cg14/probe_r3/out/FIELDS.npz');hg=load(E/'hg14/probe_r1/out/FIELDS.npz')
    assert sha(E/'hg14/probe_r1/out/FIELDS.npz')==read(E/'hg14/probe_r1/out/REPORT.json')['fields_sha256']
    _,geometry=producer.district_latlon_geometry(cfg['frame'],base.shape)
    distance=producer.district_control_distance(authored,context,cfg['frame']);mask=distance>=cfg['taper_m']
    taper=producer.smoothstep(np.clip(distance/cfg['taper_m'],0,1));c=cfg['construction'];t=cfg['targets']
    ilo,ihi=dc._rounded_interval(base.astype(float).ravel()-(c['max_initial_adjustment_m']*taper).ravel(),base.astype(float).ravel()+(c['max_initial_adjustment_m']*taper).ravel())
    cut_budget=(np.minimum(.55*t['relief_1km_mw_m'],c['max_cut_m'])*taper).ravel()
    iref=(base.astype(float)+old['requested_initial_delta_m']).astype(np.float32);iref[fixed]=base[fixed];fref=old['requested_carved_m']
    sse=lambda v,ref:math.fsum(((np.asarray(v,float)-np.asarray(ref,float))**2).ravel())
    budgets=dict(initial_sse=sse(old['initial_m'],iref),final_sse=sse(old['height_m'],fref),initial_max_m=66.17204284667969,final_max_m=16.56005859375)
    def morph(field):
        m=generated_metric_summary(np.asarray(field,np.float32),mask,cfg['frame'])
        g=assess_generated_morphology(m['metrics'],cfg['ranges'],complete_support=m['complete_contributor_support'])
        return dict(metrics={k:v for k,v in m['metrics'].items() if not isinstance(v,dict)},passed=g['passed'],failed=[k for k,v in g['comparisons'].items() if not v['inside']])
    def edges(height,receiver,drop):
        r=receiver.ravel();ids=np.flatnonzero(r>=0);return bool(np.all(height.ravel()[ids].astype(float)-height.ravel()[r[ids]]>=drop.ravel()[ids]))
    def score(f):
        I,F=f['initial_m'],f['height_m'];flo=dc._rounded_interval(I.astype(float).ravel()-cut_budget,I.astype(float).ravel())[0]
        m=morph(F);routes,_=route_stats(F,ports,mask,geometry)
        gates=dict(fixed_exact=bool(np.array_equal(I[fixed],base[fixed]) and np.array_equal(F[fixed],base[fixed])),
            initial_drains=raw_oracle(I,ports)==base.size,final_drains=raw_oracle(F,ports)==base.size,
            initial_within_adjustment_limit=bool(np.all(I.ravel()>=ilo)&np.all(I.ravel()<=ihi)),
            no_final_raises=bool(np.all(F<=I)),cut_within_limit=bool(np.all(F.ravel()>=flo)),
            initial_witness_edges=edges(I,f['initial_witness_receiver'],f['initial_witness_drop_m']),
            final_witness_edges=edges(F,f['witness_receiver'],f['witness_drop_m']),morphology=m['passed'])
        comparators=dict(initial_sse=sse(I,iref),initial_max_m=float(abs(I.astype(float)-iref).max()),final_sse=sse(F,fref),final_max_m=float(abs(F.astype(float)-fref).max()))
        comparators['within_original_budgets']={k:comparators[k]<=budgets[k] for k in budgets}
        return dict(gates=gates,all_gates_pass=all(gates.values()),final_morphology=m,initial_morphology=morph(I),requested_carved_morphology=morph(f['requested_carved_m']),
            comparators=comparators,maximum_cut_m=float((I.astype(float)-F).max()),maximum_initial_adjustment_m=float(abs(I.astype(float)-base).max()),
            final_minus_base=dict(mean_measured_m=float((F.astype(float)-base)[mask].mean()),minimum_m=float((F.astype(float)-base).min())),
            raw_run_length_m=routes['run_length_m'],southeast_fraction=routes['southeast_fraction'])
    rescored=score(hg)
    with patch.object(dc,'project_requested',side_effect=guided):
        final,stages,generation=producer.carve_reference_district_feasible(base,authored,context,ports,t,seed=cfg['seed'],
            enabled=True,metric_frame=cfg['frame'],taper_m=cfg['taper_m'],construction=c)
    assert np.array_equal(stages['requested_initial_delta_m'],old['requested_initial_delta_m']) and len(OBSERVATIONS)==2 and not any(o['null'] for o in OBSERVATIONS)
    fields=dict(baseline_m=base,height_m=final,measurement_mask=mask,authored_fixed=authored,context_fixed=context,outlets=ports,**stages)
    np.savez_compressed(a.out/'FIELDS.npz',**fields)
    np.savez_compressed(a.out/'GUIDANCE.npz',**{s+'_'+k:o[k] for s,o in zip(('initial','final'),OBSERVATIONS) for k in ('floor','ceiling','guidance','physical_lower','physical_upper','original_request')})
    new=score(fields);diagnostics=summarize(base,iref,stages['initial_m'],final,stages,ports,mask,geometry,cfg['frame'],cfg['ranges'])
    band={}
    for s,o in zip(('initial','final'),OBSERVATIONS):
        w=(o['ceiling'].astype(float)-o['floor'])[mask];pw=(o['physical_upper'].astype(float)-o['physical_lower'])[mask]
        band[s]=dict(mean_guidance_band_m=float(w.mean()),median_guidance_band_m=float(np.median(w)),mean_physical_band_m=float(pw.mean()),
            band_share_of_physical=float(w.mean()/pw.mean()),q_below_zero_cells=o['q_below_zero'],q_above_one_cells=o['q_above_one'],free_cells=o['free_cells'],
            mean_floor_minus_physical_lower_m=float((o['floor'].astype(float)-o['physical_lower'])[mask].mean()))
    for rel,digest in code.items():assert sha(a.root/rel)==digest,rel
    save(a.out/'REPORT.json',dict(passed=True,cells=base.size,fixed_cells=int(fixed.sum()),measured_cells=int(mask.sum()),seed=cfg['seed'],ranges=cfg['ranges'],targets=t,construction=c,
        decision='Author 2026-11-15: "Yes, comparator". Original-request error is reported, not gated, on this fixture.',budgets=budgets,
        hg14_probe_r1_rescored=rescored,rd15_physical_headroom=new,band=band,generation=generation,diagnostics=diagnostics,
        hg14_heights_equal_rd15=dict(initial=bool(np.array_equal(hg['initial_m'],stages['initial_m'])),final=bool(np.array_equal(hg['height_m'],final))),
        code=code,prototype_sha256=sha(D/'prototype.py'),runbook_sha256=sha(D/'RUNBOOK.md'),fields_sha256=sha(a.out/'FIELDS.npz'),guidance_sha256=sha(a.out/'GUIDANCE.npz'),
        production_code_changed=False,production_adoption=False,scientific_acceptance=False,real_terrain_attempt=False,
        scope='Temporary manufactured fixture experiment. Transfer cases not rerun; portability not claimed.'))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
