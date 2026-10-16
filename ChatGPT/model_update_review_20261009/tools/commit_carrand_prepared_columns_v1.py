"""Commit this verified input milestone, then release its exact boundary."""
import argparse
import datetime
import json
import subprocess
from prepare_carrand_region143_context_v3 import ROOT,E,P,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN


def git(*args):
    return subprocess.run(['git',*args],cwd=ROOT,check=True,capture_output=True).stdout


def paths(raw):return {p.decode('utf-8') for p in raw.split(b'\0') if p}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=('commit','release'));a=ap.parse_args()
    identity=held('prepared_height_columns_v1')
    delivery,dr=passed('carrand_prepared_columns_delivery_v1')
    assert delivery['accounting']['active_processes']==0
    assert git('branch','--show-current').decode().strip()=='codex/carrand-input-inventory-20261010'
    assert not paths(git('diff','--cached','--name-only','-z'))
    if a.mode=='commit':
        inv=read(E+'carrand_prepared_columns_delivery_v1_inventory.json')
        for row in inv['files']:assert ref(row['path'])==row,row['path']
        candidates=paths(git('ls-files','--others','--exclude-standard','-z'))|paths(git('diff','--name-only','-z'))
        docs={'ChatGPT/world_model/'+n for n in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')}
        forensic={r['identity']['path'] for r in read(E+'carrand_controller_interruption_v2.json')['zero_filled_files']}
        selected={p for p in candidates if (p.startswith((T,P,E)) or p in docs) and p not in forensic and not p.endswith(('_stdout.log','_stderr.log'))}
        assert docs<=selected and P+'carrand_system_contract_v118.json' in selected
        ordered=sorted(selected)
        for start in range(0,len(ordered),40):git('add','--',*ordered[start:start+40])
        assert paths(git('diff','--cached','--name-only','-z'))==selected
        git('-c','core.whitespace=cr-at-eol','diff','--cached','--check')
        git('commit','-q','-m','Preserve and verify every Carrand owned prepared height column')
        print(json.dumps(dict(commit=git('rev-parse','HEAD').decode().strip(),files=len(selected))))
    else:
        milestone=git('rev-parse','HEAD').decode().strip()
        for path in (E+'carrand_prepared_columns_delivery_v1.json',P+'carrand_system_contract_v118.json',T+'commit_carrand_prepared_columns_v1.py'):
            assert git('show','HEAD:'+path)==(ROOT/path).read_bytes(),path
        ack=read(CHAIN+'ACK_prepared_height_columns_v1.json')
        assert ack['next_task']['region']==121 and ack['next_task']['step']==267
        release=CHAIN+'RELEASE_prepared_height_columns_v1.json'
        save(release,dict(controller_pid=identity['controller_pid'],creation_filetime=identity['creation_filetime'],
            released_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            hold=ref(CHAIN+'HOLD_prepared_height_columns_v1.json'),ack=ref(CHAIN+'ACK_prepared_height_columns_v1.json'),
            bounded_delivery=dr,committed_milestone=milestone,next_region=121,next_step=267,
            reason='Complete owned prepared height columns passed independent full-cell verification and prior-operand comparisons. Catalogue66 preserves all assets. Resume unchanged erosion at267; whole fitting and hydrology remain pending.'))
        git('add','--',release)
        assert paths(git('diff','--cached','--name-only','-z'))=={release}
        git('-c','core.whitespace=cr-at-eol','diff','--cached','--check')
        git('commit','-q','-m','Resume Carrand erosion at step267 after prepared input preservation')
        print(json.dumps(dict(release=ref(release),commit=git('rev-parse','HEAD').decode().strip())))


if __name__=='__main__':main()
