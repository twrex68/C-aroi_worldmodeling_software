"""Observe or request a cooperative boundary on the current replacement controller."""
import argparse
import datetime
import json
import os
from prepare_carrand_region143_context_v3 import ROOT,E,read,ref
from carrand_durable_metadata_v1 import save
from carrand_process_identity_v2 import process_identity,snapshot

CHAIN=E+'carrand_continuation_chain_v3/'
def current():
    launch=read(E+'carrand_continuation_chain_v3_launch.json');state=process_identity(launch['controller_pid'])
    assert state['live'] and state['creation_filetime']==launch['creation_filetime'],state
    return state
def held(tag):
    identity=current();ack=read(CHAIN+'ACK_'+tag+'.json')
    assert ack['controller_pid']==identity['pid'] and not ack['worker_active'] and not ack['numerical_job_interrupted']
    assert ack['hold']==ref(CHAIN+'HOLD_'+tag+'.json') and not (ROOT/CHAIN/('RELEASE_'+tag+'.json')).exists()
    processes=snapshot()['python_processes'];assert {p['pid'] for p in processes}=={identity['pid'],os.getpid()},processes
    return dict(controller_pid=identity['pid'],creation_filetime=identity['creation_filetime'],next_task=ack['next_task'],worker_active=False)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=('hold','held'));ap.add_argument('tag');a=ap.parse_args()
    assert a.tag.replace('_','').isalnum()
    if a.mode=='held':print(json.dumps(held(a.tag)));return
    identity=current();p=CHAIN+'HOLD_'+a.tag+'.json'
    save(p,dict(controller_pid=identity['pid'],creation_filetime=identity['creation_filetime'],
        requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        reason='Serial bounded original preparation for59 additional contexts, verification and preservation delivery; finish the active growth step before acknowledging.'))
    print(json.dumps(dict(hold=ref(p),controller=identity)))
if __name__=='__main__':main()
