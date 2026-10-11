import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=R/'ChatGPT/world_model/profiles';E=R/'ChatGPT/world_model/evidence'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def ref(p):return dict(path=p.relative_to(R).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
old=read(P/'carrand_gap_range_v1.json')['inputs'];i={k:old[k] for k in ['source','partition','ranges','aux','holes','z13','ruled','atlas','structure','v13_report','transform']};i['fabric']=old['prefix']
i.update(context=ref(E/'saral_source_neighbours_v1.work/SARAL_SOURCE_NEIGHBOURS_v1.json'),margin_context=ref(E/'saral_margin_context_v1.work/SARAL_MARGIN_CONTEXT_v1.json'),noise=ref(E/'saral_margin_noise_v2.work/SARAL_MARGIN_NOISE_v2.json'))
with (P/'saral_range_fields_v1.json').open('x',encoding='utf-8') as f:json.dump(dict(inputs=i),f,indent=2);f.write('\n')
