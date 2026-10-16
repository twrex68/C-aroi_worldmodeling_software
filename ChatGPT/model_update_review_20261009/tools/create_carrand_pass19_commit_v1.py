"""Prepare the reviewed commit/release procedure for exact boundary370."""
from prepare_carrand_region143_context_v3 import ROOT,T

source=(ROOT/T/'commit_carrand_lone_eligibility_v1.py').read_text(encoding='utf-8')
for old,new in (
    ('lone_lowering_eligibility_v1','pass19_context_v1'),('carrand_lone_eligibility_delivery_v1','carrand_pass19_delivery_v1'),
    ('carrand_system_contract_v123','carrand_system_contract_v124'),('commit_carrand_lone_eligibility_v1.py','commit_carrand_pass19_v1.py'),
    ('Refine Carrand lone lowering dependencies against original eligibility','Reconstruct Carrand pass19 and verify complete original record coverage'),
    ('361/600','369/600'),('362','370'),('Contract123','Contract124'),('Catalogue71','Catalogue72'),
    ('Original lowering eligibility, owned-source agreement and independent mask-graph checks passed. Catalogue72 preserves all assets. Resume unchanged erosion at370. Surviving context, pass19, complete numerical fitting and hydrology remain pending; no new erosion admitted.',
     'Original pass19 source and saddle state reconstructed, combined records verified and all refined-envelope pass dependencies covered. Catalogue72 preserves all assets and setup fixes. Resume unchanged erosion at370. Full numerical context, fitting and hydrology remain pending; no new erosion ownership.'),
):source=source.replace(old,new)
with (ROOT/T/'commit_carrand_pass19_v1.py').open('x',encoding='utf-8',newline='\n') as f:f.write(source)
print('Prepared370 commit/release helper.')
