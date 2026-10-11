import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=R/'ChatGPT/world_model/profiles';E=R/'ChatGPT/world_model/evidence'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def ref(p):return dict(path=p.relative_to(R).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
a=read(P/'carrand_source_context_v1.json')['inputs'];g=read(P/'carrand_regional_context_v1.json')['inputs'];f=read(P/'carrand_fjord_support_v2.json')['inputs'];m=read(P/'saral_margin_context_v1.json')['inputs']
i={k:a[k] for k in ['partition','z13','reference']};i.update(ranges=m['ranges'],original_context=m['context'],margin_context=ref(E/'saral_margin_context_v1.work/SARAL_MARGIN_CONTEXT_v1.json'),regional_support=g['support'],fjord_districts=f['districts'],inventory=g['inventory'],args=g['args'])
with (P/'saral_source_neighbours_v1.json').open('x',encoding='utf-8') as f:json.dump(dict(inputs=i),f,indent=2);f.write('\n')
