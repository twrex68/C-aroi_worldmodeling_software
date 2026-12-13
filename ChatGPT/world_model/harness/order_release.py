"""Ticket-specific admission of saved-output review under the three-close stop."""
from pathlib import Path
from .replay_release import MODEL, REPO, PRIMARY, digest, read, require
from .ticket_budget import QUEUE
from .tile_repair_release import D as REPAIR

TICKET, ROUND = 'LP-T003', 't00306'
D = MODEL/'evidence'/ROUND
RELEASE = 'e7beaa60be658473cb5e9aaea73050b1ef279619da88e96f94a6cf6693a6b885'
STEPS = {'strip_r1':'strip.py', 'review_r1':'review.py', 'verify_r1':'verify.py',
         'review_r2':'review.py','verify_r2':'verify.py'}

def acknowledged(q,t,closes):
    if t.get('id') != TICKET or t.get('author_release') != RELEASE:
        return False
    s = read(D/'RELEASE.json')
    c = q['cycle']
    return (digest(D/'RELEASE.json') == RELEASE and closes == s['acknowledged_closes']
            and t['status'] in ('queued','in_progress') and t['budget'] == s['budget']
            and t['frozen_inputs'] == s['frozen_inputs'] and c['authorized_tickets'] == [TICKET]
            and c['id'] == TICKET and c['basis'] == RELEASE and c['status'] == 'active'
            and c['ceiling'] == {k:s['budget'][k] for k in ('jobs','owner_seconds')}
            and c['gate_exceptions'] == 0 and not (D/'checkpoint/CHECKPOINT.json').exists())

def check_reservation(q,tid,key,wall):
    rnd,job = key.split('/')
    require((tid,rnd)==(TICKET,ROUND) and job in STEPS and wall==120,'Outside T003 review')
    t = next(t for t in q['tickets'] if t['id']==tid)
    closed = sorted((x for x in q['tickets'] if x['closed_at']),key=lambda x:x['closed_at'])
    require(acknowledged(q,t,[[x['id'],x['closed_at']] for x in closed[-3:]]),'Review release differs')
    pre = read(D/(job+'_precheck.obligations.json'))
    require(pre['allowed'] and not pre['refusals'] and not pre['declaration'].get('accept')
            and pre['declaration']==read(D/('OBLIGATIONS.json' if job.startswith('review') else 'TILE.json'))
            and pre['registry_sha256']==digest(MODEL/'obligations/REGISTRY.json'),'Normal precheck required')
    manifest=D/('INPUTS_v2.json' if job.endswith('_r2') else 'INPUTS.json')
    require(digest(manifest)==t['input_manifest_sha256'] and
            all(digest(REPO/k)==v for k,v in read(manifest)['software'].items()),'Review software changed')
    if not job.startswith('review'):
        require(len(pre['tile_windows'])==2 and pre['saved_bundle_sha256']==digest(REPAIR/'bind_r2/out/BOUND.json'),
                'Saved strip controls required')

def authorize(project,declaration,worker,job,ident,round_id,report,command,registry_path):
    require((ident,round_id)==(TICKET,ROUND) and job in STEPS and not job.startswith('review')
            and Path(project).resolve()==PRIMARY and not registry_path and Path(worker).resolve()==D/STEPS[job]
            and declaration==read(REPAIR/'OBLIGATIONS.json'),'Unexpected strip review')
    q=read(QUEUE)
    t=next(t for t in q['tickets'] if t['id']==ident)
    closes=sorted((a for a in q['tickets'] if a['closed_at']),key=lambda a:a['closed_at'])
    require(t['status']=='in_progress' and acknowledged(q,t,[[a['id'],a['closed_at']] for a in closes[-3:]]),'No open review')
    receipt=t.get('job_receipts',{}).get(ROUND+'/'+job)
    if not command:
        require(not receipt and Path(report).resolve()==D/(job+'_precheck'),'Fresh precheck required')
        return
    py=PRIMARY/'ChatGPT/world_model/.venv/Scripts/python.exe'
    work,out=D/job/'w',D/job/'out'
    expected=[py,'-B','-m','world_model.owned_process_v4','--project',REPO,'--cwd',REPO,'--work',work,'--out',out,
              '--report',D/(job+'_owner'),'--memory-bytes',4294967296,'--output-bytes',3500000,
              '--min-free-bytes',68719476736,'--wall-seconds',120,'--cpu-count',4,'--',py,'-B',D/STEPS[job],
              '--root',PRIMARY,'--work',work,'--out',out]
    require(receipt and receipt['state']=='pending' and list(command)==list(map(str,expected))
            and Path(report).resolve()==D/(job+'_owner'),'Reserved review command required')
