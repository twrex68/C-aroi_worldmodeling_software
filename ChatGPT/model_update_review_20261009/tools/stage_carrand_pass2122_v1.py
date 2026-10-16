"""Generalize the isolated context checks to the interacting original passes21/22."""
from prepare_carrand_region143_context_v3 import ROOT,T,E,ref
from carrand_durable_metadata_v1 import save

edits={
 'verify_carrand_pass19_context_v1.py':('verify_carrand_pass2122_context_v1.py',[
  ("checks.update(exact_original_held_pass19_mask=np.array_equal(mask,labels==19),only_pass19_present=set(np.unique(labels))=={0,19},\n        complete_1603_pass_cells=int(mask.sum())==1603", "expected=[r['label'] for r in plan['held_pass_dependencies']];assert expected==[21,22]\n    checks.update(exact_original_held_pass_masks=np.array_equal(mask,np.isin(labels,expected)),only_registered_passes_present=set(np.unique(labels))=={0,21,22},\n        complete_registered_pass_cells=int(mask.sum())==sum(r['cells'] for r in plan['held_pass_dependencies'])==1816"),
  ('CARRAND_PASS19_SOURCE_CONTEXT_v1','CARRAND_PASS2122_SOURCE_CONTEXT_v1')]),
 'build_carrand_pass19_saddle_state_v1.py':('build_carrand_pass2122_saddle_state_v1.py',[
  ('This pass19 record is context only', 'This joint pass21/22 record is context only')]),
 'verify_carrand_pass19_saddle_state_v1.py':('verify_carrand_pass2122_saddle_state_v1.py',[
  ('This pass19 record is context only', 'This joint pass21/22 record is context only')])}
records=[]
for old,(new,replacements) in edits.items():
    original=(ROOT/T/old).read_text(encoding='utf-8-sig');source=original
    for before,after in replacements:
        expected=2 if before=='CARRAND_PASS19_SOURCE_CONTEXT_v1' else 1
        assert source.count(before)==expected,(old,before,source.count(before));source=source.replace(before,after)
    compile(source,new,'exec');restored=source
    for before,after in reversed(replacements):restored=restored.replace(after,before)
    assert restored==original
    with (ROOT/T/new).open('x',encoding='utf-8',newline='\n') as f:f.write(source)
    records.append(dict(original=ref(T+old),adapted=ref(T+new),changes=[dict(before=b,after=a) for b,a in replacements],reverse_source_exact=True))
save(E+'carrand_pass2122_operator_adaptation_v1.json',dict(passed=True,metadata_only=True,records=records,numerical_saddle_arithmetic_changed=False,scope='Register exact joint pass21/22 source identity and describe the original context-only saddle operators correctly. Arithmetic, original geometry order, retained operand and alternate-frame checks are unchanged.'))
print('Joint pass21/22 source and original saddle checks staged.')
