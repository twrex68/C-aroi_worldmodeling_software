"""Adapt the exact boundary commit/release workflow to source-coverage milestone126."""
from prepare_carrand_region143_context_v3 import ROOT,T
source=(ROOT/T/'commit_carrand_unowned_context_v1.py').read_text(encoding='utf-8')
for old,new in (
    ('unowned_height_context_v1','uncovered_source_v1'),('carrand_unowned_context_delivery_v1','carrand_uncovered_source_delivery_v1'),
    ('carrand_system_contract_v125','carrand_system_contract_v126'),('commit_carrand_unowned_context_v1.py','commit_carrand_uncovered_source_v1.py'),
    ('Verify Carrand unowned heights and original erosion-domain membership','Complete verified Carrand missing-source coverage with all original fields'),
    ('384/600','394/600'),('385','395'),('Contract125','Contract126'),('Catalogue73','Catalogue74'),
    ('Unowned prepared heights and original domain membership independently verified; broad movable label corrected to unprotected. Catalogue74 preserves all assets. Resume unchanged erosion at395. Active unowned and uncovered context, fitting and hydrology remain pending; no new erosion ownership.',
     'All923611 missing source coordinates recovered with60 original fields and complete paired-window/physical/byte verification. Catalogue74 preserves every asset and the schema fix. Resume unchanged erosion at395. Source preparation, evolved context, whole fitting and hydrology remain pending; no new erosion ownership.'),
):source=source.replace(old,new)
with (ROOT/T/'commit_carrand_uncovered_source_v1.py').open('x',encoding='utf-8',newline='\n') as f:f.write(source)
print('Prepared395 commit/release helper.')
