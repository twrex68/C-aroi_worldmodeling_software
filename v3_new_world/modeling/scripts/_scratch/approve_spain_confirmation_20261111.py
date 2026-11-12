"""Record exact author replies and the incremental test allowance."""
from pathlib import Path
from datetime import datetime,timezone
import json,os,shutil
R=Path(__file__).resolve().parents[4]; B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
p=B/'repair25_approved_cycle_20261101.json'; j=json.loads(p.read_text(encoding='utf-8-sig')); al=j['production_focused_plan_20261106']['allowance_replacement_20261108']; cl=al['close_20261109']
assert len(j['owners'])==689 and cl['owned_seconds_remaining']==38.97 and cl['new_output_bytes_remaining']==177209079
o=B/'spain_confirmation_approval_20261111'; o.mkdir(); shutil.copy2(p,o/'before_ledger.json')
a=dict(written_utc=datetime.now(timezone.utc).isoformat(),source_confirmation_reply_verbatim='Confirm both masks',source_question='Confirm the linked Spanish exclusion masks: Cordoba adds 117.905 km2 and Guadalete adds 186.533125 km2; source support with recorded limitations, not final generated terrain.',resource_reply_verbatim='Approve 240 seconds',resource_question='240 additional processing seconds to complete the required local test suite, investigate a repeat timeout if needed, and publish the checked work.',added_owned_seconds=240,added_output_bytes=0,added_layouts=0,production_fitting_authorized=False)
(o/'APPROVAL.json').write_text(json.dumps(a,indent=2)+'\n',encoding='utf-8')
cl['owned_seconds_remaining']+=240; al['owned_seconds_total']+=240; al['owned_seconds_remaining_at_record']+=240
j['spain_confirmation_author_decisions_20261111']=dict(path=str(o/'APPROVAL.json'),**a); j['written_utc']=a['written_utc']
old=p.read_bytes(); raw=(json.dumps(j,indent=2,ensure_ascii=False)+'\n'); raw=raw.replace('\n','\r\n') if b'\r\n' in old else raw
t=p.with_suffix('.confirmation.tmp')
with t.open('xb') as f:f.write((b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw.encode()); f.flush(); os.fsync(f.fileno())
os.replace(t,p); print('Author decisions recorded; 278.97 seconds available. Exact masks will be recounted before bank update.')
