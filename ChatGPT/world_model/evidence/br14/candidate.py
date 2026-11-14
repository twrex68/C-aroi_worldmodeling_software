"""Execute the one identity-bound approved profile through the existing adapter."""
import argparse,hashlib,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
from world_model.district_carver import execute
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
plan=json.loads((a.root/'ChatGPT/world_model/evidence/fi13/prepare_r1/out/NEXT_ROUND_PLAN.json').read_text(encoding='cp1252'))
binding=read(Path(__file__).parent/'registration_r1/out/REGISTRATION.json')
assert binding['passed'] and binding['original_profile']==plan['profile']
profile=a.root/binding['corrected_profile']['path'];assert sha(profile)==binding['corrected_profile']['sha256']
approval=read(Path(__file__).parent/'APPROVAL.json')
assert approval['added_terrain_attempts']==1
(a.out/'ATTEMPT_STARTED.json').write_text(json.dumps(dict(profile=binding['corrected_profile'],original_profile=plan['profile'],seed=plan['seed'],attempt=16,
    author_approval_sha256=sha(Path(__file__).parent/'APPROVAL.json'),automatic_retry=False),indent=2)+'\n')
try:
    execute(profile,a.root,a.out)
except Exception:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
    raise
