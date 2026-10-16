"""Retain inherited preparation gates after a setup-only prerequisite rejection."""
import ast
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,ref,read
from carrand_durable_metadata_v1 import save

old=T+'prepare_carrand_texture_preparation_v1.py';new=T+'prepare_carrand_texture_preparation_v2.py'
source=(ROOT/old).read_text(encoding='utf-8')
assert "cfg['execution']['prerequisites']=[dict(stage='complete_preparation_inputs'" in source
source=source.replace("cfg['execution']['prerequisites']=[dict(stage='complete_preparation_inputs'","cfg['execution']['prerequisites'] += [dict(stage='complete_preparation_inputs'")
source=source.replace('carrand_texture_preparation_part_1_v1','carrand_texture_preparation_part_1_v2').replace('carrand_texture_preparation_part_2_v1','carrand_texture_preparation_part_2_v2')
source=source.replace("key+'_v1'","key+'_v2'")
source=source.replace("'prepare_carrand_texture_preparation_v1','run_carrand_texture_preparation_v1'",
    "'prepare_carrand_texture_preparation_v1','prepare_carrand_texture_preparation_v2','repair_carrand_texture_preparation_profile_v1','run_carrand_texture_preparation_v1'")
ast.parse(source)
with (ROOT/new).open('x',encoding='utf-8') as f:f.write(source)
assert not (ROOT/P/'carrand_texture_preparation_part_1_v1.json').exists()
assert not (ROOT/E/'carrand_texture_preparation_part_1_v1.work').exists()
save(E+'carrand_texture_preparation_setup_fix_v1.json',dict(passed=True,
    issue='Setup discarded inherited native_source/geometry prerequisite gates, so validate_policy rejected the incomplete profile before publication or worker launch.',
    error='ValueError: Named preceding-stage receipts required',old_source=ref(old),corrected_source=ref(new),
    retained_dependency_file=ref(P+'carrand_texture_preparation_part_1_v1_dependencies.json'),
    correction='Append the new completed-input gate while preserving all inherited bound preceding-stage receipts. Use fresh v2 profile paths.',
    numerical_worker_attempted=False,numerical_recipe_changed=False,policy_changed=False))
print('Fresh v2 builder retains all inherited prerequisite gates; no numerical attempt occurred.')
