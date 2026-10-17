"""Reversible adaptation of existing complete raw-context assembly and proof."""
from prepare_carrand_region143_context_v3 import ROOT,T,E,ref
from carrand_durable_metadata_v1 import save
edits={
 'assemble_carrand_texture_raw_context_v1.py':('assemble_carrand_growth_raw_context_v1.py',[
  ("doc['inputs']['plan']==cfg['inputs']['plan']", "doc['inputs']['plan']==cfg['inputs']['context_schedule']"),
  ('texture_region_','growth_region_'),
  ('CARRAND_TEXTURE_RAW_CONTEXTS_v1','CARRAND_GROWTH_RAW_CONTEXTS_v1')]),
 'verify_carrand_texture_raw_context_v1.py':('verify_carrand_growth_raw_context_v1.py',[
  ('texture_region_','growth_region_'),
  ('all28670_owned_indices_unique','all1374641_initial_source_indices_unique'),
  ("plan['owned_cells']==28670", "plan['owned_cells']==1374641"),
  ('CARRAND_TEXTURE_RAW_CONTEXTS_VERIFIED_v1','CARRAND_GROWTH_RAW_CONTEXTS_VERIFIED_v1'),
  ('across all59 regions','across all52 regions')])}
rows=[]
for old,(new,changes) in edits.items():
    original=(ROOT/T/old).read_text(encoding='utf-8-sig');text=original
    for before,after in changes:
        assert text.count(before)==1,(old,before,text.count(before));text=text.replace(before,after)
    compile(text,new,'exec');restored=text
    for before,after in reversed(changes):restored=restored.replace(after,before)
    assert restored==original
    with (ROOT/T/new).open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    rows.append(dict(original=ref(T+old),adapted=ref(T+new),changes=[dict(before=b,after=a) for b,a in changes],reverse_source_exact=True))
save(E+'carrand_growth_raw_context_adaptation_v1.json',dict(passed=True,metadata_only=True,records=rows,source_arithmetic_unchanged=True,physical_verifier_unchanged=True,scope='Raw pre-saddle source buffers and rings assembled with the original initial source mask. Verified post-saddle candidate masks remain separately retained and must be carried at the saddle stage; no fitting target promotion.'))
print('Raw context assembly and independent proof staged.')
