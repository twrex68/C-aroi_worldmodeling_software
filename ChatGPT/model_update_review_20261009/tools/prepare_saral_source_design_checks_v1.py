import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=R/'ChatGPT/world_model/profiles';E=R/'ChatGPT/world_model/evidence'
paths=dict(source=E/'saral_source_core_v1.work/SARAL_PRE_CARRY_SOURCE_CORE_v1.json',designed=E/'saral_source_design_v2.work/SARAL_DESIGNED_SOURCE_CORE_v2.json',first_design=E/'saral_source_design_v1.work/SARAL_DESIGNED_SOURCE_CORE_v1.json',bank=E/'saral_valley_grade_adoption_v2.work/SARAL_NATIVE_BANK_SOURCE_v6.json',valley=E/'saral_valley_grade_adoption_v2.work/SARAL_NATIVE_VALLEY_SOURCE_v2.json')
with (P/'saral_source_design_verify_v1.json').open('x',encoding='utf-8') as f:json.dump(dict(inputs={k:dict(path=p.relative_to(R).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for k,p in paths.items()}),f,indent=2);f.write('\n')
