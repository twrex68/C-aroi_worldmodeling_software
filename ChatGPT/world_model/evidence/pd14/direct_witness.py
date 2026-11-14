"""Test one pointwise-optimal competitor, without the production algorithm.

REUSE CHECK: pd14 saved arrays and physical equations already independently
verified by verify_paths.py. Read them unchanged; construct no new fixture.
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
    report=read(D/'diagnosis_r1/out/REPORT.json');verified=read(D/'verify_r1/out/VERIFY.json')
    source=D/'diagnosis_r1/out/ARRAYS.npz'
    assert report['passed'] and verified['passed'] and sha(source)==report['arrays_sha256']==verified['arrays_sha256']
    f=next(f for f in report['fixtures'] if f['key']=='f33')
    c=next(c for c in report['cases'] if c['id']=='f33_incompatible_r0_f0')
    with np.load(source,allow_pickle=False) as z:
        base=z[f['base_key']];wish=z[f['request_key']];fixed=z[f['fixed_key']];ports=z[f['ports_key']]
        lo=z[f['rounded_lower_key']];hi=z[f['rounded_upper_key']]
        prior=z[c['keys']['height']];oldrec=z[c['keys']['receiver']];olddrop=z[c['keys']['drop']]
        closedlo=z[c['keys']['lower']];closedhi=z[c['keys']['upper']]
    h,w=base.shape;assert (h,w)==(33,33)
    wish=wish.copy();wish[fixed]=base[fixed]
    height=np.clip(wish,lo,hi)
    receiver=np.full((h,w),-1,np.int32);drop=np.zeros((h,w),np.float64)
    for y,x in np.argwhere(~ports):
        y,x=int(y),int(x);yy,xx=y+1,x
        if (y,x)==(15,8):yy,xx=16,9
        receiver[y,x]=yy*w+xx
        length=math.hypot(yy-y,xx-x)*50.
        fall=float(base[y,x])-float(base[yy,xx]);required=.005*length
        if fall>0:required=min(required,.5*fall)
        drop[y,x]=required
    active=receiver.ravel()>=0;ii=np.flatnonzero(active);jj=receiver.ravel()[active]
    margins=height.ravel()[ii].astype(float)-height.ravel()[jj].astype(float)-drop.ravel()[ii]
    feasible=bool(np.all(margins>=0) and np.all(drop.ravel()[ii]>0))
    assert np.array_equal(height[fixed],base[fixed]) and np.all(height>=lo) and np.all(height<=hi)
    reached=ports.ravel().copy()
    for i in np.argsort(height.ravel()):
        if receiver.ravel()[i]>=0:reached[i]=reached[receiver.ravel()[i]]
    feasible=feasible and bool(reached.all())
    before=prior.astype(float)-wish.astype(float);after=height.astype(float)-wish.astype(float)
    oi=np.flatnonzero(oldrec.ravel()>=0);oj=oldrec.ravel()[oi]
    oldmargins=height.ravel()[oi].astype(float)-height.ravel()[oj].astype(float)-olddrop.ravel()[oi]
    bound=np.maximum(lo.astype(float)-wish.astype(float),0)+np.minimum(hi.astype(float)-wish.astype(float),0)
    assert np.array_equal(after,bound)
    lower_bound=float(np.sum(bound**2));sse=float(np.sum(after**2));prior_sse=float(np.sum(before**2))
    assert sse==lower_bound and prior_sse==c['stats']['sse']
    np.savez(a.out/'WITNESS.npz',height=height,receiver=receiver,drop=drop)
    result=dict(passed=True,source_arrays_sha256=sha(source),source_report_sha256=sha(D/'diagnosis_r1/out/REPORT.json'),
        worker_sha256=sha(Path(__file__)),addendum_sha256=sha(D/'DIRECT_WITNESS_ADDENDUM.md'),
        cells=height.size,fixed_cells=int(fixed.sum()),edges=len(ii),feasible=feasible,reached_cells=int(reached.sum()),
        minimum_edge_margin_m=float(margins.min()),prior_sse=prior_sse,competitor_sse=sse,pointwise_lower_bound_sse=lower_bound,
        sse_reduction=prior_sse-sse,prior_maximum_request_error_m=float(abs(before).max()),maximum_request_error_m=float(abs(after).max()),
        changed_from_base_cells=int(np.count_nonzero(height!=base)),prior_changed_from_base_cells=int(np.count_nonzero(prior!=base)),
        selected_forest_violated_edges=int(np.count_nonzero(oldmargins<0)),selected_forest_minimum_margin_m=float(oldmargins.min()),
        selected_closed_interval_violations=int(np.count_nonzero((height<closedlo)|(height>closedhi))),
        strict_avoidable_error_witness=bool(feasible and sse<prior_sse and abs(after).max()<=abs(before).max()),
        witness_sha256=sha(a.out/'WITNESS.npz'),production_change=False,real_terrain_generated=False,scientific_acceptance=False)
    (a.out/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    assert read(a.out/'REPORT.json')==result
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
