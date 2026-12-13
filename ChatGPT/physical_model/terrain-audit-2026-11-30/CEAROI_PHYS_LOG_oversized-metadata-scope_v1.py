"""Freeze the exact ten previously omitted JSON metadata records and strict551 debt."""
import hashlib
import json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120')
SUMMARY=BASE/'metadata_r3/out/CEAROI_PHYS_LOG_metadata-edges-summary_v1.json'
CAT=BASE/'authority_r1/out/CEAROI_PHYS_LOG_dataset-currentness_v5.jsonl'

def identity(p):
    before=p.stat(); h=hashlib.sha256()
    with p.open('rb') as f:
        while block:=f.read(1048576):h.update(block)
    after=p.stat()
    assert (before.st_size,before.st_mtime_ns)==(after.st_size,after.st_mtime_ns)
    return dict(path=str(p),bytes=after.st_size,sha256=h.hexdigest(),mtime_ns=after.st_mtime_ns)

def main(a):
    assert declared.record()['declaration']['no_world_region']
    summary=json.loads(SUMMARY.read_text(encoding='utf-8-sig'))
    deferred=summary['deferred']; assert len(deferred)==10
    rows=[]
    for r in deferred:
        p=Path(r['path']); assert p.suffix.lower()=='.json'
        try:
            ref=identity(p)
            with p.open('r',encoding='utf-8-sig') as f:head=f.read(4096)
            rows.append(dict(r,identity=ref,schema_head=head))
        except OSError as e:rows.append(dict(r,error=repr(e)))
    unmatched=[];total=0
    with CAT.open(encoding='utf-8') as f:
        for line in f:
            r=json.loads(line);total+=1
            if r['lineage_status']=='UNRESOLVED_LINEAGE':unmatched.append(r)
    assert total==57878 and len(unmatched)==551
    result=dict(scope='EXACT_TEN_GENERIC8MIB_OMISSIONS_AND_STRICT551',
        omission_source=identity(SUMMARY),records=rows,
        preserved_prior_errors=summary['errors'],
        dataset_catalog=identity(CAT),dataset_count=total,strict_unmatched=unmatched,
        strict_unmatched_count=len(unmatched),
        payloads_hashed=0,world_cells_read=0,targets_imported=0,targets_executed=0,
        currentness_not_reclassified=True)
    p=a.out/'CEAROI_PHYS_LOG_oversized-metadata-scope_v1.json'
    p.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(dict(records=len(rows),metadata_bytes=sum(r.get('identity',{}).get('bytes',0) for r in rows),unmatched=len(unmatched),sha256=identity(p)['sha256'])))

if __name__=='__main__':dispatch(main)
