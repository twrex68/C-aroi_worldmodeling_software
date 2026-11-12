"""Record the approved intake increment, reusing the existing approval ledger."""
from pathlib import Path
from datetime import datetime, timezone
import json, os, shutil
R=Path(__file__).resolve().parents[4]; B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
p=B/'repair25_approved_cycle_20261101.json'; j=json.loads(p.read_text(encoding='utf-8-sig'))
al=j['production_focused_plan_20261106']['allowance_replacement_20261108']; cl=al['close_20261109']
assert len(j['owners'])==682 and cl['owned_seconds_remaining']==3.54
assert cl['new_output_bytes_remaining']==214324369 and cl['comparison_layouts_remaining']==0
o=B/'gedi_batches_approval_20261111'; o.mkdir()
shutil.copy2(p,o/'before_ledger.json')
approval=dict(written_utc=datetime.now(timezone.utc).isoformat(), author_reply_verbatim='approved',
    approved_request='60 additional processing seconds to validate both batches: coordinates, dates, required fields, duplicate observations and usable orbit coverage. Existing storage allowance is sufficient.',
    added_owned_seconds=60, added_output_bytes=0, added_layouts=0,
    scope='Read completed Georgia and Nebraska GEDI02_A V003 downloads in place; retain validation evidence. No terrain correction, source admission, composition, fitting or production test-suite expansion.',
    prior_remaining_seconds=3.54, remaining_seconds_after_approval=63.54)
(o/'APPROVAL.json').write_text(json.dumps(approval,indent=2)+'\n',encoding='utf-8')
cl['owned_seconds_remaining']+=60; al['owned_seconds_total']+=60; al['owned_seconds_remaining_at_record']+=60
j['gedi_batches_approval_20261111']=dict(path=str(o/'APPROVAL.json'),**approval)
j['status']='GEDI_COMPLEMENTARY_BATCH_VALIDATION_AUTHORIZED'; j['written_utc']=approval['written_utc']
t=p.with_suffix('.gedi-approval.tmp')
with t.open('xb') as f: f.write((json.dumps(j,indent=2,ensure_ascii=False)+'\n').encode()); f.flush(); os.fsync(f.fileno())
os.replace(t,p)
print('Approved intake allowance: 63.54 owned seconds; storage and layout limits unchanged.')
