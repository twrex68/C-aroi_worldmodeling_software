"""Isolate origin-dependent drops with identical absolute physical obligations.

REUSE CHECK: use the unchanged requested projector and existing seeded value
noise helper. pd14 supplies the independent saved-fixture/readback pattern.
No new producer, real terrain, tuning search or morphology acceptance.
"""
import argparse,hashlib,json,os,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
try:
    os.environ['NUMBA_CACHE_DIR']=str(a.work/'numba')
    import numpy as np
    import cearoi_noise_v1 as noise
    from world_model.drainage_contracts import project_requested
    paths=[Path(__file__),D/'RUNBOOK.md',a.root/'ChatGPT/world_model/drainage_contracts.py',
        a.root/'v3_new_world/modeling/scripts/cearoi_noise_v1.py',a.root/'v3_new_world/modeling/scripts/cearoi_seeds_v1.py',
        a.root/'v3_new_world/modeling/scripts/cearoi_erosion_v4.py']
    identities={p.relative_to(a.root).as_posix():sha(p) for p in paths}
    y,x=np.mgrid[:33,:33];fixed=(y==0)|(x==0)|(y==32)|(x==32);ports=fixed.copy()
    flat=np.full((33,33),100,np.float32);tilted=(100.+.0025*(32-y-x)).astype(np.float32);tilted[fixed]=100.
    g={k:np.full(flat.shape,v,float) for k,v in dict(gyy=.05,gxy=0.,gyx=0.,gxx=.05).items()}
    n=noise.value_noise(flat.shape,400./50.,20261114,'baseline-drop-fixture',octaves=3,persistence=.55)
    desired=(100.+4.*n).astype(np.float32);desired[fixed]=100.
    null=(100.+np.minimum.reduce([y,x,32-y,32-x])).astype(np.float32)
    lower=np.full(flat.shape,80.);upper=np.full(flat.shape,120.);lower[fixed]=upper[fixed]=100.
    arrays=dict(flat=flat,tilted=tilted,fixed=fixed,ports=ports,noise=n,desired=desired,null=null,raw_lower=lower,raw_upper=upper)
    arrays.update(g)
    cases=[];directions=[(dy,dx) for dy in (-1,0,1) for dx in (-1,0,1) if dy or dx]
    for label,origin in [('flat',flat),('tilted',tilted)]:
        down=origin.astype(float)-80.;up=120.-origin.astype(float)
        rawlo=origin.astype(float)-down;rawhi=origin.astype(float)+up
        rawlo[fixed]=rawhi[fixed]=100.
        np.testing.assert_array_equal(rawlo,lower);np.testing.assert_array_equal(rawhi,upper)
        for kind,wish in [('null',null),('noise',desired)]:
            key=label+'_'+kind
            result,lo,hi,rec,drop,meta=project_requested(origin,wish,fixed,ports,g,down_m=down,up_m=up,
                minimum_grade=.005,selection='bounded_tree_l2')
            assert np.array_equal(result[fixed],flat[fixed]) and np.all(result>=lower) and np.all(result<=upper)
            if kind=='null':np.testing.assert_array_equal(result,wish)
            ids=np.flatnonzero(rec>=0);parent=rec[ids];dy=parent//33-ids//33;dx=parent%33-ids%33
            counts={str(d):int(np.count_nonzero((dy==d[0])&(dx==d[1]))) for d in directions}
            prob=np.array(list(counts.values()),float)/len(ids);positive=prob>0
            diff=result.astype(float)-wish
            arrays.update({key+'_'+name:value for name,value in dict(height=result,lower=lo,upper=hi,
                receiver=rec.reshape(flat.shape),drop=drop.reshape(flat.shape)).items()})
            cases.append(dict(id=key,origin=label,request=kind,edges=len(ids),direction_counts=counts,
                southeast_fraction=counts['(1, 1)']/len(ids),normalized_direction_entropy=float(-np.sum(prob[positive]*np.log2(prob[positive]))/3),
                sse=float(np.sum(diff**2)),maximum_request_error_m=float(np.max(abs(diff))),metadata=meta))
    comparison={}
    for kind in ('null','noise'):
        z0,z1=arrays['flat_'+kind+'_height'],arrays['tilted_'+kind+'_height']
        r0,r1=arrays['flat_'+kind+'_receiver'],arrays['tilted_'+kind+'_receiver']
        comparison[kind]=dict(changed_height_cells=int(np.count_nonzero(z0!=z1)),changed_receiver_cells=int(np.count_nonzero(r0!=r1)),
            maximum_height_difference_m=float(np.max(abs(z0.astype(float)-z1))))
    for rel,digest in identities.items():assert sha(a.root/rel)==digest
    np.savez_compressed(a.out/'FIXTURE.npz',**arrays)
    report=dict(passed=True,source_identities=identities,arrays_sha256=sha(a.out/'FIXTURE.npz'),projector_calls=4,cells=1089,
        fixed_controls=int(fixed.sum()),identical_absolute_requests=True,identical_controls_ports_geometry=True,
        identical_absolute_physical_intervals=True,nulls_bit_exact=2,cases=cases,comparison=comparison,
        inference='Only the origin supplied to the physical edge-drop rule differs. Any observed effect isolates that dependence on this fixture, not a real-frame remedy.',
        real_terrain_generated=False,production_change=False,morphology_qualified=False,
        limitations=['Fixed border is shared; tilted interior has a manufactured edge discontinuity.',
            'No direction acceptance threshold or slope/Hurst bank qualification is inferred from this small fixture.'])
    target=a.out/'REPORT.json';target.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');assert read(target)==report
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
