"""One fixed-incision joint-path proposal under both original stage references."""
import argparse,hashlib,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    from joint import propose
    from world_model import drainage_contracts as dc
    from diagnostics import summarize,sections
    def load(p):
        with np.load(p,allow_pickle=False) as f:return {k:f[k] for k in f.files}
    C=D.parent/'cg14/probe_r3/out';H=D.parent/'hg14';old=load(C/'FIELDS.npz');source=read(C/'REPORT.json');saved=load(H/'focused_r1/out/REFUSAL_INPUTS.npz')
    cfg=read(D.parent/'bf14/baseline_r1/out/CONFIG.json');focused=read(D/'focused_r1/out/TESTS.json');assert focused['passed'] and focused['prototype_sha256']==sha(D/'joint.py')
    for rel,digest in source['code'].items():assert sha(a.root/rel)==digest,rel
    base=old['baseline_m'];fixed=old['authored_fixed']|old['context_fixed'];ports=old['outlets'];cut=old['initial_m'].astype(float)-old['height_m'];budget=saved['down_m']
    assert np.all(cut>=0) and np.all(cut<=budget) and not cut[fixed].any()
    initialref=(base.astype(float)+old['requested_initial_delta_m']).astype(np.float32);initialref[fixed]=base[fixed];finalref=old['requested_carved_m']
    icap=source['generation']['initial_witness']['maximum_request_error_m'];fcap=source['generation']['witness']['maximum_request_error_m']
    ilower=np.maximum(saved['initial_physical_lower'].astype(float),initialref.astype(float)-icap)
    iupper=np.minimum(saved['initial_physical_upper'].astype(float),initialref.astype(float)+icap)
    lower,upper=dc._rounded_interval(np.maximum(ilower-cut,finalref.astype(float)-fcap),np.minimum(iupper-cut,finalref.astype(float)+fcap))
    lower[fixed]=upper[fixed]=base[fixed];assert np.all(lower<=upper)
    geometry={k[9:]:v for k,v in saved.items() if k.startswith('geometry_')}
    selected,(floor,r,drop),meta=propose(base,cut,lower,upper,ports,geometry,initialref,finalref,cfg['construction']['minimum_grade'])
    payload=dict(base=base,cut=cut,budget=budget,fixed=fixed,ports=ports,mask=old['measurement_mask'],initial_reference=initialref,final_reference=finalref,
        initial_physical_lower=saved['initial_physical_lower'],initial_physical_upper=saved['initial_physical_upper'],initial_lower=ilower,initial_upper=iupper,
        lower=lower,upper=upper,floor=floor.reshape(base.shape),floor_receiver=r.reshape(base.shape),floor_drop=drop.reshape(base.shape))
    report=dict(passed=True,cells=base.size,fixed_cells=int(fixed.sum()),code=source['code'],prototype_sha256=sha(D/'joint.py'),config_sha256=sha(D.parent/'bf14/baseline_r1/out/CONFIG.json'),
        original_fields_sha256=sha(C/'FIELDS.npz'),failed_inputs_sha256=sha(H/'focused_r1/out/REFUSAL_INPUTS.npz'),focused_sha256=sha(D/'focused_r1/out/TESTS.json'),
        construction=cfg['construction'],seed=cfg['seed'],ranges=cfg['ranges'],initial_cap_m=icap,final_cap_m=fcap,projection=meta,
        scientific_acceptance=False,production_adoption=False,real_terrain_attempt=False,original_references_controls_limits_unchanged=True)
    if selected is None:
        report.update(status='HELD_FIXED_INCISION_SHARED_FOREST_INFEASIBLE',blocked_cells=base.size-meta['complete_cells'],selected_pair=False,morphology_repair=False)
    else:
        payload.update({'selected_'+k:v for k,v in selected.items()});initial,final=selected['initial'],selected['final'];r=selected['receiver'].ravel();ids=np.flatnonzero(r>=0);parents=r[ids];h,w=base.shape
        dy=parents//w-ids//w;dx=parents%w-ids%w;g=[np.asarray(geometry[k],float).ravel()[ids] for k in ('gyy','gxy','gyx','gxx')]
        length=np.hypot(dy*g[0]+dx*g[2],dy*g[1]+dx*g[3])*1000;target=cfg['construction']['minimum_grade']*length
        basefall=base.ravel()[ids].astype(float)-base.ravel()[parents];ifall=initial.ravel()[ids].astype(float)-initial.ravel()[parents];ffall=final.ravel()[ids].astype(float)-final.ravel()[parents]
        di=np.where(basefall>0,np.minimum(target,.5*basefall),target);df=np.where(ifall>0,np.minimum(target,.5*ifall),target)
        def errors(z,ref):return dict(maximum_m=float(abs(z.astype(float)-ref).max()),sse=float(np.sum((z.astype(float)-ref)**2)))
        ie,fe=errors(initial,initialref),errors(final,finalref);oldie,oldfe=errors(old['initial_m'],initialref),errors(old['height_m'],finalref)
        checks=dict(initial_error=ie['maximum_m']<=icap,final_error=fe['maximum_m']<=fcap,initial_sse=ie['sse']<=oldie['sse'],final_sse=fe['sse']<=oldfe['sse'],
            initial_bounds=bool(np.all(initial>=ilower)&np.all(initial<=iupper)),fixed=bool(np.array_equal(initial[fixed],base[fixed]) and np.array_equal(final[fixed],base[fixed])),
            cut_exact=bool(np.array_equal(initial.astype(float)-final,cut)),cut_limit=bool(np.all(initial.astype(float)-final<=budget)),
            initial_edges=bool(np.all(ifall>=di)),final_edges=bool(np.all(ffall>=df)),represented_initial=meta['initial_exactly_representable'])
        initialdrops=np.zeros(base.size);finaldrops=np.zeros(base.size);initialdrops[ids]=di;finaldrops[ids]=df
        stages=dict(initial_witness_receiver=selected['receiver'],initial_witness_drop_m=initialdrops.reshape(base.shape),witness_receiver=selected['receiver'],witness_drop_m=finaldrops.reshape(base.shape),requested_carved_m=finalref)
        diagnostics=summarize(base,initialref,initial,final,stages,ports,old['measurement_mask'],geometry,cfg['frame'],cfg['ranges'])
        report.update(status='EXPERIMENTAL_PAIR_REQUIRES_ALL_GATES',selected_pair=True,checks=checks,initial_error=ie,final_error=fe,old_initial_error=oldie,old_final_error=oldfe,
            changed_initial_paths=int(np.count_nonzero(selected['receiver']!=old['initial_witness_receiver'])),changed_final_paths=int(np.count_nonzero(selected['receiver']!=old['witness_receiver'])),
            diagnostics=diagnostics,morphology_repair=bool(all(checks.values()) and diagnostics['phases']['final']['morphology']['passed']))
        save(a.out/'SECTIONS.json',sections(dict(baseline=base,request=initialref,initial=initial,final=final),geometry))
        report['sections_sha256']=sha(a.out/'SECTIONS.json')
    np.savez_compressed(a.out/'PAIRED.npz',**payload);report['arrays_sha256']=sha(a.out/'PAIRED.npz')
    save(a.out/'REPORT.json',report)
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
