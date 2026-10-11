"""Immutable correction of native feature-boundary eligibility."""
import json, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
T=ROOT/'ChatGPT/model_update_review_20261009/tools';P=ROOT/'ChatGPT/world_model/profiles'
def ref(p):return dict(path=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def put(p,v):
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
src=(T/'carrand_saral_terrain_reader_v10.py').read_text(encoding='utf-8')
src=src.replace('        selected = np.flatnonzero(inside)', '''        # At exact native centres ownership is discrete. A spherical
        # round trip must not create fractional feature traces on plain cells.
        ii = np.flatnonzero(inside)
        integer = (y[ii] == np.rint(y[ii])) & (x[ii] == np.rint(x[ii]))
        b = self.bank_source_bbox
        code = self.bank_source_code[np.rint(y[ii]).astype(int)-b[0], np.rint(x[ii]).astype(int)-b[2]]
        inside[ii[integer & ((code & 7) != 2)]] = False
        selected = np.flatnonzero(inside)''')
with (T/'carrand_saral_terrain_reader_v11.py').open('x',encoding='utf-8',newline='\n') as f:f.write(src)
m=json.loads((P/'carrand_saral_terrain_v12.json').read_text(encoding='utf-8'));m['schema']='carrand-saral-terrain-manifest-v13';m['reader']=ref(T/'carrand_saral_terrain_reader_v11.py')
m['native_boundary_rule']='Exact native centres use discrete mapped-feature ownership; fractional spherical round-trip traces cannot grade an adjacent native plain.'
put(P/'carrand_saral_terrain_v13.json',m)
p=json.loads((P/'saral_valley_grade_adoption_v1.json').read_text(encoding='utf-8'));p['inputs']['terrain']=ref(P/'carrand_saral_terrain_v13.json');put(P/'saral_valley_grade_adoption_v2.json',p)
src=(T/'adopt_saral_valley_grade_v1.py').read_text(encoding='utf-8').replace('reader_v10','reader_v11').replace("adoption_v1.json'","adoption_v2.json'").replace('SARAL_NATIVE_VALLEY_SOURCE_v1','SARAL_NATIVE_VALLEY_SOURCE_v2').replace('SARAL_NATIVE_BANK_SOURCE_v5','SARAL_NATIVE_BANK_SOURCE_v6')
src=src.replace("checks['only_mapped_bank_controls_graded']", "checks['only_mapped_bank_controls_graded']")
with (T/'adopt_saral_valley_grade_v2.py').open('x',encoding='utf-8',newline='\n') as f:f.write(src)
print('Corrected native eligibility; fresh reader, profile and adoption v2 created.')
