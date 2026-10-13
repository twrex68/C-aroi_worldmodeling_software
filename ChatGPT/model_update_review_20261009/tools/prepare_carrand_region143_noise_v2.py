"""Prepare or run eleven serial, single-attempt preparation-noise jobs."""
import argparse
import copy
from datetime import datetime,timezone
import subprocess
import sys
from prepare_carrand_region143_context_v3 import ROOT,read,ref,save,passed,P,E,T
from launch_carrand_scoped_worker_v5 import bound,validate_policy

NAMES=('fjord25','fjord8','fjord60','upland12','upland4','family12','family6','family3','familyk16','familyk8','familyk4')


def main():
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['prepare','run']);args=ap.parse_args()
    donor,dr=passed('carrand_fit_region_143_donors_verified_v1')
    if args.stage=='prepare':
        support,sr=passed('carrand_fit_region_143_preparation_support_v2')
        module='build_carrand_fit_region_noise_v2'
        for key in NAMES:
            basekey=key if not key.startswith('familyk') else 'family3'
            cfg=read(P+'carrand_fit_region_012_noise_'+basekey+'_v1.json')
            cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
            cfg['inputs'].update(preparation_support=support['result']['control'],donors_verified=donor['result']['control'])
            if key.startswith('familyk'):
                scale=int(key[7:]);cfg['noise']=dict(id=key,scale_km=scale,keys=['lp','lem_v13','family_k',scale],octaves=2)
                del cfg['inputs']['noise_reference']
            cfg['execution']=copy.deepcopy(read(P+'carrand_fit_region_143_donors_verified_v1.json')['execution'])
            cfg['execution']['prerequisites'].append(dict(stage='nonlocal_donors_verified',receipt=dr,control=donor['result']['control']))
            deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
            sources[T+module+'.py']=ref(T+module+'.py');sources[T+'launch_carrand_scoped_worker_v5.py']=ref(T+'launch_carrand_scoped_worker_v5.py')
            deps['sources']=[sources[k] for k in sorted(sources)]
            name='carrand_fit_region_143_noise_'+key+'_v2'
            save(P+name+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+name+'_dependencies.json')
            validate_policy(cfg);save(P+name+'.json',cfg)
        print('Prepared '+str(len(NAMES))+' bounded jobs');return
    chain=E+'carrand_fit_region_143_noise_chain_v2/'
    (ROOT/chain).mkdir(exist_ok=False)
    hold=E+'carrand_northern_growth_chain_v2/HOLD_carrand_region143_donors_v1.json'
    ack=read(hold.replace('HOLD_','ACK_'))
    assert ack['hold']==ref(hold) and not ack['worker_active'] and not (ROOT/hold.replace('HOLD_','RELEASE_')).exists()
    save(chain+'START.json',dict(started_utc=datetime.now(timezone.utc).isoformat(),names=list(NAMES),serial=True,automatic_retry=False,hold=ref(hold),donor_verification=dr))
    completed=[]
    for key in NAMES:
        stem='carrand_fit_region_143_noise_'+key+'_v2';receipt=E+stem+'.json'
        save(chain+key+'_START.json',dict(started_utc=datetime.now(timezone.utc).isoformat(),profile=ref(P+stem+'.json')))
        proc=subprocess.run([sys.executable,'-X','faulthandler','-B',str(ROOT/T/'launch_carrand_scoped_worker_v5.py'),'--report',receipt],cwd=ROOT)
        if proc.returncode:
            save(chain+'STOPPED.json',dict(failed_job=stem,returncode=proc.returncode,completed=completed,automatic_retry=False));raise SystemExit(proc.returncode)
        r,rr=passed(stem);control=read(bound(r['result']['control']).relative_to(ROOT).as_posix());assert control['passed']
        save(chain+key+'_RESULT.json',dict(receipt=rr,control=r['result']['control'],seconds=r['seconds']))
        completed.append(key);print('Completed '+key,flush=True)
    save(chain+'COMPLETE.json',dict(passed=True,completed=completed,finished_utc=datetime.now(timezone.utc).isoformat(),terrain_grown=False))


if __name__=='__main__':main()
