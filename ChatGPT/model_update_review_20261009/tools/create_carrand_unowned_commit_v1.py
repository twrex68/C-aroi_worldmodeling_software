"""Prepare the existing exact-boundary commit workflow for milestone125."""
from prepare_carrand_region143_context_v3 import ROOT,T

source=(ROOT/T/'commit_carrand_pass19_v1.py').read_text(encoding='utf-8')
for old,new in (
    ('pass19_context_v1','unowned_height_context_v1'),('carrand_pass19_delivery_v1','carrand_unowned_context_delivery_v1'),
    ('carrand_system_contract_v124','carrand_system_contract_v125'),('commit_carrand_pass19_v1.py','commit_carrand_unowned_context_v1.py'),
    ('Reconstruct Carrand pass19 and verify complete original record coverage','Verify Carrand unowned heights and original erosion-domain membership'),
    ('369/600','384/600'),('370','385'),('Contract124','Contract125'),('Catalogue72','Catalogue73'),
    ('Original pass19 source and saddle state reconstructed, combined records verified and all refined-envelope pass dependencies covered. Catalogue73 preserves all assets and setup fixes. Resume unchanged erosion at385. Full numerical context, fitting and hydrology remain pending; no new erosion ownership.',
     'Unowned prepared heights and original domain membership independently verified; broad movable label corrected to unprotected. Catalogue73 preserves all assets. Resume unchanged erosion at385. Active unowned and uncovered context, fitting and hydrology remain pending; no new erosion ownership.'),
):source=source.replace(old,new)
with (ROOT/T/'commit_carrand_unowned_context_v1.py').open('x',encoding='utf-8',newline='\n') as f:f.write(source)
print('Prepared385 commit/release helper.')
