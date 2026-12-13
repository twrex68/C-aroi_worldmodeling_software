"""Register a separate cycle under the queue lock, preserving both predecessor closes."""
import math
import shutil

from world_model.harness import harness_dashboard as dash
from world_model.harness.queue import run,transition
from world_model.harness.replay_release import MODEL,PRIMARY,REPO,read,digest,require
from world_model.harness.ticket_budget import QUEUE,locked_queue
from world_model.harness.tile_dispatch_release import TICKET,ROUND,D,RELEASE,BUNDLE,REPAIR
from world_model.harness.tile_repair_release import PRIOR
from world_model.safe_io import write_new_json


def rel(path):
    return path.relative_to(REPO).as_posix()


def main():
    before=read(QUEUE)
    spec=read(D/'RELEASE.json')
    require(digest(D/'RELEASE.json')==RELEASE and not any(t['id']==TICKET or t['status']=='in_progress' for t in before['tickets']),
            'Unexpected release, active writer or ticket collision')
    require(shutil.disk_usage(D).free > 68719476736+8*3500000,'Insufficient owner headroom')
    checkpoints={}
    for directory in (PRIOR,REPAIR):
        cp=read(directory/'checkpoint/CHECKPOINT.json')
        for path,sha in cp['records'].items():
            # The old mutable dashboard/queue were already verified at the repair opening.
            if directory==PRIOR and path in (rel(QUEUE),rel(QUEUE.with_name('DASHBOARD.html'))):
                if path==rel(QUEUE):
                    require(digest(REPAIR/'OPEN_QUEUE.json')==sha,'Original queue snapshot changed')
                continue
            require(digest(REPO/path)==sha,'Prior close changed '+path)
        t=next(t for t in before['tickets'] if t['id']==cp['ticket'])
        require(t['status']==cp['outcome'] and t['outcome']==read(directory/'OUTCOME.json')
                and t['used']==cp['ticket_used'], 'Prior usage or outcome differs')
        checkpoints[t['id']]=cp['cycle_usage']
    cap=read(PRIOR/'RELEASE.json')
    require(before['cycle']['status']=='closed' and before['cycle']['final_usage']==dash.owner_usage(before)==checkpoints['LP-T002R']
            and before['previous_cycles'][-1]['final_usage']==checkpoints['LP-T002']
            and spec['budget']['jobs']==cap['jobs']-sum(v['jobs'] for v in checkpoints.values())
            and spec['budget']['owner_seconds']==math.floor(cap['owner_seconds']-sum(v['owner_seconds'] for v in checkpoints.values()))
            and all(v['pending_seconds']==0 for v in checkpoints.values()),'Allocation differs')
    with (D/'OPEN_QUEUE.json').open('xb') as f:
        f.write(QUEUE.read_bytes())
    with (D/'OPEN_DASHBOARD.html').open('xb') as f:
        f.write(QUEUE.with_name('DASHBOARD.html').read_bytes())
    index=read(PRIOR/'INDEX.json')
    pinned=[BUNDLE, REPAIR/'verify_r1/out/READBACK.json', REPAIR/'checkpoint/CHECKPOINT.json', PRIOR/'INDEX.json']
    pinned += [BUNDLE.parent/w['file'] for w in read(BUNDLE)['windows']]
    for case in index['cases']:
        commit=MODEL/'evidence/tt27/build_r1/out'/case['folder']/'journal/commit-000001.json'
        blob=commit.parent/read(commit)['blob']['path']
        require(digest(commit)==case['commit_sha256'] and digest(blob)==case['blob_sha256'],'Journal changed')
        pinned += [commit,blob]
    for item in index['district_inputs'].values():
        require(digest(PRIMARY/item['path'])==item['sha256'],'Frozen district file differs')
    files=pinned+[D/n for n in ('open_ticket.py','dispatch.py','verify.py','run_job.ps1','COMMAND.txt','OBLIGATIONS.json',
              'RELEASE.json','LP-E002.txt','LP-E023.txt','P12.txt','P14.txt','P6.txt','LP-2.txt','35-65.txt')]
    files += [MODEL/n for n in ('saved_tile_dispatch.py','saved_tile_controls.py','trunk_tiles.py','lake_divergence.py',
        'checkpoint.py','safe_io.py','evidence/tf27/check_feeders.py','obligations/obligations_gate.py',
        'obligations/REGISTRY.json','obligations/registry_lib.py','harness/replay_release.py','harness/ticket_budget.py',
        'harness/tile_dispatch_release.py','harness/tile_repair_release.py')]
    write_new_json(D/'INPUTS.json',dict(files={rel(p):digest(p) for p in files},district_inputs=index['district_inputs'],
        closed_cycles=checkpoints))
    ticket=dict(id=TICKET,type='code',title='Dispatch the two saved river strips to native district and marine writers',
        discovered_from='LP-T002',depends_on=spec['depends_on'],ledger_rows=['LP-E002','LP-E023'],status='queued',
        consuming_step='Reopen district-owned native cells and tile handoffs through bounded river-rooted dispatch.',
        hypothesis='The four signed tile plans dispatch each finite cell once and preserve physical receivers and all shared heights.',
        stop='Stop at the first unmatched owner, receiver or seam height and preserve its native coordinate.',
        frozen_inputs=[dict(path=rel(p),sha256=digest(p)) for p in pinned],budget=spec['budget'],
        used=dict(jobs=0,owner_seconds=0,fix_attempts=0),agents=[],needs_author=True,author_release=RELEASE,
        release_record=rel(D/'RELEASE.json'),input_manifest_sha256=digest(D/'INPUTS.json'))
    ticket['pass']='Both clean orders and fresh persisted-prefix restart agree with independent all-cell native readback at both spans on both rivers.'
    with locked_queue(QUEUE) as q:
        require(q==before,'Queue changed at registration')
        q['previous_cycles'].append(dict(q['cycle'],checkpoint=rel(REPAIR/'checkpoint/CHECKPOINT.json')))
        q['cycle']=dict(id=TICKET,status='active',ceiling={k:ticket['budget'][k] for k in ('jobs','owner_seconds')},
                        authorized_tickets=[TICKET],gate_exceptions=0,basis=RELEASE)
        q['tickets'].append(ticket)
        transition(q,TICKET,'in_progress')
    run('render',QUEUE)
    print('Registered',TICKET,run('check',QUEUE),'tickets validated; closed cycles',checkpoints)

if __name__=='__main__':
    main()
