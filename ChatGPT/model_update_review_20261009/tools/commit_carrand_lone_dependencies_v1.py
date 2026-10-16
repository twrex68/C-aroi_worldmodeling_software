"""Commit the whole input milestone and record its exact live continuation."""
import argparse
import datetime
import json
import subprocess
from prepare_carrand_region143_context_v3 import ROOT,E,P,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN

DOCS=['ChatGPT/world_model/'+n for n in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')]


def git(*args):return subprocess.run(['git',*args],cwd=ROOT,check=True,capture_output=True).stdout
def paths(raw):return {p.decode('utf-8') for p in raw.split(b'\0') if p}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=('commit','release'));a=ap.parse_args()
    identity=held('lone_spatial_dependencies_v1');delivery,dr=passed('carrand_lone_dependencies_delivery_v1')
    assert delivery['accounting']['active_processes']==0
    assert git('branch','--show-current').decode().strip()=='codex/carrand-input-inventory-20261010'
    assert not paths(git('diff','--cached','--name-only','-z'))
    if a.mode=='commit':
        inv=read(E+'carrand_lone_dependencies_delivery_v1_inventory.json')
        for row in inv['files']:assert ref(row['path'])==row,row['path']
        candidates=paths(git('ls-files','--others','--exclude-standard','-z'))|paths(git('diff','--name-only','-z'))
        forensic={r['identity']['path'] for r in read(E+'carrand_controller_interruption_v2.json')['zero_filled_files']}
        selected={p for p in candidates if (p.startswith((T,P,E)) or p in DOCS) and p not in forensic and not p.endswith(('_stdout.log','_stderr.log'))}
        assert set(DOCS)<=selected and P+'carrand_system_contract_v122.json' in selected
        ordered=sorted(selected)
        for start in range(0,len(ordered),40):git('add','--',*ordered[start:start+40])
        assert paths(git('diff','--cached','--name-only','-z'))==selected
        git('-c','core.whitespace=cr-at-eol','diff','--cached','--check')
        git('commit','-q','-m','Verify original Carrand lone spatial bounds and preserve checker fix')
        print(json.dumps(dict(commit=git('rev-parse','HEAD').decode().strip(),files=len(selected))))
        return
    milestone=git('rev-parse','HEAD').decode().strip()
    for path in (E+'carrand_lone_dependencies_delivery_v1.json',P+'carrand_system_contract_v122.json',T+'commit_carrand_lone_dependencies_v1.py'):
        assert git('show','HEAD:'+path)==(ROOT/path).read_bytes(),path
    ack=read(CHAIN+'ACK_lone_spatial_dependencies_v1.json')
    assert ack['next_task']['region']==121 and ack['next_task']['step']==338
    edits={}
    for path in DOCS[:4]:
        data=(ROOT/path).read_bytes().decode('utf-8')
        old='Region 121 completed 337/600; chain v3 is held before 338 pending committed delivery.'
        assert data.count(old)==1
        data=data.replace(old,'Region 121 completed 337/600; the committed milestone releases chain v3 to continue at 338. Later immutable job receipts govern live progress.')
        if path.endswith('HANDOFF_CARRAND_PILOT.md'):
            old='is held before Region 121 step 338.';assert data.count(old)==1
            data=data.replace(old,'is released to continue at Region 121 step 338.')
            old='Final delivery and local commit precede RELEASE_lone_spatial_dependencies_v1.';assert data.count(old)==1
            data=data.replace(old,'Final delivery and local commit passed; RELEASE_lone_spatial_dependencies_v1 authorizes exact continuation.')
        edits[path]=data
    release=CHAIN+'RELEASE_lone_spatial_dependencies_v1.json'
    save(release,dict(controller_pid=identity['controller_pid'],creation_filetime=identity['creation_filetime'],
        released_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        hold=ref(CHAIN+'HOLD_lone_spatial_dependencies_v1.json'),ack=ref(CHAIN+'ACK_lone_spatial_dependencies_v1.json'),
        bounded_delivery=dr,committed_milestone=milestone,next_region=121,next_step=338,
        reason='Original lone geometry bounds and independent graph checks passed; verifier failure/fix retained. Catalogue70 preserves all assets. Resume unchanged erosion at338. Refine conservative dependencies before new erosion admission; full numerical context, whole fits and hydrology remain pending.'))
    for path,data in edits.items():(ROOT/path).write_bytes(data.encode('utf-8'))
    note=f'\n\nContract122 committed as {milestone}; the matching lone_spatial_dependencies_v1 release was published for Region121 step338. The current runtime status is released; older held-state paragraphs describe their audit boundary. Numerical controls and policyv4 are unchanged.\n'
    for path in DOCS[4:]:
        with (ROOT/path).open('ab') as stream:stream.write(note.encode('utf-8'))
    selected={release,*DOCS};git('add','--',*sorted(selected))
    assert paths(git('diff','--cached','--name-only','-z'))==selected
    git('-c','core.whitespace=cr-at-eol','diff','--cached','--check')
    git('commit','-q','-m','Resume Carrand erosion at step338 and refresh live handoff status')
    print(json.dumps(dict(release=ref(release),commit=git('rev-parse','HEAD').decode().strip())))


if __name__=='__main__':main()
