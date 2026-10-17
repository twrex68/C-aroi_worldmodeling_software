"""Fresh setup names for unchanged original saddle operators on enlarged frames."""
from prepare_carrand_region143_context_v3 import ROOT,T
old='prepare_carrand_growth_expanded_saddles_v1.py';new='prepare_carrand_growth_expanded_saddles_v2.py'
text=(ROOT/T/old).read_text(encoding='utf-8')
for before,after in [('growth_raw_context_v1','growth_extensions_v1'),('growth_raw_contexts_v1','growth_raw_contexts_v2'),('growth_raw_contexts_verified_v1','growth_raw_contexts_verified_v2'),('growth_expanded_source_bridge_v1','growth_expanded_source_bridge_v2'),('growth_expanded_raw_region_%03d_v1','growth_expanded_raw_region_%03d_v2'),('prepare_carrand_growth_expanded_saddles_v1','prepare_carrand_growth_expanded_saddles_v2'),("stem='carrand_growth_expanded_saddles_v1'","stem='carrand_growth_expanded_saddles_v2'"),("stem='carrand_growth_expanded_saddles_verified_v1'","stem='carrand_growth_expanded_saddles_verified_v2'")]:
    assert before in text,before;text=text.replace(before,after)
compile(text,new,'exec')
with (ROOT/T/new).open('x',encoding='utf-8',newline='\n') as f:f.write(text)
print('Enlarged-context saddle setup staged.')
