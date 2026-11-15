"""Predetermined generic route cases and frozen failure comparison.

REUSE CHECK: pg14 and existing request-guided unit fixtures supply transfer
cases; bf14 supplies immutable full small-component inputs. Reuse its exact
measurement diagnostics. The only experimental method is prototype.guided.
"""
import argparse,hashlib,json,traceback
from pathlib import Path
from unittest.mock import patch
p=argparse.ArgumentParser()
for key in ('root','work','out'):p.add_argument('--'+key,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    import cearoi_noise_v1 as noise
    import l3_plains_stage_v147 as producer
    from world_model import drainage_contracts as dc
    from world_model.tests.test_request_guided_paths import outlier_fixture
    from world_model.tests.test_requested_construction import fixture as anchor_fixture
    from world_model.tests.test_witness_construction import raw_oracle
    from prototype import guided,ORIGINAL,OBSERVATIONS
    from diagnostics import summarize,sections
    arrays={};cases=[]
    def compare(name,z,wish,fixed,ports,g,down,up):
        old=ORIGINAL(z,wish,fixed,ports,g,down_m=down,up_m=up,minimum_grade=.005,selection='bounded_tree_l2',path_guidance='ceiling_guided')
        new=guided(z,wish,fixed,ports,g,down_m=down,up_m=up,minimum_grade=.005)
        target=np.where(fixed,z,wish).astype(np.float32)
        for label,result in [('prior',old),('guided',new)]:
            field,lo,hi,r,d,meta=result;ids=np.flatnonzero(r>=0)
            assert raw_oracle(field,ports)==z.size and np.array_equal(field[fixed],z[fixed])
            assert np.all(field.astype(float)>=z.astype(float)-down) and np.all(field.astype(float)<=z.astype(float)+up)
            assert np.all(field>=lo) and np.all(field<=hi)
            assert np.all(field.ravel()[ids].astype(float)-field.ravel()[r[ids]]>=d[ids])
            key=name+'_'+label
            arrays.update({key+'_'+k:v for k,v in dict(origin=z,request=wish,fixed=fixed,ports=ports,height=field,lower=lo,upper=hi,
                receiver=r.reshape(z.shape),drop=d.reshape(z.shape),raw_lower=z.astype(float)-down,raw_upper=z.astype(float)+up,**g).items()})
        s0=float(np.sum((old[0].astype(float)-target)**2));s1=float(np.sum((new[0].astype(float)-target)**2))
        m0=float(np.max(abs(old[0].astype(float)-target)));m1=float(np.max(abs(new[0].astype(float)-target)))
        assert m1<=m0
        if np.array_equal(wish,z):assert np.array_equal(new[0],z)
        observation=OBSERVATIONS[-1]
        if not observation['null']:
            for key in ('guidance','floor','ceiling','physical_lower','physical_upper','error_lower','error_upper'):
                arrays[name+'_guidance_'+key]=observation[key]
        cases.append(dict(id=name,cells=z.size,prior_sse=s0,new_sse=s1,prior_maximum_error_m=m0,new_maximum_error_m=m1,
            changed_heights=int(np.count_nonzero(old[0]!=new[0])),metadata=new[5]))
    z,wish,fixed,ports,g=outlier_fixture()
    for rotation in range(4):
        for reflect in (False,True):
            transform=lambda v:np.ascontiguousarray(np.fliplr(np.rot90(v,rotation)) if reflect else np.rot90(v,rotation))
            base,request,locked,outlets=[transform(v) for v in (z,wish,fixed,ports)]
            for label,target in [('outlier',request),('null',base)]:
                compare(f'{label}_r{rotation}_f{int(reflect)}',base,target,locked,outlets,g,4.,4.)
    y,x=np.mgrid[:33,:33];locked=(y==0)|(x==0)|(y==32)|(x==32)
    request=(100.+4*noise.value_noise((33,33),8.,20261114,'baseline-drop-fixture',octaves=3,persistence=.55)).astype(np.float32);request[locked]=100.
    for label,base in [('flat',np.full((33,33),100.,np.float32)),('tilted',(100.+.0025*(32-y-x)).astype(np.float32))]:
        base[locked]=100.;compare(label,base,request,locked,locked,g,base.astype(float)-80.,120.-base.astype(float))
    base,request,locked,outlets,geometry=anchor_fixture();locked[4,4]=True;request[4,4]=-1000.
    compare('interior_anchor_cut',base,request,locked,outlets,geometry,3.,0.)
    z,wish,fixed,ports,g=outlier_fixture();variable=dict(g,gxx=np.broadcast_to(np.linspace(.04,.05,33)[:,None],z.shape).copy())
    # Exercise the original float64 case after the represented-drop repair.
    compare('unequal_ports_variable_metric_float64',z,wish,fixed,ports,variable,4.,4.)
    tight=np.abs(np.spacing(z)).astype(float)*2
    compare('two_ulp_null',z,z,fixed,ports,g,tight,tight)
    np.savez_compressed(a.out/'TRANSFER.npz',**arrays)
    B=D.parent/'bf14';S=B/'baseline_r1/out';config=read(S/'CONFIG.json');prior=read(S/'REPORT.json')
    assert sha(S/'FIELDS.npz')==prior['fields_sha256'] and sha(S/'INPUTS.npz')==config['inputs_sha256']
    current_code={rel:sha(a.root/rel) for rel in config['code']}
    current_code['v3_new_world/modeling/scripts/l3_plains_stage_v147.py']=sha(a.root/'v3_new_world/modeling/scripts/l3_plains_stage_v147.py')
    with np.load(S/'INPUTS.npz',allow_pickle=False) as data:base,authored,context,ports=[data[k] for k in ('height_m','authored_fixed','context_fixed','outlets')]
    with patch.object(dc,'project_requested',side_effect=guided):
        final,stages,generation=producer.carve_reference_district_feasible(base,authored,context,ports,config['targets'],seed=config['seed'],
            enabled=True,metric_frame=config['frame'],taper_m=config['taper_m'],construction=config['construction'])
    _,geometry=producer.district_latlon_geometry(config['frame'],base.shape)
    mask=producer.district_control_distance(authored,context,config['frame'])>=config['taper_m']
    request=(base.astype(float)+stages['requested_initial_delta_m']).astype(np.float32);request[authored|context]=base[authored|context]
    with np.load(S/'FIELDS.npz',allow_pickle=False) as old:
        assert np.array_equal(old['requested_initial_delta_m'],stages['requested_initial_delta_m'])
        old_sse=float(np.sum((old['initial_m'].astype(float)-request)**2))
    assert raw_oracle(final,ports)==base.size and np.array_equal(final[authored|context],base[authored|context])
    np.savez_compressed(a.out/'FIELDS.npz',baseline_m=base,height_m=final,measurement_mask=mask,authored_fixed=authored,context_fixed=context,outlets=ports,**stages)
    diagnostics=summarize(base,request,stages['initial_m'],final,stages,ports,mask,geometry,config['frame'],config['ranges'])
    save(a.out/'SECTIONS.json',sections(dict(baseline=base,request=request,initial=stages['initial_m'],final=final),geometry))
    report=dict(passed=True,producer="v147 experimental headroom guidance",visual_identity_claimed=False,code=current_code,prototype_sha256=sha(D/'prototype.py'),config_sha256=sha(S/'CONFIG.json'),
        transfer_cases=cases,transfer_arrays_sha256=sha(a.out/'TRANSFER.npz'),fields_sha256=sha(a.out/'FIELDS.npz'),sections_sha256=sha(a.out/'SECTIONS.json'),
        generation=generation,diagnostics=diagnostics,prior_initial_sse=old_sse,
        new_initial_sse=float(np.sum((stages['initial_m'].astype(float)-request)**2)),
        cells=base.size,fixed_cells=int((authored|context).sum()),seed=config['seed'],ranges=config['ranges'],
        scientific_acceptance=False,real_terrain_attempt=False,production_code_changed=False,morphology_ranges_met=diagnostics["phases"]["final"]["morphology"]["passed"])
    for rel,digest in current_code.items():assert sha(a.root/rel)==digest,rel
    P=D.parent/'cg14/probe_r3/out'
    with np.load(P/'FIELDS.npz',allow_pickle=False) as old:
        assert np.array_equal(old['requested_initial_delta_m'],stages['requested_initial_delta_m'])
        historical_cut_error=float(np.max(abs(final.astype(float)-old['requested_carved_m'])))
        historical_cut_cap=read(P/'REPORT.json')['generation']['witness']['maximum_request_error_m']
        historical_initial_cap=read(P/'REPORT.json')['generation']['initial_witness']['maximum_request_error_m']
        report['frozen_reference_checks']=dict(initial_request_bit_exact=True,
            initial_cap_m=historical_initial_cap,initial_cap_pass=generation['initial_witness']['maximum_request_error_m']<=historical_initial_cap,
            historical_cut_error_m=historical_cut_error,historical_cut_cap_m=historical_cut_cap,
            historical_cut_cap_pass=historical_cut_error<=historical_cut_cap,
            generated_cut_request_matches_history=bool(np.array_equal(stages['requested_carved_m'],old['requested_carved_m'])))
    observed={};projection_rows=[]
    for label,observation,meta in [('initial',OBSERVATIONS[-2],generation['initial_witness']),('final',OBSERVATIONS[-1],generation['witness'])]:
        assert not observation['null']
        for key in ('origin','original_request','guidance','floor','ceiling','physical_lower','physical_upper','error_lower','error_upper','proposal','proposal_receiver','proposal_drop'):
            observed[label+'_'+key]=observation[key]
        prior=observation['prior']
        for key,value in zip(('prior_height','prior_lower','prior_upper','prior_receiver','prior_drop'),prior[:5]):observed[label+'_'+key]=value.reshape(base.shape)
        projection_rows.append(dict(stage=label,metadata=meta))
    np.savez_compressed(a.out/'PROJECTIONS.npz',**observed)
    report.update(projections_sha256=sha(a.out/'PROJECTIONS.npz'),projection_rows=projection_rows,
        original_sse_nonregression_all=all(v['new_sse']<=v['prior_sse'] for v in cases) and all(v['metadata'].get('headroom_original_sse_nonregression',True) for v in projection_rows),
        production_adoption=False,scope='temporary manufactured fixture experiment only')
    save(a.out/'REPORT.json',report)
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
