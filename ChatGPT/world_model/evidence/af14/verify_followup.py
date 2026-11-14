"""Independent physical fixture checks and complete real-edge recount.

REUSE CHECK: pd14 verifies saved primitives using independent edge equations.
Here use direction-sliced source arrays for the real census, unlike the producer
counter's child-index gathering. No diagnostic or production worker imports.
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
    bp=D/'binding_r1/out/REPORT.json';fp=D/'fixture_r1/out/REPORT.json';b,f=read(bp),read(fp)
    assert b['passed'] and f['passed']
    source=D/'fixture_r1/out/FIXTURE.npz';assert sha(source)==f['arrays_sha256']
    with np.load(source,allow_pickle=False) as src:arrays={k:src[k] for k in src.files}
    for value in arrays.values():assert np.isfinite(value).all()
    y,x=np.mgrid[:33,:33];fixed=(y==0)|(x==0)|(y==32)|(x==32);ports=fixed.copy()
    flat=np.full((33,33),100,np.float32);tilted=(100.+.0025*(32-y-x)).astype(np.float32);tilted[fixed]=100
    for key,value in [('flat',flat),('tilted',tilted),('fixed',fixed),('ports',ports)]:np.testing.assert_array_equal(arrays[key],value)
    lo=np.full((33,33),80.);hi=np.full((33,33),120.);lo[fixed]=hi[fixed]=100
    np.testing.assert_array_equal(arrays['raw_lower'],lo);np.testing.assert_array_equal(arrays['raw_upper'],hi)
    wish=(100.+4.*arrays['noise']).astype(np.float32);wish[fixed]=100
    null=(100.+np.minimum.reduce([y,x,32-y,32-x])).astype(np.float32)
    np.testing.assert_array_equal(arrays['desired'],wish);np.testing.assert_array_equal(arrays['null'],null)
    for k,v in dict(gyy=.05,gxy=0.,gyx=0.,gxx=.05).items():np.testing.assert_array_equal(arrays[k],np.full((33,33),v))
    directions=[(dy,dx) for dy in (-1,0,1) for dx in (-1,0,1) if dy or dx]
    checked=0;nulls=0;case_stats={}
    for case in f['cases']:
        key=case['id'];base=arrays[case['origin']];wanted=null if case['request']=='null' else wish
        z=arrays[key+'_height'];r=arrays[key+'_receiver'];d=arrays[key+'_drop']
        closedlo,closedhi=arrays[key+'_lower'],arrays[key+'_upper']
        assert np.all(z>=lo) and np.all(z<=hi) and np.all(z>=closedlo) and np.all(z<=closedhi)
        assert np.all(closedlo>=lo) and np.all(closedhi<=hi)
        np.testing.assert_array_equal(z[fixed],flat[fixed]);assert np.array_equal(r<0,ports)
        counts={str(k):0 for k in directions}
        for i in np.flatnonzero(~ports.ravel()):
            i=int(i);j=int(r.ravel()[i]);assert 0<=j<z.size
            yy,xx=divmod(i,33);py,px=divmod(j,33);dy,dx=py-yy,px-xx
            assert (dy,dx) in directions
            required=.005*50*math.sqrt(dy*dy+dx*dx);fall=float(base.ravel()[i])-float(base.ravel()[j])
            if fall>0:required=min(required,fall/2)
            np.testing.assert_allclose(d.ravel()[i],required,rtol=2e-14,atol=0)
            assert float(z.ravel()[i])-float(z.ravel()[j])>=required>0
            counts[str((dy,dx))]+=1;checked+=1
        for start in range(z.size):
            visited=set();i=start
            while not ports.ravel()[i]:
                assert i not in visited;visited.add(i);i=int(r.ravel()[i])
            assert z.ravel()[i]==100
        delta=z.astype(float)-wanted;prob=np.array(list(counts.values()),float)/sum(counts.values());nz=prob>0
        stats=dict(sse=float(np.sum(delta**2)),maximum_request_error_m=float(abs(delta).max()),
            southeast_fraction=counts['(1, 1)']/sum(counts.values()),normalized_direction_entropy=float(-np.sum(prob[nz]*np.log2(prob[nz]))/3))
        assert counts==case['direction_counts']
        for k,v in stats.items():np.testing.assert_allclose(v,case[k],rtol=1e-12,atol=1e-12)
        case_stats[key]=stats
        if case['request']=='null':np.testing.assert_array_equal(z,wanted);nulls+=1
    assert checked==3844 and nulls==2
    for kind,recorded in f['comparison'].items():
        z0,z1=arrays['flat_'+kind+'_height'],arrays['tilted_'+kind+'_height']
        r0,r1=arrays['flat_'+kind+'_receiver'],arrays['tilted_'+kind+'_receiver']
        assert recorded==dict(changed_height_cells=int(np.count_nonzero(z0!=z1)),changed_receiver_cells=int(np.count_nonzero(r0!=r1)),
            maximum_height_difference_m=float(abs(z0.astype(float)-z1).max()))
    blob=a.root/b['candidate_blob_path'];assert sha(blob)==b['candidate_blob_sha256']
    with np.load(blob,allow_pickle=False) as src:
        baseline=src['baseline_m'];initial=src['initial_m'];receiver=src['initial_witness_receiver']
        drops=src['initial_witness_drop_m'];mask=src['measurement_mask']
    h,w=baseline.shape;counts={k:0 for k in b['counts']};bins={}
    # Enumerate each direction's child/parent overlap in row strips. No use of
    # main counter's flat-id gather or population masks.
    for dy,dx in directions:
        item={k:0 for k in counts}
        left=max(0,-dx);right=min(w,w-dx)
        for top in range(max(0,-dy),min(h,h-dy),128):
            bottom=min(top+128,min(h,h-dy));child=(slice(top,bottom),slice(left,right))
            parent=(slice(top+dy,bottom+dy),slice(left+dx,right+dx))
            target=np.arange(top+dy,bottom+dy)[:,None]*w+np.arange(left+dx,right+dx)[None,:]
            use=mask[child]&mask[parent]&(receiver[child]==target)
            if not use.any():continue
            z0,z1=initial[child][use],initial[parent][use];dd=drops[child][use]
            slack=z0.astype(float)-z1.astype(float)-dd;assert np.all(slack>=0)
            near=slack<=(abs(np.spacing(z0)).astype(float)+abs(np.spacing(z1)).astype(float))
            fall=baseline[child][use].astype(float)-baseline[parent][use].astype(float)
            pos=fall>0;half=pos&(2.*dd==fall)
            vals=dict(edges=int(use.sum()),near_binding=int(near.sum()),positive_baseline_fall=int(pos.sum()),
                half_positive_baseline_fall=int(half.sum()),near_binding_half_positive_baseline_fall=int((near&half).sum()))
            for k,v in vals.items():item[k]+=v
        assert item==b['directions'][str((dy,dx))];bins[str((dy,dx))]=item
        for k,v in item.items():counts[k]+=v
    assert counts==b['counts'] and counts['edges']==11289172
    assert counts['near_binding_half_positive_baseline_fall']/counts['near_binding']==b['half_positive_fall_fraction_of_near_binding']
    assert sha(blob)==b['candidate_blob_sha256']
    for report in (b,f):
        for rel,digest in report['source_identities'].items():assert sha(a.root/rel)==digest
    result=dict(passed=True,binding_report_sha256=sha(bp),fixture_report_sha256=sha(fp),fixture_arrays_sha256=sha(source),
        candidate_blob_sha256=b['candidate_blob_sha256'],fixture_edges_checked=checked,nulls_bit_exact=nulls,
        complete_real_edge_counts=counts,real_direction_populations_independently_reproduced=True,
        case_stats=case_stats,comparison=f['comparison'],real_terrain_generated=False,production_change=False,
        limits='Controlled sensitivity demonstrated only on the manufactured fixture. Real association does not prove a morphology repair; no scientific acceptance.')
    target=a.out/'VERIFY.json';target.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');assert read(target)==result
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
