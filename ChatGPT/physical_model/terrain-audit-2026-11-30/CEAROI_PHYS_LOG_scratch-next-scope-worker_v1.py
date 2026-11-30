"""Freeze a finite disjoint next scratch source cohort using exact review states."""
import csv
import hashlib
import json
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

SCOPE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r33/out/CEAROI_PHYS_LOG_scratch-source-scope_v1.json')
def sha(raw): return hashlib.sha256(raw).hexdigest()

def main(a):
    assert declared.record()['declaration']['no_world_region']
    audit=Path(__file__).parent
    assert sha(SCOPE.read_bytes())=='b76fda84cc42826c1b4bc8dd540b60b2c3b06dce5f97159e47a171bff3cbcb06'
    frozen=json.loads(SCOPE.read_text(encoding='utf-8'))
    reconp=audit/'CEAROI_PHYS_LOG_scratch-family-reconciliation_v1.json'
    recon=json.loads(reconp.read_text(encoding='utf-8'))
    states=set(json.loads((audit/'CEAROI_PHYS_LOG_source-review-states_v1.json').read_text(encoding='utf-8'))['full_body_aliases'])
    complete=set();mapids=[]
    shared=audit/'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
    with shared.open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            if r['semantic_review'] in states: complete.add(r['sha256'].lower())
    def walk(v):
        if isinstance(v,list):
            for x in v:walk(x)
        elif isinstance(v,dict):
            h=v.get('sha256')
            if isinstance(h,str) and any(v.get(k) in states for k in ('semantic_review','source_review','state','semantic_review_state','review_state','reading_state')):complete.add(h.lower())
            for x in v.values():
                if isinstance(x,(dict,list)):walk(x)
    for p in sorted(set(audit.glob('CEAROI_PHYS_LOG_*coverage*.json'))|set(audit.glob('CEAROI_PHYS_LOG_*reviewed-identities*.json'))):
        raw=p.read_bytes();walk(json.loads(raw));mapids.append(dict(path=str(p),sha256=sha(raw)))
    prior=set(h for b in recon['corrected_batches'] if b['index']<=2 for h in b['hashes'])
    assert len(prior)==343
    byhash={r['sha256']:r for r in frozen['pending']}
    chosen=[];family_rows=[]
    for f in sorted(recon['corrected_families'],key=lambda x:x['family']):
        hs=[h for h in f['hashes'] if h not in complete and h not in prior]
        if not hs:continue
        if chosen and len(chosen)+len(hs)>200:break
        chosen.extend(hs);family_rows.append(dict(family=f['family'],hashes=hs,already_closed_hashes=[h for h in f['hashes'] if h in complete]))
        if len(chosen)>=160:break
    assert 150<=len(chosen)<=200 and not set(chosen)&(complete|prior)
    rows=[byhash[h] for h in chosen]
    out=dict(scope='NEXT_PARENT_AUTHORIZED_FINITE_SCRATCH_COHORT',frozen_scope=str(SCOPE),frozen_scope_sha256=sha(SCOPE.read_bytes()),
        family_reconciliation=str(reconp),family_reconciliation_sha256=sha(reconp.read_bytes()),
        exact_count=len(rows),source_bytes=sum(r['bytes'] for r in rows),family_count=len(family_rows),families=family_rows,records=rows,
        prior_batches_excluded=[0,1,2],prior_batch_hashes=sorted(prior),prior_complete_count=len(complete),review_maps=mapids,
        shared_csv_sha256=sha(shared.read_bytes()),other_active_scratch_assignments=[],
        semantic_state='FROZEN_NOT_YET_CAPTURED_OR_READ',target_imports=0,target_executions=0,world_cells_read=0)
    p=a.out/'CEAROI_PHYS_LOG_scratch-next-source-scope_v1.json'
    p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(exact_count=out['exact_count'],source_bytes=out['source_bytes'],families=out['family_count'],first_family=family_rows[0]['family'],last_family=family_rows[-1]['family'],sha256=sha(p.read_bytes()))),flush=True)

if __name__=='__main__':dispatch(main)
