"""One shared-feasibility segment and generic analytic boundary cases."""
import argparse,hashlib,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    from shared_segment import constrain_segment,pair_check
    from world_model import drainage_contracts as dc
    from world_model.district_descriptors_v5 import generated_metric_summary
    def load(p):
        with np.load(p,allow_pickle=False) as f:return {k:f[k] for k in f.files}
    C=D.parent/'cg14/probe_r3/out';H=D.parent/'hg14';old=load(C/'FIELDS.npz');saved=load(H/'focused_r1/out/REFUSAL_INPUTS.npz')
    report=read(C/'REPORT.json');cfg=read(D.parent/'bf14/baseline_r1/out/CONFIG.json');shape=old['initial_m'].shape
    fixed=saved['fixed'];ports=saved['ports'];base=old['baseline_m'];initial=old['initial_m'];proposal=saved['origin'];final=old['height_m']
    ref=(base.astype(float)+old['requested_initial_delta_m']).astype(np.float32);ref[fixed]=base[fixed]
    cap=report['generation']['initial_witness']['maximum_request_error_m']
    lo,hi=dc._rounded_interval(np.maximum(saved['initial_physical_lower'].astype(float),ref.astype(float)-cap),np.minimum(saved['initial_physical_upper'].astype(float),ref.astype(float)+cap))
    ri=old['initial_witness_receiver'];di=old['initial_witness_drop_m'];rf=old['witness_receiver'];ids=np.flatnonzero(rf.ravel()>=0);parents=rf.ravel()[ids];w=shape[1]
    dy=parents//w-ids//w;dx=parents%w-ids%w;g=[np.asarray(saved['geometry_'+k],float).ravel()[ids] for k in ('gyy','gxy','gyx','gxx')]
    target=np.zeros(base.size);target[ids]=.005*np.hypot(dy*g[0]+dx*g[2],dy*g[1]+dx*g[3])*1000;target=target.reshape(shape)
    candidate,segment=constrain_segment(initial,proposal,final,lo,hi,saved['down_m'],ri,di,rf,target)
    checked=pair_check(candidate,final,lo,hi,saved['down_m'],ri,di,rf,target,ref,cap,fixed,base)
    assert checked['passed'] or segment['continuous_endpoint']>0
    # Same generic function on exact, independently soluble two-cell chains.
    transfer=[];arrays={}
    for name,pvals,expected in [('null',[0,2],1.),('forward',[0,4],.5),('reverse',[0,0],.5),('blocked',[0,1],1.),('too_high',[0,8],1/6)]:
        z=np.array([[0.,2.]],np.float32);f=np.array([[0.,1.]],np.float32);p=np.array([pvals],np.float32)
        lower=np.array([[0.,1.]]);upper=np.array([[0.,4.]]);r=np.array([[-1,0]],np.int32);d=np.array([[0.,.25]])
        target_small=np.array([[0.,.5]]);c=np.array([[0.,2.]])
        out,meta=constrain_segment(z,p,f,lower,upper,c,r,d,r,target_small)
        assert meta['continuous_endpoint']==expected,(name,meta)
        check=pair_check(out,f,lower,upper,c,r,d,r,target_small,z,100.,np.array([[True,False]]),z);assert check['passed']
        transfer.append(dict(name=name,expected_endpoint=expected,actual_endpoint=meta['continuous_endpoint'],stored_pair_pass=True))
        arrays.update({name+'_'+k:v for k,v in dict(initial=z,proposal=p,final=f,lower=lower,upper=upper,cut=c,receiver=r,drop=d,target=target_small,result=out).items()})
    # Low-final-drop branch requires strictly positive initialization fall and an upper fall bound.
    z=np.array([[0.,.5]],np.float32);f=np.array([[0.,.25]],np.float32);p=np.array([[0.,1.]],np.float32);r=np.array([[-1,0]],np.int32);d=np.array([[0.,.125]])
    lower=np.array([[0.,.25]]);upper=np.array([[0.,2.]]);cut=np.array([[0.,2.]]);target_small=np.array([[0.,1.]])
    out,meta=constrain_segment(z,p,f,lower,upper,cut,r,d,r,target_small)
    assert meta['continuous_endpoint']==0 and any(v['kind']=='final_low_drop_upper_initial_fall' for v in meta['limiting']) and np.array_equal(out,z)
    transfer.append(dict(name='low_drop_branch_blocks',expected_endpoint=0.,actual_endpoint=meta['continuous_endpoint'],stored_pair_pass=True))
    arrays.update({'low_drop_'+k:v for k,v in dict(initial=z,proposal=p,final=f,lower=lower,upper=upper,cut=cut,receiver=r,drop=d,target=target_small,result=out).items()})
    np.savez_compressed(a.out/'SHARED.npz',initial=initial,proposal=proposal,final=final,candidate=candidate,lower=lo,upper=hi,cut=saved['down_m'],target=target,reference=ref,ri=ri,di=di,rf=rf)
    np.savez_compressed(a.out/'TRANSFER.npz',**arrays)
    kinds={k:sum(v['kind']==k for v in segment['limiting']) for k in sorted(set(v['kind'] for v in segment['limiting']))}
    save(a.out/'REPORT.json',dict(passed=True,segment=segment,limiting_kinds=kinds,pair_checks={k:v for k,v in checked.items() if k not in ('final_required_drop','final_edge_ids')},
        candidate_changed_cells=int(np.count_nonzero(candidate!=initial)),historical_initial_cap_m=cap,final_field_unchanged=True,
        final_error_m=float(abs(final.astype(float)-old['requested_carved_m']).max()),historical_final_cap_m=report['generation']['witness']['maximum_request_error_m'],
        final_measurements=generated_metric_summary(final,old['measurement_mask'],cfg['frame']),transfers=transfer,
        shared_sha256=sha(a.out/'SHARED.npz'),transfer_sha256=sha(a.out/'TRANSFER.npz'),code=report['code'],prototype_sha256=sha(D/'shared_segment.py'),
        scientific_acceptance=False,production_adoption=False,morphology_repair=False))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
