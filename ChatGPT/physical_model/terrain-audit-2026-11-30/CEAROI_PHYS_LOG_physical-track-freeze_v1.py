"""Freeze only exact physical_model/scripts body debt, source metadata only."""
import csv
import hashlib
import json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

INVENTORY=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/broadfamilies_r1/out/CEAROI_PHYS_LOG_broader-source-role-inventory_v1.jsonl')
HERE=Path(__file__).parent
def sha(b):return hashlib.sha256(b).hexdigest()
def main(a):
    assert declared.record()['declaration']['no_world_region']
    policy=HERE/'CEAROI_PHYS_LOG_source-review-states_v1.json'
    allowed=set(json.loads(policy.read_text(encoding='utf-8'))['full_body_aliases'])
    shared=HERE/'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
    raw=shared.read_bytes()
    with shared.open(encoding='utf-8-sig',newline='') as f:team=list(csv.DictReader(f))
    closed={r['sha256'] for r in team if r['semantic_review'] in allowed}
    relevant=[]
    with INVENTORY.open(encoding='utf-8') as f:
        for line in f:
            r=json.loads(line)
            aliases=[p for p in r['aliases'] if '/chatgpt/physical_model/scripts/' in p.replace('\\','/').lower()]
            if not aliases:continue
            relevant.append(dict(sha256=r['sha256'],path=r['path'],bytes=r['bytes'],physical_track_aliases=aliases,
                inventory_aliases=r['aliases'],shared_body_closed=r['sha256'] in closed,
                shared_states=sorted({q['semantic_review'] for q in team if q['sha256']==r['sha256']}),
                role='UNREVIEWED_BODY_ROLE_OPEN' if r['sha256'] not in closed else 'PRIOR_EXACT_BODY_CLOSURE'))
    pending=sorted((r for r in relevant if not r['shared_body_closed']),key=lambda r:(Path(r['path']).name,r['sha256']))
    out=dict(schema='finite-physical-track-source-roster-v1',inventory_path=str(INVENTORY),
        shared_path=str(shared),shared_sha256=sha(raw),shared_rows=len(team),shared_unique_sha256=len({r['sha256'] for r in team}),
        allowed_body_states=sorted(allowed),state_policy_sha256=sha(policy.read_bytes()),
        relevant_identities=len(relevant),prior_exact_body_closed=sum(r['shared_body_closed'] for r in relevant),
        pending_identities=len(pending),pending_source_bytes=sum(r['bytes'] for r in pending),
        identities=pending,reconciliation=relevant,target_source_bodies_opened=False,target_execution=False)
    p=a.out/'CEAROI_PHYS_LOG_physical-track-source-roster_v1.json'
    p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in out.items() if k not in ('identities','reconciliation','allowed_body_states')},ensure_ascii=False))
    for i,r in enumerate(pending):print(i,Path(r['path']).name,r['sha256'],r['bytes'])
if __name__=='__main__':dispatch(main)
