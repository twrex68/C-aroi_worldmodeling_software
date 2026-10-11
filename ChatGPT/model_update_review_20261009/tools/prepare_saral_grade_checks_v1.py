"""Bind adopted native controls and verification profiles."""
import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[3];T=R/'ChatGPT/model_update_review_20261009/tools';P=R/'ChatGPT/world_model/profiles';E=R/'ChatGPT/world_model/evidence'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def ref(p):return dict(path=p.relative_to(R).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def put(p,v):
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,indent=2);f.write('\n')
m=read(P/'carrand_saral_terrain_v13.json');m['schema']='carrand-saral-terrain-manifest-v14'
m['inputs']['native_bank_control']=ref(E/'saral_valley_grade_adoption_v2.work/SARAL_NATIVE_BANK_SOURCE_v6.json');m['inputs']['native_valley_control']=ref(E/'saral_valley_grade_adoption_v2.work/SARAL_NATIVE_VALLEY_SOURCE_v2.json');put(P/'carrand_saral_terrain_v14.json',m)
put(P/'saral_system_feature_verify_v2.json',dict(control=ref(P/'carrand_saral_terrain_v14.json')))
src=(T/'verify_saral_system_features_v1.py').read_text(encoding='utf-8').replace('reader_v9 as reader','reader_v11 as reader').replace('saral_system_feature_verify_v1','saral_system_feature_verify_v2').replace('combined v9 approved-feature-cut','combined v11 approved-valley-grade').replace('Broader valley grading, continuous mean assembly','Continuous mean assembly')
src=src.replace('PROFILE=','import saral_valley_grade_reader_v1 as grading\nimport build_saral_valley_context_v1 as grade_geom\nPROFILE=')
src=src.replace('[reader,bank_prior','[grading,grade_geom,reader,bank_prior')
with (T/'verify_saral_system_features_v2.py').open('x',encoding='utf-8',newline='\n') as f:f.write(src)
paths=dict(terrain=P/'carrand_saral_terrain_v14.json',study=E/'saral_valley_grade_study_v1.work/SARAL_VALLEY_GRADE_STUDY_v1.json',native_grade=E/'saral_valley_grade_adoption_v2.work/SARAL_NATIVE_VALLEY_SOURCE_v2.json',old_bank=E/'saral_feature_cut_adoption_v2.work/SARAL_NATIVE_BANK_SOURCE_v4.json',new_bank=E/'saral_valley_grade_adoption_v2.work/SARAL_NATIVE_BANK_SOURCE_v6.json',failed_native=E/'saral_valley_grade_adoption_v1.work/SARAL_NATIVE_VALLEY_SOURCE_v1.json')
put(P/'saral_grade_integration_verify_v1.json',dict(inputs={k:ref(p) for k,p in paths.items()}))
