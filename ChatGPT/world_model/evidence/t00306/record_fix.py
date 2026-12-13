from world_model.harness.order_release import D,TICKET
from world_model.harness.replay_release import digest,read,require,REPO
from world_model.harness.queue import run
from world_model.harness.ticket_budget import QUEUE,locked_queue
from world_model.safe_io import write_new_json
from review import FILES
manifest=read(D/'INPUTS.json')
require(read(D/'verify_r1_owner.result.json')['exit_code']==1 and not (D/'verify_r1/out').exists(),'Unexpected first readback outcome')
for k,sha in manifest['software'].items():
    if digest(REPO/k)!=sha:require(digest(D/'before'/(REPO/k).name)==sha,'First owner source unavailable: '+k)
files=list(manifest['software'])+[(D/'coastal.py').relative_to(REPO).as_posix()]
v2=D/'INPUTS_v2.json'
write_new_json(v2,dict(previous_sha256=digest(D/'INPUTS.json'),software={k:digest(REPO/k) for k in files},
    sources={p.relative_to(REPO).as_posix():digest(p) for p in FILES.values()},prior_checkpoint=manifest['prior_checkpoint'],
    correction='The original verifier exited 1 without producing a result. The owner requires a fresh, initially absent output directory. Create it before writing the test log and retain tracebacks. Include the independently reopened coastal frontage and split-lake witnesses omitted from the initial frontier.'))
with locked_queue(QUEUE) as q:
    t=next(t for t in q['tickets'] if t['id']==TICKET)
    require(t['status']=='in_progress' and t['used']['fix_attempts']==0 and all(x['state']=='settled' for x in t['job_receipts'].values()),'Unexpected fix state')
    t['used']['fix_attempts']=1;t['input_manifest_sha256']=digest(v2);t['input_manifest']=v2.relative_to(REPO).as_posix()
run('render',QUEUE)
print('Recorded one fix and preserved the first review and verifier receipts.')
