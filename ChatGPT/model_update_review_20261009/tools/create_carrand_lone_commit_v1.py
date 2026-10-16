"""Write the reviewed local commit/release procedure for boundary338."""
from prepare_carrand_region143_context_v3 import ROOT,T

source=(ROOT/T/'commit_carrand_postfit_passes_v1.py').read_text(encoding='utf-8')
for old,new in (
    ('postfit_pass_records_v1','lone_spatial_dependencies_v1'),
    ('carrand_postfit_pass_delivery_v1','carrand_lone_dependencies_delivery_v1'),
    ('carrand_system_contract_v121','carrand_system_contract_v122'),
    ('commit_carrand_postfit_passes_v1.py','commit_carrand_lone_dependencies_v1.py'),
    ('Assemble and verify original Carrand post-growth pass records','Verify original Carrand lone spatial bounds and preserve checker fix'),
    ('step\']==316','step\']==338'),('next_step=316','next_step=338'),
    ('Region 121 completed 315/600','Region 121 completed 337/600'),
    ('before 316','before 338'),('at 316','at 338'),('step 316','step 338'),
    ('step316','step338'),('Contract121','Contract122'),('Catalogue69','Catalogue70'),
    ('Original pass records and fresh unchanged saddle replay passed. Catalogue70 preserves all prior and new assets. Resume unchanged erosion at316; lone neighborhoods, full numerical context, whole fits and hydrology remain pending.',
     'Original lone geometry bounds and independent graph checks passed; verifier failure/fix retained. Catalogue70 preserves all assets. Resume unchanged erosion at338. Refine conservative dependencies before new erosion admission; full numerical context, whole fits and hydrology remain pending.'),
):source=source.replace(old,new)
with (ROOT/T/'commit_carrand_lone_dependencies_v1.py').open('x',encoding='utf-8',newline='\n') as f:f.write(source)
print('Prepared338 commit/release helper.')
