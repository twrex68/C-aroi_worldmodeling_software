"""Prepare exact512 release only after complete native195 delivery."""
from prepare_carrand_region143_context_v3 import ROOT,T
s=(ROOT/T/'commit_carrand_context_schedules_v1.py').read_text(encoding='utf-8')
for a,b in (
    ('commit_carrand_context_schedules_v1','commit_carrand_native195_completion_v1'),
    ('carrand_context_schedules_delivery_v1','carrand_native195_completion_delivery_v1'),
    ("'context_schedules_v1'","'native195_growth_v1'"),
    ('carrand_system_contract_v142','carrand_system_contract_v143'),
    ('completed505/600','completed511/600'),('506','512'),('Contract142','Contract143'),('catalogue90','catalogue91'),
    ('Preserve complete Carrand context erosion and native returns','Preserve native195 complete erosion and all52 raw context returns'),
    ('All51 rows-up context schedules and verified native returns preserved','Native195600-step evolution and all52 verified raw context returns preserved'),
    ('Native195 growth, principal schedules and whole fitting remain pending','Principal terminal schedules, whole fitting and hydrology remain pending'),
    ('after complete context preservation','after native195 completion preservation')):
    assert a in s,a;s=s.replace(a,b)
compile(s,'commit_carrand_native195_completion_v1.py','exec')
with (ROOT/T/'commit_carrand_native195_completion_v1.py').open('xb') as f:f.write(s.encode('utf-8'))
print('Prepared exact512 commit/release helper; not executed.')
