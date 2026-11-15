"""Generic shared-corridor boundary checks and exact full-suite applicability."""
import argparse,hashlib,itertools,json,subprocess,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    from shared_corridor import corridor
    cases=[];payload={};corner_count=0
    # Index permutation tests graph independence, including reversed order.
    for order in itertools.permutations(range(3)):
        perm=np.array(order);inverse=np.argsort(perm)
        for mode in ('normal','null','narrow','fixed_middle','unequal_metric_targets'):
            orig=np.array([0.,1.,2.],np.float32);final=np.array([0.,.75,1.5],np.float32);locked=np.array([True,False,False])
            if mode=='fixed_middle':final[1]=orig[1];locked[1]=True
            request=np.array([0.,1.15,1.8],np.float32) if mode!='null' else orig.copy();request[locked]=orig[locked]
            budget=np.array([0.,1.,1.]);lo=orig.astype(float)-.5;hi=orig.astype(float)+.5;lo[locked]=hi[locked]=orig[locked]
            if mode=='narrow':lo=orig.astype(float)-2*np.abs(np.spacing(orig));hi=orig.astype(float)+2*np.abs(np.spacing(orig));lo[locked]=hi[locked]=orig[locked]
            # Original error box, without making the candidate its own reference.
            cap=float(np.max(abs(orig.astype(float)-request)));lo=np.maximum(lo,request.astype(float)-cap);hi=np.minimum(hi,request.astype(float)+cap)
            receiver=np.array([-1,0,1]);mapped=np.array([-1 if receiver[i]<0 else inverse[receiver[i]] for i in perm],np.int32)
            target=np.array([0.,1.,.6 if mode=='unequal_metric_targets' else 1.]);drop=np.array([0.,.25,.25])
            args=[v[perm].reshape(1,3) for v in (orig,final,lo,hi,budget)];r=mapped.reshape(1,3);d=drop[perm].reshape(1,3);t=target[perm].reshape(1,3);fixed=locked[perm].reshape(1,3)
            lower,upper,meta=corridor(*args,r,d,r,t,fixed);wish=request[perm].reshape(1,3);result=np.clip(wish,lower,upper)
            assert np.sum((result.astype(float)-wish)**2)<=np.sum((args[0].astype(float)-wish)**2)
            assert float(np.max(abs(result.astype(float)-wish)))<=cap
            for bits in itertools.product((0,1),repeat=3):
                z=np.where(np.array(bits).reshape(1,3),upper,lower);flat=z.ravel();f=args[1].ravel();ids=np.flatnonzero(mapped>=0);parents=mapped[ids]
                assert np.array_equal(z[fixed],args[0][fixed]) and np.all(z>=args[2]) and np.all(z<=args[3])
                assert np.all(z>=args[1]) and np.all(z.astype(float)-args[1]<=args[4])
                fall=flat[ids].astype(float)-flat[parents];required=np.where(fall>0,np.minimum(t.ravel()[ids],.5*fall),t.ravel()[ids])
                assert np.all(fall>=d.ravel()[ids]) and np.all(f[ids].astype(float)-f[parents]>=required)
                corner_count+=1
            name=mode+'_'+'_'.join(map(str,order));cases.append(dict(name=name,all_eight_corners_pass=True,changed_cells=int(np.count_nonzero(result!=args[0])),original_error_cap_m=cap))
            payload.update({name+'_'+k:v for k,v in dict(initial=args[0],final=args[1],lower=lower,upper=upper,result=result,reference=wish).items()})
    np.savez_compressed(a.out/'TRANSFER.npz',**payload)
    source=D.parent/'cg14/TEST_INPUTS.json';identity=read(source)
    actual=sorted(set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',*identity['pathspecs']],cwd=a.root).decode('utf-8').strip('\0').split('\0')))
    assert actual==[v['path'] for v in identity['files']]
    for row in identity['files']:assert sha(a.root/row['path'])==row['sha256'],row['path']
    attpath=a.root/'ChatGPT/world_model/attestations/20261114_cg14_local.json';att=read(attpath)
    assert att['passed'] and att['tests_run']==443 and not att['skips'] and att['full_suite_rerun']
    for row in att['files']:assert sha(a.root/row['path'])==row['sha256'],row['path']
    v=read(D/'verify_r2/out/VERIFY.json');assert v['passed'] and v['all_boundary_edges']==7004 and all(v['field_matches'][k] for k in v['field_matches'] if k not in ('initial_lower_m','initial_upper_m'))
    with np.load(D/'checks_r1/out/TRANSFER.npz',allow_pickle=False) as f:
        for key,value in payload.items():assert np.array_equal(f[key],value)
    save(a.out/'IDENTITY.json',dict(passed=True,tests_passed=443,skips=0,full_suite_rerun=False,input_files=len(actual),all_hashes_match=True,file_set_unchanged=True,
        source_identity=dict(path=source.relative_to(a.root).as_posix(),sha256=sha(source)),carried_attestation=dict(path=attpath.relative_to(a.root).as_posix(),sha256=sha(attpath)),
        verification_sha256=sha(D/'verify_r2/out/VERIFY.json'),segment_compact_sha256=sha(D/'verify_r2/out/SEGMENT_COMPACT.json'),
        generic_cases=cases,corners_checked=corner_count,transfer_sha256=sha(a.out/'TRANSFER.npz'),shared_corridor_sha256=sha(D/'shared_corridor.py'),
        scientific_acceptance=False,production_adoption=False))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
