"""Write a versioned commit/release helper using the existing exact procedure."""
from prepare_carrand_region143_context_v3 import ROOT,T

source=(ROOT/T/'commit_carrand_remaining_fit_columns_v1.py').read_text(encoding='utf-8')
for old,new in (
    ('remaining_fit_columns_v1','all_owner_postfit_context_v1'),
    ('carrand_remaining_columns_delivery_v1','carrand_all_owner_context_delivery_v1'),
    ('carrand_system_contract_v119','carrand_system_contract_v120'),
    ('commit_carrand_all_owner_postfit_context_v1.py','commit_carrand_all_owner_context_v1.py'),
    ('Preserve and verify remaining Carrand owned fitting controls','Verify complete Carrand fitting components for all126 owners'),
    ('step\']==282','step\']==301'),('next_step=282','next_step=301'),
    ('Region 121 completed 281/600','Region 121 completed 300/600'),
    ('before 282','before 301'),('at 282','at 301'),('step 282','step 301'),
    ('step282','step301'),('Contract119','Contract120'),('Catalogue67','Catalogue68'),
    ('All three remaining owned-column packs and independent checks passed. Catalogue68 preserves all prior and new assets. Resume unchanged erosion at282; complete spatial state, whole fits and hydrology remain pending.',
     'All126 complete-component selections and independent checks passed. Catalogue68 preserves all prior and new assets. Resume unchanged erosion at301; full numerical context, whole fits and hydrology remain pending.'),
):
    source=source.replace(old,new)
with (ROOT/T/'commit_carrand_all_owner_context_v1.py').open('x',encoding='utf-8',newline='\n') as f:f.write(source)
print('Prepared the exact301 commit/release procedure.')
