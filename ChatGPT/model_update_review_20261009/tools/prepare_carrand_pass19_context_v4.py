"""Prepare isolated pass19 source/geometry context without erosion ownership."""
import argparse
import datetime
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import current,held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy

TAG='pass19_context_v1'
PLAN=E+'carrand_pass19_context_plan_v1.json'


def main():
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('hold','export','verify','geometry','donors','noise','apply','check'))
    ap.add_argument('--noise-id',choices=('start12','start6','start3','rim6'));a=ap.parse_args()
    if a.phase=='hold':
        state=current();save(CHAIN+'HOLD_'+TAG+'.json',dict(controller_pid=state['pid'],creation_filetime=state['creation_filetime'],
            requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            reason='Reconstruct missing original pass19 source and saddle record inside complete finite context. Verify all new source fields, geometry and original applications. Finish active erosion first; no new growth ownership or geography.'))
        print(dict(hold=TAG,controller=state));return
    state=held(TAG)
    cfg=read(P+'carrand_texture_raw_context_part_01_v1.json')
    deps=read(cfg['inputs']['provenance_dependencies']['path'])
    cfg['inputs']['boundary_hold']=ref(CHAIN+'HOLD_'+TAG+'.json');cfg['inputs']['boundary_ack']=ref(CHAIN+'ACK_'+TAG+'.json')
    cfg['controller_pid']=state['controller_pid'];cfg['initial_region']='pass019_context_only'
    cfg['inputs']['driver']=ref('ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v48_saral.py')
    cfg['inputs']['held_passes']=ref(E+'carrand_held_pass_support_v1.work/CARRAND_HELD_PASS_SUPPORT_v1.json')
    def add(key,stem):
        r,rr=passed(stem);cfg['inputs'][key]=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='pass19_'+key,receipt=rr,control=r['result']['control']))
        return read(r['result']['control']['path'])
    envelope=add('dependency_envelope','carrand_lone_lowering_eligibility_v1')
    add('dependency_verified','carrand_lone_lowering_eligibility_v1_verified')
    assert envelope['missing_pass_records']==[19]
    if a.phase=='export':
        passes=read(cfg['inputs']['held_passes']['path']);row=next(r for r in passes['components'] if r['label']==19)
        p=row['padded_bbox'];outer=[p[0]-2,p[1]+2,p[2]-2,p[3]+2];inner=[p[0]-1,p[1]+1,p[2]-1,p[3]+1]
        assert outer==[3272,3404,4360,4494]
        def overlap(b):return outer[0]<b[1] and b[0]<outer[1] and outer[2]<b[3] and b[2]<outer[3]
        assert not any(overlap(r['padded_bbox']) for r in passes['components'] if r['label']!=19)
        tiles=[dict(id='pass019_'+name,bbox=b,cells=(b[1]-b[0])*(b[3]-b[2]),initial_region=cfg['initial_region']) for name,b in (('outer',outer),('inner',inner))]
        save(PLAN,dict(passed=True,metadata_only=True,initial_region=cfg['initial_region'],native_shape=[7572,8192],native_bbox=outer,
            alternate_export_bbox=inner,held_pass_dependencies=[row],parts=[dict(part=1,tiles=tiles)],tiles=tiles,
            inputs=dict(held_passes=cfg['inputs']['held_passes'],dependency_envelope=cfg['inputs']['dependency_envelope'],driver=cfg['inputs']['driver']),
            source_context_only=True,new_erosion_ownership=False,whole_fits_complete=False,
            scope='Complete isolated pass19 padded geometry plus two enclosing frames. Current source fields exported independently in both frames; no growth region, new owner, fitted height or geography adoption.'))
    cfg['inputs']['plan']=ref(PLAN)
    module={'export':'export_carrand_preparation_context_v4','verify':'verify_carrand_pass19_context_v1',
        'geometry':'build_carrand_held_region_geometry_v1','donors':'build_carrand_held_donors_v1',
        'noise':'build_carrand_held_noise_v2','apply':'build_carrand_pass19_saddle_state_v1','check':'verify_carrand_pass19_saddle_state_v1'}[a.phase]
    stem={'export':'carrand_pass19_source_exports_v1','verify':'carrand_pass19_source_verified_v2',
        'geometry':'carrand_pass19_geometry_v2','donors':'carrand_pass19_donors_v1',
        'noise':'carrand_pass19_noise_'+str(a.noise_id)+'_v1','apply':'carrand_pass19_saddles_applied_v1','check':'carrand_pass19_saddles_verified_v1'}[a.phase]
    if a.phase=='export':cfg['part']=1
    elif a.phase=='verify':add('candidate','carrand_pass19_source_exports_v1')
    else:
        add('regional_source','carrand_pass19_source_verified_v2')
        if a.phase!='geometry':add('held_geometry','carrand_pass19_geometry_v2')
    specs={f'start{s}':dict(id=f'start{s}',scale_km=s,keys=['lp','lem_v19','pass_start',s],octaves=2,driver_dtype='<f4') for s in (12,6,3)}
    specs['rim6']=dict(id='rim6',scale_km=6,keys=['lp','lem_v20','pass_rim',6],octaves=2,driver_dtype='<f8')
    if a.phase=='noise':
        assert a.noise_id;cfg['noise']=specs[a.noise_id];cfg['inputs']['noise_source']=ref('v3_new_world/modeling/scripts/cearoi_noise_v1.py')
    if a.phase in ('apply','check'):
        add('saddle_donors','carrand_pass19_donors_v1');cfg['noises']={}
        for key in specs:
            r,rr=passed('carrand_pass19_noise_'+key+'_v1');cfg['noises'][key]=r['result']['control']
            cfg['execution']['prerequisites'].append(dict(stage='noise_'+key,receipt=rr,control=r['result']['control']))
        if a.phase=='check':add('saddle_application','carrand_pass19_saddles_applied_v1')
    # Older exporter profiles use SHA-only references. Numeric bound() requires
    # byte counts too; canonicalize only after verifying the original hashes.
    for key,value in list(cfg['inputs'].items()):
        complete=ref(value['path']);assert complete['sha256']==value['sha256'],key
        if 'bytes' in value:assert complete['bytes']==value['bytes'],key
        cfg['inputs'][key]=complete
    cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),algorithm_signature='carrand-pass19-original-context-v1|'+cfg['inputs']['plan']['sha256'])
    sources={r['path']:r for r in deps['sources']}
    for path in (T+'prepare_carrand_pass19_context_v4.py',T+'verify_carrand_pass19_context_v1.py',T+module+'.py',
        T+'carrand_held_saddles_v1.py',T+'verify_carrand_context_land_v2.py','v3_new_world/modeling/scripts/cearoi_s12_sheet_geom_v2.py',
        'v3_new_world/modeling/scripts/cearoi_noise_v1.py',cfg['inputs']['driver']['path']):sources[path]=ref(path)
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(dict(report=E+stem+'.json',boundary=state['next_task']))


if __name__=='__main__':main()
