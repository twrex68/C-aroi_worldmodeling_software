"""Record only the author's three-layout increment, using the existing ledger."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, os, shutil
R=Path(__file__).resolve().parents[4]; B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
p=B/'repair25_approved_cycle_20261101.json'; j=read(p)
al=j['production_focused_plan_20261106']['allowance_replacement_20261108']; cl=al['close_20261109']
assert len(j['owners'])==671 and cl['comparison_layouts_remaining']==0
assert cl['owned_seconds_remaining']==506.1 and cl['new_output_bytes_remaining']==310680195
o=B/'spain_review_approval_20261111'; o.mkdir()
shutil.copy2(p,o/'before_ledger.json')
source=read(B/'spain_metadata_capacity_20261111/out/REPORT.json')
rows=[r for r in source['results'] if r.get('numeric_readback')]
for r in rows: assert hashlib.sha256((R/r['path']).read_bytes()).hexdigest()==r['sha256']
approval=dict(written_utc=datetime.now(timezone.utc).isoformat(),
    author_reply_verbatim='Approved, proceed with the three Spanish review layouts.',
    scope='One registered two-source screening contact and one exclusion confirmation layout per Spanish source; same retained 30 km windows.',
    added_layouts=3,added_owned_seconds=0,added_output_bytes=0,sources=rows,
    prior_admitted_area_km2=7254.796875,newly_admitted_area_km2=0,
    source_admission=False,composition_or_fitting=False,footprint_moves=False)
(o/'APPROVAL.json').write_text(json.dumps(approval,indent=2)+'\n',encoding='utf-8')
cl['comparison_layouts_remaining']=3; al['comparison_layouts_cumulative_ceiling']+=3
j['spain_review_approval_20261111']=dict(path=str(o/'APPROVAL.json'),**approval)
j['status']='SPANISH_REVIEW_AUTHORIZED_NO_ADMISSION'; j['written_utc']=approval['written_utc']
t=p.with_suffix('.approval.tmp'); t.write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8'); os.replace(t,p)
print('Three layouts authorized, ceiling 112; existing seconds and bytes unchanged.')
