"""Prepare exact committed-delivery release for the extension checkpoint."""
from prepare_carrand_region143_context_v3 import ROOT,T
old='commit_carrand_growth_spatial_v1.py';new='commit_carrand_growth_extensions_v1.py';text=(ROOT/T/old).read_text(encoding='utf-8')
for before,after in [('growth_spatial_v1','growth_extensions_v1'),('growth_spatial_delivery_v1','growth_extensions_delivery_v1'),('v132','v133'),('Contract132','Contract133'),('455','460'),('456','461'),('catalogue80','catalogue81'),('Original spatial dependencies and24 measured extension tiles surveyed/exported and retained','All six measured context extensions independently source/saddle verified and retained'),('Extension assembly, branch proof, nonlocal operands and original native preparation remain pending','Branch proof, nonlocal operands and original native preparation remain pending')]:
    assert before in text,before;text=text.replace(before,after)
compile(text,new,'exec')
with (ROOT/T/new).open('x',encoding='utf-8',newline='\n') as f:f.write(text)
print('Boundary461 commit/release helper staged.')
