"""Read-only counts locating residual bands within retained construction stages.

REUSE CHECK: ia14/audit_saved.py already proves every interval and witness edge.
Reuse its saved identities and selected arrays; do not run a producer, project
heights, invent a terrain threshold or create a second descriptor framework.
Report exact interval contacts and witness slack within the sum of endpoint
float32 ULPs as numerical constraint diagnostics, not geomorphic acceptance.
"""
import argparse,hashlib,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
try:
    import numpy as np
    auditp=D/'audit_r1/out/VERIFY.json';audit=read(auditp);assert audit['passed']
    blob=a.root/audit['candidate_blob_path'];assert sha(blob)==audit['candidate_blob_sha256']
    summary={};directions=[(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
    with np.load(blob,allow_pickle=False) as source:
        shape=source['height_m'].shape;h,w=shape;n=h*w
        fixed=(source['authored_fixed']|source['context_fixed']).ravel();mask=source['measurement_mask'].ravel()
        for phase,actual_key,request_key,lower_key,upper_key,prefix in (
            ('initial','initial_m','requested_initial_delta_m','initial_lower_m','initial_upper_m','initial_'),
            ('final','height_m','requested_carved_m','feasibility_floor_m','cut_upper_m','')):
            actual=source[actual_key].ravel();lower=source[lower_key].ravel();upper=source[upper_key].ravel()
            if phase=='initial':
                baseline=source['baseline_m'].ravel();delta=source[request_key].ravel()
                requested=(baseline.astype(float)+delta).astype(np.float32);requested[fixed]=baseline[fixed]
                del baseline,delta
            else:requested=source[request_key].ravel()
            receiver=source[prefix+'witness_receiver'].ravel();drop=source[prefix+'witness_drop_m'].ravel()
            bins={str(d):dict(edges=0,requested_violations=0,near_binding=0,exact_zero_slack=0) for d in directions}
            counts=dict(measurement_cells=int(mask.sum()),exact_lower_contacts=0,exact_upper_contacts=0,
                request_below_lower=0,request_above_upper=0,changed_request_cells=0,absolute_request_error_sum_m=0.)
            for first in range(0,n,200000):
                end=min(n,first+200000);ids=np.arange(first,end);sel=mask[first:end]
                z=actual[first:end];wanted=requested[first:end];lo=lower[first:end];hi=upper[first:end]
                counts['exact_lower_contacts']+=int(np.count_nonzero(sel&(z==lo)))
                counts['exact_upper_contacts']+=int(np.count_nonzero(sel&(z==hi)))
                counts['request_below_lower']+=int(np.count_nonzero(sel&(wanted<lo)))
                counts['request_above_upper']+=int(np.count_nonzero(sel&(wanted>hi)))
                counts['changed_request_cells']+=int(np.count_nonzero(sel&(z!=wanted)))
                counts['absolute_request_error_sum_m']+=float(np.sum(abs(z[sel].astype(float)-wanted[sel].astype(float))))
                rec=receiver[first:end];edge=(rec>=0)&sel;ii=ids[edge];jj=rec[edge]
                interior=mask[jj];ii=ii[interior];jj=jj[interior]
                declared=drop[ii];slack=actual[ii].astype(float)-actual[jj].astype(float)-declared
                assert np.all(slack>=0)
                endpoint_ulp=(np.abs(np.spacing(actual[ii])).astype(float)+np.abs(np.spacing(actual[jj])).astype(float))
                near=slack<=endpoint_ulp;bad=requested[ii].astype(float)-requested[jj].astype(float)<declared
                dy=jj//w-ii//w;dx=jj%w-ii%w
                for d,b in bins.items():
                    direction=tuple(int(v) for v in d.strip('()').split(','));which=(dy==direction[0])&(dx==direction[1])
                    b['edges']+=int(which.sum());b['requested_violations']+=int(np.count_nonzero(which&bad))
                    b['near_binding']+=int(np.count_nonzero(which&near));b['exact_zero_slack']+=int(np.count_nonzero(which&(slack==0)))
            counts['mean_absolute_request_error_m']=counts['absolute_request_error_sum_m']/counts['measurement_cells']
            counts['directions']=bins;counts['interior_edges']=sum(v['edges'] for v in bins.values())
            counts['near_binding_edges']=sum(v['near_binding'] for v in bins.values())
            counts['request_violating_edges']=sum(v['requested_violations'] for v in bins.values())
            counts['near_binding_fraction']=counts['near_binding_edges']/counts['interior_edges']
            summary[phase]=counts
            del actual,lower,upper,requested,receiver,drop
    result=dict(passed=True,audit_sha256=sha(auditp),candidate_blob_sha256=audit['candidate_blob_sha256'],cells=n,
        phases=summary,numerical_near_binding_definition='Nonnegative witness slack no greater than the sum of absolute float32 endpoint spacings.',
        measurement_support='Every approved measurement-mask cell; direction counts use edges with both endpoints on that same mask.',
        terrain_generated=False,production_checkpoint_complete=False,
        limitations=['Constraint contact is an association, not an isolated causal experiment.',
            'No new terrain descriptors, visual layout, fitted targets or acceptance threshold.',
            'Selector runtime metadata remains unavailable; no global optimum claim.'])
    target=a.out/'CONSTRAINTS.json';target.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    assert read(target)==result
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
