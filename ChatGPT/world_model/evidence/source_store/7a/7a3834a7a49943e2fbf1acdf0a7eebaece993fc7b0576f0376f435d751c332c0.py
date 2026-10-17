"""Retain original full-sheet noise for all52 verified growth contexts, serially."""
import argparse
import datetime
import subprocess
import sys
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from prepare_carrand_region143_noise_v2 import NAMES
from carrand_controller_identity_v2 import current,held,CHAIN
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy
TAG='growth_noise_v1'

def main():
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('hold','run'));a=ap.parse_args()
    if a.phase=='hold':
        state=current()
        save(CHAIN+'HOLD_'+TAG+'.json',dict(controller_pid=state['pid'],creation_filetime=state['creation_filetime'],requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reason='Save and verify original full-sheet noise for52 growth contexts. Finish active erosion first; numerical jobs remain serial and bounded.'))
        print(state);return
    state=held(TAG)
    source_ref=ref(T+'build_carrand_remaining_noise_v1.py')
    source=(ROOT/source_ref['path']).read_bytes().decode('utf-8')
    replacements={
        "assert survey['inputs']['context_schedule'] == cfg['inputs']['context_schedule']":"assert cfg['inputs']['context_survey'] == cfg['inputs']['context_schedule']",
        "box = entry['context_bbox']":"box = entry['native_bbox']",
        "len(rows) == len(schedule['regions']) == 63":"len(rows) == len(schedule['regions']) == 52",
        'CARRAND_REMAINING_NOISE_v1':'CARRAND_GROWTH_NOISE_v1'}
    for old,new in replacements.items():
        assert source.count(old)==1,(old,source.count(old));source=source.replace(old,new)
    compile(source,'growth noise worker','exec')
    module='build_carrand_growth_noise_v1'
    with (ROOT/T/(module+'.py')).open('xb') as f:f.write(source.encode('utf-8'))
    spatial,sr=passed('carrand_growth_spatial_measurements_v3')
    verified,vr=passed('carrand_region110_real_context_verified_v1')
    base=read(P+'carrand_region110_real_context_verified_v1.json')
    chain=E+'carrand_growth_noise_chain_v1/'
    (ROOT/chain).mkdir(exist_ok=False)
    save(chain+'START.json',dict(started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),names=list(NAMES),contexts=spatial['result']['control'],source_worker=source_ref,worker=ref(T+module+'.py'),only_source_replacements=replacements,serial=True,automatic_retry=False,stop_on_failure=True,inventory=ref(E+'carrand_saved_noise_inventory_v2.json'),scope='Original full-sheet noise seeds, recipes, float32 values and moments. Save all11 inputs over52 full contexts; geometry/global preparation remains separate.'))
    completed=[]
    for name in NAMES:
        state=held(TAG)
        cfg=read(P+'carrand_remaining_noise_'+name+'_v1.json')
        original_noise_prerequisite=[r for r in cfg['execution']['prerequisites'] if r['stage']=='original_noise_reference']
        assert len(original_noise_prerequisite)==1
        cfg['inputs']['context_schedule']=spatial['result']['control'];cfg['inputs']['context_survey']=spatial['result']['control']
        cfg['inputs']['boundary_hold']=ref(CHAIN+'HOLD_'+TAG+'.json');cfg['inputs']['boundary_ack']=ref(CHAIN+'ACK_'+TAG+'.json')
        cfg['controller_pid']=state['controller_pid']
        cfg['execution']=dict(base['execution'])
        cfg['execution']['prerequisites']=list(base['execution']['prerequisites'])+original_noise_prerequisite+[dict(stage='growth_noise_spatial',receipt=sr,control=spatial['result']['control']),dict(stage='growth_noise_branch',receipt=vr,control=verified['result']['control'])]
        cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
        deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
        for path in (module+'.py','run_carrand_growth_noise_v1.py','carrand_controller_identity_v2.py','carrand_process_identity_v2.py','carrand_durable_metadata_v1.py'):
            sources[T+path]=ref(T+path)
        deps['sources']=[sources[k] for k in sorted(sources)]
        stem='carrand_growth_noise_'+name+'_v1';save(P+stem+'_dependencies.json',deps)
        cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
        validate_policy(cfg);save(P+stem+'.json',cfg)
        save(chain+name+'_START.json',dict(profile=ref(P+stem+'.json'),started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
        proc=subprocess.run([sys.executable,'-X','faulthandler','-B',str(ROOT/T/'launch_carrand_scoped_worker_v5.py'),'--report',E+stem+'.json'],cwd=ROOT)
        if proc.returncode:
            save(chain+'STOPPED.json',dict(failed_job=stem,returncode=proc.returncode,completed=completed,automatic_retry=False))
            raise SystemExit(proc.returncode)
        result,rr=passed(stem);doc=read(result['result']['control']['path'])
        assert doc['passed'] and all(doc['checks'].values()) and len(doc['regions'])==52
        save(chain+name+'_RESULT.json',dict(receipt=rr,control=result['result']['control'],seconds=result['seconds']))
        completed.append(name);print('Completed '+name,flush=True)
    save(chain+'COMPLETE.json',dict(passed=True,completed=completed,finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),full_driver_prepared=False))

if __name__=='__main__':main()
