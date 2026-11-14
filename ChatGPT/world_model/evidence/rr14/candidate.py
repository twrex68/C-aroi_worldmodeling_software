"""One approved saved candidate, using the existing identity-bound adapter."""
import argparse,hashlib,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
from world_model.district_carver import execute
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
D=Path(__file__).parent;approval=read(D/'APPROVAL.json')
planpath=a.root/approval['plan_path'];assert sha(planpath)==approval['plan_sha256'];plan=read(planpath)
profile=a.root/plan['profile']['path'];assert sha(profile)==plan['profile']['sha256']
assert approval['added_terrain_attempts']==1
(a.out/'ATTEMPT_STARTED.json').write_text(json.dumps(dict(profile=plan['profile'],seed=plan['seed'],attempt=17,
    author_approval_sha256=sha(D/'APPROVAL.json'),automatic_retry=False),indent=2)+'\n',encoding='utf-8')
try:execute(profile,a.root,a.out)
except Exception:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
