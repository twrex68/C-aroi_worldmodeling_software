"""Commit preserved preparation inputs and release the exact numerical boundary."""
import argparse
import datetime
import json
from prepare_carrand_region143_context_v3 import ROOT,E,P,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
from commit_carrand_context_growth_v1 import DOCS,git,paths
TAG='growth_preparation_support_v1'
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=('commit','release'));a=ap.parse_args()
identity=held(TAG);delivery,dr=passed('carrand_growth_preparation_delivery_v1')
assert delivery['accounting']['active_processes']==0 and identity['next_task']['region']==121 and identity['next_task']['step']==444
assert git('branch','--show-current').decode().strip()=='codex/carrand-input-inventory-20261010'
assert not paths(git('diff','--cached','--name-only','-z'))
if a.mode=='commit':
    inv=read(E+'carrand_growth_preparation_delivery_v1_inventory.json')
    for row in inv['files']:assert ref(row['path'])==row,row['path']
    candidates=paths(git('ls-files','--others','--exclude-standard','-z'))|paths(git('diff','--name-only','-z'))
    forensic={r['identity']['path'] for r in read(E+'carrand_controller_interruption_v2.json')['zero_filled_files']}
    selected={p for p in candidates if (p.startswith((T,P,E)) or p in DOCS) and p not in forensic and not p.endswith(('_stdout.log','_stderr.log'))}
    assert set(DOCS)<=selected and P+'carrand_system_contract_v130.json' in selected
    ordered=sorted(selected)
    for start in range(0,len(ordered),40):git('add','--',*ordered[start:start+40])
    assert paths(git('diff','--cached','--name-only','-z'))==selected
    git('-c','core.whitespace=cr-at-eol','diff','--cached','--check');git('commit','-q','-m','Preserve verified Carrand native preparation support and source rings')
    print(json.dumps(dict(commit=git('rev-parse','HEAD').decode().strip(),files=len(selected))));raise SystemExit(0)
milestone=git('rev-parse','HEAD').decode().strip()
for path in (E+'carrand_growth_preparation_delivery_v1.json',P+'carrand_system_contract_v130.json',T+'commit_carrand_growth_preparation_support_v1.py'):assert git('show','HEAD:'+path)==(ROOT/path).read_bytes()
edits={}
for path in DOCS[:4]:
    data=(ROOT/path).read_bytes().decode('utf-8');old='Region121 completed443/600; chain v3 is held before444 pending committed delivery.';assert data.count(old)==1
    data=data.replace(old,'Region121 completed443/600; the committed milestone releases chain v3 at444. Later immutable job receipts govern progress.')
    if path.endswith('HANDOFF_CARRAND_PILOT.md'):
        old='is held before Region121 step444.';assert data.count(old)==1;data=data.replace(old,'is released at Region121 step444.')
        old='Final delivery/local commit precedes release.';assert data.count(old)==1;data=data.replace(old,'Final delivery/local commit passed; exact release published.')
    edits[path]=data
release=CHAIN+'RELEASE_'+TAG+'.json'
save(release,dict(controller_pid=identity['controller_pid'],creation_filetime=identity['creation_filetime'],released_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),hold=ref(CHAIN+'HOLD_'+TAG+'.json'),ack=ref(CHAIN+'ACK_'+TAG+'.json'),bounded_delivery=dr,committed_milestone=milestone,next_region=121,next_step=444,reason='All52 preparation support partitions and296 surrounding source exports verified and retained in catalogue78. Resume unchanged erosion at444. Expanded source assembly, saddle carry and original native preparation remain pending; fitting targets unchanged.'))
for path,data in edits.items():(ROOT/path).write_bytes(data.encode('utf-8'))
note=f'\n\nContract130 committed as {milestone}; matching {TAG} release published for Region121 step444. Earlier held paragraphs describe the audit boundary. Policyv4 and numerical controls unchanged.\n'
for path in DOCS[4:]:
    with (ROOT/path).open('ab') as f:f.write(note.encode('utf-8'))
selected={release,*DOCS};git('add','--',*sorted(selected));assert paths(git('diff','--cached','--name-only','-z'))==selected
git('-c','core.whitespace=cr-at-eol','diff','--cached','--check');git('commit','-q','-m','Resume Carrand erosion at444 after preparation source preservation')
print(json.dumps(dict(release=ref(release),commit=git('rev-parse','HEAD').decode().strip())))
