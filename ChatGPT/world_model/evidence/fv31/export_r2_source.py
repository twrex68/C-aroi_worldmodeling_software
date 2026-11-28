"""Retain only the independently measured and rendered F3 candidate and its restart description."""
import argparse,json,os,traceback
from pathlib import Path
from world_model.obligations import declared
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent

def latest(job,name):
    found=sorted(HERE.glob(job+'_r*/out/'+name),key=lambda p:int(p.parents[1].name.split('_r')[1]))
    assert found,job
    return found[-1]

def run(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    policy=load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json')
    store=Path(policy['destination'])
    b=load_json(latest('build','BUILD.json'));c=load_json(latest('check','CHECK.json'))
    m=load_json(latest('map','MAP.json'));v=load_json(latest('viewmap','MAP.json'))
    assert all(r['status']=='PASS' for r in (b,c,m,v))
    assert b['candidate_identity']==c['candidate_identity']==m['candidate_identity']==v['native_terrain']
    assert b['restart_identity']==c['restart_identity'] and v['broken_sources']==0
    assert m['sha256']==v['paired_image_sha256']==file_identity(Path(v['paired_image']))['sha256']
    assert file_identity(Path(v['map_file']))==v['file']
    assert c['actual_raster']['new_measured']==440*520 and len(c['connected_approaches'])==3
    name='LP-F3-531-v4-'+b['candidate_identity']['sha256'][:10]
    terrain='terrain/fjord-review/'+name+'/candidate.tif'
    folder='restart/fjord-review/'+name+'/'
    sources={str(p.relative_to(HERE)):file_identity(p) for p in (HERE/'build.py',HERE/'form.py',HERE/'check.py',
        HERE/'map.py',HERE/'viewmap.py',HERE/'ownership.py',HERE/'OBLIGATIONS.json',latest('build','BUILD.json'),latest('check','CHECK.json'))}
    record=dict(scope='50 m fork review candidate',active=False,previous_manifest=b['signed_manifest'],files=sources,
        registry=b['registry_sha256'],candidate=terrain,restart=folder+'source-and-restart.npz',
        checked_approaches=c['connected_approaches'],fixed_samples=c['immutable_control_pixels_including_fork'],
        local_rough_bed_regraded=c['verified_local_regraded'],inherited_stage_preserved=c['inherited_wet_stage_exact'],
        fork_bed_m=c['fork_bed_m'],fork_stage_m=c['fork_stage_m'],modelled_bay=b['constructed_bay'],
        comparison=v['paired_image'],map=v['map_file'])
    manifest=args.out/'restart.json'
    manifest.write_text(json.dumps(record,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    files={terrain:(Path(b['candidate']),b['candidate_identity']),folder+'source-and-restart.npz':(Path(b['restart']),b['restart_identity']),
        folder+'restart.json':(manifest,file_identity(manifest))}
    pub=publish(store,'fjord-review-F3-531-v4-'+b['candidate_identity']['sha256'][:10],files,
        dict(scope='LP-F3 trunk 531 and orange o1605 review',review_only=True,activation=False),policy,args.work)
    for path,(_,identity) in files.items():assert file_identity(store/path)==identity
    (args.out/'PUBLISHED.json').write_text(json.dumps(dict(status='PASS',terrain=str(store/terrain),**pub),indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--work',type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(parents=True,exist_ok=True)
    try:run(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
