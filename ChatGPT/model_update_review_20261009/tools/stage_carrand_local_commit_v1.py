"""Create a milestone-specific commit/release helper without touching old provenance."""
from prepare_carrand_region143_context_v3 import ROOT,T
s=(ROOT/T/'commit_carrand_native_growth_v1.py').read_text(encoding='utf-8')
for a,b in (
    ('growth_native195_v1','local_schedules_v1'),
    ('carrand_native_growth_delivery_v1','carrand_local_schedules_delivery_v1'),
    ('carrand_system_contract_v140','carrand_system_contract_v141'),
    ('commit_carrand_native_growth_v1','commit_carrand_local_schedules_v1'),
    ('completed496/600','completed503/600'),
    ('497','504'),('Contract140','Contract141'),('catalogue88','catalogue89'),
    ('Preserve Carrand native inputs and localized erosion recovery','Preserve complete localized Carrand erosion and exact replay'),
    ('Native195 inputs and localized real-step/recovery proofs preserved','Localized full schedules and exact uninterrupted replay preserved'),
    ('Remaining schedules, native195 growth and terminal return integration remain pending','Remaining50 context schedules, native195 growth and terminal return integration remain pending'),
    ('after preparation source preservation','after localized schedule preservation')):
    assert a in s,a;s=s.replace(a,b)
compile(s,'commit_carrand_local_schedules_v1.py','exec')
with (ROOT/T/'commit_carrand_local_schedules_v1.py').open('xb') as f:f.write(s.encode('utf-8'))
print('Prepared exact step504 delivery/commit/release helper; not executed.')
