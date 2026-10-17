"""Specialize committed-delivery release to the measured spatial checkpoint."""
from prepare_carrand_region143_context_v3 import ROOT,T
old='commit_carrand_growth_expanded_context_v1.py';new='commit_carrand_growth_spatial_v1.py'
text=(ROOT/T/old).read_text(encoding='utf-8')
changes=[('growth_raw_context_v1','growth_spatial_v1'),('growth_expanded_context_delivery_v1','growth_spatial_delivery_v1'),(old,new),('v131','v132'),('Contract131','Contract132'),('449','455'),('450','456'),('catalogue79','catalogue80'),('All52 expanded source contexts and original saddle state independently verified and retained','Original spatial dependencies and24 measured extension tiles surveyed/exported and retained'),('Nonlocal operands and original native preparation remain pending','Extension assembly, branch proof, nonlocal operands and original native preparation remain pending')]
for before,after in changes:assert before in text,before;text=text.replace(before,after)
compile(text,new,'exec')
with (ROOT/T/new).open('x',encoding='utf-8',newline='\n') as f:f.write(text)
print('Boundary456 commit/release helper staged.')
