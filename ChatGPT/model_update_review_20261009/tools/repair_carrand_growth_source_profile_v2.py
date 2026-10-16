"""Retain required native-source and geometry gates in a fresh profile version."""
from prepare_carrand_region143_context_v3 import ROOT,T,E,ref
from carrand_durable_metadata_v1 import save
old=T+'prepare_carrand_growth_source_v1.py';new=T+'prepare_carrand_growth_source_v2.py'
s=(ROOT/old).read_text(encoding='utf-8')
before="cfg['execution']['prerequisites']=[]"
after="cfg['execution']['prerequisites']=[g for g in cfg['execution']['prerequisites'] if g['stage'] in ('native_source','geometry')]"
assert s.count(before)==1;s=s.replace(before,after)
for a,b in [('carrand_growth_source_plans_v1','carrand_growth_source_plans_v2'),('carrand_growth_source_plans_verified_v1','carrand_growth_source_plans_verified_v2'),('carrand_growth_source_part_%03d_v1','carrand_growth_source_part_%03d_v2'),("'prepare_carrand_growth_source_v1','plan_", "'prepare_carrand_growth_source_v1','prepare_carrand_growth_source_v2','repair_carrand_growth_source_profile_v2','plan_")]:
    assert a in s;s=s.replace(a,b)
compile(s,new,'exec')
with (ROOT/new).open('x',encoding='utf-8',newline='\n') as f:f.write(s)
save(E+'carrand_growth_source_profile_repair_v2.json',dict(passed=True,metadata_only=True,original=ref(old),successor=ref(new),retained_unadmitted_dependencies=ref('ChatGPT/world_model/profiles/carrand_growth_source_plans_v1_dependencies.json'),failure='Named preceding-stage receipts required: native_source and geometry were omitted by a fresh prerequisite list. No worker launched and no numerical output was produced.',fix='Retain both original successful bound gates, retain unique new stages, and use fresh v2 profile/output stems.',numerical_algorithm_changed=False,hold_released=False))
print('Fresh v2 profile builder retains mandatory native_source and geometry prerequisites.')
