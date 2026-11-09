"""Read existing owner receipts and compare the two accounting clocks."""
from pathlib import Path
from datetime import datetime, timezone
import json, shutil
OUT=Path(__file__).parent
ROOT=OUT.parents[1]
E=ROOT/'ChatGPT/world_model/evidence'
B=E/'LP_R04_20261025'
load=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
parse=lambda s:datetime.fromisoformat(s.replace('Z','+00:00')).astimezone(timezone.utc)
start=parse('2026-11-02T17:47:41Z');end=parse('2026-11-09T17:47:41Z');approval=parse('2026-11-09T03:40:00Z')
ledger=load(B/'repair25_approved_cycle_20261101.json')
registered={str(Path(x['result']).resolve()).casefold() for x in ledger['owners']}
receipts=[]
for p in [*E.glob('*owner*.result.json'),*B.glob('*owner*.result.json'),*(E/'swap_null_proofs_20261108').glob('*owner*.result.json')]:
    d=load(p)
    if d.get('schema')!='owned-process-result-v1' or not d.get('written_utc'): continue
    t=parse(d['written_utc'])
    if not start<=t<=end: continue
    receipts.append(dict(path=str(p.relative_to(ROOT)),utc=t.isoformat(),seconds=d['elapsed_seconds'],
                         state=d['state'],exit_code=d.get('exit_code'),peak_bytes=d.get('accounting',{}).get('reported_peak_job_memory_bytes'),
                         in_old_owner_list=str(p.resolve()).casefold() in registered,post_approval=t>=approval))
after=[r for r in receipts if r['post_approval']]
groups={}
for key,terms in {'earth_gap':['source_gap_','source_reconstruction'], 'receiving_join':['receiving_join_'],
                  'swap_null':['swap_null_proofs_'], 'source_variety':['source_variety_']}.items():
    rows=[r for r in receipts if any(t in r['path'] for t in terms)]
    groups[key]={'owners':len(rows),'seconds':sum(r['seconds'] for r in rows)}
res={'scope':'Known owner-receipt directories; completion timestamps select interval, not all host activity.',
     'window_receipts':len(receipts),'window_seconds':sum(r['seconds'] for r in receipts),
     'post_approval_seconds':sum(r['seconds'] for r in after),
     'derived_replacement_remaining_seconds':28800-sum(r['seconds'] for r in after),
     'post_approval_omitted_from_old_owner_list':[r for r in after if not r['in_old_owner_list']],
     'groups':groups,'disk_free_bytes_now':shutil.disk_usage(ROOT).free,'receipts':receipts}
(OUT/'resource_reconciliation.json').write_text(json.dumps(res,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in res.items() if k not in ['receipts','post_approval_omitted_from_old_owner_list']},indent=2))
print('Post-approval owners omitted from old owner list:',len(res['post_approval_omitted_from_old_owner_list']))
