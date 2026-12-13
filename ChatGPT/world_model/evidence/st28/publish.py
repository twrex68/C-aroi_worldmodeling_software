"""Place the signed 24/74 joined terrain and reusable hydraulic controls in the D-117 store."""
import argparse
import json
import os
from pathlib import Path

from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

E = Path(__file__).resolve().parents[1]
POLICY = E/'rg28/EXTERNAL_RETENTION.json'

def save(out, data):
    out.mkdir(exist_ok=True, parents=True)
    (out/'CHECK.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')

def main(out, work):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    policy = load_json(POLICY)
    assert policy['destination'] == r'F:\LP-terrain' and policy['cap_bytes']==10**12
    delivery = E/'ex28/export_r1/out'
    index = load_json(delivery/'DELIVERY.json')
    assert index['status']=='PASS'
    files = {}
    def use(name, src, expected=None):
        actual = file_identity(src)
        if expected is not None and actual != expected:
            raise ValueError(f'Verification identity differs for {name}')
        files[name] = (src, actual)
    use('terrain/24-74/coastal-plain-50m.tif', delivery/'LP_24-74_coastal_plain_50m.tif', index['terrain'])
    use('water/24-74/channel-levels.csv', delivery/'LP_24-74_channel_levels.csv',index['channel_control'])
    use('restart/24-74/export.json',delivery/'DELIVERY.json')
    checks = E/'fh27/check_r1/out/CHECK.json'
    use('restart/24-74/verification.json', checks)
    water = E/'fh27/water_r1/out'
    profiles = load_json(water/'WATER.json')
    use('water/24-74/channel-profiles-50m.npz',water/'HYDRAULIC_PROFILES.npz',profiles['payload'])
    use('water/24-74/profile-metadata.json',water/'WATER.json')
    network = E/'cg27/stages_r2/out'
    assert file_identity(network/'NETWORK.npz')['sha256'] == profiles['source_network_sha256']
    use('drainage/24-74/network.npz',network/'NETWORK.npz')
    use('drainage/24-74/grades.json',network/'STAGES.json',index['normalized_stage_source'])
    use('drainage/24-74/lake-plain-ring.npz',E/'lk28/ring_r1/out/RING.npz')
    use('drainage/24-74/lake-rule.json',E/'lk28/ring_r1/out/CHECK.json')
    for i,label in enumerate(('north','south')):
        directory = E/'fh27'/(label+'_r1')/'out'
        use(f'restart/24-74/{label}/BUILD.json',directory/'BUILD.json')
        path = directory/'terrain/journal/commit-000001.json'
        use(f'restart/24-74/{label}/journal/'+path.name,path,index['input_journals'][i]['commit'])
        blob = load_json(path)['blob']['path']
        use(f'restart/24-74/{label}/journal/'+blob,path.parent/blob,index['input_journals'][i]['terrain_payload'])
    use('restart/whole-LP/work-windows.json',E/'wh27/measure_r1/out/WORK_WINDOWS.json')
    use('restart/whole-LP/production-policy.json',POLICY)
    summary = dict(location='24/74',dry_samples=index['dry_samples'],area_km2=index['area_km2'],
        marine_samples=index['marine_samples'],verified_tiles=2,conditional_channel_stations=index['conditional_water_stations'],
        channel_datum='Stage fraction times complete rebuilt shore-plain mean less 35 m (applied to the lake head). Marine stage 0 m.',
        status=index['construction_status'])
    result = publish(Path(policy['destination']),'24-74-coast-001',files,summary,policy,work)
    save(out,dict(status='PASS',**result))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('work','out'):
        p.add_argument('--'+key,required=True,type=Path)
    args,_=p.parse_known_args()
    try:
        main(args.out,args.work)
    except Exception:
        import traceback
        args.out.mkdir(exist_ok=True,parents=True)
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
