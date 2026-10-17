"""Prepare the full-schedule wrapper for the verified localized native return."""
from prepare_carrand_region143_context_v3 import ROOT,T
s=(ROOT/T/'grow_carrand_small_region_full_v2.py').read_text(encoding='utf-8')
for old,new in (
    ('import grow_carrand_fit_region_step_v3 as original','import grow_carrand_fit_region_step_v4 as original'),
    ('returned,operator=original_return(current,',"returned,operator=v['return_native'](current,"),
    ('CARRAND_SMALL_GROWTH_PREFLIGHT_v2','CARRAND_LOCAL_GROWTH_PREFLIGHT_v1'),
    ('CARRAND_SMALL_REGION_FULL_GROWTH_v2','CARRAND_LOCAL_REGION_FULL_GROWTH_v1')):
    assert old in s;s=s.replace(old,new)
compile(s,'grow_carrand_local_region_full_v1.py','exec')
with (ROOT/T/'grow_carrand_local_region_full_v1.py').open('xb') as f:f.write(s.encode('utf-8'))
print('Prepared uninterrupted full-schedule consumer; numerical job not launched.')
