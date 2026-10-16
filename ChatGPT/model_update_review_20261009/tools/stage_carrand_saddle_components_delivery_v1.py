"""Create a milestone-specific release helper without changing earlier helpers."""
from prepare_carrand_region143_context_v3 import ROOT,T
old=T+'commit_carrand_growth_sources_v1.py';new=T+'commit_carrand_saddle_components_v1.py'
s=(ROOT/old).read_text(encoding='utf-8')
replacements=[('commit_carrand_growth_sources_v1','commit_carrand_saddle_components_v1'),('carrand_growth_sources_delivery_v1','carrand_saddle_components_delivery_v1'),('growth_source_v1','pass2122_v1'),('v128','v129'),('Contract128','Contract129'),('424','431'),('425','432'),('Catalogue76','Catalogue77'),('Preserve and verify complete Carrand computational source regions','Verify original saddle state and complete Carrand context components'),('after complete source preservation','after verified saddle component preservation'),('All52 complete computational source regions independently verified and retained. Catalogue77 preserves every prior asset and new source array. Resume unchanged erosion at432. Original pass effects, actual growth closure and transient preparation remain pending; no new fitting targets or extra erosion admitted.','All 52 computation-only component candidates and original saddle fields are independently verified and retained. Catalogue77 preserves every prior asset and new array. Resume unchanged erosion at432. Native transient preparation, working-grid proofs and further erosion admission remain pending; existing fitting targets stay fixed.')]
for before,after in replacements:
    assert before in s,before;s=s.replace(before,after)
compile(s,new,'exec')
with (ROOT/new).open('x',encoding='utf-8',newline='\n') as f:f.write(s)
print('Fresh contract129 commit/release helper staged.')
