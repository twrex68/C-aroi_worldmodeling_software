"""Commit verified recovery, release its exact initial gate, and inspect progress."""
import argparse
import datetime
import json
import subprocess
from prepare_carrand_region143_context_v3 import ROOT,E,P,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_process_identity_v2 import process_identity,snapshot

def git(*args):return subprocess.run(['git',*args],cwd=ROOT,check=True,capture_output=True).stdout
def paths(raw):return {v.decode('utf-8') for v in raw.split(b'\0') if v}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=('commit','release','observe'));a=ap.parse_args()
    chain=E+'carrand_continuation_chain_v3/';launch=read(E+'carrand_continuation_chain_v3_launch.json')
    identity=process_identity(launch['controller_pid'])
    if a.mode=='observe':
        starts=sorted((ROOT/chain).glob('JOB_*_START.json'));results=sorted((ROOT/chain).glob('JOB_*_RESULT.json'))
        print(json.dumps(dict(controller=identity,processes=snapshot()['python_processes'],
            starts=len(starts),results=len(results),
            latest_start=read(starts[-1].relative_to(ROOT).as_posix()) if starts else None,
            latest_result=read(results[-1].relative_to(ROOT).as_posix()) if results else None,
            stopped=read(chain+'STOPPED.json') if (ROOT/chain/'STOPPED.json').exists() else None,
            complete=(ROOT/chain/'COMPLETE.json').exists())))
        return
    assert identity['live'] and identity['creation_filetime']==launch['creation_filetime']
    assert not (ROOT/chain/'RUN_RELEASE.json').exists() and not list((ROOT/chain).glob('JOB_*'))
    delivery,delivery_ref=passed('carrand_boundary_delivery_v1')
    assert git('branch','--show-current').decode().strip()=='codex/carrand-input-inventory-20261010'
    assert not paths(git('diff','--cached','--name-only','-z'))
    if a.mode=='commit':
        for row in read(E+'carrand_boundary_delivery_v1_inventory.json')['files']:assert ref(row['path'])==row,row['path']
        candidates=paths(git('ls-files','--others','--exclude-standard','-z'))|paths(git('diff','--name-only','-z'))
        docs={'ChatGPT/world_model/'+n for n in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')}
        forensic={r['identity']['path'] for r in read(E+'carrand_controller_interruption_v2.json')['zero_filled_files']}
        selected={p for p in candidates if (p.startswith((T,P,E)) or p in docs) and p not in forensic and not p.endswith(('_stdout.log','_stderr.log'))}
        assert docs<=selected and P+'carrand_system_contract_v114.json' in selected
        ordered=sorted(selected)
        for start in range(0,len(ordered),40):git('add','--',*ordered[start:start+40])
        assert paths(git('diff','--cached','--name-only','-z'))==selected
        git('-c','core.whitespace=cr-at-eol','diff','--cached','--check')
        git('commit','-q','-m','Close Carrand texture inputs and recover exact held growth boundary')
        print(json.dumps(dict(commit=git('rev-parse','HEAD').decode().strip(),files=len(selected))))
    else:
        milestone=git('rev-parse','HEAD').decode().strip()
        for p in (E+'carrand_boundary_delivery_v1.json',P+'carrand_system_contract_v114.json',P+'carrand_continuation_plan_v3.json',T+'commit_carrand_restart_v1.py'):
            assert git('show','HEAD:'+p)==(ROOT/p).read_bytes(),p
        release=chain+'RUN_RELEASE.json'
        save(release,dict(controller_pid=launch['controller_pid'],creation_filetime=launch['creation_filetime'],
            start=ref(chain+'START.json'),released_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            bounded_delivery=delivery_ref,committed_milestone=milestone,next_region=121,next_step=145,
            reason='All5654 retained assets and four journals revalidated. All59 extra-region spatial/noise inputs delivered. Resume unchanged serial large schedules from exact saved state; no terrain or hydrology completion is implied.'))
        git('add','--',release);assert paths(git('diff','--cached','--name-only','-z'))=={release}
        git('-c','core.whitespace=cr-at-eol','diff','--cached','--check')
        git('commit','-q','-m','Release recovered Carrand growth queue from step145')
        print(json.dumps(dict(release=ref(release),commit=git('rev-parse','HEAD').decode().strip())))

if __name__=='__main__':main()
