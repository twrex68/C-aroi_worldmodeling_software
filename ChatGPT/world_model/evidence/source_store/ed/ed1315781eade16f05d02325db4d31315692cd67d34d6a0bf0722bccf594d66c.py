"""Narrow a schedule-replacement pattern rejected before any source publication."""
import ast
from prepare_carrand_region143_context_v3 import ROOT,T,E,ref
from carrand_durable_metadata_v1 import save

old=T+'prepare_carrand_full_growth_sources_v1.py';new=T+'prepare_carrand_full_growth_sources_v2.py'
s=(ROOT/old).read_text(encoding='utf-8')
before="('steps=300,chunk_steps=','steps=total_steps,chunk_steps=')"
after="('        steps=300,chunk_steps=','        steps=total_steps,chunk_steps=')"
assert s.count(before)==1;s=s.replace(before,after);ast.parse(s)
assert not (ROOT/T/'grow_carrand_small_region_full_v2.py').exists()
with (ROOT/new).open('x',encoding='utf-8') as f:f.write(s)
save(E+'carrand_full_growth_builder_fix_v1.json',dict(passed=True,failed_source=ref(old),corrected_source=ref(new),
    issue='Source-generation exact-occurrence guard found two matches for steps=300,chunk_steps=, including an inherited_total_steps suffix. It stopped before publishing a worker or running any numerical code.',
    correction='Anchor the preflight steps replacement to its full indentation; the terminal completed/inherited step pair has a separate explicit replacement.',
    numerical_worker_attempted=False,numerical_recipe_changed=False,old_source_retained=True))
print('Retained rejected draft; fresh generator narrows the exact preflight replacement.')
