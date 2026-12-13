"""Open the existing review row only, archiving the closed predecessor cycle."""
import shutil
from world_model.harness.order_release import D,RELEASE,TICKET
from world_model.harness.replay_release import REPO,MODEL,PRIMARY,read,digest,require
from world_model.harness.ticket_budget import QUEUE,locked_queue
from world_model.harness.queue import transition,run
from world_model.safe_io import write_new_json
from world_model.harness.harness_dashboard import owner_usage
from review import FILES

def rel(p):return p.relative_to(REPO).as_posix()
before=read(QUEUE)
prior=MODEL/'evidence/t002s06/checkpoint/CHECKPOINT.json'
cp=read(prior);spec=read(D/'RELEASE.json')
require(digest(prior)==spec['prior_checkpoint'] and all(digest(REPO/k)==v for k,v in cp['records'].items()),'Prior close inventory differs')
t=next(t for t in before['tickets'] if t['id']==TICKET)
require(t['status']=='queued' and t['budget']==spec['budget'] and t['frozen_inputs']==spec['frozen_inputs']
    and all(digest(REPO/i['path'])==i['sha256'] for i in t['frozen_inputs'])
    and before['cycle']['status']=='closed' and before['cycle']['final_usage']==owner_usage(before)
    and len(read(D/'LOOKUPS.json')['places'])==126 and shutil.disk_usage(D).free>68719476736+12*3500000,'Opening state differs')
software=[D/n for n in ('strip.py','review.py','verify.py','finish_order.py','document.py','lookup.py','run_job.ps1','TILE.json','OBLIGATIONS.json','COMMAND.txt','RELEASE.json')]
software += [MODEL/n for n in ('harness/order_release.py','harness/replay_release.py','harness/ticket_budget.py','obligations/obligations_gate.py')]
sources={rel(v):digest(v) for v in FILES.values()}
write_new_json(D/'INPUTS.json',dict(software={rel(p):digest(p) for p in software},sources=sources,prior_checkpoint=digest(prior)))
with locked_queue(QUEUE) as q:
    require(q==before and all(t['status']!='in_progress' for t in q['tickets']),'Another ticket active')
    for src,name in [(QUEUE,'OPEN_QUEUE.json'),(QUEUE.with_name('DASHBOARD.html'),'OPEN_DASHBOARD.html')]:
        with (D/name).open('xb') as f:f.write(src.read_bytes())
    q.setdefault('previous_cycles',[]).append(dict(q['cycle'],checkpoint=rel(prior)))
    q['cycle']=dict(id=TICKET,status='active',ceiling={k:spec['budget'][k] for k in ('jobs','owner_seconds')},authorized_tickets=[TICKET],gate_exceptions=0,basis=RELEASE)
    t=next(t for t in q['tickets'] if t['id']==TICKET)
    t.update(author_release=RELEASE,needs_author=True,release_record=rel(D/'RELEASE.json'),input_manifest_sha256=digest(D/'INPUTS.json'))
    transition(q,TICKET,'in_progress')
run('render',QUEUE)
print(run('check',QUEUE),'queue entries. Opened LP-T003 only.')
