import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=R/'ChatGPT/world_model/profiles';E=R/'ChatGPT/world_model/evidence'
def ref(p):return dict(path=p.relative_to(R).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
ctx=E/'saral_margin_context_v1.work/SARAL_MARGIN_CONTEXT_v1.json';d=json.loads(ctx.read_text(encoding='utf-8'))
v=dict(inputs=dict(context=ref(ctx),noise=ref(E/'saral_margin_noise_v2.work/SARAL_MARGIN_NOISE_v2.json'),source=d['inputs']['source'],native_grade=ref(E/'saral_valley_grade_adoption_v2.work/SARAL_NATIVE_VALLEY_SOURCE_v2.json')))
with (P/'saral_margin_fields_v1.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
