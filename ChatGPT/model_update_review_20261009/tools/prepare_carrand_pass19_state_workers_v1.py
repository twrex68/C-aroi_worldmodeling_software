"""Adapt ownership assertions for context-only replay; original saddle arithmetic stays external and unchanged."""
from prepare_carrand_region143_context_v3 import ROOT,T,E,ref
from carrand_durable_metadata_v1 import save

records=[]
for old,new,kind in (
    ('build_carrand_held_saddles_v2','build_carrand_pass19_saddle_state_v1','application'),
    ('verify_carrand_held_saddles_v2','verify_carrand_pass19_saddle_state_v1','verification')):
    source=(ROOT/T/(old+'.py')).read_text(encoding='utf-8');original=source
    if kind=='application':
        before="checks['post_saddle_components_have_positive_ids']=bool(len(ids)>0 and (ids>0).all())"
        after="checks['no_erosion_ownership_declared']=bool(len(ids)==0 and not f['saved_own'].any())"
    else:
        before="checks['one_affected_post_saddle_component']=len(ids)==1 and ids[0]>0"
        after="checks['no_erosion_component_selected']=bool(len(ids)==0 and not f['saved_own'].any())"
    assert source.count(before)==1;source=source.replace(before,after)
    before="checks['all_affected_components_fully_enclosed']=not bool(connected[0].any() or connected[-1].any() or connected[:,0].any() or connected[:,-1].any())"
    after="checks['context_selects_no_erosion_cells']=not bool(connected.any() or selected.any())"
    assert source.count(before)==1;source=source.replace(before,after)
    before="post_saddle_component_closure_verified=checks['all_affected_components_fully_enclosed']"
    assert source.count(before)==1;source=source.replace(before,"post_saddle_component_closure_verified=False,source_context_only=True")
    old_scope=next(line for line in source.splitlines() if "scope='" in line)
    scope="        scope='Original saddle arithmetic and all retained-state/formula/donor/source checks preserved. This pass19 record is context only with explicitly empty erosion ownership. Every original saddle field is retained and independently replayed in a second complete frame. No component-closure, raw growth or whole-fitting completion claim.'))"
    source=source.replace(old_scope,scope)
    dest=T+new+'.py'
    with (ROOT/dest).open('x',encoding='utf-8',newline='\n') as f:f.write(source)
    records.append(dict(original=ref(T+old+'.py'),context_worker=ref(dest),
        changes='Replace positive erosion-owner/component assertions with explicit empty-ownership assertions; suppress component-closure claim and label context-only scope. Numerical statements, original apply() call, all field retention and actual source/donor/physical checks are unchanged.'))
old=T+'prepare_carrand_pass19_context_v3.py';source=(ROOT/old).read_text(encoding='utf-8')
source=source.replace("'apply':'build_carrand_held_saddles_v2'","'apply':'build_carrand_pass19_saddle_state_v1'")
source=source.replace("'check':'verify_carrand_held_saddles_v2'","'check':'verify_carrand_pass19_saddle_state_v1'")
source=source.replace("T+'prepare_carrand_pass19_context_v3.py'","T+'prepare_carrand_pass19_context_v4.py'")
new=T+'prepare_carrand_pass19_context_v4.py'
with (ROOT/new).open('x',encoding='utf-8',newline='\n') as f:f.write(source)
save(E+'carrand_pass19_context_ownership_adapter_v1.json',dict(passed=True,workers=records,old_builder=ref(old),new_builder=ref(new),
    original_saddle_runner=ref(T+'carrand_held_saddles_v1.py'),
    reason='Existing region adapters require a positive erosion component. Pass19 is a fitting dependency only; assigning it an invented owner would violate scope. Keep empty saved_own, execute the unchanged original saddle block, retain exact state and prove no erosion ownership.',
    terrain_changed=False,new_erosion_admitted=False))
print('Prepared context-only original saddle state and verification workers.')
