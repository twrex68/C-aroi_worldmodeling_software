"""Prepare the exact local commit/release procedure for the verified362 boundary."""
from prepare_carrand_region143_context_v3 import ROOT,T

source=(ROOT/T/'commit_carrand_lone_dependencies_v1.py').read_text(encoding='utf-8')
for old,new in (
    ('lone_spatial_dependencies_v1','lone_lowering_eligibility_v1'),
    ('carrand_lone_dependencies_delivery_v1','carrand_lone_eligibility_delivery_v1'),
    ('carrand_system_contract_v122','carrand_system_contract_v123'),
    ('commit_carrand_lone_dependencies_v1.py','commit_carrand_lone_eligibility_v1.py'),
    ('Verify original Carrand lone spatial bounds and preserve checker fix','Refine Carrand lone lowering dependencies against original eligibility'),
    ('337/600','361/600'),('338','362'),('Contract122','Contract123'),('Catalogue70','Catalogue71'),
    ('Original lone geometry bounds and independent graph checks passed; verifier failure/fix retained. Catalogue71 preserves all assets. Resume unchanged erosion at362. Refine conservative dependencies before new erosion admission; full numerical context, whole fits and hydrology remain pending.',
     'Original lowering eligibility, owned-source agreement and independent mask-graph checks passed. Catalogue71 preserves all assets. Resume unchanged erosion at362. Surviving context, pass19, complete numerical fitting and hydrology remain pending; no new erosion admitted.'),
):source=source.replace(old,new)
with (ROOT/T/'commit_carrand_lone_eligibility_v1.py').open('x',encoding='utf-8',newline='\n') as f:f.write(source)
print('Prepared362 commit/release helper.')
