"""Write the same reviewed local commit/release procedure for the316 boundary."""
from prepare_carrand_region143_context_v3 import ROOT,T

source=(ROOT/T/'commit_carrand_all_owner_context_v1.py').read_text(encoding='utf-8')
for old,new in (
    ('all_owner_postfit_context_v1','postfit_pass_records_v1'),
    ('carrand_all_owner_context_delivery_v1','carrand_postfit_pass_delivery_v1'),
    ('carrand_system_contract_v120','carrand_system_contract_v121'),
    ('commit_carrand_all_owner_context_v1.py','commit_carrand_postfit_passes_v1.py'),
    ('Verify complete Carrand fitting components for all126 owners','Assemble and verify original Carrand post-growth pass records'),
    ('step\']==301','step\']==316'),('next_step=301','next_step=316'),
    ('Region 121 completed 300/600','Region 121 completed 315/600'),
    ('before 301','before 316'),('at 301','at 316'),('step 301','step 316'),
    ('step301','step316'),('Contract120','Contract121'),('Catalogue68','Catalogue69'),
    ('All126 complete-component selections and independent checks passed. Catalogue69 preserves all prior and new assets. Resume unchanged erosion at301; full numerical context, whole fits and hydrology remain pending.',
     'Original pass records and fresh unchanged saddle replay passed. Catalogue69 preserves all prior and new assets. Resume unchanged erosion at316; lone neighborhoods, full numerical context, whole fits and hydrology remain pending.'),
):source=source.replace(old,new)
with (ROOT/T/'commit_carrand_postfit_passes_v1.py').open('x',encoding='utf-8',newline='\n') as f:f.write(source)
print('Prepared316 commit/release helper.')
