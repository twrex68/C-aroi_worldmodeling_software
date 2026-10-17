"""Apply the existing whole-feature/noise inventory to current computation masks."""
from prepare_carrand_region143_context_v3 import ROOT,T,E,ref
from carrand_durable_metadata_v1 import save
old='inspect_carrand_texture_requirements_v1.py';new='inspect_carrand_growth_requirements_v1.py'
original=(ROOT/T/old).read_text(encoding='utf-8-sig');text=original
changes=[("'saved_own'","'candidate_growth_own'"),('CARRAND_TEXTURE_DRIVER_REQUIREMENTS_v1','CARRAND_GROWTH_DRIVER_REQUIREMENTS_v1')]
for before,after in changes:
    assert text.count(before)==(2 if before=="'saved_own'" else 1);text=text.replace(before,after)
compile(text,new,'exec');restored=text
for before,after in reversed(changes):restored=restored.replace(after,before)
assert restored==original
with (ROOT/T/new).open('x',encoding='utf-8',newline='\n') as f:f.write(text)
save(E+'carrand_growth_requirements_adaptation_v1.json',dict(passed=True,metadata_only=True,original=ref(T+old),adapted=ref(T+new),changes=changes,reverse_source_exact=True,scope='Measure whole original hills, registered island groups and saved noise coverage with actual verified candidate masks. Proposed extensions and registered group bounds are inputs for subsequent independent closure; this inventory does not admit preparation.'))
print('Whole-feature/noise requirement inspector staged.')
