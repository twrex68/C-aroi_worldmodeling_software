"""Commit the preserved source milestone and release its exact checkpoint."""
import argparse
import datetime
import json
from prepare_carrand_region143_context_v3 import ROOT,E,P,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
from commit_carrand_context_growth_v1 import DOCS,git,paths

ap=argparse.ArgumentParser();ap.add_argument('mode',choices=('commit','release'));a=ap.parse_args()
identity=held('pass2122_v1');delivery,dr=passed('carrand_saddle_components_delivery_v1')
assert delivery['accounting']['active_processes']==0 and identity['next_task']['region']==121 and identity['next_task']['step']==432
assert git('branch','--show-current').decode().strip()=='codex/carrand-input-inventory-20261010'
assert not paths(git('diff','--cached','--name-only','-z'))
if a.mode=='commit':
    inv=read(E+'carrand_saddle_components_delivery_v1_inventory.json')
    for row in inv['files']:assert ref(row['path'])==row,row['path']
    candidates=paths(git('ls-files','--others','--exclude-standard','-z'))|paths(git('diff','--name-only','-z'))
    forensic={r['identity']['path'] for r in read(E+'carrand_controller_interruption_v2.json')['zero_filled_files']}
    selected={p for p in candidates if (p.startswith((T,P,E)) or p in DOCS) and p not in forensic and not p.endswith(('_stdout.log','_stderr.log'))}
    assert set(DOCS)<=selected and P+'carrand_system_contract_v129.json' in selected
    ordered=sorted(selected)
    for start in range(0,len(ordered),40):git('add','--',*ordered[start:start+40])
    assert paths(git('diff','--cached','--name-only','-z'))==selected
    git('-c','core.whitespace=cr-at-eol','diff','--cached','--check');git('commit','-q','-m','Verify original saddle state and complete Carrand context components')
    print(json.dumps(dict(commit=git('rev-parse','HEAD').decode().strip(),files=len(selected))));raise SystemExit(0)
milestone=git('rev-parse','HEAD').decode().strip()
for path in (E+'carrand_saddle_components_delivery_v1.json',P+'carrand_system_contract_v129.json',T+'commit_carrand_saddle_components_v1.py'):
    assert git('show','HEAD:'+path)==(ROOT/path).read_bytes(),path
edits={}
for path in DOCS[:4]:
    data=(ROOT/path).read_bytes().decode('utf-8')
    old='Region 121 completed 431/600; chain v3 is held before 432 pending committed delivery.';assert data.count(old)==1
    data=data.replace(old,'Region 121 completed 431/600; the committed milestone releases chain v3 to continue at 432. Later immutable job receipts govern live progress.')
    if path.endswith('HANDOFF_CARRAND_PILOT.md'):
        old='is held before Region 121 step 432.';assert data.count(old)==1;data=data.replace(old,'is released to continue at Region 121 step 432.')
        old='Final delivery and local commit precede RELEASE_pass2122_v1.';assert data.count(old)==1;data=data.replace(old,'Final delivery and local commit passed; RELEASE_pass2122_v1 authorizes exact continuation.')
    edits[path]=data
release=CHAIN+'RELEASE_pass2122_v1.json'
save(release,dict(controller_pid=identity['controller_pid'],creation_filetime=identity['creation_filetime'],released_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    hold=ref(CHAIN+'HOLD_pass2122_v1.json'),ack=ref(CHAIN+'ACK_pass2122_v1.json'),bounded_delivery=dr,committed_milestone=milestone,next_region=121,next_step=432,
    reason='All 52 computation-only component candidates and original saddle fields are independently verified and retained. Catalogue77 preserves every prior asset and new array. Resume unchanged erosion at432. Native transient preparation, working-grid proofs and further erosion admission remain pending; existing fitting targets stay fixed.'))
for path,data in edits.items():(ROOT/path).write_bytes(data.encode('utf-8'))
note=f'\n\nContract129 committed as {milestone}; matching pass2122_v1 release published for Region121 step432. Current runtime status is released; earlier held paragraphs describe their audit boundary. Numerical controls and policyv4 remain unchanged.\n'
for path in DOCS[4:]:
    with (ROOT/path).open('ab') as f:f.write(note.encode('utf-8'))
selected={release,*DOCS};git('add','--',*sorted(selected));assert paths(git('diff','--cached','--name-only','-z'))==selected
git('-c','core.whitespace=cr-at-eol','diff','--cached','--check');git('commit','-q','-m','Resume Carrand erosion at step432 after verified saddle component preservation')
print(json.dumps(dict(release=ref(release),commit=git('rev-parse','HEAD').decode().strip())))
