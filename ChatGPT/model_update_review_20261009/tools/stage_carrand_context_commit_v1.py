"""Prepare exact506 release after completed context delivery, preserving older helpers."""
from prepare_carrand_region143_context_v3 import ROOT,T
s=(ROOT/T/'commit_carrand_local_schedules_v1.py').read_text(encoding='utf-8')
for a,b in (
    ('commit_carrand_local_schedules_v1','commit_carrand_context_schedules_v1'),
    ('carrand_local_schedules_delivery_v1','carrand_context_schedules_delivery_v1'),
    ("'local_schedules_v1'","'context_schedules_v1'"),
    ('carrand_system_contract_v141','carrand_system_contract_v142'),
    ('completed503/600','completed505/600'),('504','506'),('Contract141','Contract142'),('catalogue89','catalogue90'),
    ('Preserve complete localized Carrand erosion and exact replay','Preserve complete Carrand context erosion and native returns'),
    ('Localized full schedules and exact uninterrupted replay preserved','All51 rows-up context schedules and verified native returns preserved'),
    ('Remaining50 context schedules, native195 growth and terminal return integration remain pending','Native195 growth, principal schedules and whole fitting remain pending'),
    ('after localized schedule preservation','after complete context preservation')):
    assert a in s,a;s=s.replace(a,b)
compile(s,'commit_carrand_context_schedules_v1.py','exec')
with (ROOT/T/'commit_carrand_context_schedules_v1.py').open('xb') as f:f.write(s.encode('utf-8'))
print('Prepared exact506 commit/release helper; not executed.')
