"""Correct named policy prerequisites; retain v1's rejected setup/dependencies."""
from prepare_carrand_region143_context_v3 import ROOT,T
s=(ROOT/T/'prepare_carrand_local_growth_v1.py').read_text(encoding='utf-8')
s=s.replace('prepare_carrand_local_growth_v1','prepare_carrand_local_growth_v2').replace("stage='original_working_inputs'","stage='resampling'").replace("stage='floor_checkpoint'","stage='checkpoint'").replace("stage='first_step'","stage='growth'")
s=s.replace("carrand_local_region_%03d_growth_v1","carrand_local_region_%03d_growth_v2").replace("carrand_local_region_%03d_recovery_v1","carrand_local_region_%03d_recovery_v2")
needle="    refs=[row['control']"
assert needle in s
s=s.replace(needle,"    for name,stem0 in (('native_source','carrand_growth_preparation_inputs_v1'),('driver_preparation','carrand_growth_native_verified_v1')):\n        receipt,receipt_ref=passed(stem0);cfg['execution']['prerequisites'].append(dict(stage=name,receipt=receipt_ref,control=receipt['result']['control']))\n"+needle)
compile(s,'setup_v2','exec')
with (ROOT/T/'prepare_carrand_local_growth_v2.py').open('xb') as f:f.write(s.encode('utf-8'))
print('Named source/preparation/resampling/checkpoint gates restored. No numerical job ran under v1.')
