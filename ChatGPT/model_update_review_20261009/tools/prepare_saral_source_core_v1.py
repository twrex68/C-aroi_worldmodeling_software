import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=R/'ChatGPT/world_model/profiles';E=R/'ChatGPT/world_model/evidence'
paths=dict(neighbours=E/'saral_source_neighbours_v1.work/SARAL_SOURCE_NEIGHBOURS_v1.json',margin_context=E/'saral_margin_context_v1.work/SARAL_MARGIN_CONTEXT_v1.json',margins=E/'saral_margin_fields_v1.work/SARAL_ORDINARY_MARGIN_FIELDS_v1.json',range=E/'saral_range_fields_v1.work/SARAL_RANGE_FIELDS_v1.json')
with (P/'saral_source_core_v1.json').open('x',encoding='utf-8') as f:json.dump(dict(inputs={k:dict(path=p.relative_to(R).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for k,p in paths.items()}),f,indent=2);f.write('\n')
