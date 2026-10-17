"""Adapt read-only actual resume-boundary verification to the25-step native journal."""
from prepare_carrand_region143_context_v3 import ROOT,T
s=(ROOT/T/'verify_carrand_fit_region_recovery_v4.py').read_text(encoding='utf-8')
for a,b in (
    ("captured['one_step_at_original_dt']=kwargs['params']['n_steps']==1", "captured['native_chunk_at_original_dt']=kwargs['params']['n_steps']==25"),
    ('chunk_steps=1,pause_after_steps=done+1','chunk_steps=25,pause_after_steps=done+25'),
    ('one_completed_step=done==1','complete_native_prefix=done==25'),
    ('CARRAND_FIT_REGION_RECOVERY_VERIFIED_v4','CARRAND_NATIVE195_RECOVERY_VERIFIED_v1'),
    ('No second full step was executed by this verifier; full-size continuation comparison and remaining growth are separate.','No further erosion was executed by this verifier; native prefix continuation comparison and the remaining600-step schedule are separate.')):
    assert a in s,a;s=s.replace(a,b)
compile(s,'verify_carrand_native195_recovery_v1.py','exec')
with (ROOT/T/'verify_carrand_native195_recovery_v1.py').open('xb') as f:f.write(s.encode('utf-8'))
print('Native25-step recovery verifier prepared; no numerical job launched.')
