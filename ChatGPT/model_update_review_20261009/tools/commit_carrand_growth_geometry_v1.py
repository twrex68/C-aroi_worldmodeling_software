"""Commit preserved preparation inputs and release the exact numerical boundary."""
import argparse
import datetime
import json
from prepare_carrand_region143_context_v3 import ROOT,E,P,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
from commit_carrand_context_growth_v1 import DOCS,git,paths
TAG='growth_geometry_v1'
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=('commit','release'));a=ap.parse_args()
identity=held(TAG);delivery,dr=passed('carrand_growth_geometry_delivery_v1')
assert delivery['accounting']['active_processes']==0 and identity['next_task']['region']==121 and identity['next_task']['step']==479
assert git('branch','--show-current').decode().strip()=='codex/carrand-input-inventory-20261010'
assert not paths(git('diff','--cached','--name-only','-z'))
if a.mode=='commit':
    inv=read(E+'carrand_growth_geometry_delivery_v1_inventory.json')
    for row in inv['files']:assert ref(row['path'])==row,row['path']
    candidates=paths(git('ls-files','--others','--exclude-standard','-z'))|paths(git('diff','--name-only','-z'))
    forensic={r['identity']['path'] for r in read(E+'carrand_controller_interruption_v2.json')['zero_filled_files']}
    selected={p for p in candidates if (p.startswith((T,P,E)) or p in DOCS) and p not in forensic and not p.endswith(('_stdout.log','_stderr.log'))}
    assert set(DOCS)<=selected and P+'carrand_system_contract_v136.json' in selected
    ordered=sorted(selected)
    for start in range(0,len(ordered),40):git('add','--',*ordered[start:start+40])
    assert paths(git('diff','--cached','--name-only','-z'))==selected
    git('-c','core.whitespace=cr-at-eol','diff','--cached','--check');git('commit','-q','-m','Preserve verified Carrand native preparation support and source rings')
    print(json.dumps(dict(commit=git('rev-parse','HEAD').decode().strip(),files=len(selected))));raise SystemExit(0)
milestone=git('rev-parse','HEAD').decode().strip()
for path in (E+'carrand_growth_geometry_delivery_v1.json',P+'carrand_system_contract_v136.json',T+'commit_carrand_growth_geometry_v1.py'):assert git('show','HEAD:'+path)==(ROOT/path).read_bytes()
edits={}
for path in DOCS[:4]:
    data=(ROOT/path).read_bytes().decode('utf-8');old='Region121 completed478/600; chain v3 is held before479 pending committed delivery.';assert data.count(old)==1
    data=data.replace(old,'Region121 completed478/600; the committed milestone releases chain v3 at479. Later immutable job receipts govern progress.')
    if path.endswith('HANDOFF_CARRAND_PILOT.md'):
        old='is held before Region121 step479.';assert data.count(old)==1;data=data.replace(old,'is released at Region121 step479.')
        old='Final delivery/local commit precedes release.';assert data.count(old)==1;data=data.replace(old,'Final delivery/local commit passed; exact release published.')
    edits[path]=data
release=CHAIN+'RELEASE_'+TAG+'.json'
save(release,dict(controller_pid=identity['controller_pid'],creation_filetime=identity['creation_filetime'],released_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),hold=ref(CHAIN+'HOLD_'+TAG+'.json'),ack=ref(CHAIN+'ACK_'+TAG+'.json'),bounded_delivery=dr,committed_milestone=milestone,next_region=121,next_step=479,reason='Independent donor geometry, required whole-island maxima and full-sheet stamp-density equivalence verified and retained in catalogue84. Resume unchanged erosion at479. Native adapter/source-table equivalence and actual original preparation remain pending; fitting targets unchanged.'))
for path,data in edits.items():(ROOT/path).write_bytes(data.encode('utf-8'))
note=f'\n\nContract136 committed as {milestone}; matching {TAG} release published for Region121 step479. Earlier held paragraphs describe the audit boundary. Policyv4 and numerical controls unchanged.\n'
for path in DOCS[4:]:
    with (ROOT/path).open('ab') as f:f.write(note.encode('utf-8'))
selected={release,*DOCS};git('add','--',*sorted(selected));assert paths(git('diff','--cached','--name-only','-z'))==selected
git('-c','core.whitespace=cr-at-eol','diff','--cached','--check');git('commit','-q','-m','Resume Carrand erosion at479 after preparation source preservation')
print(json.dumps(dict(release=ref(release),commit=git('rev-parse','HEAD').decode().strip())))
