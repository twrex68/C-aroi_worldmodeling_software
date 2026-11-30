"""Fresh metadata-only rehash and exact body-reading ledger for finite syntax cohort."""
import hashlib,json,re
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
A=Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/.claude/worktrees/obligations-registry/ChatGPT/physical_model/terrain-audit-2026-11-30')
INDEX=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r21/out/CEAROI_PHYS_LOG_syntax-body-index_v1.json')
ROSTER=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/lakeclosure_r24/out/CEAROI_PHYS_LOG_lake-wrapper-syntax-role-unproven_v1.json')
def main(a):
    assert declared.record()['declaration']['no_world_region']
    done=set()
    for item in re.split(r'[,\s]+',(A/'CEAROI_PHYS_LOG_syntax-body-read-progress_v1.txt').read_text(encoding='utf-8-sig').strip()):
        if not item:continue
        bits=item.split('-');done.update(range(int(bits[0]),int(bits[-1])+1))
    index=json.loads(INDEX.read_text(encoding='utf-8-sig'))
    assert done==set(range(len(index['groups'])))==set(range(198))
    records=[]
    for n,g in enumerate(index['groups']):
        role='Scoped profile/dependency/manifest preparation; actual details and version boundaries in evidence table'
        if n==0:role='Receipt/control/source completion collector, no terrain array read'
        elif n<9:role='Saved JSON/schema inspector and arithmetic reporter'
        elif n==173:role='Exact JSON export schedule rebatching with flattened order/identity assertions'
        elif n==174:role='Exact disjoint rows-up/native JSON branch partition and retained source-record views'
        elif 175<=n<=193:role='Saved receipt/control summary; specific assertions and literal flags in evidence table'
        elif n==194:role='Full native interval/group partition proof over JSON plan, no elevation arrays'
        elif n==195:role='Full native receipt/control/payload hash and size accounting, regional shape proofs consumed'
        elif n==196:role='Owned missing-cell group/count/category reconciliation over saved JSON'
        elif n==197:role='Screen completion report/journal assertion reconciliation; v2 binds other-owner reports'
        for r in g['records']:
            p=Path(r['path']);raw=p.read_bytes();sha=hashlib.sha256(raw).hexdigest();assert sha==r['sha256']
            records.append(dict(path=str(p),sha256=sha,bytes=len(raw),family=g['family'],capture_index=n,capture=g['capture'],state='COMPLETE_LITERAL_BASELINE_AND_ALL_DELTAS_READ',body_review=True,actual_role=role,evidence='CEAROI_PHYS_LOG_syntax-body-evidence_v1.md',target_execution='NOT_ESTABLISHED_BY_SOURCE_READING',numerical_acceptance='NOT_IMPLIED'))
    frozen=json.loads(ROSTER.read_text(encoding='utf-8-sig'))['identities']
    assert {(r['path'],r['sha256']) for r in records}=={(r['path'],r['sha256']) for r in frozen}
    doc=dict(scope='Frozen syntax-role-unproven source bodies only',source_roster=dict(path=str(ROSTER),sha256=hashlib.sha256(ROSTER.read_bytes()).hexdigest()),capture_index=dict(path=str(INDEX),sha256=hashlib.sha256(INDEX.read_bytes()).hexdigest()),records=records,paths=len(records),unique_hashes=len({r['sha256'] for r in records}),families=len(done),source_bytes=sum(r['bytes'] for r in records),targets_executed=False)
    (a.out/'CEAROI_PHYS_LOG_syntax-body-coverage_v1.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:doc[k] for k in ('paths','unique_hashes','families','source_bytes','targets_executed')}))
if __name__=='__main__':dispatch(main)
