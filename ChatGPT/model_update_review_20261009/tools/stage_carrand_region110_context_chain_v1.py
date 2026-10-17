"""Fresh setup versions for the one real-context extension; numerical workers unchanged."""
from prepare_carrand_region143_context_v3 import ROOT,T,E,ref
from carrand_durable_metadata_v1 import save
changes={
'prepare_carrand_growth_raw_context_v2.py':('prepare_carrand_growth_raw_context_v3.py',[
 ("TAG='growth_extensions_v1';PLAN=E+'carrand_growth_raw_context_plan_v2.json'","TAG='region110_context_v1';PLAN=E+'carrand_growth_raw_context_plan_v3.json'"),
 ('carrand_growth_extensions_export_v1','carrand_region110_context_export_v1'),('carrand_growth_extensions_plan_v1','carrand_region110_context_export_plan_v1'),
 ('carrand_growth_expanded_source_bridge_v1','carrand_growth_expanded_source_bridge_v2'),('carrand_growth_raw_context_plan_v1','carrand_growth_raw_context_plan_v2'),
 ('carrand_growth_raw_contexts_verified_v1','carrand_growth_raw_contexts_verified_v2'),('carrand_growth_raw_contexts_v1','carrand_growth_raw_contexts_v2'),
 ('11249003','11266027'),("stem='carrand_growth_raw_contexts_v2'","stem='carrand_growth_raw_contexts_v3'"),("stem='carrand_growth_raw_contexts_verified_v2'","stem='carrand_growth_raw_contexts_verified_v3'"),
 ("stage='extended_context_'+key","stage='region110_context_'+key"),("stage='extended_raw_assembled'","stage='region110_raw_assembled'"),
 ('prepare_carrand_growth_raw_context_v2.py','prepare_carrand_growth_raw_context_v3.py'),('six exact whole-feature extensions','one real neighboring-upland context extension')]),
'prepare_carrand_growth_expanded_saddles_v2.py':('prepare_carrand_growth_expanded_saddles_v3.py',[
 ('growth_extensions_v1','region110_context_v1'),('growth_raw_contexts_v2','growth_raw_contexts_v3'),('growth_raw_contexts_verified_v2','growth_raw_contexts_verified_v3'),
 ('growth_expanded_source_bridge_v2','growth_expanded_source_bridge_v3'),('growth_expanded_raw_region_%03d_v2','growth_expanded_raw_region_%03d_v3'),
 ('prepare_carrand_growth_expanded_saddles_v2','prepare_carrand_growth_expanded_saddles_v3'),("stem='carrand_growth_expanded_saddles_v2'","stem='carrand_growth_expanded_saddles_v3'"),("stem='carrand_growth_expanded_saddles_verified_v2'","stem='carrand_growth_expanded_saddles_verified_v3'")]),
'prepare_carrand_growth_spatial_v2.py':('prepare_carrand_growth_spatial_v3.py',[
 ('growth_extensions_v1','region110_context_v1'),('growth_expanded_saddles_v2','growth_expanded_saddles_v3'),('growth_expanded_saddles_verified_v2','growth_expanded_saddles_verified_v3'),
 ('growth_raw_context_plan_v2','growth_raw_context_plan_v3'),('prepare_carrand_growth_spatial_v2.py','prepare_carrand_growth_spatial_v3.py'),("stem='carrand_growth_spatial_measurements_v2'","stem='carrand_growth_spatial_measurements_v3'")]),
'prepare_carrand_growth_requirements_v3.py':('prepare_carrand_growth_requirements_v4.py',[
 ('growth_extensions_v1','region110_context_v1'),('growth_spatial_measurements_v2','growth_spatial_measurements_v3'),('prepare_carrand_growth_requirements_v3.py','prepare_carrand_growth_requirements_v4.py'),("stem='carrand_growth_driver_requirements_v3'","stem='carrand_growth_driver_requirements_v4'")])}
records=[]
for old,(new,replacements) in changes.items():
    original=(ROOT/T/old).read_text(encoding='utf-8');text=original
    for before,after in replacements:assert before in text,(old,before);text=text.replace(before,after)
    compile(text,new,'exec')
    with (ROOT/T/new).open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    records.append(dict(original=ref(T+old),adapted=ref(T+new),changes=replacements))
save(E+'carrand_region110_context_chain_setup_v1.json',dict(passed=True,metadata_only=True,records=records,numerical_workers_unchanged=True,scope='Fresh manifests and outputs for the actual neighboring-upland extension. All original numerical assembler, physical verifier, saddle operators and spatial measurement equations unchanged.'))
print('Region110 context chain staged.')
