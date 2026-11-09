"""Record the author's attempt-7 detail field-review acceptance in the ledger.
REUSE CHECK: close_receiving_continuation_20261107 ledger conventions; the
exact delivered r2 plate and saved r5/readback identities. Acceptance covers
retained valleys/ridges/variety on the fitted window ONLY; drainage, water,
banks and novelty remain open. No caps, attempts or owners change here.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'receiving_fit_acceptance_20261109';out.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=ev/'repair25_approved_cycle_20261101.json';j=read(lp)
assert j['candidate_attempts_used']==7 and len(j['owners'])==307 and j['field_review_pending'] is False
shutil.copy2(lp,out/'before_acceptance_ledger.json')
rc=j['production_focused_plan_20261106']['connected_adaptation']['receiving_correction'];rj=rc['receiving_join_20261108']
assert rj['status']=='RECEIVING_JOIN_ASSEMBLED_ATTEMPT7_SAVED_FIELD_REVIEW_OPEN'
plate=ev/'receiving_join_fit_view_20261108_r2/visual/comparison.png'
fit=ev/'receiving_join_fit_20261108_r5';check=ev/'receiving_join_fit_readback_20261108'
fr=read(fit/'READBACK.json');cr=read(check/'READBACK.json')
assert sha(fit/'fitted.npz')==fr['payload_sha256']==cr['fit_sha256']
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
review=dict(question='Are connected valleys, ridges and variety retained after fitting?',
 author_reply='Yes, retained',reply_date='2026-11-09',recorded_utc=now,
 plate=str(plate.relative_to(root)),plate_sha256=sha(plate),
 fit_sha256=fr['payload_sha256'],readback_sha256=sha(check/'READBACK.json'),
 scope='Detail retention on the attempt-7 fitted window only; NOT drainage, water, bank-containment, novelty, production-field or final terrain acceptance.')
status='ATTEMPT7_DETAIL_ACCEPTED_WATER_BANK_NOVELTY_CHECKS_OPEN'
rj['status']='RECEIVING_JOIN_ATTEMPT7_DETAIL_FIELD_REVIEW_ACCEPTED';rj['field_review_20261109']=review
rc['status']=status;j['production_focused_plan_20261106']['connected_adaptation']['status']=status
j['production_focused_plan_20261106']['status']=status;j['status']=status
j['field_review_pending']=False;j['pending_decision']=None;j['written_utc']=now
save(lp,j);save(out/'ACCEPTANCE.json',dict(status=status,review=review,ledger_before_sha256=sha(out/'before_acceptance_ledger.json'),attempts_used=7,owners=307,no_counter_changed=True))
print(json.dumps(dict(status=status,plate_sha256=review['plate_sha256'],ledger=str(lp))))
