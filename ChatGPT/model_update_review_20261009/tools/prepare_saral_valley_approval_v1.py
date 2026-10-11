"""One-shot approval/profile bookkeeping; no numerical terrain work."""
import json
import hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
PKG=ROOT/'ChatGPT/world_model'
def read(p):return json.loads((ROOT/p).read_bytes().decode('utf-8'))
def ref(p):return dict(path=p,sha256=hashlib.sha256((ROOT/p).read_bytes()).hexdigest())
def put(p,v):
    with (ROOT/p).open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
grade=ref('ChatGPT/world_model/evidence/saral_valley_grade_v3.work/SARAL_VALLEY_GRADE_v3.json')
ap='ChatGPT/world_model/profiles/saral_valley_grade_approval_v1.json'
put(ap,dict(schema='saral-valley-grade-author-approval-v1',author_reply='approved',approved=True,
    scope='Surrounding mountain/hill grading shown in the accepted 80 km review views, around the previously approved tributary cuts.',
    grade=grade,review=ref('ChatGPT/world_model/evidence/saral_valley_grade_review_v1.work/SARAL_VALLEY_GRADE_REVIEW_v1.json'),
    plate=ref('ChatGPT/world_model/evidence/saral_valley_grade_review_v1.work/SARAL_VALLEY_GRADE_REVIEW_v1.png'),
    verification=ref('ChatGPT/world_model/evidence/saral_valley_grade_verified_v2.json'),
    source_shape_approved=True,terrain_adopted=False,hydrology_computed=False,
    implementation_standing='Displayed result accepted; numerical recipe parameters are implementation choices, not verbatim numerical author rulings. Continue source integration and full terrain verification.'))
m=read('ChatGPT/world_model/profiles/carrand_saral_terrain_v11.json');m['schema']='carrand-saral-terrain-manifest-v12'
m['inputs'].update(valley_grade=grade,valley_grade_approval=ref(ap))
m['reader']=ref('ChatGPT/model_update_review_20261009/tools/carrand_saral_terrain_reader_v10.py')
m['valley_grade_reader']=ref('ChatGPT/model_update_review_20261009/tools/saral_valley_grade_reader_v1.py')
m['land_role']='Approved bank cuts and broader valley-grade source targets. Exact analytic water and inner-bank priority retained. Native mean controls remain separately reconciled. Full fresh production stages unfinished.'
mp='ChatGPT/world_model/profiles/carrand_saral_terrain_v12.json';put(mp,m)
put('ChatGPT/world_model/profiles/saral_valley_grade_adoption_v1.json',dict(inputs=dict(approval=ref(ap),terrain=ref(mp),native_bank=m['inputs']['native_bank_control'])))
print('Approval, terrain manifest v12 and adoption profile created.')
