"""Save exact full-sheet preparation noise for the59 closed texture contexts."""
import datetime
import subprocess
import sys
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from prepare_carrand_region143_noise_v2 import NAMES
from carrand_controller_identity_v1 import held
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    held('texture_dependencies_v1')
    source=(ROOT/T/'build_carrand_remaining_noise_v1.py').read_bytes().decode('utf-8')
    replacements={
        "assert survey['inputs']['context_schedule'] == cfg['inputs']['context_schedule']":"assert cfg['inputs']['context_survey'] == cfg['inputs']['context_schedule']",
        "box = entry['context_bbox']":"box = entry['native_bbox']",
        "len(rows) == len(schedule['regions']) == 63":"len(rows) == len(schedule['regions']) == 59",
        'CARRAND_REMAINING_NOISE_v1':'CARRAND_TEXTURE_NOISE_v1'}
    for old,new in replacements.items():
        assert source.count(old)==1,(old,source.count(old));source=source.replace(old,new)
    compile(source,'<texture noise worker>','exec')
    module='build_carrand_texture_noise_v1'
    with (ROOT/T/(module+'.py')).open('xb') as f:f.write(source.encode('utf-8'))
    spatial,sr=passed('carrand_texture_extended_contexts_verified_v2')
    spatial_profile=read(P+'carrand_texture_extended_contexts_verified_v2.json')
    chain=E+'carrand_texture_noise_chain_v1/'
    (ROOT/chain).mkdir(exist_ok=False)
    save(chain+'START.json',dict(started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),names=list(NAMES),
        contexts=spatial['result']['control'],serial=True,automatic_retry=False,stop_on_failure=True,
        scope='Original global noise algorithm, seeds, dtype and moments; retain all59 exact context crops for all11 original operands.'))
    completed=[]
    for name in NAMES:
        held('texture_dependencies_v1')
        cfg=read(P+'carrand_remaining_noise_'+name+'_v1.json')
        cfg['inputs']['context_schedule']=spatial['result']['control'];cfg['inputs']['context_survey']=spatial['result']['control']
        cfg['inputs']['boundary_hold']=spatial_profile['inputs']['boundary_hold'];cfg['inputs']['boundary_ack']=spatial_profile['inputs']['boundary_ack']
        cfg['execution']=spatial_profile['execution'].copy()
        cfg['execution']['prerequisites']=list(cfg['execution']['prerequisites'])+[dict(stage='all59_spatial_contexts',receipt=sr,control=spatial['result']['control'])]
        cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
        deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
        for path in (module+'.py','run_carrand_texture_noise_v1.py','carrand_controller_identity_v1.py','carrand_durable_metadata_v1.py'):
            sources[T+path]=ref(T+path)
        deps['sources']=[sources[k] for k in sorted(sources)]
        stem='carrand_texture_noise_'+name+'_v1';save(P+stem+'_dependencies.json',deps)
        cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
        validate_policy(cfg);save(P+stem+'.json',cfg)
        save(chain+name+'_START.json',dict(profile=ref(P+stem+'.json'),started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
        proc=subprocess.run([sys.executable,'-X','faulthandler','-B',str(ROOT/T/'launch_carrand_scoped_worker_v5.py'),'--report',E+stem+'.json'],cwd=ROOT)
        if proc.returncode:
            save(chain+'STOPPED.json',dict(failed_job=stem,returncode=proc.returncode,completed=completed,automatic_retry=False))
            raise SystemExit(proc.returncode)
        result,rr=passed(stem);doc=read(result['result']['control']['path'])
        assert doc['passed'] and all(doc['checks'].values()) and len(doc['regions'])==59
        save(chain+name+'_RESULT.json',dict(receipt=rr,control=result['result']['control'],seconds=result['seconds']))
        completed.append(name);print('Completed '+name,flush=True)
    save(chain+'COMPLETE.json',dict(passed=True,completed=completed,finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),full_driver_prepared=False))


if __name__=='__main__':main()
