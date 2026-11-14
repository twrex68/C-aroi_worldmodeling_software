"""Predetermined analytical and temporary component comparison; no terrain release."""
import argparse,hashlib,json,math,traceback
from pathlib import Path
from unittest.mock import patch
p=argparse.ArgumentParser()
for key in ('root','work','out'):p.add_argument('--'+key,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();arrays={};cases=[]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
try:
    import numpy as np
    from prototype import guided,ORIGINAL
    from world_model import drainage_contracts as dc
    from world_model.district_carver import condition_targets,assess_generated_morphology
    from world_model.tests.test_requested_construction import fixture as anchor_fixture
    from world_model.tests.test_district_carver import fixture as component
    from world_model.tests.test_witness_construction import raw_oracle
    from world_model.district_descriptors_v5 import generated_metric_summary
    import l3_plains_stage_v145 as producer
    import cearoi_metric_v1 as metric
    import cearoi_noise_v1 as noise
    def compare(name,z,wish,fixed,ports,g,down,up):
        for label,project in [('prior',ORIGINAL),('guided',guided)]:
            result,lo,hi,receiver,drops,meta=project(z,wish,fixed,ports,g,down_m=down,up_m=up,
                minimum_grade=.005,selection='bounded_tree_l2')
            key=name+'_'+label
            fields=dict(origin=z,request=wish,fixed=fixed,ports=ports,height=result,lower=lo,upper=hi,
                        receiver=receiver.reshape(z.shape),drop=drops.reshape(z.shape),
                        raw_lower=z.astype(float)-down,raw_upper=z.astype(float)+up,**g)
            arrays.update({key+'_'+k:v for k,v in fields.items()})
            assert raw_oracle(result,ports)==z.size and np.array_equal(result[fixed],z[fixed])
            ids=np.flatnonzero(receiver>=0);dy=receiver[ids]//z.shape[1]-ids//z.shape[1];dx=receiver[ids]%z.shape[1]-ids%z.shape[1]
            cases.append(dict(id=key,cells=z.size,changed_cells=int(np.count_nonzero(result!=z)),
                sse=float(np.sum((result.astype(float)-np.where(fixed,z,wish))**2)),metadata=meta,
                direction_counts={str((yy,xx)):int(np.sum((dy==yy)&(dx==xx))) for yy in (-1,0,1) for xx in (-1,0,1) if yy or xx}))
    y,x=np.mgrid[:33,:33];z=(100.+.02*(32-y)+.01*(32-x)+2*np.sin(2*np.pi*x/32)).astype(np.float32)
    fixed=(y==0)|(x==0)|(y==32)|(x==32);ports=(y==32)|(x==32)
    g={k:np.full(z.shape,v,float) for k,v in dict(gyy=.05,gxy=0.,gyx=0.,gxx=.05).items()}
    wish=z.copy();wish[16,8]+=100.
    compare('outlier',z,wish,fixed,ports,g,4.,4.)
    compare('outlier_null',z,z,fixed,ports,g,4.,4.)
    flat=np.full(z.shape,100,np.float32);tilted=(100.+.0025*(32-y-x)).astype(np.float32);tilted[fixed]=100.
    n=noise.value_noise(z.shape,400./50.,20261114,'baseline-drop-fixture',octaves=3,persistence=.55)
    request=(100.+4*n).astype(np.float32);request[fixed]=100.
    null=(100.+np.minimum.reduce([y,x,32-y,32-x])).astype(np.float32)
    for label,origin in [('flat',flat),('tilted',tilted)]:
        for kind,w in [('noise',request),('null',null)]:
            compare(label+'_'+kind,origin,w,fixed,fixed,g,origin.astype(float)-80.,120.-origin.astype(float))
    z,w,fixed,ports,g=anchor_fixture();fixed[4,4]=True;w[4,4]=-1000.
    compare('fixed_anchor_cut',z,w,fixed,ports,g,3.,0.)
    assert next(v for v in cases if v['id']=='outlier_guided')['sse']==9216.
    assert next(v for v in cases if v['id']=='outlier_guided')['changed_cells']==1
    profile_path=a.root/'ChatGPT/world_model/evidence/il14/preflight_r1/out/PROFILE.json'
    profile=read(profile_path);source=a.root/profile['inputs']['measurements']['path']
    assert sha(source)==profile['inputs']['measurements']['sha256']
    targets,mixture=condition_targets(read(source),profile['seed'])
    z,authored,context,ports=component(257);fixed=authored|context
    step_m=50.*(1.-1e-10);latitude_step=step_m/(metric.KM_PER_DEG*1000.)
    south=40.-256.5*latitude_step
    frame=dict(H=257,W=257,lat_n=40.,lon_w=80.,dlat_deg=latitude_step,
               dlon_deg=step_m/(metric.KM_PER_DEG*1000.*math.cos(math.radians(south))))
    construction={k:v for k,v in profile['connectivity'].items() if k!='method'}
    support=producer.district_control_distance(authored,context,frame)>=profile['context_taper_m']
    component_results=[]
    for label,project in [('prior',ORIGINAL),('guided',guided)]:
        with patch.object(dc,'project_requested',side_effect=project):
            result,stages,metadata=producer.carve_reference_district_feasible(z,authored,context,ports,targets,
                seed=profile['seed'],enabled=True,metric_frame=frame,taper_m=profile['context_taper_m'],construction=construction)
        assert raw_oracle(result,ports)==z.size and np.array_equal(result[fixed],z[fixed])
        measurements=generated_metric_summary(result,support,frame)
        gate=assess_generated_morphology(measurements['metrics'],mixture['comparison_ranges'],complete_support=measurements['complete_contributor_support'])
        arrays.update({label+'_'+k:v for k,v in dict(height=result,baseline=z,authored=authored,context=context,ports=ports,support=support,**stages).items()})
        component_results.append(dict(id=label,cells=z.size,frame=frame,targets=targets,construction=construction,
            seed=profile['seed'],taper_m=profile['context_taper_m'],measurements=measurements,morphology_gate=gate,generation=metadata))
    np.savez_compressed(a.out/'ARRAYS.npz',**arrays)
    report=dict(passed=True,real_terrain_attempt=False,scientific_acceptance=False,production_change=False,
        cases=cases,component=component_results,arrays_sha256=sha(a.out/'ARRAYS.npz'),
        source_profile_sha256=sha(profile_path),descriptor_source_sha256=sha(source),
        prototype_sha256=sha(Path(__file__).with_name('prototype.py')))
    (a.out/'REPORT.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
