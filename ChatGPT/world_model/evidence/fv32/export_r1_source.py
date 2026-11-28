"""Retain the verified, local v5 fork and its executable restart lineage in the LP store."""
import argparse,json,os,traceback
from pathlib import Path
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent

def latest(job,name):
    return max(HERE.glob(job+'_r*/out/'+name),key=lambda p:int(p.parents[1].name.split('_r')[1]))

def run(work,out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json')
    b,c,m,v=[load_json(latest(job,doc)) for job,doc in [('build','BUILD.json'),('check','CHECK.json'),('map','MAP.json'),('viewmap','MAP.json')]]
    assert all(r['status']=='PASS' for r in (b,c,m,v))
    assert b['candidate_identity']==c['candidate_identity']==m['candidate_identity']==v['native_terrain']
    assert b['restart_identity']==c['restart_identity']
    assert b['baseline_identity']==c['baseline_identity']==m['previous_identity']
    assert c['wet_bed_and_stage_exact']==b['wet'] and c['southwest_fine_grid_response_reduced']
    assert v['broken_sources']==0 and v['paired_image_sha256']==m['sha256']
    assert file_identity(Path(v['map_file']))==v['file']
    assert file_identity(Path(m['review_image']))['sha256']==m['sha256']
    assert m['previous_relief_pixel_exact'] and m['physical_relief_size']==[520,440]
    assert file_identity(Path(m['native_relief_png']))==m['native_relief_identity']
    assert len(v['default_relief_layers'])==2 and len(v['optional_contour_layers'])==2
    assert c['dry_depressions_5cm']['new_locations']==0
    tag='LP-F3-531-v5-'+b['candidate_identity']['sha256'][:10]
    terrain='terrain/fjord-review/'+tag+'/candidate.tif'
    prefix='restart/fjord-review/'+tag+'/'
    record=dict(scope='LP-F3 review at the 531/o1605 fork',active=False,registry=b['registry_sha256'],
        previous_release=b['baseline_manifest'],previous_terrain=b['baseline_identity'],previous_restart=b['baseline_restart_identity'],
        numerical_terrain=terrain,flow_restart=prefix+'source-and-restart.npz',wet_exact=c['wet_bed_and_stage_exact'],
        protected=c['protected_exact'],stage=c['stage_m'],fork_bed=c['fork_bed_m'],terrain_change_m=c['dry_delta_p50_p90_p99_max_m'],
        comparison=m['review_image'],plain_shaded_relief=m['native_relief_png'],map=v['map_file'],
        sources={p.name:file_identity(p) for p in (HERE/'build.py',HERE/'relief.py',
        HERE/'map.py',HERE/'check.py',HERE/'viewmap.py',HERE/'OBLIGATIONS.json')})
    doc=out/'restart.json';doc.write_text(json.dumps(record,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    files={terrain:(Path(b['candidate']),b['candidate_identity']),prefix+'source-and-restart.npz':(Path(b['restart']),b['restart_identity']),
        prefix+'restart.json':(doc,file_identity(doc))}
    store=Path(policy['destination'])
    pub=publish(store,'fjord-review-'+tag,files,dict(scope=tag,review_only=True,activation=False),policy,work)
    for key,(_,identity) in files.items():assert file_identity(store/key)==identity
    (out/'PUBLISHED.json').write_text(json.dumps(dict(status='PASS',terrain=str(store/terrain),**pub),indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--work',type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(parents=True,exist_ok=True)
    try:run(a.work,a.out)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
