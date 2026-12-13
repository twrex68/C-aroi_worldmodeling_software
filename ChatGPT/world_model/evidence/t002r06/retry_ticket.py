"""Account for the failed first write and register its single scoped repair."""
from world_model.harness.queue import run
from world_model.harness.replay_release import REPO, digest, read, require
from world_model.harness.ticket_budget import QUEUE, locked_queue
from world_model.harness.tile_repair_release import D, ROUND, TICKET
from world_model.safe_io import write_new_json

def stage():
    old = read(D/'INPUTS.json')['files']
    files = {}
    for rel, signature in old.items():
        target = REPO/rel
        if digest(target) != signature:
            before = D/'first_attempt'/target.name
            require(digest(before)==signature, 'Missing original source: '+rel)
            files[before.relative_to(REPO).as_posix()] = signature
        files[rel] = digest(target)
    for path in (D/'bind_retry.py',D/'retry_ticket.py',D/'INPUTS.json',D/'bind_r1_owner.result.json',
                 D/'bind_r1_source.py',D/'bind_r1_owner.obligations.json'):
        files[path.relative_to(REPO).as_posix()] = digest(path)
    with locked_queue(QUEUE) as q:
        t=next(t for t in q['tickets'] if t['id']==TICKET)
        first=read(D/'bind_r1_owner.result.json')
        require(t['status']=='in_progress' and t['input_manifest_sha256']==digest(D/'INPUTS.json')
                and t['used']==dict(jobs=1,owner_seconds=first['elapsed_seconds'],fix_attempts=1)
                and first['exit_code']==1 and first['logical_output_bytes']==0 and not (D/'bind_r1/out').exists()
                and t['job_receipts'][ROUND+'/bind_r1']['state']=='settled'
                and read(D/'bind_r1_owner.obligations.json')['allowed'],'Unexpected first attempt')
        write_new_json(D/'INPUTS_v2.json',dict(files=files))
        t.update(last_fix_failed=True,initial_input_manifest_sha256=t['input_manifest_sha256'],
                 input_manifest_sha256=digest(D/'INPUTS_v2.json'),pending_fix_job=ROUND+'/bind_r2')
    run('render',QUEUE)

def settle():
    with locked_queue(QUEUE) as q:
        t=next(t for t in q['tickets'] if t['id']==TICKET)
        require(t.get('pending_fix_job')==ROUND+'/bind_r2' and t['used']['fix_attempts']==1
                and t['job_receipts'][t['pending_fix_job']]['state']=='settled','Expected second fix result')
        t.pop('pending_fix_job')
        t['used']['fix_attempts']+=1
        t['last_fix_failed']=read(D/'bind_r2_owner.result.json')['exit_code']!=0
    run('render',QUEUE)

if __name__=='__main__':
    import sys
    {'stage':stage,'settle':settle}[sys.argv[1]]()
