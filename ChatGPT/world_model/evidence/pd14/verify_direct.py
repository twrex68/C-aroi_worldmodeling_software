"""Independent all-cell and full-chain check of the direct small competitor.

REUSE CHECK: use the recorded f33 equation and physical edge contract, with
no production or diagnostic imports and no new projector evaluations.
"""
import argparse,hashlib,json,math,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
try:
    import numpy as np
    rp=D/'direct_r1/out/REPORT.json';report=read(rp);wp=D/'direct_r1/out/WITNESS.npz'
    assert report['passed'] and sha(wp)==report['witness_sha256']
    assert sha(D/'direct_witness.py')==report['worker_sha256']
    assert sha(D/'DIRECT_WITNESS_ADDENDUM.md')==report['addendum_sha256']
    with np.load(wp,allow_pickle=False) as src:
        assert set(src.files)=={'height','receiver','drop'}
        z=src['height'];rec=src['receiver'];drop=src['drop']
    yy,xx=np.mgrid[:33,:33]
    base=(100+.02*(32-yy)+.01*(32-xx)+2*np.sin(2*np.pi*xx/32)).astype(np.float32)
    fixed=(yy==0)|(xx==0)|(yy==32)|(xx==32);ports=(yy==32)|(xx==32)
    wish=base.copy();wish[16,8]=float(base[16,8])+100.
    lo=base.astype(float)-4.;hi=base.astype(float)+4.;lo[fixed]=hi[fixed]=base[fixed]
    assert z.dtype==np.float32 and z.shape==rec.shape==drop.shape==(33,33)
    assert np.isfinite(z).all() and np.isfinite(drop).all() and np.all(z>=lo) and np.all(z<=hi)
    np.testing.assert_array_equal(z[fixed],base[fixed]);assert np.array_equal(rec<0,ports)
    # Exact height-independent path walks certify all cells, not stored order.
    checked=0;minimum=math.inf
    for i in range(z.size):
        current=i;seen=set()
        while not ports.ravel()[current]:
            assert current not in seen;seen.add(current)
            j=int(rec.ravel()[current]);assert 0<=j<z.size
            y,x=divmod(current,33);ny,nx=divmod(j,33)
            dy,dx=ny-y,nx-x;assert max(abs(dy),abs(dx))==1
            distance=50.*math.sqrt(dy*dy+dx*dx)
            required=.005*distance;fall=float(base[y,x])-float(base[ny,nx])
            if fall>0:required=min(required,fall/2)
            assert float(drop[y,x])==required
            margin=float(z[y,x])-float(z[ny,nx])-required
            assert required>0 and margin>=0;minimum=min(minimum,margin)
            current=j
        checked+=1
    np.testing.assert_array_equal(drop[ports],np.zeros(int(ports.sum())))
    # Every real feasible scalar lies in [lo,hi]. Its squared error cannot beat
    # this separable lower bound. This float32 feasible field attains it exactly.
    lower_bound=0.;sse=0.;max_error=0.
    for i in range(z.size):
        q=float(wish.ravel()[i]);l=float(lo.ravel()[i]);h=float(hi.ravel()[i])
        best=l if q<l else h if q>h else q
        lower_bound+=(best-q)**2;sse+=(float(z.ravel()[i])-q)**2
        max_error=max(max_error,abs(float(z.ravel()[i])-q))
        assert float(z.ravel()[i])==best
    assert lower_bound==sse==report['pointwise_lower_bound_sse']==report['competitor_sse']==9216.
    sp=D/'diagnosis_r1/out/REPORT.json';prior=read(sp);ap=D/'diagnosis_r1/out/ARRAYS.npz'
    assert sha(sp)==report['source_report_sha256'] and sha(ap)==report['source_arrays_sha256']
    c=next(c for c in prior['cases'] if c['id']=='f33_incompatible_r0_f0')
    with np.load(ap,allow_pickle=False) as data:
        old=data[c['keys']['height']];r=data[c['keys']['receiver']];d=data[c['keys']['drop']]
        cl=data[c['keys']['lower']];ch=data[c['keys']['upper']]
    old_sse=float(np.sum((old.astype(float)-wish.astype(float))**2))
    assert old_sse==report['prior_sse'] and old_sse-sse==report['sse_reduction']>0
    oldmax=float(np.max(np.abs(old.astype(float)-wish.astype(float))))
    assert max_error==report['maximum_request_error_m']==oldmax==report['prior_maximum_request_error_m']
    violated=0;worst=math.inf
    for i in np.flatnonzero(r.ravel()>=0):
        j=int(r.ravel()[i]);slack=float(z.ravel()[i])-float(z.ravel()[j])-float(d.ravel()[i])
        violated+=int(slack<0);worst=min(worst,slack)
    assert violated==report['selected_forest_violated_edges']==95 and worst==report['selected_forest_minimum_margin_m']
    interval_fail=int(np.count_nonzero((z<cl)|(z>ch)))
    assert interval_fail==report['selected_closed_interval_violations']==16
    assert int(np.count_nonzero(z!=base))==report['changed_from_base_cells']==1
    assert int(np.count_nonzero(old!=base))==report['prior_changed_from_base_cells']==186
    assert checked==report['reached_cells']==report['cells']==1089
    assert int(fixed.sum())==report['fixed_cells']==128 and int((~ports).sum())==report['edges']==1024
    assert minimum==report['minimum_edge_margin_m'] and report['feasible'] and report['strict_avoidable_error_witness']
    result=dict(passed=True,report_sha256=sha(rp),witness_sha256=sha(wp),cells_checked=checked,
        full_path_walks=checked,physical_edges=1024,fixed_controls=128,pointwise_global_lower_bound_attained=True,
        sse_lower_bound=lower_bound,sse_reduction=old_sse-sse,maximum_request_error_m=max_error,
        prior_selected_forest_excludes_feasible_optimum=True,selected_forest_violated_edges=violated,
        selected_closed_interval_violations=interval_fail,scientific_acceptance=False,real_terrain_generated=False,
        limits='A strict counterexample for this analytical fixture; not a general optimizer or a validated real-frame repair.')
    target=a.out/'VERIFY.json';target.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');assert read(target)==result
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
